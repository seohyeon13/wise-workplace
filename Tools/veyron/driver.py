"""Bake the same SK_Operator07 into a door reach, right-foot entry, seated steer and exit.
All keys are normalized parent-space transforms. No IK or Python runs in the game.
"""
import json, struct
from pathlib import Path
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.spatial.transform import Rotation
from player_model import (mat3, mult, vec, solve, basis, side, hands, Arm, Leg, Zhip, Zknee,
                          Zank, Zback, Zhead, Zshoulder, Zelbow, Zwrist)
from .geometry import ROOT, QA, DATA

def eased(x):
    u=np.clip(x,0,1)
    return u*u*(3.-2.*u)
def curve(t,keys):
    a=np.array(keys,dtype=float)
    return PchipInterpolator(a[:,0],a[:,1:],axis=0)(t)
def adjust(a,b,f):
    return a+(b-a)*np.asarray(f)[:,None]
def roll(vec):
    return Rotation.from_rotvec(vec).as_matrix()

def boarding(b,t,steering=None):
    n=len(t)
    zero=np.zeros(n)
    if steering is None:steering=zero
    phase=eased((t-.091)/.223)*(1.-eased((t-.742)/.225))
    angles=mat3(61.*phase)
    hinge=np.array([78.1,-89.,67.5])
    handle=hinge+mult(angles,[-97.,-8.8,.1])
    pull=hinge+mult(angles,[-76.,21.5,-7.1])
    base=curve(t,[(0,-39,-146,92),(.09,-37,-144,80),(.19,-34,-158,79),
                  (.30,-14,-160,78),(.41,-1,-133,67),(.5,2,-100,47),(.6,8,-65,34.6),
                  (.68,10,-42,33),(.79,10,-38.6,32.9),(1,10,-38.6,32.9)])
    # Tuck the helmet below the leading edge of the roof, then let the cushion
    # rebound as the left leg and the hand come inside and the door latches.
    base[:,2]-=eased((t-.43)/.097)*(.78+3.61*(1.-eased((t-.877)/.116)))
    # Rotate across the sill, duck beneath the A-pillar and settle against the seat.
    yaw,twist,lean,tilt,gaze,pitch=curve(t,[
        (0,69,1,3,0,59,8),(.105,64,-14,39,6,55,31),(.192,48,-10,34,7,35,25),
        (.306,29,-8,32,7,18,20),(.40,-9,22,43,-5,30,31),(.51,-31,53,46,-8,26,35),
        (.60,-45,42,27,-13,2,18),(.682,-22,7,10,-11,-13,10),(.764,-5,-16,-2,9,-27,8),
        (.871,0,-16,-11,8,-18,5),(.963,0,-4,-23,2,-8,1),(1,0,0,-24,0,0,0)]).T
    pelvis=mat3(yaw)
    suit=mat3(yaw+twist+steering*3.4,lean,tilt+steering*.87)
    vest=base+mult(pelvis,[0.,0.,Zback-Zhip])
    head=vest+mult(suit,[.85,0.,Zhead-Zback])
    orient=mat3(gaze+steering*11.3,pitch,tilt*.34)
    poses={}
    def put(key,p,q):poses[key]=(p,q)
    put('root',vec(zero,zero,zero),mat3(zero))
    put('belt',base,pelvis)
    put('vest',vest,suit)
    put('head',head,orient)
    put('ground',vec(base[:,0],base[:,1],zero+.39),mat3(zero))
    shadow={}
    for sign in (-1,1):
        key=side(sign)
        hip=base+mult(pelvis,[0,sign*Leg,0])
        if sign>0:
            keys=[(0,-51,-139,8.4,65,0),(.125,-51,-139,8.4,65,0),
                  (.198,-50,-155,18,44,13),(.26,-36,-160,8.5,22,0),(.292,-36,-160,8.5,22,0),
                  (.345,-7,-129,30,30,14),(.414,17,-92,47,21,3),
                  (.486,53,-62,44,18,-12),(.61,78,-34,29,8,-18),(.763,84,-27,27.5,4,-16),(1,84,-27,27.5,4,-16)]
        else:
            keys=[(0,-27,-153,8.4,53,0),(.162,-27,-153,8.4,53,0),
                  (.232,-15,-169,14,24,5),(.302,4,-172,8.4,4,0),(.327,4,-172,8.4,4,0),
                  (.412,14,-153,11,-19,2),(.499,15,-144,8.4,-35,0),(.57,15,-140,10,-41,0),
                  (.637,33,-112,35,-34,-1),(.697,48,-88,51,-20,-12),(.774,75,-54,30,-2,-11),
                  (.824,81,-50,27.5,0,-17),(1,81,-50,27.5,0,-17)]
        guide=curve(t,keys)
        boot=mat3(guide[:,3],guide[:,4])
        bend=eased((t-.226)/.25)
        pole=mult(pelvis,vec(1.-bend,sign*(.16+.12*bend),bend+.07))
        knee,ankle,error=solve(hip,guide[:,:3],pole,Zhip-Zknee,Zknee-Zank)
        put('thigh'+key,hip,basis(hip,knee,pelvis))
        put('shin'+key,knee,basis(knee,ankle,pelvis))
        put('boot'+key,ankle,boot)
        put('footGoal'+key,ankle,boot)
        put('kneeGuide'+key,knee+pole*53,mat3(zero))
        put('shade'+key,vec(ankle[:,0],ankle[:,1],zero+.41),mat3(guide[:,3]))
        shadow['shade'+key]=1.-eased((ankle[:,2]-8.)/25.)
        shoulder=vest+mult(suit,[0.,sign*Arm,Zshoulder-Zback])
        # The wrist stays a palm's length behind the rotating steering rim.
        axis=np.array([-1.,0.,.32])/np.hypot(1.,.32)
        steer=roll(steering[:,None]*axis*1.052)
        wheel=np.array([45.1,-38.6,68.3])
        vertical=np.cross([0.,1.,0.],axis)
        right=np.array([0.,sign,0.])
        phi=np.radians(19.)
        radial=np.cos(phi)*right+np.sin(phi)*vertical
        tangential=-np.sin(phi)*right+np.cos(phi)*vertical
        wrist=wheel+mult(steer,radial*(17.16+2.81)+axis*8.28)
        # Knuckles follow the rim tangent. The thumb opposes the fingers on
        # the driver's side. Retain that orientation through full steering lock.
        hold=steer@np.stack([tangential,sign*radial,axis],axis=1)
        if sign<0:
            goal=curve(t,[(0,-18,-149,85),(.10,-22,-102,70),(.31,30,-166,71),
                          (.399,25,-157,66),(.493,30,-137,67),(.574,32,-122,67),
                          (.662,18,-103,62),(.755,23,-91,65),(.86,8,-93,63),
                          (.95,29,-74,67),(1.,37,-55.,71)])
            reach=eased((t-.017)/.083)*(1.-eased((t-.307)/.1))
            pull_alpha=eased((t-.65)/.128)*(1.-eased((t-.902)/.065))
            goal=adjust(goal,handle+mult(angles,[-6.,-5.,2.8]),reach)
            goal=adjust(goal,pull+mult(angles,[-5.,9.,2.2]),pull_alpha)
            drive=eased((t-.915)/.085)
            curl=.19+.66*(reach+pull_alpha)
        else:
            goal=curve(t,[(0,-54,-131,85),(.126,-41,-118,65),(.255,-40,-127,65),
                         (.333,-16,-114,67),(.418,12,-90,83),(.55,35,-49,78),(.71,38,-23,70),(1.,38,-23,70)])
            drive=eased((t-.531)/.134)
            curl=.19+zero
        target=adjust(goal,wrist,drive)
        pole=mult(pelvis,vec(-.55+zero,sign*(.82-.4*drive),-.81-.42*drive))
        elbow,actual,error=solve(shoulder,target,pole,Zshoulder-Zelbow,Zelbow-Zwrist)
        upper=basis(shoulder,elbow,suit)
        lower=basis(elbow,actual,suit)
        hand=lower@mat3(sign*(-21.+drive*13.),-drive*7.,sign*(-3.5+drive*1.7))
        swing=Rotation.from_matrix(hold@hand.transpose(0,2,1)).as_rotvec()
        hand=roll(swing*drive[:,None])@hand
        put('arm'+key,shoulder,upper)
        put('sleeve'+key,elbow,lower)
        put('glove'+key,actual,hand)
        grip=curl*(1.-drive)+drive
        for name,(p,r) in hands.hand_frames(sign,[('driver',grip)],n,zero).items():
            if not name.endswith('Tip'):put(name,actual+mult(hand,p),hand@r)
    bones=b['bones'].tolist()
    assert set(poses)==set(bones)
    xyz=np.stack([poses[k][0] for k in bones],axis=1)
    mat=np.stack([poses[k][1] for k in bones],axis=1)@b['alignment']
    scale=np.ones_like(xyz)
    shadow['ground']=1.-eased((t-.41)/.24)
    for k,f in shadow.items():scale[:,bones.index(k)]=np.maximum(.0001,f)[:,None]
    return xyz,mat,scale

