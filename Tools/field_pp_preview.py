"""Record the S12 in-engine incident, return to the line and approach the tray.
Uses the practice menu, followed by G and regular W/S and V input. The final close shots are QA
cameras. All frames are rendered by UE. The audio comes from the two scene banks.
"""
from pathlib import Path
import argparse, subprocess, sys, json, math, re, shutil
import numpy as np
from scipy.io import wavfile
from field_reel import root,media,bank,rate,step,doc,ffmpeg,run_ffmpeg,check_movie,digest
from test_field import test
from test_field_pp import pos
FPS=24
PROFILE='PPReel'
LABELS={
    'Edge':'걸어가면 손이 받침대에 닿기 전에 멈춥니다.',
    'Back':'등을 대고 물러서도 팔과 허리가 받침대 밖에 있습니다.',
    'Printed':'판 위에 희미한 인쇄와 눌린 자국이 남아 있습니다.',
    'Wash':'회전하는 날개가 물에 뜬 PP 조각을 밀어냅니다.',
    'Drain':'배수판을 지나온 조각이 금속망 위에 쌓입니다.',
    'Flakes':'분쇄된 조각이 롤러 아래로 떨어집니다.',
    'Sheet':'절단면에는 두 겹의 판을 잇는 얇은 칸막이가 보입니다.'}
def track():
    seq=[]
    def op(command,key='',delay=0,**kw):seq.append(step(command,key,delay,**kw))
    def rec(key,frames):op('record',key,n=frames)
    def angle(key,eye,aim,fov,frames):
        op('cam',delay=7,fromPt=pos(eye),to=pos(aim),fov=fov)
        rec(key,frames)
    op('log','Menu',22)
    for n in (5,5,14):op('press','Three',n)
    op('press','G',11)
    op('press','R',2)
    rec('Film',13*FPS)
    rec('Rewind',60)
    op('press','E',10)
    # Walk the full distance from the practice return. No staged positions.
    op('log','Began')
    op('skin','Toward')
    op('down','W')
    rec('Walk',30)
    op('quiet',n=1,delay=1)
    op('cam',delay=1,fromPt=pos((248.,503.,191.)),to=pos((11.,369.,98.)),fov=65.)
    op('log','AtCut')
    rec('Step',18)
    op('up','W',0)
    rec('Edge',60)
    op('log','Bump')
    op('skin','Return')
    op('player',delay=4)
    def change_view():
        op('down','V',1)
        op('up','V',11)
    change_view()
    op('look',yaw=90.,pitch=-5.,delay=9)
    op('down','W',18)
    op('up','W',8)
    op('log','BackStart')
    op('down','S',34)
    op('up','S',10)
    op('log','Reverse')
    change_view()
    angle('Back',(-29.,557.,313.),(-13.,365.,84.),56.,65)
    op('skin','')
    angle('Flakes',(-172.,398.,144.),(-211.,239.,119.),52.,67)
    angle('Wash',(-825.,310.,333.),(-817.,136.,134.),64.,64)
    angle('Drain',(-1023.,493.,251.),(-813.,208.,139.),58.,69)
    angle('Printed',(-43.,343.,161.),(-74.,275.,107.),48.,61)
    angle('Sheet',(-92.,356.,126.),(-77.,286.,106.),46.,71)
    op('log','Finish',2)
    op('quit')
    return seq
def validate(name,seq):
    raw=(root/'Saved/Logs'/('Field-'+name+'.log')).read_text('utf8',errors='replace')
    clocks=re.findall(r'SF_TAKE_SCENE Film S12 f=(\d+) t=([\d.]+) step=([\d.]+)',raw)
    expected=next(x['n']for x in seq if x.get('key')=='Film')
    assert len(clocks)>24 and int(clocks[-1][0])==expected-1,clocks[-1:]
    assert max(abs(float(t)-(int(f)-1)/FPS) for f,t,_ in clocks[1:])<.05
    distances=[]
    for key in ['Began','Bump','BackStart','Reverse','Finish']:
        m=re.search('SF_CHECK '+key+r' act=12 .+? X=([-\d.]+) Y=([-\d.]+) Z=([-\d.]+)',raw)
        assert m,key
        x=float(m[1])+11046.
        if key=='Began':assert abs(x+81.)<1.
        else:assert -32.<x<22.,(key,x)
        distances.append(float(m[2])+10289.-323.57)
    cut=re.search(r'SF_CHECK AtCut act=12 .+? Y=([-\d.]+)',raw)
    assert cut and 85.<float(cut[1])+10289.-323.57<245.
    assert distances[0]>345. and distances[2]>131.,distances
    assert all(57.28<distances[i]<58.1 for i in (1,3,4)),distances
    assert not any(op['do'] in ('jump','enter','align','hand') for op in seq)
    print('Playback',clocks[0],clocks[-1],'lip distances',distances,flush=True)
    from test_field_operator import audit
    audit(name)
def mix(seq):
    counts={x['key']:round(x['n']*rate/FPS) for x in seq if x['do']=='record'}
    incident=np.fromfile(bank/'Cues/S12.pcm','<i2')
    assert len(incident)==counts['Film']
    out=np.zeros(sum(counts.values()),np.float32)
    out[:len(incident)]=incident
    edge=int(rate*.08)
    out[len(incident)-edge:len(incident)]*=np.linspace(1.,0.,edge)
    row=next(q for q in doc(bank/'FloorAudio.json')['drives'] if q['key'].startswith('S12 '))
    with (bank/'FloorAudio.pcm').open('rb') as f:
        f.seek(row['offset'])
        motor=np.fromfile(f,'<i2',count=row['count']).astype(np.float32)
    bed=out[len(incident):]
    bed[:]=np.resize(motor,len(bed))*row['gain']
    bed[:edge*4]*=np.linspace(0.,1.,4*edge)
    bed[-edge*6:]*=np.linspace(1.,0.,6*edge)
    assert np.max(np.abs(out))<32768 and np.std(bed)>20.
    return np.rint(out).astype('<i2')
