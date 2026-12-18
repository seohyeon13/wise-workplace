"""Small production geometry library, dimensions in centimetres in the UE floor frame.
UV0, UV1, UV2 hold linear paint and physical finish, or print coordinates for the label subset.
All transforms stay rigid. One localized mesh per machine or fixture, two material sections at most.
"""
from flow_layout import *
import numpy as np
from math import sin,cos,pi,sqrt
from contextlib import contextmanager
from functools import lru_cache
palette={
'cast':(.365,.404,.378,.10,.43),'ivory':(.605,.571,.482,.085,.38),
'ice':(.49,.594,.611,.09,.396),'ocean':(.026,.142,.226,.15,.394),
'teal':(.025,.217,.18,.135,.387),'sage':(.234,.31,.175,.12,.39),
'green':(.018,.142,.08,.11,.41),'bronze':(.32,.16,.052,.68,.35),
'orange':(.711,.092,.019,.1,.385),'rust':(.385,.048,.012,.1,.47),
'amber':(.775,.35,.012,.084,.381),'lemon':(.774,.514,.024,.06,.39),
'red':(.452,.019,.008,.08,.36),'signal':(.765,.018,.006,.01,.27),
'blue':(.016,.056,.148,.105,.42),'slate':(.065,.098,.123,.133,.43),
'frame':(.042,.05,.054,.27,.445),'rubber':(.012,.014,.013,.014,.66),
'wire':(.011,.012,.014,.014,.416),'void':(.004,.006,.007,.01,.74),
'tool':(.143,.153,.151,.73,.356),'steel':(.263,.283,.287,.766,.299),
'nickel':(.445,.459,.448,.824,.226),'chrome':(.622,.642,.646,.899,.183),
'zinc':(.417,.435,.439,.657,.368),'sheet':(.368,.37,.378,.759,.395),
'poly':(.128,.152,.165,.022,.388),'emerald':(.018,.471,.146,.02,.213),
'pvc':(.768,.708,.556,.02,.56),'stock':(.342,.184,.072,.02,.69),
'stock2':(.462,.272,.126,.019,.67),'tape':(.634,.412,.184,.02,.32),
'paper':(.676,.669,.59,.013,.681),'label':(.805,.796,.728,.009,.57),
'wood':(.358,.216,.102,.02,.648),'wood2':(.272,.121,.035,.02,.605),
'ram':(.025,.077,.228,.101,.353),'hose':(.035,.147,.27,.01,.295),
'gray':(.294,.317,.314,.15,.422),'drum':(.032,.13,.304,.076,.385),
'crate':(.017,.166,.187,.023,.355),'cherry':(.36,.014,.019,.04,.39),
'light':(.817,.809,.763,.02,.24),'glass':(.046,.107,.129,.54,.155),
'abs':(.028,.035,.041,.017,.367),'fold':(.307,.169,.076,.01,.701),
'copper':(.411,.159,.041,.68,.363),'stone':(.073,.074,.08,.21,.318)}
# Atlas index, 4 x 12 on a square map, half-height cards packed with gutters.
cards=['Spool','Caution','Stamp05','Gauge','Part','Quality','Stamp06','Electrical','Lot','Steel',
       'Status','Program','Release','Shipment','Tooling','QC','Assembly','Stock','Press','Pallet',
       'Dies','Oil','Return','Packing','ZoneA','ZoneB','ZoneC','ZoneD','Dispatch','Receive','Table','Red',
       'Lift','Stack','Kit','Dial','Way','Scale','Orange','Coil','Wrap','Manual','Room','StampData',
       'Socket','Board','Tag','Hold']
def unit(a):return a/max(1e-12,np.linalg.norm(a))
def rot(angle,axis=2):
    t=angle*pi/180;r=np.eye(3)
    i=(axis+1)%3;j=(i+1)%3
    r[i,i]=r[j,j]=cos(t);r[i,j]=-sin(t);r[j,i]=sin(t)
    return r
origin=np.zeros(3);basis=np.eye(3)
@contextmanager
def local(p,angle=0,axis=2):
    global origin,basis
    o,b=origin,basis
    origin=o+b@p;basis=b@rot(angle,axis)
    try:yield
    finally:origin,basis=o,b
@lru_cache(None)
def grids(r,c):
    k=np.arange(r*c,dtype='i').reshape(r,c)
    return np.stack([k[:-1,:-1],k[:-1,1:],k[1:,1:],k[1:,:-1]],axis=-1).reshape(-1,4)
