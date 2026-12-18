"""Retarget the supplied SafeFactory Mixamo Standard Run to SK_Operator07.

Decode the motion with node Tools/player_source.mjs --run before baking. The
web player uses the same run.glb with planar hip travel removed. Keep all
twists in 3D, including wrist pronation and a boot rotating past 90 degrees.
The only live input is distance along the ground, as in the existing graph.
"""
from pathlib import Path
import hashlib
import json

import numpy as np
from scipy.interpolate import CubicSpline, CubicHermiteSpline
from scipy.spatial.transform import Rotation
from player_source import Rig, AXES
from player_model import mult, side, solve, smoothstep, Zank, Zhip, Zknee

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'SourceArt/models/characters/real/anim/run.glb'
LENGTH = 308.0  # centimetres per L-R pair. Keep in sync with Field/Sprint.inl.
CONTACT = 32. / 120.  # full sole support for the slower 4.62 m/s pace
FPS = 120  # keys per normalized cycle, not the game's frame rate


def unit(v):
    return v / np.maximum(1.e-9, np.linalg.norm(v, axis=-1, keepdims=True))


def swing(u, v):
    """Map one bone axis onto another without adding arbitrary axial twist."""
    u, v = unit(u), unit(v)
    axis = np.cross(u, v)
    angle = np.arctan2(np.linalg.norm(axis, axis=-1), (u*v).sum(axis=-1))
    return Rotation.from_rotvec(unit(axis)*angle[..., None]).as_matrix()


def to_axis(rot, local, direction):
    return swing(mult(rot, local), direction) @ rot


def continuous(q):
    q = q.copy()
    flip = np.cumsum((q[:-1]*q[1:]).sum(-1) < 0., axis=0) % 2
    q[1:] *= 1.-2.*flip[...,None]
    return q


def capture(t):
    src = Rig('run')
    # The exported animation has 18 samples at 24 Hz. Its final sample
    # precedes the first, rather than duplicating it. Estimate the missing
    # fraction from the displacement and adjacent velocities of both limbs.
    times = max((src.values(s['input'])[:,0] for s in src.clip['samplers']),key=len)
    assert src.clip['name']=='mixamo.com' and len(times)==18
    raw = src.frames(times)
    ref = src.frames()[0]
    idx = src.names.index
    hip = idx('Hips')
    loc = (raw[:,:,:3,3] @ AXES.T)*100.
    loc[:,:,:2] -= loc[:,hip:hip+1,:2].copy()
    limb = loc[:,[idx(w+k) for w in ('Left','Right') for k in
                  ('Leg','Foot','ToeBase','ForeArm','Hand')]].reshape(len(times),-1)
    velocity = ((limb[1]-limb[0])+(limb[-1]-limb[-2]))*.5
    gap = np.clip((limb[0]-limb[-1]) @ velocity / (velocity@velocity), .35, 1.)
    frame = (times-times[0])/np.median(np.diff(times))
    duration = frame[-1]+gap
    # One timing change for the entire skeleton. Fit the loaded part of
    # each step to the distance travelled, keeping the airborne recoil.
    start = 5.26
    rate = (10.96-start)/CONTACT
    half = t % .5
    clock = CubicHermiteSpline([0., CONTACT, .5], [0.,10.96-start,duration/2.],
                               [rate*.90,rate*.77,rate*.90])(half)
    phase = (start+clock+(t % 1. >= .5)*duration*.5) % duration
    def loop(v):
        return CubicSpline(np.r_[frame,duration],np.concatenate([v,v[:1]]),axis=0,
                           bc_type='periodic')(phase)
    delta = AXES @ raw[:,:,:3,:3] @ ref[None,:,:3,:3].swapaxes(-1,-2) @ AXES.T
    rotations = Rotation.from_matrix(delta.reshape(-1,3,3)).as_quat().reshape(len(times),-1,4)
    q = continuous(rotations)
    assert np.all((q[0]*q[-1]).sum(-1)>0.)
    rot = Rotation.from_quat(loop(q).reshape(-1,4)).as_matrix().reshape(len(t),-1,3,3)
    positions=loop(loc)
    refp=(ref[:,:3,3] @ AXES.T)*100.
    return ({k:positions[:,j] for j,k in enumerate(src.names)},
            {k:rot[:,j] for j,k in enumerate(src.names)},
            {k:refp[j] for j,k in enumerate(src.names)},phase/duration)


