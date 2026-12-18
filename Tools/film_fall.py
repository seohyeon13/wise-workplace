"""Articulate the descent, contacts and recovery of the training cast.

Positions are centimetres in the set, angles are degrees. A falling worker
keeps the same reference skeleton as the live scene. The costume, ears,
radio and helmet follow the body. All calculations run at bake time.
"""
from film_pose import *
from pathlib import Path
from functools import lru_cache

def keys(*rows):
    """Sample independent joint channels at 30 Hz without overshooting stops."""
    return through(*[(r[0],r[1:]) for r in rows]).T

def fall_clock(scene,at,span,rate):
    """Dilate the brief loss of support. Continue to ground contact at 1x."""
    scene.manifest.update(hold=0.,stretch=(at,span,rate))
    def on_screen(t):
        return t+(1.-rate)*np.clip((np.asarray(t)-at)/rate,0.,span)
    return on_screen

def follow(scene,*shots):
    """A dolly can track a falling subject without a succession of cuts."""
    positions=[(round(t*FPS)/FPS,[*eye,*look,fov]) for t,eye,look,fov in shots]
    scene.cut(*shots[0])
    scene.paths.append((positions[0][0],positions[-1][0],through(*positions)))

def limbs(side_id,heading,upper,splay,lower,spread,turn,tip,arm):
    # Proximal and distal pitch are measured against gravity. The hand
    # may turn palm down while the elbow remains out to the side.
    a=heading@ry(upper)@rx(side_id*splay)
    b=heading@ry(lower)@rx(side_id*spread)
    if arm:
        return a@rz(side_id*turn*.19),b@rz(side_id*turn*.73),b@rz(side_id*turn)@rx(side_id*tip)
    return a,b,heading@rz(side_id*turn)@ry(tip)@rx(side_id*spread*.49)

def pose(w,yaw,amount,spine,legs,hands,*,arms_in=None,legs_in=None,open_hand=1.,spin=0.):
    """Blend off a planted stance. Interpolate rotations, then propagate
    positions outwards so that every long bone retains its actual length.

    Spine keys give the belt point, pelvic pitch, chest pitch, lateral
    lean, twist, nod and head turn. Leg keys include toe-out and boot
    pitch. Arm keys include pronation and wrist extension.
    """
    w.finish()
    ch=w.ch; h=w.h
    x,y,z,seat,lean,bank,twist,nod,look=spine
    heading=rz(yaw)
    hip0,p0=ch['belt'];base0,r0=ch['vest']
    hip=mix(hip0,V(x,y,z),amount)
    pelvis=steer(p0,heading@ang(twist*.23,seat)@rz(spin*.68)@rx(bank*.37),amount)
    torso=steer(r0,heading@ang(twist,lean)@rz(spin)@rx(bank),amount)
    neck=steer(ch['head'][1],torso@ang(look,nod),amount)
    base=hip+pelvis[:,:,2]*((Zback-Zhip)*h)
    ch['belt']=(hip,pelvis)
    ch['vest']=(base,torso)
    ch['head']=(base+apply(torso,[.85*h,0.,(Zhead-Zback)*h]),neck)
    for j,s in enumerate((-1,1)):
        k=side(s)
        dl=amount if legs_in is None else legs_in[j]
        da=amount if arms_in is None else arms_in[j]
        def turn_limb(names,targets,u):
            return [steer(ch[m+k][1],r,u) for m,r in zip(names,targets)]
        thigh,shin,boot=turn_limb(('thigh','shin','boot'),limbs(s,heading,*legs[j],False),dl)
        joint=hip+pelvis[:,:,1]*(s*Leg*h)
        knee=joint-thigh[:,:,2]*((Zhip-Zknee)*h)
        ankle=knee-shin[:,:,2]*((Zknee-Zank)*h)
        ch['thigh'+k]=(joint,thigh)
        ch['shin'+k]=(knee,shin)
        ch['boot'+k]=(ankle,boot)

        upper,lower,hand=turn_limb(('arm','sleeve','glove'),limbs(s,heading,*hands[j],True),da)
        shoulder=[0.,s*Arm*h,(Zshoulder-Zback)*h]
        clavicle=ch['arm'+k][0]-(base0+apply(r0,shoulder))
        arm=base+apply(torso,shoulder)+clavicle*col(1.-da)
        elbow=arm-upper[:,:,2]*((Zshoulder-Zelbow)*h)
        wrist=elbow-lower[:,:,2]*((Zelbow-Zwrist)*h)
        prev,grip=ch['glove'+k]
        inv=np.transpose(grip,(0,2,1))
        ch['arm'+k]=(arm,upper)
        ch['sleeve'+k]=(elbow,lower)
        ch['glove'+k]=(wrist,hand)
        for name,(knuckle,rot) in hand_frames(s,[('steady',open_hand)],N).items():
            if name.endswith('Tip'):continue
            p,r=ch[name]
            loc=mix(apply(inv,p-prev),knuckle*h,da)
            ch[name]=(wrist+apply(hand,loc),hand@steer(inv@r,rot,da))
        pad=mix(apply(inv,w.pins[s]-prev),V(0.,-s*2.52,-10.4)*h,da)
        w.pins[s]=wrist+apply(hand,pad)
    return w

