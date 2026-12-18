"""Build the playable operator's motion in world centimetres, then export parent-local keys."""
import json
from crew_ik import (np, mat3, mult, solve, basis, hands, side, gate, mix,
                     Zhip,Zknee,Zank,Zback,Zshoulder,Zelbow,Zwrist,Zhead,Arm,Leg,cache,art)
from scipy.interpolate import CubicHermiteSpline, PchipInterpolator, CubicSpline
from scipy.spatial.transform import Rotation
from scipy.ndimage import gaussian_filter1d
from player_body import worker_body
from player_source import adjust_arm
import player_capture

FPS=30
name='SK_Operator07'
# Contact interval as a fraction of the stride, full stride distance, foot position
# at impact, clearance at mid swing. Each cycle contains two footfalls.
GAITS={
    'Walk':    (.590,151.,36.6, 9.0),
    'Run':     (.345,221.,23.2,25.0),
    'LowWalk': (.584, 94.,25., 6.8),
    'Back':    (.550,104.,27., 7.4),
    'FastBack':(.408,134.,27.,13.2),
    'LowBack': (.582, 80.,20., 6.1),
    'Side':    (.463, 64.,14.82, 5.3),
    'FastSide':(.370, 82.,15.17,10.5),
    'LowSide': (.498, 61.,15.19, 4.8)
}
ACTIONS={'Wave':54,'Point':45,'Use':33,'Lock':39,'Tag':39}

def vec(*v):return np.column_stack(np.broadcast_arrays(*v))

def curve(t,*values):
    return PchipInterpolator(np.linspace(0,1,len(values)),values)(t)

def smoothstep(v):
    v=np.clip(v,0,1)
    return v*v*(3-2*v)

def ramp(t,a,b):return smoothstep((t-a)/(b-a))

def swing_angle(f,x,y):
    return CubicSpline(x,y,bc_type='periodic')(f)

def blend_rotation(a,b,u):
    # Always apply the same signed arc through a gesture.
    delta=Rotation.from_matrix(a.transpose(0,2,1)@b)
    q=delta.as_quat()
    q[1:]*=np.where(np.cumsum(np.sum(q[1:]*q[:-1],axis=1)<0)%2,-1.,1.)[:,None]
    if q[0,3]<0:q*=-1
    theta=2*np.arctan2(np.linalg.norm(q[:,:3],axis=1),q[:,3])
    axis=q[:,:3]/np.maximum(np.linalg.norm(q[:,:3],axis=1)[:,None],1.e-8)
    return a@Rotation.from_rotvec(axis*(u*theta)[:,None]).as_matrix()

def hierarchy(bones):
    parents={'vest':'belt','head':'vest'}
    for s in (-1,1):
        suf=side(s)
        for parent,child in [('belt','thigh'),('thigh','shin'),('shin','boot'),
                             ('vest','arm'),('arm','sleeve'),('sleeve','glove')]:
            parents[child+suf]=parent if parent in ('belt','vest') else parent+suf
        for finger in hands.fingers:
            for i in range(3):
                parents[hands.key(finger,s,i)]='glove'+suf if not i else hands.key(finger,s,i-1)
    indices=np.array([bones.index(parents.get(b,'root')) for b in bones])
    assert all(0<=indices[i]<i for i in range(1,len(bones)))
    return indices

def sole_profiles(body):
    # The supporting tread changes as the heel rolls onto the toe. The
    # integral of the ankle height gives the forward offset for no-slip roll.
    profiles={}
    degrees=np.arange(-40.,75.25,.25)
    angles=np.radians(degrees)
    for s in (-1,1):
        i=body['bones'].tolist().index('boot'+side(s))
        shoe=body['p'][body['weights'][:,i]>.999]-body['rest'][i]
        h=(shoe[None,:,0]*np.sin(angles[:,None])-shoe[None,:,2]*np.cos(angles[:,None])).max(axis=1)
        dx=np.r_[0.,np.cumsum(.5*(h[1:]+h[:-1])*np.diff(angles))]
        dx-=np.interp(0.,degrees,dx)
        profiles[s]=(degrees,dx,h)
    return profiles

