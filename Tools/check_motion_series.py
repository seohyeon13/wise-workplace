"""Analyse PIE bone samples in game centimetres. All angle deltas exclude pawn rotation."""
from pathlib import Path
from scipy.spatial.transform import Rotation
from scipy.spatial import ConvexHull
import numpy as np
import json,sys
root=Path(__file__).resolve().parents[1]
saved=root/'Saved'
def load(path):return json.loads(path.read_text('utf8'))
def shoes(model):
    with np.load(saved/'FlowData'/(model+'.npz')) as d:
        names=d['bones'].tolist()
        p,w,r=d['p'],d['weights'],d['rest']
        shape={}
        for name in ('bootL','bootR'):
            i=names.index(name)
            points=(p[w[:,i]>.999]-r[i]).astype(float)
            shape[name]=points[ConvexHull(points).vertices]
    return shape
def projected_boot_gap(rows,soles):
    """A separating axis in the ground plane also separates the 3D boots.

    Evaluate the actual sole vertices and animated ankle transforms where
    both shoes are close to the floor. Positive numbers are clearance in cm.
    """
    clouds=[]
    for bone,shape in soles.items():
        poses=np.array([r['pose'][bone] for r in rows])
        rotated=Rotation.from_quat(poses[:,3:]).as_matrix()@shape.T
        clouds.append(rotated.transpose(0,2,1)+poses[:,None,:3])
    gaps=[]
    for left,right in zip(*clouds):
        if max(left[:,2].min(),right[:,2].min())>12.:continue
        a,b=[p[ConvexHull(p[:,:2]).vertices,:2] for p in (left,right)]
        edges=np.concatenate([np.roll(p,1,axis=0)-p for p in (a,b)])
        normals=edges[:,::-1]*[-1.,1.]/np.linalg.norm(edges,axis=1)[:,None]
        x,y=a@normals.T,b@normals.T
        gaps.append(max((x.min(0)-y.max(0)).max(),(y.min(0)-x.max(0)).max()))
    return round(float(min(gaps)),4)
def analyze(rows,soles):
    t=np.array([r['t'] for r in rows])
    pos=np.array([r['pos'] for r in rows])
    yaw=Rotation.from_euler('z',[[-r['rot']] for r in rows],degrees=True)
    speed=np.linalg.norm([r['vel'][:2] for r in rows],axis=1)
    world={b:np.array([r['pose'][b] for r in rows]) for b in rows[0]['pose']}
    def location(b):return world[b][:,:3]
    def local(b):return yaw.apply(location(b)-pos)
    def rotation(b):return Rotation.from_quat(world[b][:,3:])
    def angle(b):
        q=yaw*rotation(b)
        return np.degrees((q[:-1].inv()*q[1:]).magnitude())
    def alpha(k):return np.array([r['alpha'][k] for r in rows])
    def maximum(a,mask=None):
        if mask is None:return float(np.max(a))
        return float(np.max(a[mask],initial=0.))
    def length(v):return np.linalg.norm(v,axis=1)
    def bend(a,b,c):
        u,v=location(b)-location(a),location(c)-location(b)
        return np.degrees(np.arccos(np.clip((u*v).sum(1)/(length(u)*length(v)),-1,1)))
    soles_z=np.stack([(rotation(k).as_matrix()[:,2,:]@v.T).min(1)+location(k)[:,2] for k,v in soles.items()])
    floor=soles_z.min(0)
    turn=np.abs(np.diff(np.unwrap(np.radians([-r['rot'] for r in rows]))))
    height=location('head')[:,2]
    moving=(speed>150.)&(speed<175.)&(alpha('MoveAlpha')>.99)&(alpha('LowAlpha')<.005)
    steady=moving[:-1]&moving[1:]&(turn<.001)
    stance=[]
    turns=[]
    full=[]
    knees=[]
    for s in 'LR':
        phase=(alpha('StepPhase')+(.5 if s=='R' else 0))%1.
        support=(phase>.09)&(phase<.39)
        planted=steady&support[:-1]&support[1:]
        drift=length(np.diff(location('boot'+s),axis=0))
        stance.extend(drift[planted].tolist())
        # Measure turning and direction changes too. The straight-walk
        # statistic above explicitly excludes these harder transitions.
        active=support&(alpha('MoveAlpha')>=.95)&(alpha('LowAlpha')<.005)&(alpha('AirAlpha')<.005)
        loading=active[1:]&active[:-1]
        full.extend(drift[loading].tolist())
        turns.extend(drift[loading&(turn>np.radians(.1))].tolist())
        knees.append(bend('thigh'+s,'shin'+s,'boot'+s))
    lift=np.array([r.get('lift',0.) for r in rows])
    settle=np.array([r.get('settle',0.) for r in rows])
    assert settle.max()<=0. and settle.min()>=-1.6001
    lifted=lift>.001
    offsets=np.array([r.get('soles',[]) for r in rows])
    if offsets.size:
        assert np.max(np.abs(offsets[:,:,2]))==0.
        reach=np.max(np.linalg.norm(offsets,axis=-1),axis=1)
    else:reach=np.zeros(len(rows))
    mid=t-t[0]
    camera=np.array([r['camera'] for r in rows])
    wave=alpha('ActionAlpha')
    out=dict(n=len(t),dtMin=min(np.diff(t)),dtMax=max(np.diff(t)),speed=maximum(speed),
             lowestFoot=min(floor),highestSupport=max(floor),heightChange=max(height)-min(height),
             landingLiftMax=maximum(lift),landingLiftFrames=int(lifted.sum()),
             nonFallingLift=maximum(lift,np.array([r['vel'][2]>=0. for r in rows])),
             maxForearmDelta=max(maximum(angle('sleeve'+s)) for s in 'LR'),
             maxHandDelta=max(maximum(angle('glove'+s)) for s in 'LR'),
             maxHandTravel=max(maximum(length(np.diff(local('glove'+s),axis=0))) for s in 'LR'),
             headDelta=maximum(length(np.diff(local('head'),axis=0))),
             cameraDelta=maximum(length(np.diff(camera-pos,axis=0))),
             stanceFrames=len(stance),stanceMean=np.mean(stance) if stance else None,
             stanceMax=max(stance) if stance else None,
             turnFrames=len(turns),turnMax=max(turns) if turns else None,
             loadFrames=len(full),loadMax=max(full) if full else None,
             maxAnchorShift=maximum(reach),anchorFrames=int((reach>.1).sum()),
             maxHipDrop=-settle.min(),
             straightKnee=min(k.min() for k in knees),bentKnee=max(k.max() for k in knees),
             actionPeak=max(wave),endAction=wave[-1],
             pointHold=np.mean(wave[(mid>2.82)&(mid<3.22)]) if max(mid)>3.22 else None,
             peakAir=max(alpha('AirAlpha')),peakLow=max(alpha('LowAlpha')),
             endLow=alpha('LowAlpha')[-1],firstFrames=sum(int(r['first']) for r in rows))
    return {k:round(float(val),4) if isinstance(val,(float,np.floating)) else val for k,val in out.items() if val is not None}
