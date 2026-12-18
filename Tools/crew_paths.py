"""Connected shift choreography. Coordinates are ground centimetres in L_Press, time in seconds.
Only the two handlers use the cross-aisle. Footfalls have non-sliding support intervals.
"""
from crew_skin import *
import functools
from scipy.interpolate import CubicSpline, PchipInterpolator
from scipy.signal import savgol_filter
from scipy.ndimage import gaussian_filter1d
from scipy.spatial.transform import Rotation, Slerp
FPS=24
SECONDS=120
TICKS=int(FPS*SECONDS)
ts=np.linspace(0,SECONDS,TICKS+1)
def arr(*a):return np.array(a,float)
def s_curve(x):
    x=np.clip(x,0.,1.)
    return x*x*(3.-2.*x)
def mix(a,b,w):return a+(b-a)*w
def ramp(t,a,b):return s_curve((t-a)/(b-a))
def gate(t,a,b,c,d):return ramp(t,a,b)*(1-ramp(t,c,d))
def speed(x,s=.17):
    x=np.clip(x,0,1)
    return np.where(x<s,x*x*.5/s,np.where(x>1-s,1.-s-(1.-x)**2*.5/s,x-s*.5))/(1.-s)
def wrap(y):return (y+180.)%360.-180.
def rotate(v,d):
    angle=np.radians(d)
    c,s=np.cos(angle),np.sin(angle)
    x,y=v[:,0],v[:,1]
    return np.column_stack((c*x-s*y,s*x+c*y,v[:,2]))
def mat3(yaw,pitch=0,roll=0):
    return Rotation.from_euler('ZYX',np.column_stack(np.broadcast_arrays(yaw,pitch,roll)),degrees=True).as_matrix()
def mult(m,v):return np.einsum('tij,tj->ti',m,v) if np.ndim(v)>1 else m@v
def acos(a):return np.degrees(np.arccos(np.clip(a,-1.,1.)))
def degl(v):return np.degrees(np.arctan2(v[:,1],v[:,0]))
def take(a,x):
    x=np.clip(x,0.,len(a)-1)
    j=np.minimum(x.astype('i'),len(a)-2)
    f=x-j
    return mix(a[j],a[j+1],f if a.ndim==1 else f[:,None])
def dist(v):return np.linalg.norm(v,axis=-1)
def unitrows(v):
    return v/np.maximum(.0001,dist(v))[:,None]
def ground(x,y):
    z=np.zeros_like(x,dtype=float)
    for a in [-910,115,621]:
        z=np.maximum(z,1.601*ramp(x,-565,-538)*(1-ramp(x,-459,-427))*(1-ramp(np.abs(y-a),72.,96.)))
    for a in [-362,99,553]:
        z=np.maximum(z,1.599*ramp(x,603,628)*(1-ramp(x,697,721))*(1-ramp(np.abs(y-a),75.,96.)))
    return z
def travel_path(points,x,radius=61):
    # Arc-length parameterized segments with circular-like, continuous turns.
    pts=[np.array(q,float) for q in points]
    result=[pts[0]]
    for a,b,c in zip(pts,pts[1:],pts[2:]):
        u,w=dist(b-a),dist(c-b)
        rad=min(radius,u*.399,w*.399)
        p=b-(b-a)*(rad/max(u,.1));q=b+(c-b)*(rad/max(.1,w))
        t=np.linspace(0,1,28)[:,None]
        result.extend((1-t)**2*p+2*t*(1-t)*b+t*t*q)
    result.append(pts[-1])
    v=np.array(result)
    u=np.cumsum(np.r_[0,dist(np.diff(v,axis=0))])
    return np.column_stack([np.interp(x*u[-1],u,v[:,i]) for i in [0,1]]),u[-1]