def footstep(t,s,gait,direction,profile,src):
    plant,length,contact,clearance=GAITS[gait]
    side_step=gait.endswith('Side')
    backward=gait.endswith('Back')
    fast=gait=='Run' or gait.startswith('Fast')
    # Use the same contact phase for the same foot at every speed.
    f=(t+(.5 if s>0 else 0))%1
    sw=np.clip((f-plant)/(1-plant),0,1)
    track=CubicHermiteSpline([0,plant,1],[contact,contact-plant*length,contact],[-length]*3)(f)
    if side_step:
        pitch=2.7*np.sin(np.pi*sw)**2
        # The trailing foot closes beside the lead foot without crossing it.
        width=24.7 if fast else 22.96 if gait=='Side' else 22.72
        x=(s*direction*4.2)+np.sin(np.pi*sw)**2*4.
        y=s*width+direction*track
        yaw=5.5*s+direction*11.
    elif backward:
        pitch=PchipInterpolator([0,.115,plant-.11,plant,plant+.13,.90,1],[12,0,0,-6,-10,14,12])(f)
        x=-track
        y=s*(Leg+.5+np.sin(np.pi*sw)**2*1.3)
        yaw=6.5*s
    else:
        if src:
            who='Right' if s>0 else 'Left'
            weight,ref_x,flight,pitch=player_capture.roll_foot(src,who,fast,f,sw,length)
            y=src[who+'Foot'][:,1]
            y=s*np.clip(abs(y),4.,12.)
            y=mix(s*(Leg-2.79),y,.62)+s*2.*np.sin(np.pi*sw)**2
            y=mix(s*(Leg-2.79),y,weight)
            yaw=s*(4.12 if fast else 5.6)
        else:
            pitch=swing_angle(f,[0,.092,.197,.347,.442,plant,.661,.79,.916,1],
                [-14,0,0,0,9,31,36,8,-7,-14])*.64
            pitch=np.where((f>=.095)&(f<=.347),0.,pitch)
            y=s*(Leg+1.3+np.sin(np.pi*sw)**2*2.8)
            yaw=5.4*s
        x=track
    rot=mat3(yaw,pitch,t*0)
    degrees,dx,h=profile
    correction=mult(mat3(t*0+yaw),vec(np.interp(pitch,degrees,dx),t*0,np.interp(pitch,degrees,h)))
    lift=clearance*np.sin(np.pi*sw)**2*(1.+(.38 if fast else .26)*np.cos(np.pi*sw))
    if src:
        x+=weight*np.clip(ref_x-x-correction[:,0],-9.4,9.4)*.7
        lift=flight
    elif not side_step and not backward:
        lift+=gate(sw,.63,.81,.88,1.)*(2. if fast else 1.75)
    ankle=vec(x,y,lift)+correction
    return ankle,rot,mat3(t*0+yaw)