def support(t, sign, ankle, rot, shoe):
    """Roll the actual rigid sole over its lowest point.

    The original feet have articulated toes. The safety boots here are
    rigid so integrate the material point at each change in orientation
    and softly return to the captured ankle path once the foot is free.
    """
    f=(t+(.5 if sign>0 else 0.)+.20)%1.-.20
    sorted_indices=np.argsort(f[:-1])
    def restore(v):
        a=v[np.argsort(sorted_indices)]
        return np.concatenate([a,a[:1]])
    u=f[sorted_indices]
    r=rot[sorted_indices]
    a=ankle[sorted_indices]
    points=shoe @ r[:,2,:].T
    floor=-points.min(0)
    # Contact between two samples is on the lower hull at their midpoint.
    anchor=shoe[np.argmin(points[:,:-1]+points[:,1:],axis=0)]
    travel=np.vstack((np.zeros((1,3)),np.cumsum(-mult(np.diff(r,axis=0),anchor),axis=0)))
    travel[:,0]-=u*LENGTH
    load=(u>=-1.e-5)&(u<=CONTACT+.0001)
    travel+=np.mean(a[load]-travel[load],axis=0)
    # Horizontal release follows vertical separation. The rigid toe
    # protrudes below the captured toe joint late in push-off. Lifting
    # the boot first avoids dragging it forward when the knee flexes.
    mix=smoothstep((u+.123)/.091)*smoothstep((CONTACT+.083-u)/.067)
    clearance=np.maximum(0.,a[:,2]-floor)*smoothstep(-u/.041)
    release=np.maximum(u-CONTACT,0.)
    arc=157.*release**2/(release+.010)
    restore_swing=smoothstep((release-.053)/.125)
    clearance+=arc*(1.-restore_swing)+np.maximum(0.,a[:,2]-floor)*restore_swing
    ankle=a+(travel-a)*mix[:,None]
    ankle[:,2]=floor+clearance
    return restore(ankle),restore(clearance)