def subtitles(seq,width,height):
    def stamp(f):
        q=round(f*100/FPS)
        return '0:%02d:%02d.%02d'%(q//6000,(q//100)%60,q%100)
    value=f"""[Script Info]
ScriptType: v4.00+
PlayResX: {width}
PlayResY: {height}
ScaledBorderAndShadow: yes
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Scene,Malgun Gothic,{round(height*.047)},&H00FFFFFF,&H00FFFFFF,&H131F170C,&H131F170C,1,0,0,0,100,100,0,0,3,9,0,2,25,25,{round(height*.069)},1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    index=0
    for item in seq:
        if item['do']!='record':continue
        key=item['key'];end=index+item['n']
        if key in LABELS:
            anchor=r'{\an8}' if key in ('Back','Flakes','Wash','Drain','Sheet') else ''
            value+=f'Dialogue: 0,{stamp(index+1)},{stamp(end-2)},Scene,,0,0,0,,{anchor}{LABELS[key]}\n'
        index=end
    return value
def export(name,folder,seq,width,height,keep):
    validate(name,seq)
    sections=[(x['key'],x['n']) for x in seq if x['do']=='record']
    frames=[folder/f'{k}_{i:04d}.png' for k,n in sections for i in range(n)]
    assert all(q.is_file() and q.stat().st_size>80 for q in frames)
    sound=folder/'Scene.wav'
    sub=folder/'Labels.ass'
    frames_count=len(frames)
    wavfile.write(sound,rate,mix(seq))
    sub.write_text(subtitles(seq,width,height),'utf-8-sig')
    media.mkdir(parents=True,exist_ok=True)
    target=media/'S12-PP.mp4'
    work=folder/'S12-PP.next.mp4'
    filters='ass=Labels.ass,fade=t=out:st=%.5f:d=0.32,scale=out_color_matrix=bt709'%(frames_count/FPS-.33)
    args=[ffmpeg,'-hide_banner','-nostdin','-loglevel','error','-y','-f','image2pipe','-framerate',FPS,
          '-c:v','png','-threads','2','-i','pipe:0','-i',sound,'-map','0:v:0','-map','1:a:0',
          '-vf',filters,'-c:v','libx264','-preset','veryfast','-threads','3','-crf','18',
          '-pix_fmt','yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709',
          '-g',FPS*2,'-c:a','aac','-b:a','96k','-metadata','title=S12 · PP보드 분쇄 | 세이프팩토리',
          '-movflags','+faststart',work]
    with subprocess.Popen(list(map(str,args)),cwd=folder,stdin=subprocess.PIPE,stdout=subprocess.DEVNULL,
        stderr=subprocess.PIPE,creationflags=subprocess.CREATE_NO_WINDOW)as p:
        try:
            for q in frames:p.stdin.write(q.read_bytes())
            p.stdin.close()
        except BrokenPipeError:pass
        why=p.stderr.read().decode('utf8',errors='replace')
        if p.wait():raise RuntimeError(why[-700:])
    unique=check_movie(work,frames_count)
    reference=digest(work)
    print('Verified',unique,'distinct decoded frames of',frames_count,frames_count/FPS,'seconds',work.stat().st_size,flush=True)
    if target.exists() and reference!=digest(target):
        target=media/(name+'-S12-PP.mp4')
        assert not target.exists()
    if not target.exists():work.replace(target)
    assert digest(target)==reference
    print(target,flush=True)
    # Keep one proof frame from every camera. The remaining per-frame PNGs
    # belong only to this export and are not part of the game or saved plays.
    if not keep:
        proofs={f'{k}_{n//2:04d}.png'for k,n in sections}
        for q in frames:
            if q.name in proofs:continue
            assert q.resolve().parent==folder and re.fullmatch(r'[a-zA-Z]+_\d{4}.png',q.name)
            q.unlink()
def render(build,name,width,recover,keep):
    assert re.fullmatch(r'PPSample[A-Za-z0-9]{1,14}',name)
    assert build not in (root/'Play-SafeFactory.cmd').read_text('ascii')
    assert 960<=width<=1280 and width%32==0
    height=width*9//16
    base=(root/'Saved/FieldReview'/PROFILE/'Saved/FieldReview/Tests').resolve()
    folder=(base/name).resolve()
    assert folder.parent==base and root.resolve()in folder.parents
    seq=track()
    if not recover:
        assert not folder.exists()
        assert shutil.disk_usage(root).free>sum(x['n']for x in seq if x['do']=='record')*width*height*2+450_000_000
        assert ' ass ' in run_ffmpeg('-filters').decode(errors='ignore')
        test(seq,build,name,'-FieldMenu -FieldMovies -FieldLineQA',f'{width}x{height}',fps=FPS,seconds=1350,profile=PROFILE)
    export(name,folder,seq,width,height,keep)
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('build');ap.add_argument('name')
    ap.add_argument('--width',type=int,default=1088)
    ap.add_argument('--recover',action='store_true')
    ap.add_argument('--keep',action='store_true')
    render(**vars(ap.parse_args()))
