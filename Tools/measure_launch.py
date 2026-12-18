"""Compare timed Win64 smoke tests from the S01 HUD event to UE's exit request."""
from pathlib import Path
import re
import json
import datetime

root = Path(__file__).resolve().parents[1]


def measure(name):
    log = (root/'Saved/Logs'/name).read_text('utf8', errors='replace')
    if not ('LogExit: Exiting.' in log and 'Log file closed' in log):
        raise RuntimeError('Incomplete test '+name)
    events = {}
    index = 0
    prev = None
    for stamp, frame, line in re.findall(r'^\[([0-9.:-]+)\]\[\s*(\d+)\](.+)$', log, re.M):
        frame = int(frame)
        # UE displays only the last three digits of the game frame. With
        # sparse messages we can see 091 -> 042 on the first wrap. Account
        # for that at the end of a timed test, away from startup threads.
        if prev is not None and (prev-frame > 500 or
            ('RequestExit(0, FEngineLoop::Tick.Benchmarking)' in line and prev>frame
             and 'start' in events and 'stop' not in events)):
            index += 1000
        prev = frame
        for key, matcher in [('start','S01_READY'),('stop','RequestExit(0, FEngineLoop::Tick.Benchmarking)'),
                             ('end','LogExit: Exiting.')]:
            if matcher in line and key not in events:
                events[key]=(datetime.datetime.strptime(stamp, '%Y.%m.%d-%H.%M.%S:%f'),frame+index)
    t0,f0 = events['start']
    t1,f1 = events['stop']
    return dict(log=name,elapsed_from_hud_s=round((t1-t0).total_seconds(),3),
                frames_from_hud=f1-f0,shutdown_s=round((events['end'][0]-t1).total_seconds(),3),
                pso_wait_log_lines=log.count('Waited for PSO creation'),
                config=re.findall(r'Set CVar \[\[(r\.PSOPre[^]]+)',log),
                errors=[l for l in log.splitlines() if ': Error:' in l or 'Fatal error' in l])


if __name__=='__main__':
    report={'test':'S01 / Win64 Development / Intel Iris Xe / DX12 / 1280x720 / 24s / 60 fps cap',
            'scope':'Includes startup stalls. Same computer, consecutive runs. Driver cache may differ.',
            'runs':[measure(p) for p in ('CatalogGame.log','CatalogTuned.log','CatalogFinal.log')]}
    result=json.dumps(report,indent=2)
    print(result)
    (root/'Review/launch.json').write_text(result,'utf8')