def shade(w,steps):
    # Contact decals on the soles must not float in an opening. In air
    # and prone poses only the scene lighting casts the body's shadow.
    for label,(a,b) in zip(('shadeL','shadeR','ground'),steps):
        if label not in w.ch:continue
        p,r=w.ch[label]
        # Dialogue uses the surveyed support, independent of the hidden
        # contact decal. Keep it in set coordinates even on rungs or pipe.
        if label=='ground' and not hasattr(w,'support'):
            w.support=serialize(p,r)
        w.ch[label]=p-V(0.,0.,ease(a,b)*850.),r

@lru_cache(maxsize=5)
def costume(role):
    path=Path(__file__).resolve().parents[1]/'Saved'/'FlowData'/('SK_Shift'+role+'U03.npz')
    with np.load(path) as data:
        names=data['bones'].tolist()
        weight=data['weights']
        keep=~np.isin(np.array(names)[weight.argmax(1)],['root','ground','shadeL','shadeR'])
        xyz=data['p'][keep].astype(float); weight=weight[keep]
        basis=data['rest']
        major=np.array(names)[weight.argmax(1)]
    links=[]
    for i,name in enumerate(names):
        ids=np.flatnonzero(weight[:,i]>1.e-6)
        if len(ids):links.append((name,ids,xyz[ids]-basis[i],weight[ids,i]))
    return major,links

def heights(w,frames_,axis=2):
    """Exact skin support, including soft joints, the occupied gloves and PPE."""
    major,links=costume(w.role)
    values=np.zeros((len(frames_),len(major)))
    for name,ids,offset,weight in links:
        p,r=w.ch[name]
        row=r[frames_,axis]
        if name in CORRECT:row=row@CORRECT[name]
        values[:,ids]+=weight*(np.einsum('tc,vc->tv',row,offset)+p[frames_,None,axis])
    return values,major

def floor_fit(w,start,ground=0.,margin=.075,*,snap=None):
    """Resolve the last centimetres against the actual skinned costume.
    Keep the pose rigid within a frame and smooth the lift before contact.
    """
    chosen=np.flatnonzero(T>=start)
    z,_=heights(w,chosen)
    if callable(ground):
        x,_=heights(w,chosen,0)
        z-=ground(x)
    else:z-=ground
    clearance=z.min(axis=1)
    lift=np.zeros(N)
    lift[chosen]=np.maximum(0.,margin-clearance)
    if snap is not None:
        lift[chosen]-=ease(*snap)[chosen]*np.maximum(clearance-margin,0.)
    # Ease the approach to the contact envelope without smoothing through it.
    for i in (1,2,3):
        lift[:-i]=np.maximum(lift[:-i],lift[i:]-.57*i*i)
    correction=np.maximum(lift,gaussian_filter1d(lift,.84))
    for k,(p,r) in w.ch.items():
        if k not in ('ground','shadeL','shadeR'):w.ch[k]=p+V(0.,0.,correction),r
    for s in w.pins:w.pins[s]=w.pins[s]+V(0.,0.,correction)
    return correction

def plant(w,s,amount,foot,angles,pole):
    """Re-solve a knee when the heel stays against the floor as the
    hips travel past. The supplied foot is the neutral sole location.
    """
    k=side(s)
    a=w.ch['thigh'+k][0]
    boot0,old=w.ch['boot'+k]
    rot=steer(old,angles,amount)
    # Choose the support point of the actual rubber tread as it rolls.
    _,links=costume(w.role)
    tread=next(offset for name,ids,offset,weight in links if name=='boot'+k)
    height=-np.min(np.einsum('ti,ki->tk',angles[:,2],tread),axis=1)+.072
    target=mix(boot0,foot+V(0.,0.,height),amount)
    b,_,_=solve(a,target,unit(pole),(Zhip-Zknee)*w.h,(Zknee-Zank)*w.h)
    out=unit(np.cross(pole,target-a))
    lengths=((Zhip-Zknee)*w.h,(Zknee-Zank)*w.h)
    for part,zaxis,d in zip(('thigh','shin'),(a-b,b-target),lengths):
        rr=steer(w.ch[part+k][1],plane(zaxis,out),amount)
        w.ch[part+k]=(a,rr)
        a=a-rr[:,:,2]*d
    w.ch['boot'+k]=(a,rot)
    return norm(a-target)

