"""Generate floor channels from waypoints in the factory coordinate system."""
from pathlib import Path
import math,cv2,numpy as np
root=Path(__file__).resolve().parents[1]
out=root/'SourceArt/Press/Stores'
W,H=2048,4096
rng=np.random.default_rng(1124)
cv2.setNumThreads(2)
def pt(x,y):return int((x/2400+.5)*W),int((y/4000+.5)*H)
rubber=np.zeros((H,W),'uint8')
oil=rubber.copy()
marks=rubber.copy()
def line(layer,pts,c,w):
    cv2.polylines(layer,[np.array([pt(x,y) for x,y in pts],np.int32)],False,int(c),int(w),lineType=cv2.LINE_AA)
# Paired wheel tracks are routed around the machines, with a turning radius and intermittent pickup.
def lane(p):
    p=np.array(p,'f')
    q=np.linspace(0,1,340)[:,None]
    xy=(1-q)**3*p[0]+3*q*(1-q)**2*p[1]+3*q*q*(1-q)*p[2]+q**3*p[3]
    diff=np.gradient(xy,axis=0)
    n=np.stack([-diff[:,1],diff[:,0]],axis=1)
    n/=np.linalg.norm(n,axis=1)[:,None]
    for s in [-1,1]:
        for d in (-3.6,-1.8,.2,3.5):
            path=xy+n*(s*36+d)
            for j in range(0,330,5):
                if rng.random()<.16:continue
                line(rubber,path[j:j+7],rng.integers(36,99),rng.choice([1,2,3]))
            for i in range(3):
                k=rng.integers(25,300)
                line(rubber,path[k:k+rng.integers(3,12)],rng.integers(65,160),2)
for path in [
 [(275,-1920),(259,-1408),(-210,-1260),(-225,-788)],
 [(-228,-797),(-243,-101),(-216,1446),(-349,1488)],
 [(369,-1911),(416,-1010),(205,-1343),(201,-588)],
 [(194,-605),(176,344),(314,1042),(-248,1344)],
 [(-88,1631),(-96,1383),(-442,1150),(-468,1015)],
 [(-244,714),(-215,327),(-394,515),(-455,302)]]:
    lane(path)
for z in range(170):
    x=rng.uniform(-468,439);y=rng.uniform(-1700,1650)
    a=rng.uniform(0,6.28);r=rng.uniform(6,55)
    dx,dy=math.cos(a),math.sin(a)
    for k in range(rng.integers(1,6)):
        b=rng.uniform(-4,4)
        line(rubber,[(x+b*dy,y-b*dx),(x+b*dy+dx*r,y-b*dx+dy*r)],rng.integers(38,148),1)
for y0 in [-1100,-400,300,1000]:
    for _ in range(34):
        x=-589+rng.normal(9,52);y=y0+rng.normal(0,58)
        for _ in range(8):
            a,b=rng.uniform(1,6),rng.uniform(1,4)
            cv2.ellipse(oil,pt(x+rng.normal(0,5),y+rng.normal(0,4)),(int(a),int(b)),rng.uniform(0,360),0,360,int(rng.integers(50,202)),-1,cv2.LINE_AA)
    for _ in range(230):
        x=-505+rng.normal(0,43);y=y0+rng.normal(0,60)
        cv2.circle(marks,pt(x,y),int(rng.choice([1,1,1,2,3,4])),int(rng.integers(80,225)),-1,cv2.LINE_AA)
# Fine settlement joints and occasional forks. Steer away from a regular grid.
for i in range(31):
    x=rng.uniform(-970,960);y=rng.uniform(-1699,1670)
    a=rng.uniform(0,6.28)
    path=[(x,y)]
    for j in range(rng.integers(7,24)):
        b=a+rng.normal(0,.62);length=rng.uniform(2.,9.)
        x+=math.cos(b)*length;y+=math.sin(b)*length
        path.append((x,y))
        if j%7==6:line(rubber,[(x,y),(x-3,y+6),(x-1,y+8),(x-5,y+16)],104,1)
    line(rubber,path,rng.integers(70,167),1)
rubber=cv2.addWeighted(rubber,.66,cv2.GaussianBlur(rubber,(9,9),1.9),.52,0.)
oil=cv2.addWeighted(oil,.74,cv2.GaussianBlur(oil,(21,21),4),.34,0.)
cv2.imwrite(str(out/'T_Traffic.png'),cv2.merge((marks,oil,rubber)))

