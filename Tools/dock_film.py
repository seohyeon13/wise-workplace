"""Render the audio in the FL-01 short from the same spatial cues as in game."""
from pathlib import Path
import numpy as np,json,math,subprocess,shutil
from scipy.io import wavfile
from scipy import signal
base=Path(__file__).resolve().parents[1]
src=base/'SourceArt'/'Press'
assets=src/'Audio'
review=base/'Review'
sr=44100

def mix(folder,shots):
    cfg=json.loads((src/'Crew/dock.json').read_text('utf8'))
    sound=json.loads((assets/('Dock'+cfg['sound']+'.json')).read_text('utf8'))
    stages=json.loads((src/'Crew/dock-shots.json').read_text('utf8'))
    angles=np.concatenate([np.array(k[-1]) for k in stages])
    n=len(shots)
    assert n==len(angles)==1800
    time=np.array([s['truck'] for s in shots])
    assert max(abs(time-.2-np.arange(n)/30.))<.005
    camera=np.array([s['cam'] for s in shots])
    delta=angles[:,1,:2]-camera[:,:2]
    right=delta[:,::-1]*np.array([-1.,1.])
    right/=np.maximum(np.linalg.norm(right,axis=1,keepdims=True),1.)
    bus=np.zeros((sr*60,2))
    cue=0
    for e in sound['tracks']['Dock']:
        t0=e['t']
        if t0>60.2:continue
        group=sound['sounds'][e['sound']]
        rate,data=wavfile.read(assets/(group['asset']+'.wav'))
        assert data.ndim==1 and rate==sr and e['pitch']==1.
        signal0=data.astype(float)/32768.*e['gain']
        i=round((t0-time[0])*sr)
        end=min(i+len(data),len(bus))
        a=max(i,0)
        if end<=a:continue
        signal0=signal0[a-i:end-i]
        inst=np.asarray([s['fork'] if e['bone']=='slide' else s['truckPosition'] for s in shots])
        if e['bone'].startswith('gate'):
            inst[:]=[-875 if e['bone']=='gateA' else 875,-2470.,101.]
        elif e['bone']!='slide':
            path=np.asarray([s['handR'] for s in shots])
            if e['bone']=='lever':inst=path
            else:
                inst+=.82*(path-inst)
                inst[:,2]=61.
        direction=inst-camera
        r=np.linalg.norm(direction,axis=1)
        lo,width=sound['spans'][group['range']]
        pan=(direction[:,:2]*right).sum(1)/np.maximum(95.,r)
        amp=np.clip(1.-(r-lo)/width,.0,1.)
        gains=np.sqrt(1.+np.column_stack((-pan,pan))*.78)*amp[:,None]
        at=np.arange(a,end)*30./sr
        for ch in range(2):
            bus[a:end,ch]+=signal0*np.interp(at,np.arange(n),gains[:,ch])
        cue+=1
    assert cue==len(sound['tracks']['Dock'])//2,cue
    # The exhibition film isolates this vehicle. Distant press and footsteps
    # from the rest of the shop remain part of the live level only.
    bus=signal.sosfilt(signal.butter(2,36.,'highpass',fs=sr,output='sos'),bus,axis=0)
    bus=np.tanh(bus*min(4.,1.6/np.max(np.abs(bus))))*.915
    assert np.max(np.abs(bus))<1 and np.std(bus)>.013 and np.isfinite(bus).all()
    wav=folder/'FL01-Mix.wav'
    wavfile.write(wav,sr,np.rint(bus*32767).astype('<i2'))
    return wav,dict(cues=cue,rms=round(float(np.std(bus)),6),peak=round(float(np.max(np.abs(bus))),6))


def make(ff,folder,first=0):
    shots=json.loads((folder/'trace.json').read_text('utf8'))[first:first+1800]
    cfg=json.loads((src/'Crew/dock.json').read_text('utf8'))
    models=json.loads((folder/'models.json').read_text('utf8'))
    assert models['Dock_FL01']==cfg['driver']['mesh']
    assert models['Dock_Forklift']==cfg['truck']['mesh']
    for j,frame in enumerate(shots):
        assert frame['i']==j+first and frame['scene'].startswith('FL-')
        assert frame['eyeDelta']<2. and abs(frame['truck']-frame['rider'])<.001
    wav,audio=mix(folder,shots)
    def run(*args):
        return subprocess.run([str(ff),'-hide_banner','-loglevel','error','-nostdin','-y',*map(str,args)],
                              capture_output=True,encoding='utf8',errors='replace',check=True).stdout
    start=folder/f'{first:04d}.png'
    assert start.exists()
    movie=folder/'FL01-Delivery.mp4'
    stages=json.loads((src/'Crew/dock-shots.json').read_text('utf8'))
    marks=[';FFMETADATA1','title=Safe Factory  /  FL-01 지게차 운전과 팔레트 상하차','language=kor']
    headers=[(0,'공급대로 진입'),(1,'포크 삽입'),(2,'리프트 레버와 인양'),(4,'후방 확인과 후진'),
             (7,'적재 주행과 회전'),(10,'출하대에 내려놓기'),(12,'빈 차 후진'),(13,'출하 이송'),
             (14,'공급대로 복귀'),(16,'다음 팔레트 공급')]
    ticks=[sum(v[2] for v in stages[:i]) for i,title in headers]+[1800]
    for k,(i,title) in enumerate(headers):
        marks+=['[CHAPTER]','TIMEBASE=1/30','START='+str(ticks[k]),'END='+str(ticks[k+1]),'title='+title]
    chapterfile=folder/'FL-01.ffmeta'
    chapterfile.write_text('\n'.join(marks)+'\n','utf8')
    run('-threads',2,'-framerate',30,'-start_number',first,'-i',folder/'%04d.png','-i',wav,'-i',chapterfile,
        '-t',60,'-map','0:v:0','-map','1:a:0','-map_metadata',2,'-map_chapters',2,
        '-vf','pad=ceil(iw/2)*2:ceil(ih/2)*2','-c:v','libx264','-pix_fmt','yuv420p',
        '-threads',3,'-crf',16,'-preset','fast','-movflags','+faststart','-c:a','aac','-b:a','192k',
        '-force_key_frames',','.join(str(round(t/30.,6)) for t in ticks[:-1]),movie)
    ok=run('-xerror','-threads',2,'-i',movie,'-map','0:v','-map','0:a','-progress','pipe:1','-nostats','-f','null','-')
    assert 'frame=1800' in ok.splitlines() and 'progress=end' in ok.splitlines()
    marks=run('-i',movie,'-f','ffmetadata','-')
    assert marks.count('[CHAPTER]')==len(headers)
    run('-ss',22.7,'-i',movie,'-frames:v',1,'-q:v',2,review/'FL01-Delivery.jpg')
    export=review/movie.name
    movie.replace(export)
    data=dict(audio=audio,seconds=60,frames=len(shots),fps=30,cameras=len(stages),
        maxTimeError=max(abs(s['rider']-s['truck']) for s in shots),
        peakCameraErrorCm=max(s['eyeDelta'] for s in shots),revision=cfg['version'],bytes=export.stat().st_size)
    (review/'dock-film.json').write_text(json.dumps(data,indent=1),'utf8')
    print('Verified',export,data)
if __name__=='__main__':
    log=(base/'Saved/dock-reel.log').read_text('utf8').splitlines()
    assert log[-1].startswith('PASSED 1800'),log[-3:]
    ff=base/'Saved/MediaTools/ffmpeg.exe'
    if not ff.exists():ff=shutil.which('ffmpeg')
    assert ff,'FFmpeg is missing'
    make(ff,Path(log[0]))
