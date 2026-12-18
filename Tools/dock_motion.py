"""FL-01. Centre of the front axle, in cm, in a bay attached to the shipping door.
All motions are keyed on the shop clock. Positive Y faces the press hall.
"""
import math
import numpy as np
from crew_ik import ts, mat3, mult, series, FPS, art, cache
from types import SimpleNamespace

BASE = np.array([0., -2760., 0.])
PICK, DROP = -510., 640.
AXLE, RADIUS = 138., 190.
STOP, RUN = 190., 300.
LANE = STOP - RUN - RADIUS
DECK = 14.
HALF, REAR = 45., 38.
BED = 290.
TOP = 11.65             # fork ceiling above the bottom runners
GAP = 3.6
STROKE = 13.
FORK_PIVOT = np.array([31., 0., 37.])
CYCLE = 60.
t = ts % CYCLE
# Each reverse quarter turn is paired with an opposite forward quarter turn.
# The remaining signed odometry in one round trip is twice the dock pitch.
DISTANCE = 2.*(DROP-PICK)
FRONT_R = DISTANCE/(2*math.pi*13)
REAR_R = DISTANCE/(2*math.pi*16)


def ramp(x,a,b):
    u=np.clip((x-a)/(b-a),0.,1.)
    return u*u*u*(10+u*(-15.+6.*u))


def window(x,a,b,c,d):
    return ramp(x,a,b)-ramp(x,c,d)


def cruise(x,start,end,dt,brake=None):
    """Integrate a raised-cosine velocity profile, including both dwells."""
    r=brake if brake is not None else dt
    v=np.clip(x-start,0.,end-start)
    total=end-start-(dt+r)/2.
    assert dt+r<end-start
    def ease(v,w):
        a=np.minimum(v,w)
        return .5*(a-w/math.pi*np.sin(a*math.pi/w))
    return np.where(v<dt,ease(v,dt),np.where(v>end-start-r,
                    total-ease(end-start-v,r),v-dt/2.))/total


def travel(start,end,length,v0,v1,ease_in,ease_out):
    # Integrate a continuous speed curve. Neighbouring legs share end velocities.
    total=end-start
    assert ease_in+ease_out<=total
    peak=(length-.5*(v0*ease_in+v1*ease_out))/(total-.5*(ease_in+ease_out))
    x=np.clip(t-start,0.,total)
    def ease(a,span):
        y=np.clip(a,0.,span)
        return .5*(y-span/np.pi*np.sin(y*np.pi/span))+np.maximum(a-span,0.)
    return v0*x+(peak-v0)*ease(x,ease_in)+(v1-peak)*ease(x-total+ease_out,ease_out)


def vec(x,y=0.,z=0.):
    return np.column_stack(np.broadcast_arrays(x,y,z,ts)[:3])


def corner():
    # Clothoid-like transition at both ends: zero steering speed on the
    # straight, then a smooth ramp in curvature rather than a snapped axle.
    u=np.linspace(0.,1.,6001)
    a=window(u,0.,.334,.666,1.)
    def integrate(v):
        return np.r_[0.,np.cumsum(.5*(v[:-1]+v[1:]))]/(len(v)-1)
    k=a*(math.pi/2)/integrate(a)[-1]
    phi=integrate(k)
    X,Y=integrate(np.cos(phi)),integrate(np.sin(phi))
    length=RADIUS/X[-1]
    assert abs(length*Y[-1]-RADIUS)<.0001
    return u,length, X*length,Y*length,phi,k/length