def motion(body,kind,n,soles):
    t=np.linspace(0,1,n+1)
    phase=t*2*np.pi
    zero=t*0
    source=player_capture.loop(kind.lower(),t) if kind in ('Idle','Walk','Run') else {}
    low=kind.startswith('Low')
    if low and kind[3:] in ACTIONS:kind=kind[3:]
    direction=1 if kind.endswith('Right') else -1 if kind.endswith('Left') else 0
    gait=kind.replace('Right','Side').replace('Left','Side')
    moving=gait in GAITS
    run=kind=='Run' or kind.startswith('Fast')
    back=gait.endswith('Back')
    turn=kind.startswith('Turn')
    lateral=direction!=0 and moving
    jump=kind in ('Air','AirRun')
    if jump:source=player_capture.flight(kind=='AirRun',t)
    land=kind=='Land'
    rest=kind in ('Idle','LowIdle')
    action=kind in ACTIONS
    reach=kind in ('Use','Lock','Tag')
    wave=kind=='Wave'
    point=kind=='Point'
    active=gate(t,0.,.325,.695,1.) if action else zero
    breathe=(np.sin(phase*2-.35)+.20*np.sin(phase*4)) if rest else zero
    shift=np.sin(phase-.7) if rest else zero
    impact=gate(t,0,.28,.31,1.) if land else zero
    step=np.sin(phase) if moving or turn else zero
    # Compression after impact, followed by extension at mid stance. Pelvis
    # and ribcage lead the limbs by different amounts instead of moving in lockstep.
    sway=.81*shift+.32*breathe
    x=zero+(-10.5 if low else -.24)
    h=zero+(63.4 if low else 93.25)+.11*breathe
    hip_turn=.89*shift
    lean=zero+(23. if low else 1.6)+breathe*.47
    chest_turn=.65*breathe+.86*shift
    hip_roll=-.28*sway
    if rest and not low:
        sway+=.189*source['hip'][:,1]
        hip_turn+=source['pelvis'][:,0]*.44
        hip_roll+=source['pelvis'][:,2]*.48
        h+=.28*source['hip'][:,2]
    if moving:
        sway=-(2.4 if low else 1.22 if run else 1.99)*np.sin(phase+.02)
        hip_turn=(4.9 if low else 8.7 if run else 7.4)*np.cos(phase+.07)
        if back:hip_turn*=-.8
        hip_roll=(2.2 if run else 2.8)*np.sin(phase-.45)
        if lateral:
            hip_turn=direction*12.+3.8*np.cos(phase)
            hip_roll=1.6*np.sin(phase-.45)
        chest_turn=-hip_turn*(.53 if low else .92)+.85*np.sin(phase-.05)
        if lateral:chest_turn=direction*5.5-3.2*np.cos(phase-.34)
        lean+=(-2.1 if back else 8.6 if run else 2.05)+.86*np.cos(phase*2-.62)
        if low:
            h=63.5-1.6*np.cos(phase*2-.52)
        elif lateral:
            h=(86.8 if run else 88.2)-(1.56 if run else 1.42)*np.cos(phase*2-.38)
            h+=direction*(1.15 if run else 2.38)*np.cos(phase+.29)
        elif run:
            h=(89.1 if not back else 89.65)-3.5*np.cos(phase*2-1.59)
        else:
            h=91.85-1.385*np.cos(phase*2-.4)
            h+=.415*gate((t*2)%1,0.,.18,.34,.56)
        x+=.67*np.sin(phase*2-.63)
        if source:
            # The gait sample defines the weight transfer and hip rotation
            # as well as the opposite arm. The planted shoe constrains it.
            sway=mix(sway,source['hip'][:,1],.69)
            hip_turn=mix(hip_turn,source['pelvis'][:,0],.69 if not run else .45)
            hip_roll=mix(hip_roll,source['pelvis'][:,2],.58 if not run else .35)
            h=(87.77 if run else 91.1)+source['hip'][:,2]*(.819 if run else .625)
            chest_turn=-hip_turn*(.28 if run else .48)
            lean=zero+(12.9 if run else 3.1)
            x+=1.9 if run else .32
    if turn:
        h=92.05-.95*np.cos(phase*2-.1)
        sway=-2.*step
        hip_turn=direction*3.2*np.cos(phase*2)
        chest_turn=direction*11.5+1.33*step
    if jump:
        flying=kind=='AirRun'
        lean=curve(t,10,14,13,10,7) if flying else curve(t,6,8,11,7,5)
        h=curve(t,89,87,86,88,90) if flying else curve(t,90,89,85,88,91)
        hip_turn=source['pelvis'][:,0]*.44
        chest_turn=-hip_turn*.37
    if land:
        h=91.23-11.6*impact+1.97*ramp(t,.38,1.)
        lean=6+12.2*impact-4.4*ramp(t,.34,1.)
        x-=4.75*impact
    if action:
        chest_turn-=active*(7. if wave else 16. if point else 19.)
        lean+=active*(1.7 if wave else 4.6 if point else 10.2)
    pelvis=mat3(hip_turn,lean*.13,hip_roll)
    chest_roll=.7*sway-direction*(3.1 if lateral else 0)
    if source:
        weight=.71 if rest else .0 if jump else .87 if not run else .34
        yaw,pitch,roll=source['chest'].T
        chest_turn+=weight*yaw
        lean+=weight*pitch
        chest_roll+=weight*roll
    chest=mat3(chest_turn,lean,chest_roll)
    gaze_yaw=.15*chest_turn+3.1*shift+1.19*breathe
    gaze_pitch=lean*.19+.91*breathe+(active*10.2 if reach else 0)
    if turn:gaze_yaw+=direction*12.
    if wave:gaze_pitch+=gate(t,.09,.22,.27,.48)*5.3
    gaze=mat3(gaze_yaw,gaze_pitch,.32*chest_roll)
    if source:gaze=gaze@mat3(*(source['head']*(.73 if rest else .23 if jump else .54)).T)
    pose={}
    def put(b,p,r):pose[b]=(p,r)
    legs={}
    for s in (-1,1):
        if moving:
            ankle,rot,flat=footstep(t,s,gait,direction,soles[s],source)
        else:
            fx=zero+s*3.7
            fy=zero+s*(Leg+2.45)
            yaw=zero+s*(6.1 if not low else 9.)
            toe=zero
            lift=zero
            if jump:
                fx,fy,lift,toe=player_capture.airborne_foot(source,'Right' if s>0 else 'Left',flying,t)
            if turn:
                f=(t+(.5 if s>0 else 0))%1
                spin=CubicHermiteSpline([0,.5,1],[25,-25,25],[-100]*3)(f)*direction
                yaw+=spin
                lift=5.2*np.sin(2*np.pi*np.maximum(0,f-.5))**2
                offset=mult(mat3(spin),vec(fx,fy,zero))
                fx,fy=offset[:,0],offset[:,1]
            flat=mat3(yaw)
            rot=mat3(yaw,toe,zero)
            dz=np.interp(toe,soles[s][0],soles[s][2])
            ankle=vec(fx,fy,lift+dz)
        hip=mult(pelvis,[0,s*Leg,0])
        # No knee hyperextension even at the transition from heel to toe.
        h=np.minimum(h,ankle[:,2]-hip[:,2]+np.sqrt(np.maximum(0,(Zhip-Zank-.31)**2-
                    (hip[:,0]+x-ankle[:,0])**2-(hip[:,1]+sway-ankle[:,1])**2)))
        legs[s]=hip,ankle,flat
        put('boot'+side(s),ankle,rot)
        put('shade'+side(s),vec(ankle[:,0],ankle[:,1],zero+.41),flat)
    if moving:
        h=np.minimum(h,gaussian_filter1d(h[:-1],1.7 if lateral else 1.22,mode='wrap').take(np.arange(n+1)%n))
    base=vec(x,sway,h)
    pivot=base+mult(pelvis,[0,0,Zback-Zhip])
    put('belt',base,pelvis)
    put('vest',pivot,chest)
    put('head',pivot+mult(chest,[.85,0,Zhead-Zback]),gaze)
    put('ground',vec(zero,sway,zero+.39),mat3(zero))
    for s in (-1,1):
        suffix=side(s)
        hip,ankle,flat=legs[s]
        hip=hip+base
        pole=vec(zero+1,zero+s*(.30 if low or lateral else .115)+direction*(.14 if lateral else 0),zero)
        knee,_,err=solve(hip,ankle,pole,Zhip-Zknee,Zknee-Zank)
        assert err.max()<.1,(kind,'leg',err.max())
        put('thigh'+suffix,hip,basis(hip,knee,pelvis))
        put('shin'+suffix,knee,basis(knee,ankle,flat))
        # Forward kinematics keeps the wrist on an arc about the elbow. The
        # shoulder leads the elbow, and the palm follows a few frames later.
        shoulder=pivot+mult(chest,[0,s*Arm,Zshoulder-Zback])
        if source:
            k='Left' if s<0 else 'Right'
            clavicle=source[k+'Clavicle']
            shoulder[:,2]+=np.clip(clavicle[:,2]-np.mean(clavicle[:,2]),-2.7,2.7)*.54
        arm_yaw=chest_turn*.69
        raise_arm=zero-6.4+1.1*breathe+s*.72*shift
        flare=zero+7.85+.44*breathe
        twist=zero-12.
        flex=zero+20.5+1.56*breathe
        palm=zero-4.
        bend=zero-1.
        spread=zero
        fist=zero
        gestures=[]
        if rest and not low:
            # Rest a little closer to the thighs, leaving space for the radio.
            flare-=3.2+s*.45
            raise_arm-=1.5
            flex-=2.8+s*1.7
            palm+=5.2-1.7*shift
            gestures=[('driver',.137+.037*shift)]
        if low:
            raise_arm+=3.
            flex+=36.
            flare+=4.
            twist-=4.
        if moving:
            swing=s*np.cos(phase-.205)
            if back:swing=-swing
            if lateral:swing=-s*.39*np.sin(phase-.34)
            if run:
                raise_arm=-18.+38.*swing
                flex=85.+12.*swing+4.56*s*np.sin(phase-.24)
                flare=10.4-2.3*swing
                twist=-14.-6.*swing
                palm+=3.6*swing
                fist=.62+.049*swing
            else:
                raise_arm=(-8.5 if low else -6.2)+(11. if low else 18.6)*swing
                flex=(52. if low else 23.8)+7.6*swing+3.8*s*np.sin(phase-.59)
                flare+=.87*s*np.sin(phase+.21)
                twist-=2.9*swing
                bend-=3.51*s*np.sin(phase-.43)
                fist=.15+.065*swing
        if turn:
            raise_arm+=s*5.*np.sin(phase)
            flex+=6.
        if jump:
            # Lift the hands from the actual loaded stance. Avoid arriving in
            # mid-swing on the first airborne frame or snapping back on impact.
            raise_arm=curve(t,-5,16,25,9,-1) if s<0 else curve(t,-7,-15,-19,-9,-4)
            flare=curve(t,10,17,23,19,12)
            flex=curve(t,33,52,59,48,37) if s<0 else curve(t,34,54,57,49,38)
            if flying:
                # Left knee leads all the way to the first ground contact.
                # Retain the opposite arm through impact, then let Run take
                # over the weight transfer instead of crossing the arms twice.
                raise_arm=curve(t,-38,-46,-38,-28,-35) if s<0 else curve(t,9,32,27,15,7)
                flex=curve(t,52,42,47,52,49) if s<0 else curve(t,63,57,60,64,60)
                flare=curve(t,11,15,21,19,12)
            twist=curve(t,-16,-24,-12,-4,-10)
            palm=curve(t,-5,-10,-20,-23,-12)
        if land:
            raise_arm=curve(t,0,-12,-18,-10,-6.4)
            flare=curve(t,12,21,16,10,7.85)
            flex=curve(t,39,49,46,29,20.5)
        if s>0 and action:
            upper=gate(t,0.,.29,.714,1.)
            lower=gate(t,.045,.34,.68,.956)
            rotate=gate(t,.089,.35,.668,.923)
            shoulder+=vec(1.59*upper,.16*upper,(3.12 if wave else 1.3)*upper)
            if wave:
                # An open palm turns toward the viewer. Keep the forearm
                # upright and wave mainly from the wrist, twice, with follow-through.
                # Lead each beat with the elbow. The second arc is smaller
                # and the fingers settle after the wrist on the return.
                keys=[0.,.18,.275,.366,.483,.592,.673,.77,1.]
                path=PchipInterpolator(keys,[0.,-.12,-.62,.95,-1.,.72,-.31,0.,0.])
                rock=path(t)
                follow=path(np.maximum(0.,t-.036))
                raise_arm=mix(raise_arm,59.+2.1*rock,upper)
                flare=mix(flare,28.5+2.6*rock,upper)
                twist=mix(twist,11.+12.*rock,lower)
                flex=mix(flex,113.-3.2*rock,gate(t,.012,.255,.71,.961))
                palm=mix(palm,-55.-5.1*rock,rotate)
                bend=mix(bend,13.6*follow,rotate)
                spread=mix(spread,4.7+3.4*follow,rotate)
                gestures=[('greeting',gate(t,.07,.26,.699,.974))]
            elif point:
                raise_arm=mix(raise_arm,81.5,upper)
                flare=mix(flare,5.1,upper)
                twist=mix(twist,-39.,lower)
                flex=mix(flex,17.,lower)+26.*gate(t,.01,.14,.18,.36)+18.*gate(t,.64,.77,.80,.95)
                gestures=[('indicate',gate(t,.058,.271,.705,.954))]
            else:
                # Lead with the elbow, extend, actuate, release, then retract.
                engage=gate(t,.214,.389,.569,.748)
                roll=gate(t,.31,.56,.63,.839)
                raise_arm=mix(raise_arm,{'Use':54.,'Lock':47.,'Tag':58.}[kind]+7.*engage,upper)
                flare=mix(flare,13.-4.2*engage,upper)
                twist=mix(twist,-31.,lower)
                flex=mix(flex,61.-21.5*engage,gate(t,0.,.202,.757,.97))
                grip={'Use':'buttons','Tag':'guide','Lock':'driver'}[kind]
                gestures=[(grip,gate(t,.103,.333,.63,.94))]
        if moving:gestures=[('driver',fist)]
        arm=mat3(arm_yaw,-raise_arm,s*flare)@mat3(s*twist)
        sleeve=arm@mat3(zero,-flex,zero)
        # Pronate along the forearm without displacing the wrist.
        if point and s>0:sleeve=sleeve@mat3(-24.*rotate)
        if source:
            who='Left' if s<0 else 'Right'
            amount=.48 if rest else .15 if jump else .49 if run else .79
            upper=source[who+'Upper'].copy()
            lower=source[who+'Fore'].copy()
            if moving or rest:
                upper[:,1]=s*np.clip(s*upper[:,1]*.66,.082,.265)
                lower[:,1]*=.78
            arm=adjust_arm(arm,upper,amount)
            sleeve=adjust_arm(sleeve,lower,amount)
        hand=sleeve@mat3(s*palm,-bend,s*spread)
        if s>0 and (point or reach):
            if point:goal=mat3(zero-26.,zero-100.)@mat3(zero-76.)
            else:goal=mat3(zero-8.,zero-81.,-8.+(49.*roll if kind=='Lock' else zero))
            hand=blend_rotation(hand,goal,rotate)
        elbow=shoulder+mult(arm,[0.,0.,Zelbow-Zshoulder])
        wrist=elbow+mult(sleeve,[0.,0.,Zwrist-Zelbow])
        put('arm'+suffix,shoulder,arm)
        put('sleeve'+suffix,elbow,sleeve)
        put('glove'+suffix,wrist,hand)
        for k,(p,r) in hands.hand_frames(s,gestures,n+1,breathe).items():
            if not k.endswith('Tip'):put(k,wrist+mult(hand,p),hand@r)
    bones=body['bones'].tolist()
    xyz=np.zeros((n+1,len(bones),3),'f')
    mat=np.tile(np.eye(3,dtype='f'),(n+1,len(bones),1,1))
    scale=np.ones_like(xyz)
    for i,b in enumerate(bones[1:],1):
        xyz[:,i],mat[:,i]=pose[b]
        if jump and b in ('ground','shadeL','shadeR'):scale[:,i]=.0001
    for v in (xyz,mat,scale):
        assert np.isfinite(v).all(),kind
        if not jump and not land:assert np.allclose(v[0],v[-1],atol=.001),(kind,np.abs(v[0]-v[-1]).max())
    mat[:]=mat@body['alignment']
    return xyz,mat,scale

