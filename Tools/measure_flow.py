"""Measure consecutive tests of the same 1280x720 Win64 press map."""
from pathlib import Path
from datetime import datetime
import re,json
from measure_launch import measure,root
def trial(name,aa,screenshot=False):
    file=name+'.log'
    s=(root/'Saved/Logs'/file).read_text('utf8',errors='replace')
    baseline=measure(file)
    assert not baseline['errors'] and 'S01_WALK_READY' in s and 'D3D12RHI' in s
    events=[]
    for stamp,frame,line in re.findall(r'^\[([0-9.:-]+)\]\[\s*(\d+)\](.+)$',s,re.M):
        f=int(frame)
        if line.startswith('r.AntiAliasingMethod = ') and 87<=f<=96:
            assert f'"{aa}"' in line
            if 'Release' in name:assert 'SystemSettingsIni' in line
            k='warm'
        elif 'RequestExit(0, FEngineLoop::Tick.Benchmarking)' in line:k='exit'
        elif line.startswith('r.ScreenPercentage = ') and f>=300:k='marker'
        elif 'Screenshot was successfully saved' in line and f>=100:k='shot'
        else:continue
        events.append((k,datetime.strptime(stamp,'%Y.%m.%d-%H.%M.%S:%f'),f))
    assert events[0][0]=='warm' and events[-1][0]=='exit',(file,events)
    dt=(events[-1][1]-events[0][1]).total_seconds()
    frames=sum((j[2]-i[2])%1000 for i,j in zip(events,events[1:]))
    # Keep the early marker and the end point. Never infer multiple wraps
    # from the same sparse interval. Record raw stamps for independent checks.
    assert 0 < frames <= dt*61 and dt>5
    record=dict(log=file,mode='TAA' if aa==2 else 'TSR',capture=screenshot,
        elapsed_s=round(dt,3),frames=frames,fps=round(frames/dt,1),
        markers=[[k,t.isoformat(timespec='milliseconds'),f] for k,t,f in events])
    print(name,record['fps'],frames,round(dt,3))
    return record
runs=[trial(*a) for a in [('FlowA1',2),('FlowB1',4),('FlowA2',2),('FlowRelease',2),
                    ('winFlowTSR',4,True),('winFlowNative',2,True),('winFlowRelease',2,True)]]
data=dict(build='20261214-152301',device='Intel Iris Xe',api='D3D12',window=[1280,720],
          scope='Stationary spawn, 60 fps cap. From frame 90-92 until UE requests timed exit. Frame counter modulo 1000. Samples with screenshots include capture stalls. Background load varies.',
          launcher={'r.AntiAliasingMethod':2,'r.TemporalAA.Quality':2,'r.Tonemapper.Sharpen':0.38},runs=runs)
(root/'Review/flow-performance.json').write_text(json.dumps(data,indent=2),'utf8')