def route():
    u,L,xx,yy,ang,cur=corner()
    pitch=DROP-PICK
    x,y,yaw,curvature,s=vec(PICK,STOP-RUN,90.)[:,0],np.full(len(ts),STOP-RUN),np.full(len(ts),90.),ts*0.,ts*0.
    def straight(amount,heading,sign=1.):
        x[:]+=amount*math.cos(math.radians(heading))*sign
        y[:]+=amount*math.sin(math.radians(heading))*sign
        s[:]+=amount*sign
    def turn(amount,heading,direction,travel):
        h=math.radians(heading)
        a,b=[np.interp(amount/L,u,q) for q in [xx,yy]]
        x[:]+=travel*(math.cos(h)*a-direction*math.sin(h)*b)
        y[:]+=travel*(math.sin(h)*a+direction*math.cos(h)*b)
        s[:]+=amount*travel
        yaw[:]+=direction*np.degrees(np.interp(amount/L,u,ang))
        curvature[:]+=direction*travel*np.interp(amount/L,u,cur)
    straight(RUN*cruise(t,.48,6.23,1.32,2.14),90.)
    for left,t0,t1 in [(True,10.87,17.89),(False,36.73,43.05)]:
        change=t0+(3.31 if left else 3.0)
        entry=87. if left else 96.
        q=travel(t0,change,RUN,0.,entry,1.20,1.12)+travel(change,t1,L,entry,0.,.99,1.34)
        straight(np.minimum(q,RUN),90.,-1.)
        turn(np.maximum(q-RUN,0.),90.,-1 if left else 1,-1.)
    q=travel(19.01,25.59,pitch,0.,89.,1.97,2.04)
    q+=travel(25.59,28.70,L,89.,89.,1.04,1.04)
    q+=travel(28.70,32.10,RUN,89.,0.,1.02,1.47)
    straight(np.minimum(q,pitch),0.)
    turn((q-pitch).clip(0.,L),0.,1,1.)
    straight((q-pitch-L).clip(0.,RUN),90.)
    q=travel(44.40,54.32,pitch,0.,84.,2.62,2.)+travel(54.32,58.30,L,84.,0.,1.22,1.68)
    straight(np.minimum(q,pitch),180.)
    turn((q-pitch).clip(0.,L),180.,-1,1.)
    revs=np.floor(ts/CYCLE)
    s+=DISTANCE*revs
    xyz=vec(x,y)
    vel=np.gradient(s)*FPS
    accel=np.gradient(vel)*FPS
    assert np.linalg.norm(xyz[0]-xyz[-1])<.002
    tires={}
    for axle,radius,offset,width in [('front',FRONT_R,0.,HALF),('rear',REAR_R,-AXLE,REAR)]:
        for side in [-1,1]:
            # Inner/outer wheels have different path lengths and steering.
            dx=1.-side*width*curvature
            dy=offset*curvature
            steering=np.degrees(np.arctan2(dy,dx))
            stride=np.hypot(dx,dy)
            integral=np.r_[0.,np.cumsum(.5*(stride[1:]+stride[:-1])*np.diff(s))]
            # Remove only the quadrature residual (< 0.1 cm per trip).
            slip=integral[-1]-2*DISTANCE
            assert abs(slip)<.1,slip
            integral-=slip*ts/120.
            tires[axle,side]=SimpleNamespace(radius=radius,steer=steering,
                roll=np.degrees(integral/radius),center=[offset,side*width,radius])
    r=mat3(yaw)
    tilt=-2.35*window(t,8.62,9.74,32.32,33.27)
    up=GAP*window(t,6.80,7.38,34.96,35.77)+STROKE*window(t,7.38,8.63,33.50,34.96)
    fork_height=DECK+TOP-GAP+up
    moving=np.abs(vel)
    pitch_rot=mat3(0.,tilt)
    mast=r@pitch_rot
    hub=xyz+mult(r,FORK_PIVOT)
    carriage=hub+mult(mast,vec(0.,0.,fork_height-FORK_PIVOT[2]))
    payload=carriage+mult(mast,[100.-FORK_PIVOT[0],0.,-TOP])
    # A right-hand command at the steering wheel makes the rear wheels
    # point left. While reversing this swings the rear around first.
    grip=np.degrees(np.arctan(AXLE*curvature))*3.04
    return SimpleNamespace(pos=xyz,yaw=yaw,rot=r,dist=s,curvature=curvature,speed=vel,accel=accel,
        tires=tires,tilt=tilt,fork=fork_height,mast=mast,hinge=hub,carriage=carriage,cargo=payload,
        grip=grip,corner_length=L)


def freight(v,idx):
    # Two physical pallets alternate between conveyors. A tray is only
    # recirculated below the slab while hidden behind both closed doors.
    phase=(ts-idx*CYCLE)%120.
    held=(phase>=7.38)&(phase<=34.96)
    xx=PICK+(DROP-PICK)*ramp(phase,10.,32.)+(1040.-DROP)*cruise(phase,39.88,45.44,1.3)
    xx-=2080.*cruise(phase,53.,102.,4.)
    xx+=(PICK+1040.)*cruise(phase,112.28,118.39,1.38)
    zz=DECK-180.*window(phase,46.93,51.75,104.,109.21)
    pos=vec(xx,BED,zz)
    pos[held]=v.cargo[held]
    r=mat3(phase*0.+90.)
    r[held]=v.mast[held]
    return SimpleNamespace(phase=phase,held=held,pos=pos,rot=r)


def belts():
    a=cruise(t,52.28,58.39,1.38)
    b=cruise(t,39.88,45.44,1.3)
    trips=np.floor(ts/CYCLE)
    return [
        (PICK, -1040., 1., 530., a+trips, window(t,50.76,52.12,55.93,57.12)),
        (DROP, 1040., -1.,400., b+trips, window(t,38.32,39.56,45.58,46.77))
    ]


if __name__=='__main__':
    v=route()
    for T in (0,6,8.7,11,14,16,18,21,24,26,28,30,32,34,36,39,42,44,47,51,54,56,59):
        i=round(T*FPS)
        print(T,np.round(v.pos[i,:2],2),round(v.yaw[i],1),round(v.speed[i],1),round(v.grip[i],1))
    for idx in range(2):
        p=freight(v,idx)
        assert abs(p.pos[-1]-p.pos[0]).max()<.005
        print('pallet max step',np.linalg.norm(np.diff(p.pos,axis=0),axis=1).max())