def route(code):
    # A crossing over a station is explicitly rounded via the two aisle ends.
    paths=[]
    def go(a,b,x,y,yaw,*via):paths.append((a,b,(x,y,yaw),via))
    if code=='Press':
        start=(-472,320,180)
        go(2.53,5.973,-500,115,180,(-453.,279.),(-456.,171.))
        go(14.2,17.136,-444,-44.355,180,(-440.,30.))
        go(18.935,22.11,-498,115,180,(-442.,39.))
        go(25.25,27.67,-532,187,177,(-482.,181.))
        go(33.85,36.26,-494,115,180,(-481.,184.))
        go(40.34,43.76,-472,320,180,(-451.,204.),(-457.,269.))
        go(49.7,53.2,-498,115,180,(-455.,273.),(-458.,176.))
        go(61.43,64.8,-444,-44.355,180,(-446.,41.))
        go(71.23,74.53,-493,114,180,(-443.,40.))
        go(81.2,83.85,-532,187,177,(-483.,183.))
        go(91.73,94.2,-499,115,180,(-483.,183.))
        go(100.4,103.985,-472,320,180,(-453.,195.),(-451.,273.))
    elif code=='Runner':
        start=(-308,-196,180)
        go(2.3,5.9,-397,-372,209,(-346.,-278.))
        go(11.9,15.79,-299,-163,150,(-327.,-256.))
        go(18.98,21.533,-443.9,-44.355,180)
        go(23.37,43.064,628,960,0,(-277.,-17.),(-226.,152.),(-226.,1010.),(565.,1010.))
        go(44.944,49.596,312,1201,170,(548.,1166.))
        go(53.73,67.367,-280,295,180,(-224.,1156.),(-265.,752.))
        go(73.14,79.52,-239,-264,5,(-267.,86.))
        go(85.3,94.45,-261,-1131,191,(-276.,-658.))
        go(101.6,112.75,*start,(-298.,-915.),(-318.,-441.))
    elif code=='Quality':
        start=(658,856,0)
        go(9.3,11.2,662,906,0)
        go(21.77,23.69,658,855,0)
        go(37.2,39.31,652,812,1)
        go(45.37,48.139,627,960,0,(612.,901.))
        go(49.951,52.464,661,858,0,(623.,929.))
        go(59.24,62.344,627,995,0,(612.,943.))
        go(64.06,67.21,662,906,0,(603.,980.),(606.,906.))
        go(79.3,81.31,659,858,0)
        go(92.04,94.227,661,903,0)
        go(103.73,105.887,*start)
    elif code=='Dispatch':
        start=(581,-1182,-54)
        go(2.6,5.836,673,-1275,4)
        go(12.7,22.916,384,-401,180,(400.,-1216.))
        go(27.179,36.85,373,581,180)
        go(45.4,51.824,381,1106,14)
        go(56.65,60.327,502,1188,-6)
        go(65.2,67.851,627,995,0,(556.,1043.))
        go(69.652,94.46,653,-1163,0,(375.,1046.),(361.,946.),(361.,-1134.),(556.,-1163.))
        go(95.965,99.233,585,-1326,-31,(574.,-1202.))
        go(104.91,110.98,679,-1597,6,(663.,-1440.))
        go(114.59,119.335,*start,(660.,-1408.))
    elif code=='Packing':
        start=(655,-1102,0)
        go(5.16,8.562,715,-864,0,(675.,-982.))
        go(16.14,19.543,655,-1102,0,(676.,-959.),(651.,-1032.))
        go(25.744,28.73,672,-1275,0,(633.,-1176.))
        go(34.44,37.825,655,-1102,0,(632.,-1200.))
        go(45.62,49.32,711,-864,0,(675.,-983.))
        go(55.54,58.42,698,-962,2)
        go(67.743,70.53,714,-864,0)
        go(79.24,81.9,698,-962,0)
        go(86.7,89.73,711,-864,0)
        go(94.4,97.06,653,-1069,0,(677.,-983.))
        go(97.14,98.63,653,-1163,0)
        go(100.242,102.126,655,-1102,0)
    elif code=='Service':
        # Stand beside the hazard point, outside the clear line between the player and the switch.
        start=(-480,-276,197)
    elif code=='Assembly':
        start=(672,553,0)
    elif code=='Line':
        start=(-485,822,180)
        go(4.725,7.664,-450,753,190)
        go(8.31,10.157,*start)
        go(12.568,15.992,-501,621,180,(-454.,775.),(-457.,689.))
        go(24.34,27.35,-460,460.645,180,(-443.,548.))
        go(34.38,37.842,-500,617,180,(-445.,555.))
        go(42.863,46.13,-527,691,180,(-476.,676.),(-491.,691.))
        go(55.149,58.81,-486,820,180,(-467.,747.))
        go(63.73,68.152,-499,621,180,(-464.,738.))
        go(74.636,77.851,-460,460.645,180,(-447.,548.))
        go(85.927,89.355,-500,619,180,(-443.,557.))
        go(95.303,97.92,-526,691,180,(-475.,675.),(-492.,691.))
        go(107.652,111.372,*start,(-470.,749.))
    elif code=='First':
        start=(-479,-707,180)
        go(2.179,5.625,-501,-910,180,(-455.,-753.),(-453.,-853.))
        go(14.357,17.582,-455,-1069.355,180,(-440.,-991.))
        go(22.66,26.24,-494,-910,180,(-445.,-979.))
        go(31.362,34.32,-527,-838,178,(-480.,-847.))
        go(40.968,43.96,*start,(-462.,-786.))
        go(51.13,54.475,-500,-910,180,(-463.,-758.),(-457.,-845.))
        go(61.54,64.62,-455,-1069.355,180,(-444.,-985.))
        go(71.317,74.882,-497,-910,180,(-443.,-981.))
        go(82.221,85.357,-528,-838,177,(-482.,-849.))
        go(92.176,95.318,-493,-910,180,(-475.,-862.))
        go(104.617,108.114,*start,(-452.,-839.),(-455.,-754.))
    else:raise ValueError(code)
    return start,paths
