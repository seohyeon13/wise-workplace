"""Export real, complete game takes for the local web build, one scene at a time."""
from field_motion_reel import jobs,take,event,soundtrack
from field_reel import root,bank,test,doc,rate,run_ffmpeg,check_movie,digest
from pathlib import Path
from scipy.io import wavfile
import numpy as np
import time, re, shutil, json, os, argparse, hashlib
web=root/'Web'/'media'
profile='StudyClips'
meta=root/'Saved'/'FieldReview'/profile
def source(build,name):
    assert re.fullmatch(r'\d{8}-\d{6}',build)
    assert build not in (root/'Play-SafeFactory.cmd').read_text('ascii')
    binary=root/'Builds'/build/'Windows'/'SafeFactoryUE'
    assert not (binary/'Saved').exists()
    assert re.fullmatch('[A-Za-z0-9]{3,55}',name)
    return binary/'Content/FieldData'
def guard(size,frames):
    # Bound scratch usage by the full uncompressed screen (RGBA + PNG rows).
    w,h=map(int,size.split('x'))
    if shutil.disk_usage(root).free<1240_000_000+frames*(w*h*4.05+8192):
        raise RuntimeError('not enough staging space for '+str(frames)+' frames')
def encode(name,key,n,fps,wave,label,params):
    assert re.fullmatch('S[0-9]{2}(-[0-9]{2})?',key)
    folder=(meta/'Saved/FieldReview/Tests'/name).resolve()
    assert folder.parent==(meta/'Saved/FieldReview/Tests').resolve()
    paths=[folder/f'{key}_{i:04d}.png' for i in range(n)]
    assert min(p.stat().st_size for p in paths)>880
    assert len(wave)==round(n/fps*rate)
    dest=web/(key+'.mp4')
    tmp=folder/(key+'.next.mp4')
    wav=folder/(key+'.wav')
    wavfile.write(wav,rate,wave)
    run_ffmpeg('-y','-framerate',fps,'-i',folder/(key+'_%04d.png'),'-i',wav,
        '-map','0:v','-map','1:a','-c:v','libx264','-preset','fast','-crf','21','-threads','3',
        '-vf','scale=out_color_matrix=bt709','-colorspace','bt709','-color_trc','bt709',
        '-color_primaries','bt709','-pix_fmt','yuv420p','-g',fps*2,'-c:a','aac','-b:a','72k',
        '-metadata','title='+key+' '+label,'-movflags','+faststart',tmp)
    distinct=check_movie(tmp,n)
    assert len(run_ffmpeg('-i',tmp,'-map','0:a:0','-ac','1','-ar',rate,'-f','s16le','pipe:1'))>=2*len(wave)-400
    record=dict(name=name,code=key,frames=n,distinct=distinct,fps=fps,size=tmp.stat().st_size,sha256=digest(tmp),**params)
    print('Encoded',key,n,distinct,record['size'],flush=True)
    tmp.replace(dest)
    (meta/(key+'.json')).write_text(json.dumps(record,ensure_ascii=False,indent=1),'utf8')
    for p in paths+[wav]:
        assert p.resolve().parent==folder
        p.unlink()
def render(build,mode,n,size,fps,recover=''):
    tag=f'S{n:02d}'; web.mkdir(parents=True,exist_ok=True)
    name=recover or 'Lesson'+mode+tag+time.strftime('%y%m%d%H%M%S')
    assets=source(build,name)
    flags='-FieldMenu -FieldLineQA'
    commands=[event('log','Ready',24)]
    if mode=='film':
        flags+=' -FieldMovies'
        for ext in ['pose','pcm']:
            part='Cues/'+tag+'.'+ext
            assert digest(assets/part)==digest(bank/part)
        scene=doc(assets/'Shots.json')['sequences'][tag]
        assert scene==doc(bank/'Shots.json')['sequences'][tag]
        commands.extend([event('drill',n=n,delay=8),event('enter','gate',11),event('quiet',n=1,delay=1),
                         event('press','R',2),event('record',tag,n=13*fps)])
        count=fps*13
    else:
        items=jobs()[n]['objects']
        alternate=mode=='alt'
        run,entries=take(n,items,fps,{2} if alternate else None,alternate)
        commands+=run
        count=sum(e['frames']for e in entries)
    commands+=[event('log','Ended',5),event('quit')]
    if not recover:
        guard(size,count)
        test(commands,build,name,flags,size,800,fps,profile=profile)
    if mode=='film':
        log=(root/f'Saved/Logs/Field-{name}.log').read_text('utf8',errors='replace')
        stamps=re.findall(r'SF_TAKE_SCENE '+tag+' '+tag+r' f=(\d+) t=([\d.]+) step=([\d.]+) shown=(\d)',log)
        print(stamps[:1],stamps[-1:],flush=True)
        assert len(stamps)>=25
        assert all(abs(float(t)-int(i)/fps)<.14 and abs(float(dt)-1./fps)<.003 for i,t,dt,_ in stamps)
        pcm=np.fromfile(assets/('Cues/'+tag+'.pcm'),'<i2')
        encode(name,tag,count,fps,pcm,doc(bank/'Training.json')['cases'][n-1]['name'],
               dict(track=digest(assets/('Cues/'+tag+'.pose')),audio=digest(assets/('Cues/'+tag+'.pcm'))))
    else:
        for row in entries:
            if recover and (meta/(row['code']+'.json')).exists() and (web/(row['code']+'.mp4')).is_file():continue
            encode(name,row['code'],row['frames'],fps,soundtrack(row),row['title'],dict(op=row['token']))
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('build')
    ap.add_argument('mode',choices=['motion','alt','film'])
    ap.add_argument('cases',type=int,nargs='+',choices=range(1,25))
    ap.add_argument('--size',default='960x540')
    ap.add_argument('--fps',type=int,default=24)
    ap.add_argument('--recover',default='')
    a=ap.parse_args()
    for n in a.cases:render(a.build,a.mode,n,a.size,a.fps,a.recover)