def series(model):
    blocks=load(saved/(model+'-poses.json'))
    soles=shoes(model)
    report={}
    for rate,scenes in blocks.items():
        report[rate]={}
        for scene,rows in scenes.items():
            item=analyze(rows,soles)
            if scene in ('corner','reverse','arc','arcLeft','side','walk'):
                item['projectedShoeGapCm']=projected_boot_gap(rows,soles)
            report[rate][scene]=item
    return report
def evaluate(report):
    for model,rates in report.items():
        for fps,tests in rates.items():
            print(model,fps,'Hz   speed   shoe min/max    forearm  hand   hand cm    stance     head     point')
            for title,d in tests.items():
                print('%-16s %6.1f %6.2f %6.2f %7.2f %7.2f %7.2f   %6.2f %7.1f %7.2f'%(title,d['speed'],
                    d['lowestFoot'],d['highestSupport'],d['maxForearmDelta'],d['maxHandDelta'],
                    d['maxHandTravel'],d.get('stanceMax',0),d['headDelta'],d.get('pointHold',0)))
def verify(rates):
    assert set(rates)=={'30','17','14','15','20','24','60','90'}
    for rate,scenes in rates.items():
        all_routes=rate in ('30','17','14')
        routes='walk sprint hop leap other corner low signal side reverse arc arcLeft' if all_routes else ('hop leap' if rate in ('15','20','60') else 'hop')
        assert set(scenes)==set(routes.split())
        for name,d in scenes.items():
            assert abs(d['dtMin']-1/int(rate))<.00025 and abs(d['dtMax']-1/int(rate))<.00025,(rate,name,d)
            assert d['lowestFoot']>-.2,(rate,name,d)
            if 'projectedShoeGapCm' in d:assert d['projectedShoeGapCm']>1.,(rate,name,d)
            assert d['nonFallingLift']==0. and 0.<=d['landingLiftMax']<=2.15,(rate,name,d)
            if name in ('hop','leap','other'):
                assert d['lowestFoot']>-.08,(rate,name,d)
                assert d['peakAir']==1 and 70.<d['highestSupport']<110.,(name,d)
                # Below 17 Hz keep the same bound on speed in cm and degrees
                # per second, accounting for the longer time between samples.
                step=max(1.,17./int(rate))
                assert d['maxHandTravel']<23*step and d['maxHandDelta']<32.*step,(rate,name,d)
            else:assert d['peakAir']==0.,(name,d)
        if not all_routes:continue
        assert abs(scenes['walk']['speed']-164.)<1. and scenes['walk']['stanceFrames']>5
        assert scenes['walk']['stanceMax']<.6 and scenes['walk']['highestSupport']<.5
        assert scenes['corner']['stanceMax']<.8,scenes['corner']
        assert scenes['corner']['loadMax']<2.,scenes['corner']
        assert scenes['side']['loadMax']<1.2,scenes['side']
        assert scenes['reverse']['loadMax']<3.2 and scenes['reverse']['highestSupport']<3.,scenes['reverse']
        for side in ('arc','arcLeft'):
            arc=scenes[side]
            assert arc['turnFrames']>=10 and arc['anchorFrames']>=10 and arc['turnMax']<.8,arc
        assert abs(scenes['sprint']['speed']-308.)<1.
        assert scenes['low']['peakLow']==1 and scenes['low']['endLow']==0
        assert scenes['low']['lowestFoot']>-.32
        assert scenes['side']['firstFrames']>=int(rate)*2
        assert scenes['signal']['pointHold']>.99 and scenes['signal']['endAction']==0
    print('PIE movement checked at 14, 17 and 30 Hz. Additional landing checks at 15, 20, 24, 60 and 90 Hz')
def main():
    model=load(root/'SourceArt/Press/Crew/operator.json')['mesh']
    selected=sys.argv[1:] or [m for m in dict.fromkeys(['SK_Operator04',model]) if (saved/(m+'-poses.json')).exists()]
    assert selected
    report={k:series(k) for k in selected}
    evaluate(report)
    if model in report:verify(report[model])
    (root/'Review/operator-playback.json').write_text(json.dumps(report,indent=2),'utf8')
if __name__=='__main__':main()