def leg_targets(body):
    """Blend the intended foot position independently of the bent leg.

    The child ankle follows an arc when crouched and standing poses are
    interpolated. Root-space guides instead follow the two contact points in
    a straight line. The runtime knee solve preserves the thigh/shin lengths.
    """
    names=body['bones'].tolist()
    targets=[]
    for side in ('L','R'):
        thigh,knee,ankle=[names.index(k+side) for k in ('thigh','shin','boot')]
        pos=body['xyz']
        leg=pos[:,ankle]-pos[:,thigh]
        arm=pos[:,knee]-pos[:,thigh]
        pole=arm-leg*(np.sum(arm*leg,axis=1)/np.sum(leg*leg,axis=1))[:,None]
        normal=pole/np.maximum(np.linalg.norm(pole,axis=1,keepdims=True),.001)
        targets.extend([('footGoal'+side,ankle,pos[:,ankle],body['mat'][:,ankle]),
                        ('kneeGuide'+side,knee,pos[:,knee]+normal*85.,body['mat'][:,0])])
    for key,index,sign in [('xyz',2,None),('mat',3,None),('scale',2,1.)]:
        values=np.stack([v[index] for v in targets],axis=1)
        if sign is not None:values.fill(sign)
        body[key]=np.concatenate([body[key],values],axis=1)
    body['bones']=np.asarray(names+[v[0] for v in targets])
    body['rest']=np.vstack([body['rest'],body['rest'][[v[1] for v in targets]]])
    body['weights']=np.pad(body['weights'],((0,0),(0,len(targets))))
    body['parents']=np.pad(body['parents'],(0,len(targets)))
    body['alignment']=np.concatenate([body['alignment'],np.repeat(np.eye(3)[None],len(targets),axis=0)])