def run_cycle(body, frames=FPS):
    t=np.linspace(0.,1.,frames+1)
    pos,rot,rest,phase=capture(t)
    names=body['bones'].tolist()
    neutral=dict(zip(names,body['rest']))
    keys={}
    def put(k,p,r):
        keys[k]=(p,r)
    def joint(parent,k,rotation,offset=0.):
        p,r=keys[parent]
        put(k,p+mult(r,neutral[k]-neutral[parent])+offset,rotation)
    ident=np.broadcast_to(np.eye(3),(len(t),3,3))
    zero=np.zeros((len(t),3))
    put('root',zero,ident)
    # On this UE mesh the belt is centred *between* the thigh sockets,
    # unlike the Mixamo Hips joint which is about 6 cm above them.
    center=(pos['LeftUpLeg']+pos['RightUpLeg'])*.5
    leg_length=sum(np.linalg.norm(rest['Left'+a]-rest['Left'+b])
                     for a,b in [('UpLeg','Leg'),('Leg','Foot')])
    base=zero.copy()
    base[:,2]=Zank+(center[:,2]-rest['LeftFoot'][2])*(Zhip-Zank)/leg_length
    # Compensate at the pelvis around toe-off. The work boot has no
    # toe joint and reaches full extension earlier than the capture.
    base[:,2]-=3.15*np.maximum(0.,-np.cos(4.*np.pi*t))**2
    pelvis=rot['Hips']
    trunk=rot['Spine2']
    put('belt',base,pelvis)
    joint('belt','vest',trunk)
    joint('vest','head',rot['Head'])
    put('ground',zero+[0,0,.39],ident)
    scales=np.ones((len(t),len(names),3))

    for sign,who in ((-1,'Left'),(1,'Right')):
        suffix=side(sign)
        def key(s):return s+suffix
        def pt(s):return pos[who+s]
        def motion(s):return rot[who+s]
        # No analytic arm cycle: shoulders, elbows, wrists and finger folds
        # follow their matching Mixamo joints. Only bone lengths change.
        local=mult(trunk.swapaxes(1,2),pt('Arm')-pos['Spine2'])
        shift=local-local[:-1].mean(0)
        upper=to_axis(motion('Arm'),[0,sign,0],pt('ForeArm')-pt('Arm'))
        lower=to_axis(motion('ForeArm'),[0,sign,0],pt('Hand')-pt('ForeArm'))
        joint('vest',key('arm'),upper,mult(trunk,shift))
        joint(key('arm'),key('sleeve'),lower)
        joint(key('sleeve'),key('glove'),motion('Hand'))
        for digit in ('Thumb','Index','Middle','Ring','Little'):
            finger='Hand'+('Pinky' if digit=='Little' else digit)
            for i in (1,2,3):
                # The operator's knuckle meshes use a straight T-pose.
                # Restore the splay of each digit from the recorded phalanx.
                origin=finger+str(i)
                segment=pt(finger+str(i+1))-pt(origin)
                turn=to_axis(motion(origin),[0,sign,0],segment)
                parent='glove' if i==1 else digit+str(i-1)
                joint(key(parent),key(digit+str(i)),turn)

        hip=base+mult(pelvis,neutral[key('thigh')]-neutral['belt'])
        up=unit(pt('Leg')-pt('UpLeg'))
        down=unit(pt('Foot')-pt('Leg'))
        pole=up-down
        boot=motion('Foot')
        ankle=hip+up*(Zhip-Zknee)+down*(Zknee-Zank)
        j=names.index(key('boot'))
        shoe=body['p'][body['weights'][:,j]>.999]-neutral[key('boot')]
        ankle,lift=support(t,sign,ankle,boot,shoe)
        knee,actual,err=solve(hip,ankle,pole,Zhip-Zknee,Zknee-Zank)
        if np.max(abs(err))>.002:
            raise ValueError(f'Unreachable {who} ankle {err.max():.3f} cm at {t[np.argmax(err)]:.3f}')
        put(key('thigh'),hip,to_axis(motion('UpLeg'),[0,0,-1],knee-hip))
        put(key('shin'),knee,to_axis(motion('Leg'),[0,0,-1],actual-knee))
        put(key('boot'),ankle,boot)
        put(key('footGoal'),ankle,boot)
        axis=unit(ankle-hip)
        guide=unit(pole-axis*(axis*pole).sum(1,keepdims=True))
        put(key('kneeGuide'),knee+85.*guide,ident)
        yaw=np.arctan2(-boot[:,0,1],boot[:,1,1])
        shade=Rotation.from_euler('Z',yaw[:,None]).as_matrix()
        shadow=ankle.copy()
        shadow[:,2]=.41
        put(key('shade'),shadow,shade)
        scales[:,names.index(key('shade')),:2]=(1.-.985*np.clip(lift/22.,0.,1.))[:,None]

    assert set(names)==set(keys)
    xyz=np.stack([keys[k][0] for k in names],axis=1)
    # All rotations above already act on the real T-pose of the mesh.
    mat=np.stack([keys[k][1] for k in names],axis=1)
    for data in (xyz,mat,scales):
        assert np.isfinite(data).all() and np.allclose(data[0],data[-1],atol=1.e-4)
        data[-1]=data[0]
    return xyz,mat,scales


def local_tracks(body, frames=FPS):
    xyz,mat,scale=run_cycle(body,frames)
    tracks={}
    for i,name in enumerate(body['bones'].tolist()):
        parent=body['parents'][i]
        trans=xyz[:,i]
        rot=mat[:,i]
        if i:
            inv=mat[:,parent].transpose(0,2,1)
            trans=mult(inv,trans-xyz[:,parent])
            rot=inv@rot
        quat=continuous(Rotation.from_matrix(rot).as_quat())
        values=np.column_stack([trans,quat,scale[:,i]]).round(7).tolist()
        assert values[0]==values[-1],name
        tracks[name]=values
    return dict(mesh='SK_Operator07',fps=frames,cycleCm=LENGTH,support=CONTACT,
                source='Mixamo Standard Run',sourceSha256=hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
                tracks=tracks)


if __name__=='__main__':
    with np.load(ROOT/'Saved/FlowData/SK_Operator07.npz') as data:
        take=local_tracks(dict(data))
    output=ROOT/'Saved/RunReview/Sprint.json'
    output.parent.mkdir(exist_ok=True,parents=True)
    output.write_text(json.dumps(take,separators=(',',':')),encoding='utf8')
    print('Wrote',output,len(take['tracks']),'channels',take['fps']+1,'keys each')
