"""Capture a production cycle in the game, then encode it with its actual sound cues.

This offline helper uses only an isolated test profile and an existing development
build. Never sync or write into a deployed game. Set SF_FFMPEG if needed.
"""
import argparse, hashlib, json, math, os, re, shutil, subprocess, time
from collections import Counter
from pathlib import Path
import numpy as np
from scipy.io import wavfile
from test_field import root, test

media=root/'Saved/FieldReview/Clips'
profile='CyclePreview'
bank=root/'Content/FieldData'
press=root/'SourceArt/Press'
sound=press/'Audio'
ffmpeg=os.environ.get('SF_FFMPEG',str(root/'Saved/MediaTools/ffmpeg.exe'))
rate=24000
# offset and duration in seconds for jobs that are part of a 120 s shift.
WINDOWS={'CP-01':(0,24),'CP-03':(0,24),'CP-04':(10,24),'QC-01':(46,30),
         'PK-01':(90,30),'AS-03':(0,15),'LG-01':(17,36),'LG-02':(63,36)}
KEYS='One Two Three Four Five Six Seven Eight Nine'.split()
def doc(name):
    return json.loads(name.read_text('utf8'))
def cells():
    rows={}
    for i,name in enumerate(('Main','Port')):
        allrows=doc(bank/(name+'.json'))['cells']
        if not i:allrows+=doc(bank/'PressWatch.json')['press']
        areas=[]
        for row in allrows:
            key=row['section']
            if key not in areas:areas.append(key)
            code=row['code']
            start,duration=WINDOWS.get(code,(0,row['period']))
            assert code not in rows
            rows[code]=dict(site=name,siteKey=KEYS[i],sectionKey=KEYS[areas.index(key)],
                row=sum(c['section']==key for c in allrows[:allrows.index(row)]),
                period=row['period'],start=start,seconds=duration,clip=row.get('clip',''),
                manual='clip' in row,marks=row['marks'],views=row['views'],role=row['job'])
    return rows
def step(cmd,key='',delay=0,**kw):
    return dict(do=cmd,key=key,delay=delay,**kw)
def visit(key,c,n):
    # The private capture command selects the process directly by its ID.
    ops=[step('cellshot',key,12),step('watchlog',key,1,cell=key)]
    if c['manual']:
        ops.append(step('lineclip',t=c['start'],play=True))
    else:
        ops.append(step('startcell',t=c['start']))
    ops.append(step('record',key,n=n))
    return ops
def plan(catalog,keys,fps):
    data=catalog[keys[0]]
    assert all(catalog[k]['site']==data['site'] for k in keys)
    out=[step('log','Home',17),step('press','Two',3),step('press',data['siteKey'],10)]
    for key in keys:
        c=catalog[key]
        out+=visit(key,c,round(c['seconds']*fps))
    return out+[step('log','Ended',6),step('quit')]
def fixture(key):
    if key=='FL-01':
        version=doc(press/'Crew/dock.json')['sound']
        return doc(sound/('Dock'+version+'.json')),['Dock']
    return doc(sound/'events.json'),{
        'AS-03':['Trace'],'CP-01':['First','Trace'],'CP-03':['Press','Trace'],
        'CP-04':['Line','Trace'],'P-05':['Feed'],'P-06':['Hydro'],
        'LG-01':['Runner','Trace'],'LG-02':['Dispatch','Trace'],'QC-01':['Quality','Trace'],
        'PK-01':['Packing','Trace'],'MT-02':['Drive']}[key]
def belongs(key,bone):
    if key in ('CP-01','CP-03','CP-04'):
        suffix={'CP-01':'01','CP-03':'','CP-04':'04'}[key]
        return bone in {b+suffix for b in ('shoe','nest','capR')} or (not suffix and bone in ['formed','blank'])
    return bone in {'AS-03':['driver'],'QC-01':['formed','caliper'],'PK-01':['formed','box'],
                    'LG-01':['formed'],'LG-02':['formed']}.get(key,[])
