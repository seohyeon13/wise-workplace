"""Retarget Running (2).fbx to SK_Operator07 after player_run_fbx.py.

The controller owns forward travel. Retain the step timing and contacts,
steady the helmet and chest, and fit the arm swing to the operator's vest.
"""
from pathlib import Path
import hashlib
import json

import numpy as np
from scipy.interpolate import CubicSpline
from scipy.spatial.transform import Rotation
from player_model import mult, side, solve, smoothstep, Zank, Zhip, Zknee

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'SourceArt/Press/Crew/Running (2).fbx'
LENGTH = 308.0  # centimetres per L-R pair. Keep in sync with Field/Sprint.inl.
CONTACT = 30. / 120.  # left / right toe contact in the supplied running take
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


def steady(rotation, lean, amount):
    """Keep the captured timing, with smaller deviations from forward travel."""
    # The running take is upright throughout. No axis approaches the Euler
    # singularity. xyz here is roll, forward lean and turn in world space.
    angles=Rotation.from_matrix(rotation).as_euler('xyz',degrees=True)
    motion=angles-angles[:-1].mean(0)
    return Rotation.from_euler('xyz',motion*amount+[0.,lean,0.],degrees=True).as_matrix()


def arm_swing(trunk, shoulder, elbow, wrist, sign):
    """Rotate the full arm at the shoulder, preserving elbow flex and wrist roll."""
    def dot(a,b):
        return (a*b).sum(axis=1,keepdims=True)

    def basis(upper,bend):
        return np.stack((upper,bend,np.cross(upper,bend)),axis=2)

    # Measure the flare relative to the rotating chest. Keep a little more
    # clearance when the upper arm passes behind the vest and radio.
    upper=unit(elbow-shoulder)
    outward=sign*trunk[:,:,1]
    back=smoothstep((-dot(upper,trunk[:,:,0])-.1)/.52)
    flare=dot(upper,outward)
    # Retain about 3.7 cm of clearance beyond each shoulder. The turn
    # of the vest also affects the measured 50 cm mean elbow span.
    tucked=.0605+flare*(.135+.025*back)
    sagittal=unit(upper-flare*outward)
    # With quieter shoulders the upper arm supplies the fore/aft reach.
    # Preserve each side's timing while equalising its range of motion.
    angle=np.arctan2(-dot(sagittal,trunk[:,:,0]),-dot(sagittal,trunk[:,:,2]))
    swing_angle=np.deg2rad(-26.+70.*(angle-angle.min())/np.ptp(angle))
    sagittal=-np.sin(swing_angle)*trunk[:,:,0]-np.cos(swing_angle)*trunk[:,:,2]
    aim=sagittal*np.sqrt(1.-tucked*tucked)+outward*tucked
    new_elbow=shoulder+aim*np.linalg.norm(elbow-shoulder,axis=1,keepdims=True)

    # Swivel about the new upper-arm axis. Let the glove swing in toward
    # the chest on the forward stroke while clearing the belt at the hip.
    advance=smoothstep((wrist[:,0:1]-8.)/37.)
    target_y=.24*wrist[:,1:2]+.76*sign*(25.8-11.*advance)
    forearm=wrist-elbow
    along=dot(forearm,upper)
    bend=forearm-upper*along
    radius=np.linalg.norm(bend,axis=1,keepdims=True)
    forward=unit(np.cross(aim,[0.,1.,0.]))
    across=np.cross(forward,aim)
    offset=target_y-new_elbow[:,1:2]-along*aim[:,1:2]
    lateral=offset/(radius*across[:,1:2])
    if not np.all(np.abs(lateral)<1.):
        raise ValueError('Wrist target exceeds the captured elbow range')
    new_bend=forward*np.sqrt(1.-lateral*lateral)+across*lateral
    return basis(aim,new_bend)@basis(upper,unit(bend)).swapaxes(1,2)


def continuous(q):
    q = q.copy()
    flip = np.cumsum((q[:-1]*q[1:]).sum(-1) < 0., axis=0) % 2
    q[1:] *= 1.-2.*flip[...,None]
    return q


