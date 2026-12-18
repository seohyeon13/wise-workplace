"""Check the exported operator tracks without requiring Unreal Editor."""
from pathlib import Path
import json
import numpy as np
from scipy.spatial.transform import Rotation
from player_graph import pads,twist_axis

root=Path(__file__).resolve().parents[1]
def metrics(meta,check_feet=False):
    info=json.loads(meta.read_text('utf8'))
    with np.load(root/'Saved/FlowData'/(info['mesh']+'.npz')) as data:
        p,r,names=data['xyz'],data['mat'],data['bones'].tolist()
        if check_feet:
            # Exclude the contact-shadow cards. Only measure boot vertices.
            vertices,rest,weights=data['p'],data['rest'],data['weights']
            shoes={s:vertices[weights[:,names.index(s)]>.999]-rest[names.index(s)]
                   for s in ('bootL','bootR')}
    fps=info['fps']
    summary={}
    for kind,(begin,length) in info['tracks'].items():
        span=slice(round(begin*fps),round((begin+length)*fps)+1)
        def xyz(b):return p[span,names.index(b)].astype(float)
        def mat(b):return r[span,names.index(b)].astype(float)
        def speed(b):
            q=mat(b)
            return round(float(np.degrees(Rotation.from_matrix(q[:-1].transpose(0,2,1)@q[1:]).magnitude()).max()),3)
        def bend(a,b,c):
            u=xyz(b)-xyz(a)
            v=xyz(c)-xyz(b)
            dot=np.sum(u*v,axis=1)/(np.linalg.norm(u,axis=1)*np.linalg.norm(v,axis=1))
            values=np.degrees(np.arccos(np.clip(dot,-1,1)))
            return [round(float(fn(values)),2) for fn in (min,max)]
        def chain_error(s):
            diffs=[]
            for a,b,d in [('arm','sleeve',31.4),('sleeve','glove',26.6),('thigh','shin',42.75),('shin','boot',42.7)]:
                diffs.append(float(np.max(np.abs(np.linalg.norm(xyz(a+s)-xyz(b+s),axis=1)-d))))
            return max(diffs)
        values=dict(maxHandDeltaDeg=speed('gloveR'),maxForearmDeltaDeg=max(speed('sleeveL'),speed('sleeveR')),
            elbowBendDeg=bend('armR','sleeveR','gloveR'),kneeBendDeg=bend('thighR','shinR','bootR'),
            maxSegmentErrorCm=round(max(chain_error('L'),chain_error('R')),5))
        if check_feet:
            gait=kind.replace('Left','Side').replace('Right','Side')
            if gait in info['strides']:
                from player_model import GAITS
                phase=np.linspace(0.,1.,len(xyz('bootL')))
                contact=[]
                for k,shoe in shoes.items():
                    heights=(mat(k)[:,2]@shoe.T).min(1)+xyz(k)[:,2]
                    stance=((phase+(.5 if k=='bootR' else 0.))%1.)<=GAITS[gait][0]
                    contact.extend(heights[stance])
                    assert heights.min()>-.01 and heights.max()>4.,(kind,k,heights)
                values['maxSoleHeightErrorCm']=round(float(np.max(np.abs(contact))),5)
                assert values['maxSoleHeightErrorCm']<.01,(kind,values)
            action=kind.removeprefix('Low')
            if action in pads:
                tip=xyz('Index3R')+mat('Index3R')[:,:,1]*1.62-xyz('gloveR')
                phase=np.linspace(0.,1.,len(tip))
                t=np.clip((phase-.31)/.25,0.,1.)
                amount=49.*t*t*(3.-2.*t) if action=='Lock' else np.zeros_like(phase)
                rot=Rotation.from_rotvec(np.radians(amount)[:,None]*twist_axis)
                residual=np.linalg.norm(tip-rot.apply(pads[action]),axis=1)
                values['maxGripErrorCm']=round(float(residual[(phase>=.36)&(phase<=.63)].max()),5)
                assert values['maxGripErrorCm']<.025,(kind,values)
        summary[kind]=values
    return dict(mesh=info['mesh'],framesPerSecond=fps,tracks=summary)

def main():
    path='SourceArt/Press/Crew/operator.json'
    report={'current':metrics(root/path,True)}
    before=root/'Saved/FlowBackup/workers004614'/path
    if before.exists() and (root/'Saved/FlowData/SK_Operator04.npz').exists():
        report['previous']=metrics(before)
    for key,row in report['current']['tracks'].items():
        assert row['maxSegmentErrorCm']<.01,(key,row)
        assert row['maxHandDeltaDeg']<25 and row['maxForearmDeltaDeg']<25,(key,row)
    print(len(report['current']['tracks']),'continuous motion tracks')
    for version,entry in report.items():
        print(version,entry['mesh'],entry['tracks']['Wave'])
    (root/'Review/operator-kinematics.json').write_text(json.dumps(report,indent=2),'utf8')
if __name__=='__main__':main()
