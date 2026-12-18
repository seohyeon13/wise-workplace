"""Measure stance, leg crossover and wrist posture before and after the cast change."""
from pathlib import Path
import json
import numpy as np
from scipy.spatial.transform import Rotation
from crew_paths import ground,wrap

root=Path(__file__).resolve().parents[1]
directory=root/'Saved/FlowData'

def contact(model,origin):
    # Reconstruct the sole from the actual shoe geometry. Check translation
    # only while the full sole is flat. The boot pivots during toe-off.
    from check_motion_series import shoes
    with np.load(directory/(model+'.npz')) as data:
        xyz=data['xyz']+origin
        mat=data['mat']
        names=data['bones'].tolist()
    gap,drift=[],[]
    for key,hull in shoes(model).items():
        j=names.index(key)
        foot=xyz[:,j]
        anchor=xyz[:,names.index('shade'+key[-1])]
        floor=ground(*anchor[:,:2].T)
        delta=foot[:,2]+(mat[:,j,2,:]@hull.T).min(1)-floor
        gap.append(delta)
        flat=(delta<.001)&(abs(mat[:,j,2,0])<.0005)
        drift.extend(np.linalg.norm(np.diff(foot[:,:2],axis=0),axis=1)[flat[1:]&flat[:-1]])
    return dict(flatIntervals=len(drift),maxDriftCm=round(float(max(drift)),5),
                minSoleCm=round(float(np.min(gap)),5),
                maxSupportGapCm=round(float(np.min(gap,axis=0).max()),5))

def measure(file,origin,scale):
    with np.load(file) as data:
        xyz=data['xyz'].astype(float)+origin
        mat=data['mat'].astype(float)
        bones=data['bones'].tolist()
        fps=int(data['fps'])
        linked='parents' in data
    def pos(key):return xyz[:,bones.index(key)]
    def rot(key):return mat[:,bones.index(key)]
    def yaw(key):
        x=rot(key)[:,:,0]
        return np.degrees(np.arctan2(x[:,1],x[:,0]))
    def angle(key):
        a=rot(key)
        d=a[1:]@a[:-1].transpose(0,2,1)
        return np.degrees(Rotation.from_matrix(d).magnitude())
    def largest(seq):
        i=int(np.argmax(seq))
        return [round(float(seq[i]),3),round(i/fps,3)]
    belt=pos('belt')
    h=(belt[:,2]-ground(*belt[:,:2].T))/scale
    right=rot('belt')[:,:,1]
    stride=pos('bootR')-pos('bootL')
    separation=(stride*right).sum(1)
    feet=np.maximum(*[abs(wrap(yaw('boot'+s)-yaw('belt'))) for s in 'LR'])
    foot_dist=np.linalg.norm(stride[:,:2],axis=1)
    wrists=[]
    for s in 'RL':
        # Use the actual finger direction in either reference pose.
        ray=pos('glove'+s)-pos('sleeve'+s)
        mid=(pos('Middle1'+s)+pos('Ring1'+s))*.5-pos('glove'+s)
        dot=(ray*mid).sum(1)/np.linalg.norm(ray,axis=1)/np.linalg.norm(mid,axis=1)
        wrists.append(np.degrees(np.arccos(np.clip(dot,-1,1))))
    limit=np.max(wrists,0)
    joints=['belt','vest','head']+[b+s for s in 'LR' for b in ['arm','sleeve','glove','thigh','shin','boot']]
    speed={b:largest(angle(b)) for b in joints}
    steps={k:largest(np.linalg.norm(np.diff(pos(k),n=2,axis=0),axis=1)) for k in ('belt','bootL','bootR','gloveL','gloveR')}
    return dict(name=file.stem,frames=len(xyz),linked=bool(linked),worstBootTwist=largest(feet),
                minLateralCm=round(float(separation.min()),2),minAnkleDistanceCm=round(float(foot_dist.min()),2),
                crossedFrames=int(np.sum(separation<0)),wristBend=largest(limit),wristBentOver60Sec=round(float(np.sum(limit>60)/fps),3),
                minPelvisNormalizedCm=round(float(h.min()),2),anglePerFrame=speed,accelerationCmPerFrame2=steps,
                loopErrorCm=round(float(np.max(abs(xyz[0]-xyz[-1]))),5))

def report(strict=False):
    from crew_skin import getstyle
    cfg=json.loads((root/'SourceArt/Press/Crew/shift.json').read_text('utf8'))
    jobs={k:v for k,v in cfg['roles'].items() if 'style' in v}
    result={}
    for role,info in jobs.items():
        pair={}
        for key,name in [('before','SK_Shift'+role+'D'),('after',info['mesh'])]:
            path=directory/(name+'.npz')
            if key=='before' and not path.exists():continue
            data=measure(path,np.array(info['origin']),getstyle(info['style']).height)
            pair[key]=data
            if key=='after':
                data['stance']=contact(name,np.array(info['origin']))
                peak=max(data['anglePerFrame'].items(),key=lambda r:r[1][0])
                print(role,'twist',data['worstBootTwist'],'gap',data['minLateralCm'],'ankles',data['minAnkleDistanceCm'],
                      'wrist',data['wristBend'],data['wristBentOver60Sec'],'height',data['minPelvisNormalizedCm'],
                      'peak',peak,'belt',data['accelerationCmPerFrame2']['belt'])
        result[role]=pair
    if strict:
        assert len(result)==10
        for role,check in result.items():
            a=check['after']
            assert a['linked'] and a['loopErrorCm']<.01 and a['frames']==2881,role
            assert a['crossedFrames']==0 and a['minAnkleDistanceCm']>12 and a['minLateralCm']>9,role
            assert a['worstBootTwist'][0]<75 and a['minPelvisNormalizedCm']>81,role
            assert max(d[0] for d in a['anglePerFrame'].values())<25,role
            assert a['wristBend'][0]<60,role
            stance=a['stance']
            assert stance['minSoleCm']>-.01 and stance['maxSupportGapCm']<.02,role
            assert stance['flatIntervals']>100 and stance['maxDriftCm']<.01,role
        with np.load(directory/(jobs['Service']['mesh']+'.npz')) as active, np.load(directory/(jobs['Signed']['mesh']+'.npz')) as signed:
            for attr in ('bones','parents','rest','xyz','mat','scale'):
                assert np.array_equal(active[attr],signed[attr]),attr
            assert not np.array_equal(active['source_uv'],signed['source_uv'])
        print('Identical observer poses across all checklist changes')
        print('Linked cast checks passed')
    return result

if __name__=='__main__':
    import sys
    result=report('--strict' in sys.argv)
    (root/'Review/shift-motion.json').write_text(json.dumps(result,indent=2),'utf8')