def capture(t):
    with np.load(ROOT/'Saved/RunReview/Running.npz') as src:
        assert src['sha256'].item()==hashlib.sha256(SOURCE.read_bytes()).hexdigest()
        raw,ref,times=src['frames'],src['bind'],src['times']
        names=src['names'].tolist()
    axes=np.array([[0.,-1.,0.],[-1.,0.,0.],[0.,0.,1.]])
    hip=names.index('Hips')
    loc=raw[:,:,:3,3] @ axes.T
    assert len(times)==22 and np.allclose(times,np.arange(22)/30.)
    assert abs(loc[-1,hip,0]-loc[0,hip,0]-297.875)<.2
    loc[:,:,0]-=loc[:,hip:hip+1,0].copy()
    loc[:,:,1]-=loc[:-1,hip,1].mean()
    # Frame 21 repeats frame 0 one stride farther forward. Use the toe
    # plants at 7.9 and 18.4 as the phase origins for each leg.
    assert np.max(np.abs(loc[0]-loc[-1]))<.06
    duration=len(times)-1
    phase=(7.9+duration*(t%1.))%duration
    def loop(v):
        return CubicSpline(np.arange(len(times)),np.concatenate([v[:-1],v[:1]]),axis=0,
                           bc_type='periodic')(phase)
    delta = axes @ raw[:,:,:3,:3] @ ref[None,:,:3,:3].swapaxes(-1,-2) @ axes.T
    rotations = Rotation.from_matrix(delta.reshape(-1,3,3)).as_quat().reshape(len(times),-1,4)
    q = continuous(rotations)
    assert np.all((q[0]*q[-1]).sum(-1)>0.)
    rot = Rotation.from_quat(loop(q).reshape(-1,4)).as_matrix().reshape(len(t),-1,3,3)
    positions=loop(loc)
    refp=ref[:,:3,3] @ axes.T
    return ({k:positions[:,j] for j,k in enumerate(names)},
            {k:rot[:,j] for j,k in enumerate(names)},
            {k:refp[j] for j,k in enumerate(names)},phase/duration)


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
    base[:,1]=center[:,1]-center[:-1,1].mean()
    base[:,2]=Zank+(center[:,2]-rest['LeftFoot'][2])*(Zhip-Zank)/leg_length
    # Compensate at the pelvis around toe-off. The work boot has no
    # toe joint and reaches full extension earlier than the capture.
    base[:,2]-=3.15*np.maximum(0.,-np.cos(4.*np.pi*t))**2
    # Stabilise the torso in the character frame. The 53 cm rigid vest
    # would otherwise swing the entire neck through the captured chest turn.
    source_base=base.copy()
    base[:,1]*=.68
    # Lower the highest flight phase while preserving room for knee flex.
    mean_z=base[:-1,2].mean()
    base[:,2]=mean_z-.45+.58*(base[:,2]-mean_z)
    pelvis=steady(rot['Hips'],5.,[.55,.62,.75])
    trunk=steady(rot['Spine2'],16.,[.24,.22,.26])
    head=steady(rot['Head'],5.,[.24,.35,.24])
    shoulder_delta=trunk@rot['Spine2'].swapaxes(1,2)
    put('belt',base,pelvis)
    joint('belt','vest',trunk)
    joint('vest','head',head)
    put('ground',zero+[0,0,.39],ident)
    scales=np.ones((len(t),len(names),3))

    for sign,who in ((-1,'Left'),(1,'Right')):
        suffix=side(sign)
        def key(s):return s+suffix
        def pt(s):return pos[who+s]
        def motion(s):return rot[who+s]
        # First fit the recorded pose to the operator's bone lengths.
        local=mult(rot['Spine2'].swapaxes(1,2),pt('Arm')-pos['Spine2'])
        shift=.52*(local-local[:-1].mean(0))
        upper=shoulder_delta@to_axis(motion('Arm'),[0,sign,0],pt('ForeArm')-pt('Arm'))
        lower=shoulder_delta@to_axis(motion('ForeArm'),[0,sign,0],pt('Hand')-pt('ForeArm'))
        shoulder=keys['vest'][0]+mult(trunk,neutral[key('arm')]-neutral['vest']+shift)
        elbow=shoulder+mult(upper,neutral[key('sleeve')]-neutral[key('arm')])
        wrist=elbow+mult(lower,neutral[key('glove')]-neutral[key('sleeve')])
        turn_arm=arm_swing(trunk,shoulder,elbow,wrist,sign)
        # The same world rotation on every descendant leaves all local
        # tracks below the shoulder, including the fingers, intact.
        put(key('arm'),shoulder,turn_arm@upper)
        joint(key('arm'),key('sleeve'),turn_arm@lower)
        joint(key('sleeve'),key('glove'),turn_arm@shoulder_delta@motion('Hand'))
        for digit in ('Thumb','Index','Middle','Ring','Little'):
            finger='Hand'+('Pinky' if digit=='Little' else digit)
            for i in (1,2,3):
                # The operator's knuckle meshes use a straight T-pose.
                # Restore the splay of each digit from the recorded phalanx.
                origin=finger+str(i)
                segment=pt(finger+str(i+1))-pt(origin)
                turn=to_axis(motion(origin),[0,sign,0],segment)
                parent='glove' if i==1 else digit+str(i-1)
                joint(key(parent),key(digit+str(i)),turn_arm@shoulder_delta@turn)

        offset=neutral[key('thigh')]-neutral['belt']
        # Anchor the soles to the original contact positions. Solve the
        # knees underneath the new pelvis instead of dragging the boots.
        source_hip=source_base+mult(rot['Hips'],offset)
        hip=base+mult(pelvis,offset)
        up=unit(pt('Leg')-pt('UpLeg'))
        down=unit(pt('Foot')-pt('Leg'))
        pole=up-down
        boot=motion('Foot')
        ankle=source_hip+up*(Zhip-Zknee)+down*(Zknee-Zank)
        j=names.index(key('boot'))
        shoe=body['p'][body['weights'][:,j]>.999]-neutral[key('boot')]
        ankle,lift=support(t,sign,ankle,boot,shoe)
        # The longer safety boot reaches full extension just before landing.
        # Ease a free ankle up through the final millimetres of the IK range.
        # Keep the planted sole fixed and the knee on the captured side.
        reach=np.sqrt((Zhip-Zank-.29)**2-np.sum((ankle[:,:2]-hip[:,:2])**2,axis=1))
        clearance=hip[:,2]-ankle[:,2]-reach
        # Blend into knee extension earlier in the air so the change of
        # pelvis height does not snap a straight leg as the foot lifts.
        ease=.12+.69*smoothstep(lift/3.)
        rise=ease*np.logaddexp(0.,clearance/ease)*smoothstep(lift/.25)
        ankle[:,2]+=rise
        lift+=rise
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
                source=SOURCE.name,sourceSha256=hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
                tracks=tracks)


if __name__=='__main__':
    with np.load(ROOT/'Saved/FlowData/SK_Operator07.npz') as data:
        take=local_tracks(dict(data))
    output=ROOT/'Saved/RunReview/Sprint.json'
    output.parent.mkdir(exist_ok=True,parents=True)
    output.write_text(json.dumps(take,separators=(',',':')),encoding='utf8')
    print('Wrote',output,len(take['tracks']),'channels',take['fps']+1,'keys each')