def mix_line(key,c):
    spec,tracks=fixture(key)
    slots=spec['sounds']
    y=np.zeros(round(rate*c['seconds']),np.float32)
    cache={}
    # Audio cues use the UAnimNotify source times. Trace is a single rig
    # shared by several machines. Emit only the task's own contact sounds.
    for track in tracks:
        for cue in spec['tracks'][track]:
            if track=='Trace' and not belongs(key,cue['bone']):continue
            if track=='Drive' and cue['sound']!='Fan':continue
            t=cue['t']-c['start']
            if t< -7 or t>=c['seconds']:continue
            filename=sound/(slots[cue['sound']]['asset']+'.wav')
            if filename not in cache:
                hz,p=wavfile.read(filename)
                cache[filename]=(hz,p.astype(np.float32)/32768.)
            hz,p=cache[filename]
            pos=np.arange(0,len(p),hz*cue.get('pitch',1.)/rate)
            wave=np.interp(pos,np.arange(len(p)),p)*cue['gain']
            if track=='Drive':wave*=.23
            a=round(t*rate)
            i=max(0,a);j=min(len(y),a+len(wave))
            if j>i:y[i:j]+=wave[i-a:j-a]
    return y
def mix_sound(key,c):
    if c['manual']:y=mix_line(key,c)
    else:
        data=doc(bank/'FloorAudio.json')
        row=next(v for v in data['cells'] if v['key']==key)
        assert data['rate']==rate
        with (bank/'FloorAudio.pcm').open('rb') as f:
            f.seek(row['offset'])
            y=np.fromfile(f,dtype='<i2',count=row['count']).astype(np.float32)/32768.
        y=y[:round(rate*c['seconds'])]
    assert np.isfinite(y).all() and np.max(abs(y))>.0001,key
    # Keep short transients below digital full scale. Fade the ends to avoid
    # clicks at the boundary when the player loops the excerpt.
    env=min(9.,.85/np.max(abs(y)),.068/(np.std(y)+.00001))
    y*=env
    fade=np.linspace(0,1,round(rate*.026))
    y[:len(fade)]*=fade
    y[-len(fade):]*=fade[::-1]
    return np.round(y*32767).astype('<i2')
def run_ffmpeg(*args):
    proc=subprocess.run([ffmpeg,'-hide_banner','-nostdin','-loglevel','error','-threads','2',*map(str,args)],
                        stdout=subprocess.PIPE,stderr=subprocess.PIPE,check=False,creationflags=subprocess.CREATE_NO_WINDOW)
    if proc.returncode:raise RuntimeError(proc.stderr.decode('utf8',errors='replace')[-722:])
    return proc.stdout
def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
def check_movie(path,n):
    # Decode to checksums to catch blank, truncated or stationary footage.
    tree=run_ffmpeg('-i',path,'-map','0:v:0','-f','framemd5','pipe:1').decode().splitlines()
    hashes=[v.split(',')[-1].strip() for v in tree if not v.startswith('#')]
    assert len(hashes)==n,(path,len(hashes),n)
    assert len(set(hashes))>n*.78,(path,len(set(hashes)),n)
    return len(set(hashes))
def offline_audio():
    data=cells()
    for key,c in data.items():
        y=mix_sound(key,c)
        assert abs(len(y)-round(rate*c['seconds']))<2,key
    print('PASS',len(data),'audio timelines',sum(c['seconds'] for c in data.values()),'seconds')
