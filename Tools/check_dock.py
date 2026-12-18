"""Geometric and motion checks in centimetres, in the source cache and PIE.
No editor Python module is needed for the numerical validation.
"""
import math,itertools,json,sys
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation
import dock_motion as M
import dock_driver as D
import dock_lift as L
from dock_motion import mult,ts,t,FPS,cache,BASE
root=Path(__file__).resolve().parents[1]
db=json.loads((root/'SourceArt/Press/Crew/dock.json').read_text('utf8'))
distance=lambda p:np.linalg.norm(p,axis=-1)
def deg(r):
    return np.degrees(np.arccos(np.clip((np.trace(r,axis1=1,axis2=2)-1.)*.5,-1.,1.)))
def apply(m,x):return np.einsum('...ij,...j->...i',m,x)
def peak(x):return round(float(np.max(np.abs(x))),6)

def source():
    v=M.route()
    hands=D.controls(v)
    joints,err=D.solve_local(v)
    mat=v.rot
    p=v.pos
    report=dict(version=db['version'],hz=24,seconds=float(ts[-1]),samples=len(ts),deliveryCycles=2)
    assert len(ts)==2881 and np.isfinite(p).all()
    assert peak(p[0]-p[-1])<1e-4
    assert not np.any((np.abs(v.speed)>.2)&(np.abs(np.gradient(v.fork))>.01))
    assert peak(v.speed)<235. and peak(np.gradient(v.grip)*FPS)<305.
    assert np.min(v.speed)>-138.
    assert np.min(np.abs(v.speed[t>59.8]))<.001
    body=np.stack([p+mult(mat,[x,y,0]) for x,y in itertools.product((-188.,41.),(-62.,62.))])
    low=body.min((0,1))
    high=body.max((0,1))
    # Fixed shelf buffer is at y=-523. The closest side machines extend
    # into x=818 only by the conveyors, where the body is already straight.
    assert low[1]>-487. and low[0]>-1100. and high[0]<1100.
    # Main body and backrest stay behind the rear of the load even at the
    # stop. Low rollers extend past the pallet; the bottom of the mast is
    # at z=14 cm, above the 12 cm conveyor flange on the approach side.
    assert high[1]<M.BED-55.
    assert M.FORK_PIVOT[2]-23.>12.1 and M.DECK+M.TOP-M.GAP-L.THICK>M.DECK
    assert np.all(np.abs(body[:,:,0][body[:,:,1]>180.])<775.)
    assert peak(np.gradient(v.yaw)*FPS)<56.
    # Steering opposite to the rear carrier in a rear-steered truck.
    assert np.all(v.tires['rear',1].steer*v.grip<=1e-7)
    assert np.all(v.tires['rear',-1].steer*v.grip<=1e-7)
    assert peak(v.tires['rear',1].steer-v.tires['rear',-1].steer)>8.
    assert np.max(v.speed[(t>10.9)&(t<17.86)])<=.0001
    report.update(maxWheelDegPerSec=peak(np.gradient(v.grip)*FPS),maxForwardKmh=round(v.speed.max()*.036,2),
        maxReverseKmh=round(-v.speed.min()*.036,2),rearGuardMarginCm=round(low[1]+523.,2),
        frontGuardMarginCm=round(490.-(M.BED+55.),2),fit=err)
    for k,w in v.tires.items():
        assert peak(w.roll[-1]/360.-round(w.roll[-1]/360.))<.0001
        # Difference between the wheel centre path and integrated rotation.
        r=p+mult(mat,w.center)
        travelled=distance(np.diff(r,axis=0))
        roll=np.abs(np.diff(np.radians(w.roll))*w.radius)
        assert peak(roll-travelled)<.025,(k,peak(roll-travelled))
    motion={}
    for key in ('head','gloveL','gloveR','sleeveL','sleeveR','armL','armR','bootL','bootR'):
        q,r=joints[key]
        m=peak(deg(r[1:]@r[:-1].transpose(0,2,1)))
        d=peak(distance(np.diff(q,axis=0)))
        motion[key]=dict(maxDeltaDegrees=m,maxDeltaCm=d)
        assert m<13. and d<4.6,(key,m,d)
    report['joints']=motion
    yaw=np.degrees(np.arctan2(joints['head'][1][:,1,0],joints['head'][1][:,0,0]))
    assert yaw[round(10.84*FPS)]>100. and yaw[round(36.70*FPS)]<-91.
    def grasp(k,s,dst,mask):
        q,r=joints[k]
        offset=M.mat3(0.,86.)@np.array([7.27,-s*5.08,0.])*(D.SCALE/.958)
        estimate=q+mult(r,offset)
        return peak(distance(estimate[mask]-dst[mask]))
    errors=[grasp('gloveL',-1,hands.knob,t>=0.),
            grasp('gloveR',1,hands.stick,(t<9.84)|(t>17.82)),
            grasp('gloveR',1,M.series(D.HANDRAIL),(t>=11.32)&(t<=15.96))]
    assert max(errors)<.001,errors
    report['graspOffsetMm']=[round(x*10.,3) for x in errors]
    report['rearCheckDeg']=[round(yaw.min(),1),round(yaw.max(),1)]
    p1,p2=[M.freight(v,i) for i in [0,1]]
    for b in (p1,p2):
        c=b.pos+mult(b.rot,[0,0,M.TOP])
        h=v.carriage+mult(v.mast,[69.,0.,0.])
        assert peak(distance(c[b.held]-h[b.held]))<.001
        assert peak(distance(np.diff(b.pos,axis=0)))<10.
        assert peak(b.pos[-1]-b.pos[0])<.001
        assert peak(b.rot[-1]-b.rot[0])<.001
        assert np.all(np.abs(b.pos[b.pos[:,2]<13.,0])>=966.) or np.all(
            b.pos[(np.abs(b.pos[:,0])<966.)&(b.pos[:,2]<13.),2]<-116.)
        for st,x,sign,pitch,phase,opening in M.belts():
            overlap=(np.abs(b.pos[:,0]+L.DOOR*sign)<61.)&(b.pos[:,2]>0.)&(b.pos[:,1]>222.)
            assert overlap.any() and np.min(opening[overlap])>.9998
    # Part and carrier meet at a rest on level rollers.
    for i,st in [(round(6.45*FPS),M.PICK),(round(36.25*FPS),M.DROP)]:
        assert peak(p1.pos[i]-[st,290.,M.DECK])<.001
        assert abs(v.fork[i]-M.DECK-M.TOP+M.GAP)<.0001
    vertical=M.TOP-M.GAP-L.THICK-2.
    width=min(L.SLOT_Y-L.WIDTH*.5-4.45,44.55-L.SLOT_Y-L.WIDTH*.5)
    assert vertical>2.5 and width>11.
    report['forkEntryCm']=dict(belowTip=round(vertical,3),aboveTip=M.GAP,sideClearance=round(width,3),
                               insertion=L.TIP-14.,lift=M.STROKE)
    report['lotIds']=['A-07','A-08']
    return report