def fit_waist(body):
    p=body['p']
    group=body['a'][:,0]
    z=p[:,2]
    radial=p[:,:2]/np.maximum(np.linalg.norm(p[:,:2],axis=1,keepdims=True),1.)
    def step(a,b):
        w=np.clip((z-a)/(b-a),0.,1.)
        return w*w*(3.-2.*w)
    # The high-vis layer hangs outside the waistband when the hip turns.
    # Keep the pockets and cuffs aligned with the original UVs.
    side_ease=np.clip((np.abs(p[:,1])-9.)/6.,0.,1.)*(1.-step(95.,100.))
    give=(group==3)*(.56+.29*side_ease)*(1.-step(104.,116.))
    tuck=(group==5)*.76*step(88.5,94.)
    names=body['bones'].tolist()
    waist=(group==5)*step(91.,96.)
    for leg in ('thighL','thighR'):
        w=body['weights'][:,names.index(leg)]
        transfer=w*waist
        body['weights'][:,names.index('belt')]+=transfer
        w-=transfer
    p[:,:2]+=(give-tuck)[:,None]*radial

def build():
    body=worker_body()
    fit_waist(body)
    body['parents']=hierarchy(body['bones'].tolist())
    soles=sole_profiles(body)
    takes=[('Idle',210),('LowIdle',210),('Air',30),('AirRun',30),('AirRunRight',30),('Land',30),('TurnLeft',30),('TurnRight',30)]
    for key in GAITS:
        if key.endswith('Side'):
            takes.extend((key[:-4]+d,30) for d in ('Left','Right'))
        else:takes.append((key,30))
    takes+=list(ACTIONS.items())+[('Low'+key,n) for key,n in ACTIONS.items()]
    index={}
    start=0
    tracks=[]
    for key,frames in takes:
        if key=='AirRunRight':
            # Reflect in rest space, swapping the left and right channels.
            # Keep the physical setup and workwear on their original sides.
            keys=body['bones'].tolist()
            src=[keys.index(k[:-1]+('L' if k[-1]=='R' else 'R')) if k.endswith(('L','R')) else keys.index(k) for k in keys]
            mirror=np.array([1.,-1.,1.],'f')
            p,r,h=tracks[-1]
            tracks.append((p[:,src]*mirror,r[:,src]*mirror[None,None,:,None]*mirror,h[:,src]))
        else:tracks.append(motion(body,key,frames,soles))
        index[key]=[start/FPS,frames/FPS]
        start+=frames+1
    for key,rows in zip(['xyz','mat','scale'],zip(*tracks)):
        body[key]=np.concatenate(rows)
    leg_targets(body)
    body['fps']=FPS
    np.savez(cache/(name+'.npz'),**body)
    meta=dict(mesh=name,look='Operator',fps=FPS,tracks=index,frames=start,bones=len(body['bones']),vertices=len(body['p']),
              strides={key:values[1] for key,values in GAITS.items()})
    (art/'Crew/operator.json').write_text(json.dumps(meta,indent=2),'utf8')
    print(name,start,'frames',len(takes),'actions')

if __name__=='__main__':build()
