"""Measure the actual packaged UE submix, never a microphone or a system recording."""
from pathlib import Path
import argparse,json,math,re
import numpy as np
from scipy.io import wavfile
root=Path(__file__).resolve().parents[1]
def dbfs(x):
    return round(20*math.log10(max(float(x),1e-9)),2)
def rms(wave):
    return np.sqrt(np.mean(np.square(wave)))
def measure(source):
    rate,x=wavfile.read(source)
    assert x.ndim==2 and x.shape[1]>=2,(source,rate,x.shape)
    if np.issubdtype(x.dtype,np.integer):
        x=x.astype('float64')/(1<<(x.dtype.itemsize*8-1))
    else:x=x.astype('float64')
    assert np.isfinite(x).all()
    window=rate//10
    y=x[:(len(x)//window)*window].reshape(-1,window,x.shape[1])
    peak=np.max(np.abs(y),axis=(1,2))
    levels=[dbfs(rms(s)) for s in y]
    active=np.where(peak>.0001)[0]
    duration=len(x)/rate
    assert len(active)>0
    gaps=np.diff(active)-1
    stereo=x[:,0]-x[:,1]
    return dict(sample_rate=rate,channels=x.shape[1],duration_s=round(duration,4),
        rms_dbfs=dbfs(rms(x)),peak_dbfs=dbfs(np.max(np.abs(x))),
        clipped_samples=int(np.count_nonzero(np.abs(x)>=.99996)),
        channel_dbfs=[dbfs(rms(channel)) for channel in x.T],
        side_dbfs=dbfs(rms(stereo)),non_silent_tenths=len(active),intervals=len(peak),
        longest_internal_pause_s=round(float(max(gaps,default=0))*.1,2),
        first_active_s=round(float(active[0])*.1,2),rms_dbfs_per_tenth=levels)
def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('name',help='Run identifier, e.g. MachineD')
    parser.add_argument('--api',default=11,type=int)
    parser.add_argument('--source',type=Path)
    args=parser.parse_args()
    logfile=root/'Saved/Logs'/('win'+args.name+'Release'+str(args.api)+'.log')
    log=logfile.read_text('utf8',errors='replace')
    assert all(x in log for x in ['S01_AUDIO_TEST_BEGIN','S01_AUDIO_TEST_END','S01_PANEL_ONLINE5','S01_PANEL_ONLINE6'])
    which=list((root/('Saved/Game'+args.name)).rglob('ShiftOutput.wav'))
    if args.source:which=[args.source]
    assert len(which)==1,which
    wav=which[0]
    wav.resolve().relative_to(root)
    events=[s for s in log.splitlines() if re.search(r'underrun|starv(ed|ation)',s,re.I) and not ('underruns: 0' in s.lower())]
    meta=measure(wav)
    meta.update(log=logfile.name,wav=str(wav.resolve().relative_to(root)).replace('\\','/'),underrun_lines=events)
    print({k:v for k,v in meta.items() if k not in ('rms_dbfs_per_tenth','underrun_lines')},'underrun messages',len(events))
    assert 10.<=meta['duration_s']<24.
    assert meta['clipped_samples']==0
    assert max(meta['channel_dbfs'])<-.8 and min(meta['channel_dbfs'])>-70.
    assert meta['side_dbfs']>-81.
    assert meta['non_silent_tenths']>15
    (root/'Review'/(args.name+'-output.json')).write_text(json.dumps(meta,indent=1,ensure_ascii=False),'utf8')
if __name__=='__main__':main()