def enginesample(report):
    # Compare UE world space positions after FBX conversion and animation
    # compression, using the actual times seen by the game camera.
    path=root/'Saved'/('dock'+db['version']+'_actors.json')
    shots=json.loads(path.read_text('utf8'))
    samples={}
    for key,label in (('driver','Dock_FL01'),('truck','Dock_Forklift')):
        pack=np.load(cache/(db[key]['mesh']+'.npz'))
        xyz=pack['xyz']
        bones=pack['bones'].tolist()
        samples[key]={}
        errs=[]
        for shot,actors in shots.items():
            item=actors[label]
            tick=item['time']*FPS
            i=min(len(ts)-2,int(tick))
            pos=xyz[i]+(tick-i)*(xyz[i+1]-xyz[i])+BASE
            want=np.array([item['bones'][k] for k in bones])
            e=distance(want-pos)
            maxerr=peak(e)
            errs.append(maxerr)
            samples[key][shot]=[maxerr,bones[int(np.argmax(e))]]
        assert max(errs)<.32,(key,max(errs),sorted(samples[key].values())[-3:])
    contacts=[]
    for shot,pair in shots.items():
        truck,driver=pair['Dock_Forklift'],pair['Dock_FL01']
        assert abs(driver['time']-truck['time'])<.001
        def applybone(key,pt):
            return truck['bones'][key]+Rotation.from_quat(truck['quat'][key]).apply(pt)
        sec=truck['time']%60.
        if 7.38<=sec<=34.96:
            tip=applybone('slide',[69.,0.,0.])
            top=applybone('cargo1' if truck['time']<60. else 'cargo2',[0.,0.,M.TOP])
            contacts.append(10.*float(distance(tip-top)))
    assert len(contacts)>=5 and max(contacts)<2.1,contacts
    report.update(PIE=dict(poses=len(shots),cargoErrorMmMax=round(max(contacts),5),
        cargoSamples=len(contacts),worstBoneErrorCm={k:max(x[0] for x in data.values()) for k,data in samples.items()}))
    return report