def add(mat,points,faces,smooth=False,uv=None):
    p=np.asarray(points,'f').reshape(-1,3)@basis.T+origin
    fs=np.asarray(faces,'i').reshape(-1,4)
    color=palette[mat] if type(mat)==str else mat
    cols=np.broadcast_to(np.array(color,'f'),(len(p),5)).copy()
    if uv is not None:cols[:,:2]=np.asarray(uv,'f').reshape(-1,2)
    parts.append((p.astype('f'),fs,cols,uv is not None,smooth))
def skin(mat,p,smooth=False,uv=None):
    a=np.asarray(p,'f')
    add(mat,a,grids(*a.shape[:2]),smooth,uv)
def face(mat,v):
    add(mat,v,[[0,1,2,3]])
def box(m,p,d,b=0,step=999.):
    # Edges use three flat-normal strips. Broad faces get extra vertices for soft contact shadows.
    h=np.array(d)*.5
    if min(h)<=0:raise ValueError((m,p,d))
    b=min(b,.87*min(h))
    if b==0 and step>=max(d):
        v=unit_cube*h+p
        add(m,v,cube_q)
        return
    for a in range(3):
        i=(a+1)%3;j=(i+1)%3
        def spans(k):
            e=h[k]-b
            return np.linspace(-e,e,max(2,math.ceil(2*e/step)+1))
        x,y=np.meshgrid(spans(i),spans(j))
        for s in [-1,1]:
            q=np.empty((*x.shape,3));q[:,:,a]=s*h[a];q[:,:,i]=x*s;q[:,:,j]=y
            skin(m,q+p)
    if not b:return
    # Constant width chamfer. Split long strips where the panel is tessellated.
    for a in range(3):
        i=(a+1)%3;j=(i+1)%3
        for s,t in [(-1,-1),(-1,1),(1,-1),(1,1)]:
            e=spans(a)
            q=np.zeros((len(e),2,3))
            q[:,:,a]=e[:,None]
            q[:,0,i]=s*h[i];q[:,0,j]=t*(h[j]-b)
            q[:,1,i]=s*(h[i]-b);q[:,1,j]=t*h[j]
            if s*t<0:q=q[:,::-1]
            skin(m,q+p)
    for side in corners:
        v=side*(h-b+np.eye(3)*b)+p
        if np.prod(side)<0:v=v[::-1]
        # Nondegenerate fourth corner lies halfway on the final edge.
        face(m,[v[0],v[1],v[2],(v[0]+v[2])*.5])
corners=np.asarray(list(itertools.product([-1,1],repeat=3)))
unit_cube=[];cube_q=[]
for k in range(3):
    i=(k+1)%3;j=(i+1)%3
    for s in (-1,1):
        q=np.empty((4,3))
        q[:,k]=s;q[:,i]=np.array([-1,1,1,-1])*s;q[:,j]=[-1,-1,1,1]
        cube_q.append(np.arange(4)+len(unit_cube))
        unit_cube.extend(q)
unit_cube=np.array(unit_cube);cube_q=np.array(cube_q)
def B(m,x,y,z,w,d,h,b=0,step=999):box(m,(x,y,z),(w,d,h),b,step)
def tube(m,a,b,r,n=12,r2=None,cap=True,smooth=None):
    """Tapered or straight sections with separate cap normals."""
    a=np.asarray(a);b=np.asarray(b)
    axis=unit(b-a)
    if np.linalg.norm(axis)<.1:raise ValueError((m,a,b))
    u=unit(np.cross(axis,[0,0,1] if abs(axis[2])<.9 else [1,0,0]));v=np.cross(axis,u)
    theta=np.linspace(0,pi*2,n+1)[:,None]
    rim=u*np.cos(theta)+v*np.sin(theta)
    r2=r if r2 is None else r2
    skin(m,[a+rim*r,b+rim*r2],n>=9 if smooth is None else smooth)
    if cap:
        for p,scale,s in [(a,r,-1),(b,r2,1)]:
            rim0=rim[::s]*scale
            skin(m,[p+rim0,p+rim0*.0003])
def X(m,x,y,z,l,r,n=12,**kw):tube(m,(x-l/2,y,z),(x+l/2,y,z),r,n,**kw)
def Y(m,x,y,z,l,r,n=12,**kw):tube(m,(x,y-l/2,z),(x,y+l/2,z),r,n,**kw)
def Z(m,x,y,z,l,r,n=12,**kw):tube(m,(x,y,z-l/2),(x,y,z+l/2),r,n,**kw)
def ring(m,p,low,high,length,axis=0,n=32,angle=360,start=0):
    a=np.eye(3)[axis];u=np.eye(3)[(axis+1)%3];v=np.eye(3)[(axis+2)%3]
    theta=np.linspace(start*pi/180,(angle+start)*pi/180,n+1)[:,None]
    rim=u*np.cos(theta)+v*np.sin(theta)
    lo=p-a*length*.5;hi=p+a*length*.5
    skin(m,[lo+rim*high,hi+rim*high],True)
    skin(m,[hi+rim*low,lo+rim*low],True)
    skin(m,[hi+rim*high,hi+rim*low])
    skin(m,[lo+rim*low,lo+rim*high])