def backward(w,start,yaw,*,time=1.,distance=0.,veer=0.,turn=0.,reach=1,
             catch=False,slide=None,floor=0.,extra=0.):
    """Seat, shoulder and heel contacts in a backward loss of balance.

    The initial pelvis and both supports come from the job animation.
    Local distances are in cm. Extra motion supplied by an impact can
    translate the whole rig, including the heels, once traction is lost.
    The reaching side and bracing hand use independent contact clocks.
    """
    def at(v):return start+v*time
    def frameset(*rows):
        return keys(*[(at(v),*q) for v,*q in rows])
    w.finish()
    index=int(round(start*FPS))
    p0=w.ch['belt'][0][index]
    sole={j:w.ch['boot'+side(j)][0][index] for j in (-1,1)}
    h=p0[2]-floor
    direction=rz(yaw)
    right=direction[:,:,1]
    forward=direction[:,:,0]
    lean=reach
    arch=9. if catch else 0.
    spine=frameset((0.,0.,0.,h,2,9,2,0,11,0),
      (.183,-7.,-.7,h-3.7,-5,-9.-arch,-6,12,7,-4),
      (.357,-19.,-1.6,min(71.,h-8.),-12,-9.-arch,-12,15,9,-13),
      (.531,-41.,-3.,42.,-28,2.,-11,11,19,-12),
      (.66,-54.,-5.,11.8,-46,5.-arch,-7,3,22,4),
      (.733,-58.,-6.,13.,-51,-14.,-6,-3,17,11),
      (.881,-62.,-6.5,13.35,-65,-49,-5,-9,17,26),
      (.982,-65.,-7.,13.3,-81,-91,1,-6,0,43),
      (1.05,-66.,-7.,13.4,-79,-87,-2,-4,3,44),
      (1.176,-67.,-7.,13.3,-82,-92.,-3,-4,-1.1,49),
      (1.475,-67.,-7.,13.3,-82,-92.4,-3,-4,-1.,53))
    landing=ease(at(.18),at(1.06))
    spin=yaw+turn*ease(at(.185),at(.961))
    drift=V(0.,0.,0.) if slide is None else slide
    location=p0+forward*col(spine[0]-distance*landing)+right*col(lean*spine[1]+veer*landing)+drift
    spine[:2]=location[:,:2].T
    spine[2]+=floor
    spine[5:9]*=lean
    # The near hand first hangs behind the recoil, then attempts to
    # catch the weight. Its elbow yields as the shoulders hit the floor.
    near=frameset((0.,-10,16,-63,5,-27,5),
          (.21,-8,29,-69,3,-17,3),
          (.44,21,37,-18,-1,-27,1),
          (.584,32,30,-7,-11,-28,7),
          (.697,38,46,-34,-8,-13,11),
          (.826,33,64,-66,16,18,8),
          (.994,-15,64,-103,20,41,0),
          (1.168,-41,62,-101,18,55,3),
          (1.45,-60,56,-92,15,61,5))
    if catch:
        near=frameset((0.,-46,15,-79,4,-41,1),(.196,-67,31,-124,-3,-10,7),
          (.48,-44,34,-99,-4,-31,7),(.728,-19,66,-75,3,-26,5),
          (.89,-24,62,-93,24,41,7),(.991,-59,48,-103,15,53,1),
          (1.23,-74,46,-87,16,66,6))
    extended=frameset((0.,-36,18,-117,5,-12,5),(.22,-23,16,-132,-14,-4,12),
          (.426,-39,21,-99,-16,-13,8),(.67,-47,34,-97,-4,7,12),
          (.794,-49,43,-118,-2,19,7),(.968,-74,51,-144,-7,41,2),
          (1.084,-74,48,-97,8,56,6),(1.225,-72,48,-91,11,59,5),
          (1.47,-72,48,-89,14,61,4))
    arms=(near,extended) if reach==1 else (extended,near)
    # The leg rotations here are replaced by the support solve below.
    no_leg=frameset((0.,0.,0.,0.,0.,0.,0.),(1.,0.,0.,0.,0.,0.,0.))
    still=frames(0.)
    pose(w,spin,ease(start,at(.256)),spine,(no_leg,no_leg),arms,
         arms_in=tuple(ease(at(.011),at(.343 if j==reach else .312)) for j in (-1,1)),
         legs_in=(still,still),open_hand=1.-.75*ease(at(.33),at(1.22)))
    seated=ease(at(.22),at(.858))
    for j in (-1,1):
        away=j==reach
        relax=ease(at(.62 if away else .478),at(1.345 if away else 1.18))
        roll=(9. if away else 28.)*j*relax
        heel=(-61. if away else -39.)*relax
        rot=ang(yaw+turn*seated*.33+j*(5.6+relax*(14. if away else 25.)),heel,roll)
        pole=apply(rz(spin),V(1.-.85*seated,
               j*(.14+(.26 if away else .68)*seated+.16*relax),seated))
        foot=V(sole[j][0],sole[j][1],floor)+drift+right*col(j*(4. if away else 7.)*seated+
                    veer*landing*.53)+forward*col((6. if away else -7.)*relax-distance*.75*landing)
        plant(w,j,ease(start,at(.204)),foot,rot,pole)
    shade(w,[(at(.18),at(.29)),(at(.22),at(.31)),(at(.1),at(.22))])
    floor_fit(w,start,floor+extra,snap=(at(.605),at(.691)))
    return [('cloth',start,at(.754)),('knee',at(.661),at(.886)),
            ('land',at(.974),at(1.267)),('settle',at(1.104),at(1.39))]