def full_cycle(report):
    """Use a consecutive PIE recording, including the handoff to the next cycle."""
    log=json.loads((root/'Saved/drive-probe.json').read_text('utf8'))
    assert log['step_hz']==FPS and log['dock_revision']==db['version']
    frames=log['frames']
    clock=np.array([f['clock'] for f in frames])
    assert len(frames)>2880 and clock[0]<.6 and clock[-1]>121.
    assert peak(np.diff(clock)[1:]-1./FPS)<.001
    packs={k:[f['dock'][k] for f in frames] for k in ('Dock_Forklift','Dock_FL01')}
    time=np.array([s['time'] for s in packs['Dock_Forklift']])
    drift=peak(np.array([s['time'] for s in packs['Dock_FL01']])-time)
    assert drift<.001 and np.count_nonzero(np.diff(time)<-119)==1
    stats=dict(stepHz=int(FPS),samples=len(frames),clockStart=clock[0],clockEnd=clock[-1],
               maxClockErrorMs=drift*1000.,revision=db['version'],positionCm={},lots={})
    tick=time*FPS
    i=np.clip(tick.astype(int),0,len(ts)-2)
    for key,label in [('truck','Dock_Forklift'),('driver','Dock_FL01')]:
        with np.load(cache/(db[key]['mesh']+'.npz')) as source:
            bones=source['bones'].tolist()
            xyz=source['xyz']
        names=list(packs[label][0]['bones'])
        good={}
        for name in names:
            j=bones.index(name)
            expected=xyz[i,j]+(tick-i)[:,None]*(xyz[i+1,j]-xyz[i,j])+BASE
            actual=np.array([s['bones'][name][:3] for s in packs[label]])
            diff=distance(actual-expected)
            good[name]=peak(diff)
            assert good[name]<.32,(name,good[name],time[np.argmax(diff)])
        stats['positionCm'][key]=good
    def pose(name,offset):
        encoded=np.array([s['bones'][name] for s in packs['Dock_Forklift']])
        return encoded[:,:3]+Rotation.from_quat(encoded[:,3:7]).apply(offset)
    # The exported palm axes include the bind alignment from shift_body.
    # Undo this alignment before measuring each grip on the live sockets.
    skin=D.shift_body.base()
    def hand(side):
        name='glove'+('R' if side>0 else 'L')
        local=M.mat3(0.,86.)@np.array([7.27,-side*5.08,0.])*(D.SCALE/.958)
        point=skin['alignment'][skin['bones'].tolist().index(name)].T@local.reshape(3)
        values=np.array([s['bones'][name] for s in packs['Dock_FL01']])
        return values[:,:3]+Rotation.from_quat(values[:,3:7]).apply(point)
    left,right=hand(-1),hand(1)
    phase=time%60.
    def contact(x,y,mask):
        err=distance(x[mask]-y[mask])*10.
        assert len(err)>200 and peak(err)<3.2,(len(err),peak(err),time[mask][np.argmax(err)])
        return dict(samples=len(err),maxMm=peak(err),p95Mm=round(float(np.percentile(err,95)),4))
    stats['grips']={
        'wheel':contact(left,pose('steering',D.SPINNER),time>=0),
        'lever':contact(right,pose('lever',[0.,0.,D.LEVER]),(phase<9.84)|(phase>17.82)),
        'rail':contact(right,pose('truck',D.HANDRAIL),(phase>=11.32)&(phase<=15.96))}
    print('Grip contact',stats['grips'])
    fork=pose('slide',[69.,0.,0.])
    for j,lot in enumerate(report['lotIds']):
        start=j*60.
        held=(time>start+7.4)&(time<start+34.94)
        box=pose('cargo'+str(j+1),[0.,0.,M.TOP])
        error=10.*distance(fork[held]-box[held])
        assert len(error)>=655 and peak(error)<2.1,(lot,len(error),peak(error))
        bottom=pose('cargo'+str(j+1),[0.,0.,0.])-BASE
        def dwell(second,station):
            here=(time>start+second)&(time<start+second+.45)
            return peak(distance(bottom[here]-[station,M.BED,M.DECK]))
        spans=[dwell(6.45,M.PICK),dwell(35.3,M.DROP)]
        assert max(spans)<.22,(lot,spans)
        delta=peak(distance(np.diff(bottom,axis=0)))
        assert delta<10.,(lot,delta)
        stats['lots'][lot]=dict(loadedSamples=int(len(error)),cargoErrorMm=peak(error),
                                maxStepCm=delta,deckErrorCm=spans)
    stats['continuousWrap']=True
    (root/'Review/dock-cycle.json').write_text(json.dumps(stats,indent=1),'utf8')
    print('Continuous play',len(frames),'frames',stats['lots'])


if __name__=='__main__':
    info=source()
    if '--source' not in sys.argv:enginesample(info)
    if '--cycle' in sys.argv:full_cycle(info)
    (root/'Review/dock-contacts.json').write_text(json.dumps(info,indent=1),'utf8')
    print('FL-01',info['samples'],'samples',info['graspOffsetMm'],'max grip error mm',info.get('PIE',''))
