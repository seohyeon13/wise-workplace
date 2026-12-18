"""Offline pose fit for the UB-2410. All target dimensions here are in centimetres.
Solve the right-hand palm first. Left-hand positions and angles mirror at the workpiece.
Actual skinned contact and the reach during movement are audited separately.
"""
from crew_hands import fingers,start
import numpy as np
from scipy.spatial.transform import Rotation
from scipy.optimize import least_squares
lengths=np.array([f[3] for f in fingers])
radii=np.array([f[4] for f in fingers])
base=np.array([start(f,1) for f in fingers])
# palm volume sampled in the hand coordinate system
hull=np.array([[-3.63,-1.56,-9.66],[4.03,-1.47,-9.27],[0.,-2.43,-9.56],
   [-4.47,-1.32,-6.87],[0.,-2.54,-6.85],[4.38,-1.6,-6.71],
   [0.,-2.63,-4.46],[0.,-3.27,0.]])
def coords(v):
    origin=v[:3]
    rot=Rotation.from_euler('ZYX',v[3:6],degrees=True).as_matrix()
    ang=v[6:].reshape(5,4)
    b=np.radians(np.cumsum(ang[:,:3],1))
    a=np.radians(ang[:,3:])
    d=np.stack([-np.sin(a)*np.cos(b),-np.sin(b),-np.cos(a)*np.cos(b)],-1)
    endpoints=base[:,None]+np.cumsum(d*lengths[:,:,None],axis=1)
    joints=np.concatenate([base[:,None],endpoints],axis=1)@rot.T+origin
    return joints,hull@rot.T+origin
def loss(v,leg,ref):
    p,hand=coords(v)
    tip=p[:,-1]
    u=p[:,:-1,None,:]+np.diff(p,axis=1)[:,:,None,:]*np.linspace(0,1,7)[None,None,:,None]
    rr=radii[:,None,None]*np.array([1.135,1.028,.932])[None,:,None]
    f=u[:4]
    x,y,z=f.transpose(3,0,1,2)
    # Flange is y = [-.20, 0]. The blank presents the same reference edge.
    high=4.399 if leg else .19
    d=np.sqrt(np.maximum(0,abs(x)-4.99)**2+np.maximum(0,np.maximum(z-high,-z))**2+np.maximum(0.,y)**2)
    closest=np.min(d-rr[:4],axis=(1,2))
    z0=tip[:4,2]
    target=np.array([-.55,-1.369,2.485]) if leg else np.array([-.55,-2.194,1.286])
    t=u[4]
    xx,yy,zz=t.transpose(2,0,1)
    if leg:
        dist=np.sqrt(np.maximum(0.,np.maximum(yy,-.2-yy))**2+np.maximum(0.,np.maximum(zz-high,-zz))**2)
    else:
        dist=np.sqrt(np.maximum(0,yy)**2+np.maximum(0.,np.maximum(zz-high,-zz))**2)
    dist-=rr[4]
    behind=np.maximum(0,.81-y)*np.maximum(0.,max(high+1.0,2.04)-z)
    gt=np.maximum(0,1.216-hand[:,2])
    gx=np.maximum(0,high+.405-hand[:,2])*np.maximum(0,.4-hand[:,1])
    below=np.maximum(0.,(.081 if leg else -.69)+rr[:4]-z)
    strain=(v-ref)*np.r_[[.106,.142,.155,.017,.017,.016],np.tile([.019,.018,.012,.031],4),[.012,.012,.018,.009]]
    return np.concatenate([(tip[4]-target)*[.635,2.54,3.98],
      (closest-[.13,.04,.04,.04])*[1.5,3.66,3.71,3.66],(z0-(2.384 if leg else .407))*.97,
      (tip[:4,1]-np.array([.921,.869,.913,.901]))*(.8 if leg else 1.761),
      (tip[:4,0]-[-3.3,-1.21,1.1,3.16])*.53,np.maximum(.004-closest,0)*4.,
      np.minimum(dist-.01,0.).ravel()*2.46,strain,below.ravel()*2.2,behind.ravel()*1.9,gt*1.4,gx*1.5])
def fit(leg,verbose=True):
    ref=np.array([-10.23,4.633,11.567,-14.,-42.,7.]+
        [12.,19.,16.,2.,10.,16.,12.,.5,10.,16.,12.,-.5,11.,13.,12.,-2.]+[51.,27.,16.,-27.])
    lo=[-16.,.12,6.1,-54.,-79.,-67.]+[-8.,2.,1.,-17.]*4+[11.,-44.,-38.,-87.]
    hi=[-4.,11.,16.,39.,-16.,69.]+[73.,69.,48.,17.]*4+[96.,61.,56.,33.]
    solution=least_squares(loss,ref,args=(leg,ref),bounds=(lo,hi),ftol=1e-6,max_nfev=360)
    v=solution.x
    q,h=coords(v)
    if verbose:
        print('U' if leg else 'flat',solution.nfev,round(solution.cost,3))
        print('wrist',v[:6].round(3).tolist(),'fingers',v[6:].reshape(5,4).round(3).tolist())
        for (name,*_),p in zip(fingers,q):print(name,p.round(2).tolist())
    return v
if __name__=='__main__':
    fit(False)
    fit(True)
