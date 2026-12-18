"""Retarget the local performance library in the operator's centimetre frame.

Support feet are solved against the boot tread after re-timing. Flight clips
supply *relative* limb paths only. UE is responsible for the actual jump arc.
"""
import functools
import numpy as np
from scipy.interpolate import CubicSpline,PchipInterpolator
from scipy.spatial.transform import Rotation
from scipy.ndimage import gaussian_filter1d
from player_source import Rig,AXES

@functools.lru_cache(None)
def read(name):
    model=Rig(name)
    n=round(model.length*24)
    frames=model.frames(np.linspace(0,model.length,n+1))
    reference=model.frames()[0]
    joints={}
    def pos(k):return frames[:,model.names.index(k),:3,3]@AXES.T*100.
    def orientation(k):
        i=model.names.index(k)
        m=AXES@frames[:,i,:3,:3]@reference[i,:3,:3].T@AXES.T
        return Rotation.from_matrix(m).as_euler('ZYX',degrees=True)
    hips=pos('Hips')
    joints.update(hip=hips,pelvis=orientation('Hips'),chest=orientation('Spine2'),head=orientation('Head'))
    for side in ('Left','Right'):
        arm=pos(side+'Arm')
        elbow=pos(side+'ForeArm')
        hand=pos(side+'Hand')
        ankle=pos(side+'Foot')
        toe=pos(side+'ToeBase')
        pitch=-np.degrees(np.arctan2((toe-ankle)[:,2],np.linalg.norm((toe-ankle)[:,:2],axis=1)))
        base=np.median(pitch[np.argsort(ankle[:,2])[:3]])
        upper=pos(side+'UpLeg')
        knee=pos(side+'Leg')
        def unit(v):return v/np.maximum(.0001,np.linalg.norm(v,axis=1,keepdims=True))
        joints[side+'Upper']=unit(elbow-arm)
        joints[side+'Fore']=unit(hand-elbow)
        joints[side+'Clavicle']=arm-hips
        joints[side+'Foot']=ankle-hips
        joints[side+'Ankle']=ankle[:,2]
        joints[side+'Toe']=toe[:,2]
        joints[side+'Pitch']=pitch-base
        joints[side+'Knee']=np.degrees(np.arccos(np.clip((unit(knee-upper)*unit(ankle-knee)).sum(1),-1.,1.)))
    return joints

def loop(name,t):
    data=read(name)
    phase=(t+{'walk':.252,'run':.284,'idle':0.}[name])%1.
    result={}
    for k,raw in data.items():
        value=raw.copy()
        if k in ('hip','chest','pelvis','head'):
            value-=value.mean(0)
            if k=='hip':value[:,0]=0.
        value=gaussian_filter1d(value,.58,axis=0,mode='wrap')
        result[k]=CubicSpline(np.linspace(0.,1.,len(value)+1),
                              np.concatenate([value,value[:1]]),bc_type='periodic')(phase)
    return result

def flight(running,t):
    # The clips have a different lead leg and takeoff time. Map the interval
    # between liftoff and landing to normalized CharacterMovement vertical speed.
    k='run_jump' if running else 'jump'
    samples=read(k)
    time=PchipInterpolator([0.,.23,.5,.77,1.],([.63,3.48,7.53,12.5,15.14] if running else
                 [12.29,15.78,19.61,22.91,26.14]))(t)
    return {key:CubicSpline(np.arange(len(v)),v)(time) for key,v in samples.items()}

def airborne_foot(src,who,running,t):
    # Retarget lateral balance to the work boots. The sole is above the
    # capsule bottom only while the character is airborne.
    x,y,z=src[who+'Foot'].T
    foot=1. if who=='Right' else -1.
    airborne=np.sin(np.pi*t)**1.41
    neutral=-foot*(12.5 if running else 1.85)
    weight=(.28+.39*airborne) if running else (.093+.26*airborne)
    fore=neutral*(1.-weight)+weight*x
    lateral=foot*(10.2+.86*airborne)+np.clip(y-foot*10.,-6.,6.)*.35
    lift=np.clip((z+74.)*(.64 if running else .48),0.,35.)*airborne
    pitch=np.clip(src[who+'Pitch']*.57,-13.,40.)*(.39+.61*airborne)
    if running:
        # Remove the long-jump scissor at the end of the source. The lead
        # leg takes weight, the trailing foot flows into the next stride.
        path=[0.,.25,.50,.75,1.]
        lead=who=='Left'
        target=PchipInterpolator(path,[3.,29.,42.,34.,19.] if lead else [-19.,-31.,-27.,-18.,-14.])(t)
        fore=target+np.clip(fore-target,-8.5,8.5)*.36*airborne
        lift+=PchipInterpolator(path,[12.,7.,4.,1.7,0.] if lead else [1.,6.,6.8,9.,11.])(t)
        pitch=np.where(lead,pitch*(1.-t),pitch*.59+15.)
    return fore,lateral,lift,pitch

def roll_foot(src,who,fast,f,swing,length):
    # Rescale the actor's swing around the planted leg. A short window on
    # either side of support blends the source path into the no-slip path.
    def fade(x):
        t=np.clip(x,0.,1.)
        return t*t*(3-2*t)
    ft=src[who+'Foot']
    toe=src[who+'Toe']
    ankle=src[who+'Ankle']
    flat=np.percentile(ankle,9)
    min_toe=np.percentile(toe,9)
    weight=fade((swing-.016)/.25)*fade((.989-swing)/.29)
    lift=np.clip(np.minimum(ankle-flat,toe-min_toe),0.,34.)
    lift=weight*lift*(.70 if fast else .80)+np.sin(np.pi*swing)**2*(5.1 if fast else 2.4)
    # Limit the toe excursion on the loaded foot. The elevation of the boot
    # changes continuously at the transition between heel and forefoot.
    pitch=src[who+'Pitch']
    if fast:
        a=[0.,.08,.15,.235,.33,.435,.61,.81,.935,1.]
        b=[-3.,0.,0.,8.,32.,53.,25.,-3.,-7.,-3.]
        floor=(f>.066)&(f<.157)
    else:
        a=[0.,.098,.239,.343,.438,.526,.605,.711,.812,.949,1.]
        b=[-16.,0.,0.,0.,6.,23.,42.,36.,10.,-13.,-16.]
        floor=(f>.094)&(f<.346)
    guide=CubicSpline(a,b,bc_type='periodic')(f)
    pitch=guide+np.clip(pitch-guide,-9.,9.)*weight*.58
    pitch=np.where(floor,0.,pitch)
    key=ft[:,0]*(length/(291. if fast else 171.))
    return weight,key,lift,pitch
