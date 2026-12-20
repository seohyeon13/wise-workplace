"""Run the shipped field controls and capture the approach, each grip and release.
Cases are replayed in a disposable QA profile. All timestamps are seconds."""
import json,sys,subprocess,re
from pathlib import Path
from field_motion_reel import jobs,take,event
from test_field_hands import review,root,base

def make(name,views,fps):
    data=jobs()
    ops=[event('log','Ready',20)]
    desired=set()
    for no,cuts in views.items():
        n=abs(int(no));acts=data[n]['objects']
        tag=f'S{n:02d}'+('B' if int(no)<0 else '')
        run,_=take(n,acts,fps,set(),int(no)<0)
        available={str(a['n']) for a in run if a['do']=='tap'}
        # Reorder entire tap/quiz/result groups, preserving the recorded
        # control path and testing that independent actions can be reversed.
        route=cuts.get('_order')
        if route:
            slots=[j for j,x in enumerate(run)if x['do']=='hand']
            assert len(slots)==len(route) and set(route)=={int(i)for i in available}
            stages={run[j]['n']:run[j:end]for j,end in zip(slots,slots[1:]+[len(run)])}
            run=run[:slots[0]]+[x for i in route for x in stages[i]]
        missing=set(cuts)-available-{'_order'}
        if missing:
            hint=' (select -6 for the ladder route)' if n==6 else ''
            raise ValueError(f'{tag} has no tokens {sorted(missing)} on this route{hint}')
        for op in run:
            if op['do']=='tap':
                i=op['n']
                desired.add((n,i))
                if str(i) in cuts:ops.append(event('snap',tag+'A'+str(i),delay=1))
            if op['do']=='await' and op.get('key','').startswith(f'S{n:02d}-'):
                i=int(op['key'].split('-')[1])
                if str(i) in cuts and acts[i]['take']:
                    ops.append(event('snap',tag+f'P{i}F00',delay=0))
                elif str(i) in cuts:
                    row=acts[i];last=(row['frames']-1)/30.
                    shown=cuts[str(i)]
                    if not shown:
                        shown=[.26,.88,1.37,1.91,2.49,last-.21,last+.27]
                        if row.get('cuts'):
                            bounds=sorted(set([0.]+[s['begin']for s in row['cuts']]+[last]))
                            shown=[(a+b)*.5 for a,b in zip(bounds,bounds[1:])]
                            shown.append(last+.21)
                    for j,t in enumerate(shown):
                        if t>last+.39:continue
                        key=tag+f'P{i}F{j:02d}'
                        ops.extend([event('grip',key,t=t,max=600,delay=0),event('snap',key,delay=0)])
            ops.append(op)
    ops.extend([event('log','Done',delay=3),event('quit')])
    (base/(name+'.json')).write_text(json.dumps(dict(play=ops)),encoding='utf8')
    return desired

if __name__=='__main__':
    build,name,width,hz=sys.argv[1:5]
    assert re.fullmatch('[A-Za-z0-9_-]{1,54}',name)
    views=json.loads(sys.stdin.read())
    wanted=make(name,views,int(hz))
    size=width+'x'+str(round(int(width)*9/32)*2)
    cmd=[sys.executable,'-B','Tools/test_field.py',build,name,'--flags=-FieldMenu -FieldLineQA -FieldHandTrace -FieldPointerTrace',
          '--fps='+hz,'--size='+size,'--seconds='+str(243+244*len(views)),*sys.argv[5:]]
    r=subprocess.run(cmd,cwd=root,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
    print(r.stdout.decode('utf-8','replace')[:1143],flush=True)
    p=root/'Saved/Logs'/('Field-'+name+'.log')
    if not p.is_file() or not review(p,wanted):sys.exit(1)
    sys.exit(r.returncode)
