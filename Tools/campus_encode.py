"""Encode real UE frames; reconstruct only authored cues from the same motion phase, without music."""
from pathlib import Path
import subprocess,json,math,hashlib,os,sys,struct
import numpy as np
from scipy.io import wavfile
from scipy import signal
root=Path(__file__).resolve().parents[1]
saved=root/'Saved'
out=root/'Review'
ff=saved/'MediaTools/ffmpeg.exe'
report=(saved/'campus-reel.log').read_text('utf8').splitlines()
assert any(r.startswith('PASSED ') for r in report),report[-4:]
frames=Path(report[0])
assert frames.resolve().is_relative_to((saved/'CampusReel').resolve())
trace=json.loads((frames/'trace.json').read_text('utf8'))
fps=30
assert len(trace)==int(next(line for line in report if line.startswith('PASSED ')).split()[1])
assert len(trace)==len(list(frames.glob('*.png')))
cuts={}
dims=set()
last=None
duplicates=0
for i,r in enumerate(trace):
    path=frames/f'{i:05}.png'
    data=path.read_bytes()
    assert len(data)>24576 and data[:8]==b'\x89PNG\r\n\x1a\n' and data[-8:-4]==b'IEND',path
    dims.add(struct.unpack('>II',data[16:24]))
    assert r['i']==i
    digest=hashlib.sha256(data).digest()
    if digest==last:duplicates+=1
    last=digest
    sec=cuts.setdefault(r['scene'],dict(first=i,frames=0))
    assert sec['first']+sec['frames']==i
    sec['frames']+=1
assert len(dims)==1
for name in ('A1','C1','Button'):
    segment=[r for r in trace if r['scene']==name]
    assert all(v['first']==(name!='A1') for v in segment)
    assert [v for v in segment if v['input']=='E']
    assert any(v['mode']==2 and .475<=v['age']<=.86 and v['finger']==int(name!='Button') for v in segment)
    assert any(v['mode']==2 and v['age']>=1.3 for v in segment)
assert max(v['player'][0] for v in trace if v['scene']=='A1')>1700
assert max(v['player'][0] for v in trace if v['scene']=='C1')>3850
print('Source',len(trace),dims,duplicates,'identical pairs')
# Silent editor capture. Replay the in-game door and stride cues using the recorded events.
source=root/'SourceArt/Press/Audio'
hz=44100
channels=2
audio=np.zeros((len(trace)*hz//fps,channels),'f')
samples={}
soundEvents=[]
def cue(frame,key,gain,pitch=1.,pan=0.):
    if key not in samples:
        sr,v=wavfile.read(source/('SW_Floor_'+key+'.wav'))
        assert sr==hz and v.ndim==1
        samples[key]=v.astype('f')/32768.
    w=samples[key]
    if pitch!=1.:w=signal.resample_poly(w,1000,round(pitch*1000))
    t=round(frame*hz/fps)
    count=min(len(w),len(audio)-t)
    if count<=0:return
    p=np.array([math.sqrt(1.-pan),math.sqrt(1.+pan)],dtype='f')
    audio[t:t+count]+=w[:count,None]*gain*p
    soundEvents.append([frame,key,round(gain,4)])
rng=np.random.default_rng(1279)
for a,r in zip(trace,trace[1:]):
    f=r['i']
    if r['scene']!=a['scene']:continue
    if r['mode']==2 and a['age']<.475<=r['age']:
        cue(f,'Latch',.245,1.,.08)
        cue(f,'Slide',.14,.82)
    if r['mode']==0 and a['mode']==2:cue(f,'Contact',.145,.83)
    if r['pace']>35.:
        first=r['step']<a['step']
        if first or a['step']<.5<=r['step']:
            cue(f,'Boot0' if first else 'Boot3',.058+.00045*r['pace'],float(rng.uniform(.95,1.05)),-.082 if first else .082)
    if r['scene'] in ('B1','Transfer'):
        for phase,name,gain in [(.916,'Latch',.084),(1.232,'Lift',.03),(4.36,'Contact',.125),(4.91,'Slide',.09)]:
            if a['roller']<phase<=r['roller']:cue(f,name,gain,.9)
for k in ('A1','B1','Transfer'):
    cue(cuts[k]['first'],'Fan',.021 if k=='A1' else .017,.945)
for k,cut in cuts.items():
    i=cut['first']*hz//fps
    j=(cut['first']+cut['frames'])*hz//fps
    if k not in ('Button',):audio[i:i+1200]*=np.linspace(0.,1.,1200)[:,None]
    if k not in ('C1',):audio[j-4000:j]*=np.linspace(1.,0.,4000)[:,None]
peak=float(np.abs(audio).max())
assert .02<peak<1.
wavfile.write(str(frames/'cues.wav'),hz,(audio*(.77/peak)*32767.).astype('<i2'))
def run(*args):
    return subprocess.run([str(ff),'-hide_banner','-loglevel','error','-nostdin',*map(str,args)],
                          check=True,stdout=subprocess.PIPE).stdout.decode('utf8','ignore')
def encode(name,n):
    dst=out/(name+'.mp4')
    duration=n/fps
    run('-y','-framerate',fps,'-i',frames/'%05d.png','-i',frames/'cues.wav','-t',f'{duration:.7f}',
        '-map','0:v:0','-map','1:a:0','-vf','pad=ceil(iw/2)*2:ceil(ih/2)*2','-c:v','libx264','-pix_fmt','yuv420p',
        '-threads','3','-crf','16','-preset','fast','-c:a','aac','-b:a','176k','-movflags','+faststart',dst)
    result=run('-xerror','-i',dst,'-progress','pipe:1','-nostats','-f','null','-')
    assert 'frame='+str(n) in result.splitlines(),result[-250:]
    print(name,n,round(duration,2),dst.stat().st_size)
    return dict(file=dst.name,frames=n,seconds=round(duration,3))
short=encode('Door-Interaction',cuts['Gate']['first'])
tour=encode('Campus-Tour',len(trace))
for k,choice in [('Door-Interaction',next(r['i'] for r in trace if r['scene']=='A1' and r['age']>.73 and r['mode']==2)),
                 ('Campus-Tour',cuts['Site']['first']+53)]:
    run('-y','-i',frames/f'{choice:05d}.png','-frames:v',1,'-q:v',2,out/(k+'.jpg'))
(out/'Campus-Reel.json').write_text(json.dumps(dict(fps=fps,sourceSize=list(dims)[0],short=short,tour=tour,cuts=cuts,
    sound='Game cues sequenced from the motion trace',events=soundEvents,identicalPairs=duplicates),indent=1),'utf8')
