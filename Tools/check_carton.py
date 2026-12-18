"""Verify both gloves against moving lid planes and the rear of the carton."""
from pathlib import Path
import json,sys
import numpy as np
from verify_drive import hand_points
from crew_ik import RigTrack,ts,fmt,dist,side
import shift_body,shift_motion,shift_steps
root=Path(__file__).resolve().parents[1]
def authored():
    actors=shift_steps.actors()
    cycle=RigTrack(actors)
    shift_motion.fit_carton(cycle)
    v=actors[4]
    body=shift_body.make(v.style)
    table,meta=shift_motion.placement(v,shift_motion.sole_profiles(shift_body.base()))
    d=fmt(body,table,np.zeros(3))
    d['mat'][:]=d['mat']@d.pop('alignment')
    return d,cycle,meta
def measure(d,cycle):
    report={}
    for sign in (-1,1):
        suffix=side(sign)
        for action,target in [('close','lid'+suffix),('send','box')]:
            prop=cycle.props[target]
            v=cycle.group[4]
            task=next(a for a in v.grip[int(sign>0)] if a.note==action)
            frames=np.where(task.alpha>.015)[0]
            keys=d['bones'].tolist()
            p,labels=hand_points(d,suffix,frames)
            q=(p-prop.xyz[frames,None,:])@prop.mat[frames]
            if action=='close':
                in_bounds=(np.abs(q[:,:,0])<11.096)&(q[:,:,1]*sign<=0)&(q[:,:,1]*sign>-13.638)
                plane=q[:,:,2]-np.where(np.abs(q[:,:,1])>11.72,.318,.273)
            else:
                in_bounds=(np.abs(q[:,:,1])<13.77)&(q[:,:,2]>0.)&(q[:,:,2]<8.358)
                plane=-q[:,:,0]-11.1835
            minimum=np.where(in_bounds,plane,100.).min(1)
            i=frames[minimum.argmin()]
            locked=minimum[task.alpha[frames]>.99999]
            contact=labels[np.argmin(np.where(in_bounds,plane,100.),axis=1)]
            wrist=d['xyz'][frames,keys.index('glove'+suffix)]
            elbow=d['xyz'][frames,keys.index('sleeve'+suffix)]
            # The T-pose hand extends along local Y.
            hand=d['mat'][frames,keys.index('glove'+suffix),:,1]*sign
            angle=np.degrees(np.arccos(np.clip(np.sum(hand*(wrist-elbow),axis=1)/dist(wrist-elbow),-1.,1.)))
            report[action+suffix]=dict(samples=len(locked),minCm=float(minimum.min()),timeMin=float(ts[i]),
                contactMinCm=float(locked.min()),contactMaxCm=float(locked.max()),
                wristDeg=float(max(angle)),timeBend=float(ts[frames[np.argmax(angle)]]),
                closest=sorted(set(contact[task.alpha[frames]>.99999].tolist())))
    return report
if __name__=='__main__':
    if '--baked' in sys.argv:
        from verify_drive import data
        d=data('Packing')
        cycle=RigTrack(shift_steps.actors())
        shift_motion.fit_carton(cycle)
    else:
        d,cycle,meta=authored()
        print({k:a for k,a in meta.items() if k in ('contact_send','contact_close','armR','armL')})
    report=measure(d,cycle)
    for name,vals in report.items():
        print(name,{k:round(v,4) if isinstance(v,float) else v for k,v in vals.items()})
        assert vals['samples']>=24 and vals['wristDeg']<60.,name
        assert vals['minCm']>-.02 and vals['contactMaxCm']<.1,name
    if '--baked' in sys.argv:
        (root/'Review/carton-grip.json').write_text(json.dumps(report,indent=1),'utf8')