def local(b,xyz,mat,scale):
    inv=mat[:,b['parents']].transpose(0,1,3,2)
    p=np.einsum('tkij,tkj->tki',inv,xyz-xyz[:,b['parents']])
    r=inv@mat
    p[:,0]=xyz[:,0]
    r[:,0]=mat[:,0]
    q=Rotation.from_matrix(r.reshape(-1,3,3)).as_quat().reshape(r.shape[0],r.shape[1],4)
    keys=np.concatenate((p,q,scale),axis=2).astype('<f')
    assert np.isfinite(keys).all()
    return keys

def build():
    b=dict(np.load(ROOT/'Saved/FlowData/SK_Operator07.npz'))
    enter=boarding(b,np.linspace(0.,1.,101))
    steering=boarding(b,np.ones(37),np.linspace(-1.,1.,37))
    meta=json.loads((ROOT/'SourceArt/Press/Crew/operator.json').read_text('utf8'))
    start=round(meta['tracks']['Walk'][0]*30)
    walk=tuple(b[k][start:start+31] for k in ('xyz','mat','scale'))
    idle=tuple(b[k][:2] for k in ('xyz','mat','scale'))
    data=[local(b,*d) for d in (enter,steering,walk,idle)]
    QA.mkdir(exist_ok=True,parents=True)
    np.savez(QA/'Driver.npz',pos=enter[0],mat=enter[1],scale=enter[2],seat=steering[0])
    assert np.allclose(data[0][-1],data[1][18],atol=1.e-4)
    with (DATA/'Driver.sfride').open('wb') as f:
        f.write(struct.pack('<4sIIIII',b'SFD2',len(b['bones']),*[len(d) for d in data]))
        for name in b['bones']:f.write(struct.pack('<24s',name.encode('ascii')))
        for keys in data:f.write(keys.tobytes())
    print('Entry',data[0].shape,'steering',data[1].shape,'walking',data[2].shape)
    print('head',np.round(enter[0][::10,3,:],1))

if __name__=='__main__':build()