def hose(m,pts,r,n=8,closed=False):
    pts=np.array(pts,float)
    tang=np.diff(pts,axis=0)
    tang=np.array([unit(x) for x in tang])
    begin=unit(tang[0]+tang[-1]) if closed else tang[0]
    end=begin if closed else tang[-1]
    directions=np.vstack((begin,tang[1:]+tang[:-1],end))
    theta=np.linspace(0,pi*2,n+1)[:,None]
    u=np.cross(begin,[0,0,1] if abs(begin[2])<.89 else [1,0,0])
    q=[]
    for a,d in zip(pts,directions):
        d=unit(d);v=unit(np.cross(d,u));u=np.cross(v,d)
        q.append(a+r*(u*np.cos(theta)+v*np.sin(theta)))
    skin(m,q,True)
def arc(m,p,r,t,axis=0,n=32,count=6,start=0,end=360):
    u=np.eye(3)[(axis+1)%3];v=np.eye(3)[(axis+2)%3]
    theta=np.linspace(start*pi/180,end*pi/180,n+1)[:,None]
    hose(m,np.asarray(p)+r*(u*np.cos(theta)+v*np.sin(theta)),t,count,end-start==360)
def cord(m,pts,r=.72,n=6,samples=19):
    t=np.linspace(0,1,samples)[:,None]
    q=np.asarray(pts)
    for _ in range(len(pts)-1):
        q=np.asarray([a*(1-t)+b*t for a,b in zip(q,q[1:])])
    hose(m,q[0],r,n)
def ink(card,x,y,z,w,h,side='W'):
    # Signed outward normals. Horizontal direction is screen-right when facing the label.
    u={'E':(0,-1,0),'W':(0,1,0),'N':(1,0,0),'S':(-1,0,0),'U':(1,0,0)}[side]
    v=(0,0,1) if side!='U' else (0,-1,0)
    a=np.array(u)*w/2;b=np.array(v)*h/2;o=np.array([x,y,z])
    i=cards.index(card)
    u0=(i%4+.014)/4;u1=(i%4+.986)/4
    v0=1-(i//4+.966)/12;v1=1-(i//4+.034)/12
    add('paper',[o-a-b,o-a+b,o+a+b,o+a-b],[[0,1,2,3]],uv=[(u0,v0),(u0,v1),(u1,v1),(u1,v0)])
def bolt(x,y,z,r=1,axis=0,side=-1):
    o=np.array([x,y,z])
    d=np.eye(3)[axis]*r*side
    tube('tool',o,o+d*.27,r*1.42,9)
    tube('zinc',o+d*.26,o+d*1.02,r,6)
def foot(x,y,z=0,r=4):
    Z('rubber',x,y,z+.9,1.8,r,12);Z('tool',x,y,z+2.05,.9,r*.92,9)
    Z('nickel',x,y,z+4,5,r*.32,9);Z('zinc',x,y,z+5.1,1.44,r*.62,6)
def begin(name,title,mode='box',zone='press'):
    global parts,identity
    assert not parts
    identity=(name,title,mode,zone)
    parts=[]
    groups.clear()
parts=[];report={}
groups={}
def actuator(name='fixed'):
    """Start an optional rigid group. Retain the original face order for the wear maps."""
    groups[len(parts)]=name
def end():
    global parts
    name,title,mode,zone=identity
    p=np.vstack([v[0] for v in parts])
    st=np.cumsum([0]+[len(v[0]) for v in parts[:-1]])
    q=np.vstack([v[1]+i for i,v in zip(st,parts)])
    a=np.vstack([v[2] for v in parts])
    ids=np.repeat([int(v[3]) for v in parts],[len(v[1]) for v in parts]).astype('i')
    sm=np.repeat([v[4] for v in parts],[len(v[1]) for v in parts])
    assert len(q)==len(ids) and p.shape[0]==a.shape[0] and np.isfinite(p).all()
    mn=p.min(axis=0);mx=p.max(axis=0)
    org=np.rint((mn+mx)*.5);org[2]=0
    artname='SM_Flow_'+name
    np.savez(cache/(artname+'.npz'),p=p,q=q.astype('i'),a=a,ids=ids,sm=sm)
    if name in report:raise ValueError(name)
    report[name]=dict(title=title,mesh=artname,zone=zone,physics=mode,pos=org.tolist(),bounds=np.stack((mn,mx)).round(3).tolist(),sections=int(max(ids)+1),quads=len(q))
    print(name,len(q),'quads',flush=True)
    parts=[]