def encode(name,key,c,fps,size,keep=False):
    assert re.fullmatch('[A-Za-z0-9_-]+',name) and re.fullmatch('[A-Z0-9_-]+',key)
    folder=(root/'Saved/FieldReview'/profile/'Saved/FieldReview/Tests'/name).resolve()
    assert folder.parent==(root/'Saved/FieldReview'/profile/'Saved/FieldReview/Tests').resolve()
    frames=round(fps*c['seconds'])
    paths=[folder/f'{key}_{i:04d}.png' for i in range(frames)]
    sizes=[p.stat().st_size for p in paths]
    assert min(sizes)>10000,(key,min(sizes))
    base=media/key
    temp=media/(key+'.next.mp4')
    audio=folder/(key+'.wav')
    wavfile.write(audio,rate,mix_sound(key,c))
    run_ffmpeg('-y','-framerate',fps,'-i',folder/(key+'_%04d.png'),'-i',audio,
               '-map','0:v','-map','1:a','-c:v','libx264','-preset','fast','-crf','22','-threads','3',
               '-vf','scale=out_color_matrix=bt709','-colorspace','bt709','-color_trc','bt709',
               '-color_primaries','bt709','-pix_fmt','yuv420p','-g',fps*2,'-c:a','aac','-b:a','72k',
               '-metadata','title='+key+' '+c['role'],'-movflags','+faststart',temp)
    unique=check_movie(temp,frames)
    meta={**c,'code':key,'take':name,'fps':fps,'frames':frames,'unique':unique,'size':size,
          'bytes':temp.stat().st_size,'sha256':digest(temp)}
    log=(root/f'Saved/Logs/Field-{name}.log').read_text('utf8',errors='ignore')
    phases=[(int(f),int(v),float(t))for f,v,t in re.findall('SF_TAKE '+key+' '+key+
                  r' f=(\d+) view=(\d+) t=([\d.]+) ',log)]
    assert phases and phases[-1][0]==frames-1,(key,phases[-1:])
    phase_err=[]
    for f,v,t in phases:
        diff=(t-c['start']-f/fps)%c['period']
        phase_err.append(min(diff,c['period']-diff))
    meta['peakDrift']=round(max(phase_err),4)
    meta['cuts']=[p for i,p in enumerate(phases) if not i or phases[i-1][1]!=p[1]]
    print(key,frames,unique,'distinct',round(temp.stat().st_size/1e6,2),'MB',
          'phase error',meta['peakDrift'],'s',flush=True)
    assert max(phase_err)<.1,(key,phases[:3],phases[-3:])
    temp.replace(base.with_suffix('.mp4'))
    base.with_suffix('.json').write_text(json.dumps(meta,ensure_ascii=False,indent=1),'utf8')
    if not keep:
        for target in paths+[audio]:
            assert target.resolve().parent==folder
            target.unlink()

def capture(build,keys,size='960x540',fps=24,keep=False,label='Tour',limit=0,recover=''):
    media.mkdir(exist_ok=True,parents=True)
    catalog=cells()
    assert all(k in catalog for k in keys) and len(set(keys))==len(keys)
    assert re.fullmatch('[A-Za-z0-9_-]{1,28}',label)
    assert re.fullmatch('[1-9][0-9]{2,3}x[1-9][0-9]{2,3}',size)
    assert 12<=fps<=30
    if limit:
        assert limit>=2
        for k in keys:catalog[k]['seconds']=min(limit,catalog[k]['seconds'])
    if recover:
        name=recover
    else:
        duration=sum(catalog[k]['seconds'] for k in keys)
        name=label+time.strftime('%y%m%d%H%M%S')
        assert shutil.disk_usage(root).free>4*1024**3+duration*fps*2000000
        assert not (root/'Saved/FieldReview'/profile/'Saved/FieldReview/Tests'/name).exists()
        test(plan(catalog,keys,fps),build,name,'-FieldMenu -FieldLineQA',size,math.ceil(duration*1.5+90),
             fps,profile=profile)
    for key in keys:encode(name,key,catalog[key],fps,size,keep)

if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('build')
    ap.add_argument('keys',nargs='+')
    ap.add_argument('--size',default='960x540')
    ap.add_argument('--fps',type=int,default=24)
    ap.add_argument('--keep',action='store_true')
    ap.add_argument('--label',default='Tour')
    ap.add_argument('--recover',default='')
    ap.add_argument('--limit',type=int,default=0)
    capture(**vars(ap.parse_args()))