def roots(style):
    start,routes=route(style.code)
    p=np.tile(np.array(start,'f'),(TICKS+1,1)).astype(float)
    sway=np.zeros(len(ts))
    heave=sway.copy();counter=sway.copy();active=sway.copy()
    xsep=10.72*style.height
    foot={};lift={};pitch={}
    for s in [-1,1]:
        foot[s]=p+rotate(np.tile([s*2.17,xsep*s,0.],(len(ts),1)),p[:,2])
        lift[s]=sway.copy()
        pitch[s]=sway.copy()
    state=np.array(start,float)
    end=-1.
    for j,(a,b,nextpoint,via) in enumerate(routes):
        assert a>end and b>a
        end=b
        x=np.clip((ts-a)/(b-a),0,1)
        dest=np.array(nextpoint,float)
        broad=b-a>5.0
        pts,L=travel_path([state[:2]]+list(via)+[dest[:2]],speed(x,min(.24,.43/(b-a))),62 if broad else 41)
        sign=1 if (j+style.id)%2 else -1
        vel=np.gradient(pts,axis=0)
        vel=gaussian_filter1d(vel,5.4,axis=0)
        turn=np.degrees(np.unwrap(np.radians(degl(vel)[(x>0)&(x<1)])))
        yaw=np.full(len(x),state[2],float)
        span=(x>0)&(x<1)
        if L<=78.:
            yaw=state[2]+wrap(dest[2]-state[2])*s_curve(x)
        else:
            turn=turn+360*round((state[2]-turn[0])/360)
            yaw[span]=turn
            yaw[x>=1.]=turn[-1]
            yaw=mix(state[2],yaw,ramp(ts,a,a+min(.737,(b-a)*.339)))
            yaw=mix(yaw,turn[-1]+wrap(dest[2]-turn[-1]),ramp(ts,b-min(.746,(b-a)*.342),b))
        m=ts>=a
        p[m]=np.column_stack((pts,yaw))[m]
        # Each foot lands ahead of its hip, stays in that world-space contact
        # through the next foot's swing and returns to a two-footed stance.
        n=max(3,int(np.ceil(L/(57.3*style.height)))+1,round((b-a)*1.58))
        phases=x*n
        phasebit=s_curve(np.minimum(x,1-x)*n)
        amp=np.clip(L/((b-a)*96),.33,1.)
        active+=phasebit*amp
        sway+=sign*np.sin((phases-.91)*pi)*phasebit*2.32*amp
        heave+=phasebit*amp*(.71+1.84*np.sin((phases-.25)*pi)**2)
        counter+=sign*np.sin((phases-.38)*pi)*phasebit*amp
        for k in range(n):
            s=sign*(-1 if k%2 else 1)
            at=1. if k>=n-2 else (k+1.522)/n
            ix=min(TICKS,int(round((a+at*(b-a))*FPS)))
            ang=yaw[ix]
            sep=xsep*(1.-.258*amp*(at<.98))
            offset=rot(ang)@np.array([s*2.17 if at>.993 else 0.,sep*s,0.])
            goal=np.r_[pts[ix]+offset[:2],ang]
            u=np.clip((phases-k-.034)/.908,0,1)
            idx=u>0
            prev=foot[s][idx]
            target=np.broadcast_to(goal,prev.shape).copy()
            target[:,2]=prev[:,2]+wrap(goal[2]-prev[:,2])
            foot[s][idx]=mix(prev,target,s_curve(u[idx])[:,None])
            lift[s]+=np.sin(pi*u)**1.6*(3.6+4.83*amp)
            pitch[s]+=np.sin(2*pi*u)*13.677*amp
        state=dest
    assert np.allclose(state,start)
    for s in [-1,1]:
        foot[s][:,2]=np.degrees(np.unwrap(np.radians(foot[s][:,2])))
    p[:,2]=np.degrees(np.unwrap(np.radians(p[:,2])))
    p[:,2]-=360.*round(p[0,2]/360)
    return SimpleNamespace(xy=p[:,:2],yaw=p[:,2],feet=foot,lift=lift,ankle=pitch,sway=sway,heave=heave,counter=counter,active=active)
def actors():
    people=[]
    for k in range(len(styles)):
        st=getstyle(k)
        v=roots(st)
        v.style=st
        v.pos=np.column_stack((v.xy,ground(*v.xy.T)))
        v.rot=mat3(v.yaw)
        people.append(v)
    return people
def encounter(v,w):return dist(v.xy-w.xy)
if __name__=='__main__':
    group=actors()
    for k,v in enumerate(group):
        vr=dist(np.gradient(v.xy,axis=0)*FPS)
        spd=dist(np.diff(v.feet[1][:,:2],axis=0))*FPS
        dyaw=abs(np.gradient(v.yaw)*FPS)
        print(v.style.code,'travel m',round(vr.sum()/FPS/100,1),'peak cm/s',round(vr.max()),'turn deg/s',round(dyaw.max()),'foot max',round(spd.max()),'yaw range',round(v.yaw.min()),round(v.yaw.max()))
        for w in group[k+1:]:
            a=encounter(v,w)
            if a.min()<91:
                i=a.argmin();print('near',v.style.code,w.style.code,round(a[i]),'t',round(ts[i],2),v.xy[i].round(),w.xy[i].round())

