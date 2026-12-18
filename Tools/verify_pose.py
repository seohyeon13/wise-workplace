"""Cross-check PIE bone locations at authored timestamps against the imported take and its contacts."""
import argparse,sys
from pathlib import Path
import json,math,numpy as np
root=Path(__file__).resolve().parents[1]
source=root/'SourceArt/Press/Crew'
saved=root/'Saved'
review=root/'Review'
def read(p):return json.loads(p.read_text('utf8'))
p=argparse.ArgumentParser()
p.add_argument('prefix')
p.add_argument('--strict',action='store_true')
args=p.parse_args()
db=read(source/'shift.json');meta=db['roles']
actual=read(saved/(args.prefix+'_actors.json'))
cameras=read(saved/(args.prefix+'_poses.json'))
series='crewPhase0' if args.prefix.startswith('crewPhase') else 'crewDrive0' if args.prefix.startswith('crewDrive') else 'crew0'
f={'crewPhase0':'phase-views','crewDrive0':'drive-views','crew0':'views'}[series]
if args.prefix.startswith('crewGrip'):series,f='crewGrip0','grip-views'
if args.prefix.startswith('crewGuard'):series,f='crewGuard0','guard-views'
if args.prefix.startswith('crewShop'):series,f='crewShop0','shop-views'
if args.prefix.startswith('crewDemo'):series,f='crewDemo0','demo-views'
if args.prefix.startswith('crewDeck'):series,f='crewDeck0','deck-views'
if args.prefix.startswith('crewFocus'):series,f='crewFocus0','focus-views'
if args.prefix.startswith('crewLog'):series,f='crewLog0','log-views'
original={a[0]:a for a in read(saved/(series+'_poses.json'))}
times={k:t for k,t,*_ in read(source/(f+'.json'))}
assert all(v==original[v[0]] for v in cameras if v[0] in original)
report=dict(series=args.prefix,frame_count=len(actual),roles={},match=True,view_stats={},version=db['version'])
fail=[]
for role,row in meta.items():
    values=[]
    rigid=[]
    file=saved/'FlowData'/(row['mesh']+'.npz')
    b=np.load(file)
    xyz=b['xyz']+np.array(row['origin'])
    bones=b['bones'].tolist()
    assert np.isfinite(xyz).all()
    for view,m in actual.items():
        snap=m[role]
        t=snap['time']
        assert abs(times[view]-t)<.005,(view,t)
        f=t*int(b['fps'])
        k=min(len(xyz)-2,int(f))
        w=f-k
        ref=xyz[k]+(xyz[k+1]-xyz[k])*w
        for i,key in enumerate(bones[1:],1):
            pos=snap['bones'][key]
            err=float(np.linalg.norm(np.subtract(pos,ref[i])))
            values.append((err,view,key))
            if role!='Signed' and err>1.5:fail.append([role,view,key,round(err,2)])
        report['view_stats'].setdefault(view,[]).append(round(max(x[0] for x in values[-len(bones)+1:]),4))
    worst=max(values)
    stats=np.array([v[0] for v in values])
    report['roles'][role]=dict(sample_count=len(values),position_error_cm=[round(float(n),4) for n in (stats.mean(),np.percentile(stats,95),stats.max())],worst=list(worst[1:]))
    print(role,report['roles'][role]['position_error_cm'],worst[1:],flush=True)
report['fail_count']=len(fail)
report['match']=not fail
print(len(fail),'unexpected positions',fail[:4])
if args.strict:
    assert not fail
    assert len(actual)>=min(12,len(times))
    out={'crewPhase0':'phase-poses','crewDrive0':'drive-poses','crew0':'shift-poses',
         'crewGuard0':'guard-poses','crewGrip0':'grip-poses',
         'crewDemo0':'demo-poses','crewShop0':'shop-poses','crewDeck0':'deck-poses','crewFocus0':'focus-poses',
         'crewLog0':'tablet-poses'}[series]
    (review/(out+'.json')).write_text(json.dumps(report,ensure_ascii=False,indent=1),'utf8')

