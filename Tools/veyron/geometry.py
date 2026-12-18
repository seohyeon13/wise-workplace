"""Surface construction for the G1 coupe. Author dimensions in cm from the nose, right, up."""
from contextlib import contextmanager
from pathlib import Path
from dataclasses import dataclass
import numpy as np
from numpy import sin, cos, pi, sqrt, clip
from scipy.interpolate import CubicSpline, PchipInterpolator
from scipy.spatial.transform import Rotation

ROOT=Path(__file__).resolve().parents[2]
ART=ROOT/'SourceArt/Field/Veyron'
QA=ROOT/'Saved/CarReview'
DATA=ROOT/'Content/FieldData'
X,Y,Z=np.eye(3)
FRONT,REAR=92.9,363.9
LENGTH=446.2
SIDE=(-1,1)
AXLES=((FRONT,85.7,34.0,26.5),(REAR,80.85,35.5,36.5))
def xy(x,y):return np.stack(np.broadcast_arrays(x,y),axis=-1)
def V(x,y,z):return np.stack(np.broadcast_arrays(x,y,z),axis=-1)
def dot(a,b):return (a*b).sum(-1)
def unit(v):return v/np.maximum(1e-9,np.linalg.norm(v,axis=-1,keepdims=True))
def line(n,left=0.,right=1.):return np.linspace(left,right,n+1)
def circle(n=32):return np.arange(n)*(pi*2/n)
def grid(a,b):
    return np.meshgrid(line(a) if np.ndim(a)==0 else a,line(b) if np.ndim(b)==0 else b,indexing='ij')
def mix(a,b,t):return a+(b-a)*t
def ease(t):
    t=clip(t,0.,1.)
    return t*t*(3-2*t)
def spow(x,n):return np.sign(x)*np.abs(x)**n
def arc(a,b,count=12):return np.linspace(np.deg2rad(a),np.deg2rad(b),count+1)
def cubic(rows,smooth=True):
    tab=np.array(rows,float)
    return (CubicSpline if smooth else PchipInterpolator)(tab[:,0],tab[:,1:] if tab.shape[1]>2 else tab[:,1])
def curve(pts,n=18,closed=False):
    a=np.asarray(pts,float)
    if closed:a=np.vstack((a,a[0]))
    t=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(a,axis=0),axis=1))]
    return CubicSpline(t,a,bc_type='periodic' if closed else 'natural')(np.linspace(0,t[-1],n+int(not closed)))
def superoval(half1,half2,pow=.5,n=48,angle=0.):
    a=circle(n)+angle
    return xy(half1*spow(cos(a),pow),half2*spow(sin(a),pow))
def turn(axis,radians):return Rotation.from_rotvec(np.asarray(axis)*radians).as_matrix()
def side(i):return 'L' if i<0 else 'R'
def planar(points):return unit(np.cross(points[1]-points[0],points[2]-points[0]))
def ortho(axis):
    a=unit(np.array(axis,float))
    u=unit(np.cross(a,np.eye(3)[np.argmin(abs(a))]))
    return u,np.cross(a,u)
def perimeter(a,b,total=0):
    return np.concatenate([s[:-1] for s in (a,b)]) if total else np.concatenate([a[:-1],b])
def serial(s):
    p=np.asarray(s)
    return np.r_[0.,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]

# sRGB, metallic, perceptual roughness, shader family. Per-vertex ambient visibility is baked later.
FINISH={
 'Black pearl':('171927',.46,.135,1),'Black inlay':('0c1016',.25,.21,1),
 'Blue graphite':('282d37',.38,.23,1),'Mirror':('e4e9ed',1.,.062,2),
 'Polished':('ced3df',.92,.145,2),'Machined':('bfc6cf',.9,.235,2),
 'Brushed alloy':('a7adb2',.78,.31,2),'Dark alloy':('424652',.83,.30,2),
 'Black chrome':('42444b',.9,.155,2),'Bronze':('bd8d53',.8,.24,2),
 'Gunmetal':('383d42',.7,.435,0),'Liner':('15161b',.025,.73,0),
 'Rubber':('19191c',.01,.61,0),'Seam':('060709',0.,.7,0),
 'Carbon':('21232a',.39,.29,3),'Honeycomb':('373b40',.5,.36,4),
 'Glass':('152631',.0,.085,5),'Lens':('ccdfed',0.,.07,6),
 'Leather':('25252a',0.,.43,7),'Suede':('191a20',0.,.78,7),
 'Stitch':('b8b7b9',.05,.53,0),'Instrument':('191b20',.1,.32,0),
 'Skin':('a8896c',0.,.6,7),'Ceramic':('57585a',.41,.49,8),
 'Tyre':('242425',.04,.59,9),'Sidewall':('1f1f20',.04,.55,10),
 'Red jewel':('c6090d',.21,.17,11),'Rear lamp':('dc0713',.3,.13,12),
 'Reverse':('b6bfcb',.48,.21,13),'Headlamp':('f5f8ea',.19,.12,14),
 'Amber':('ee600b',.12,.2,15),'Ice':('c8e1f3',.44,.24,16),
 'Badge':('c51117',.09,.19,17),'White enamel':('f5f4ec',.23,.18,0),
 'Occlusion':('171822',0.,.9,18),'Red stitch':('8b1515',0.,.57,7),
 'Belt':('242424',0.,.74,0),'Index':('f2efdc',0.,.36,19),
 'Indicator':('d54908',.21,.2,20),'Exhaust':('343337',.38,.39,0)}
@dataclass
class Patch:
    label:str
    group:str
    mat:str
    p:np.ndarray
    n:np.ndarray
    uv:np.ndarray
    tri:np.ndarray
    ao:np.ndarray

parts=[]
stack=[('Coach','Body')]
@contextmanager
def part(label,group=None):
    stack.append((group or stack[-1][0],label))
    try:yield
    finally:stack.pop()

def emit(mat,pos,tri,normals=None,uv=None,bright=1.,hint=None):
    assert mat in FINISH,mat
    p=np.asarray(pos,dtype='f').reshape(-1,3)
    faces=np.asarray(tri,dtype=np.int32).reshape(-1,3)
    v=p[faces]
    cross=np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0])
    keep=dot(cross,cross)>1.e-12
    faces=faces[keep]
    cross=cross[keep]
    if not len(faces):return
    if normals is None:
        n=np.zeros_like(p)
        for j in range(3):np.add.at(n,faces[:,j],unit(cross))
    else:n=np.broadcast_to(normals,np.shape(pos)).reshape(-1,3).astype('f')
    n=unit(n)
    if hint is not None:
        h=np.broadcast_to(hint,np.shape(pos)).reshape(-1,3)
        if dot(n,h).sum()<0:n=-n
    flip=dot(cross,n[faces].sum(1))<0
    faces[flip]=faces[flip,::-1]
    if uv is None:uv=p[:,[0,1]]
    uv=np.broadcast_to(np.asarray(uv).reshape(-1,2),(len(p),2)).astype('f')
    ao=np.broadcast_to(bright,np.shape(pos)[:-1]).reshape(-1).astype('f')
    assert np.all(np.isfinite(p)) and np.isfinite(n).all() and np.isfinite(uv).all(),stack[-1]
    parts.append(Patch(stack[-1][1],stack[-1][0],mat,p,n,uv,faces,ao))

def tangent(p,k,closed):
    return np.roll(p,-1,k)-np.roll(p,1,k) if closed else np.gradient(p,axis=k,edge_order=2 if p.shape[k]>2 else 1)

def skin(mat,p,hint=None,wrap=(False,False),normals=None,uv=None,bright=1.):
    p=np.asarray(p)
    rows,cols=p.shape[:2]
    if normals is None:
        a,b=[tangent(p,i,wrap[i]) for i in range(2)]
        normals=unit(np.cross(a,b))
    idx=np.arange(rows*cols).reshape(rows,cols)
    if wrap[0]:idx=np.vstack((idx,idx[0]))
    if wrap[1]:idx=np.column_stack((idx,idx[:,0]))
    a,b,c,d=idx[:-1,:-1],idx[1:,:-1],idx[1:,1:],idx[:-1,1:]
    tri=np.stack((a,b,c,a,c,d),axis=2).reshape(-1,3)
    emit(mat,p,tri,normals,uv,bright,hint)

def plate(mat,p,normal=None,bright=1.,uv=None):
    p=np.asarray(p)
    n=len(p)
    mids=np.vstack((p,p.mean(0)))
    if uv is not None:uv=np.vstack((uv,uv.mean(0)))
    emit(mat,mids,np.column_stack((np.full(n,n),np.arange(n),np.roll(np.arange(n),-1))),
         normals=normal,uv=uv,bright=bright)
def strip(mat,a,b,hint=None,closed=False,bright=1.):
    skin(mat,np.stack((a,b)),hint=hint,wrap=(False,closed),bright=bright)
def pipe(mat,points,r=.2,n=6,closed=False,bright=1.,axis=None):
    p=np.asarray(points,float)
    if len(p)<2:return
    d=unit(tangent(p,0,closed))
    if axis is None:axis=np.eye(3)[np.argmin(np.abs(d).max(0))]
    x=unit(np.cross(d,axis))
    bad=np.linalg.norm(x,axis=1)<.01
    if np.any(bad):
        for i in np.flatnonzero(bad):x[i]=ortho(d[i])[0]
    x*=np.cumprod(np.r_[1,np.where(dot(x[1:],x[:-1])<0,-1,1)])[:,None]
    y=np.cross(d,x)
    a=circle(n)
    off=x[:,None]*cos(a)[None,:,None]+y[:,None]*sin(a)[None,:,None]
    radii=np.broadcast_to(r,(len(p),))
    skin(mat,p[:,None]+radii[:,None,None]*off,normals=off,wrap=(closed,True),bright=bright)
def axis_profile(mat,origin,axis,profile,n=32,bright=1.,reverse=False,uvtype=None):
    origin=np.asarray(origin)
    axis=unit(np.asarray(axis,float))
    u,v=ortho(axis)
    prof=np.asarray(profile)
    a=line(n,0.,2*pi) if uvtype else circle(n)
    rings=u*cos(a)[:,None]+v*sin(a)[:,None]
    p=origin+prof[:,0,None,None]*axis+prof[:,1,None,None]*rings[None]
    normals=unit(np.cross(tangent(p,1,not uvtype),tangent(p,0,False)))
    if reverse:normals*=-1
    uv=None
    if uvtype=='wall':
        # Angular UVs run clockwise as seen from outside the wheel. Keep the
        # sidewall writing on one atlas row, outside the rim on both axle sizes.
        phase=.5 if axis[1]<0 else 1.
        radial=np.clip((prof[0,1]-prof[:,1,None])/3.15,0.,1.)
        uv=xy(phase-a[None,:]/(2*pi),29.06+3.925*radial)
    elif uvtype:
        uv=xy(a[None,:]/(2*pi),prof[:,0,None] if uvtype=='tread' else prof[:,1,None])
    skin(mat,p,normals=normals,wrap=(False,not uvtype),bright=bright,uv=uv)
def disk(mat,center,axis,radius,n=24,bright=1.):
    axis=unit(np.array(axis,float))
    u,v=ortho(axis)
    a=circle(n)
    plate(mat,center+radius*(cos(a)[:,None]*u+sin(a)[:,None]*v),axis,bright)
def barrel(mat,a,b,r,n=16,ends=True,bright=1.):
    a=np.asarray(a,float)
    b=np.asarray(b,float)
    d=unit(b-a)
    axis_profile(mat,a,d,[(0,r),(np.linalg.norm(b-a),r)],n,bright)
    if ends:
        disk(mat,a,-d,r,n,bright)
        disk(mat,b,d,r,n,bright)
def torus(mat,center,axis,r,w,n=32,m=6,bright=1.):
    u,v=ortho(axis)
    a=circle(n)
    pipe(mat,center+r*(cos(a)[:,None]*u+sin(a)[:,None]*v),w,m,True,bright,axis)
def ball(mat,center,r,n=20,m=10,orient=None,bright=1.,span=(-90,90)):
    u,v=grid(circle(n),arc(*span,m))
    d=V(cos(v)*cos(u),cos(v)*sin(u),sin(v))
    p=d*r
    normals=unit(d/r)
    if orient is not None:p,normals=p@orient.T,normals@orient.T
    skin(mat,p+center,normals=normals,wrap=(True,False),bright=bright)
def block(mat,center,size,bevel=0.,orient=None,bright=1.):
    half=np.asarray(size)*.5
    b=min(float(min(half))*.98,bevel)
    for i in range(3):
        j,k=(i+1)%3,(i+2)%3
        def seq(x):return np.array([-x,-x+b,x-b,x]) if b else np.array([-x,x])
        u,v=grid(seq(half[j]),seq(half[k]))
        for s in SIDE:
            p=np.empty(u.shape+(3,))
            p[...,i]=s*half[i]
            p[...,j]=u
            p[...,k]=v
            inner=clip(p,-half+b,half-b)
            n=unit(p-inner) if b else np.broadcast_to(np.eye(3)[i]*s,p.shape)
            if b:p=inner+n*b
            if orient is not None:p,n=p@orient.T,n@orient.T
            skin(mat,p+center,normals=n,bright=bright)
def rim(mat,edge,axis,thick,depth,n=7,bright=1.):
    edge=np.asarray(edge)
    pipe(mat,edge,thick,n,True,bright,axis=axis)
    if depth:strip(mat,edge,edge-axis*depth,closed=True,bright=bright*.66)

def pack():
    offsets=np.cumsum([0]+[len(f.p) for f in parts])
    p=np.vstack([e.p for e in parts])
    n=np.vstack([e.n for e in parts])
    tri=np.vstack([e.tri+o for e,o in zip(parts,offsets)])
    uv=np.vstack([e.uv for e in parts])
    ao=np.concatenate([e.ao for e in parts])
    names=list(FINISH)
    ids=np.repeat([names.index(e.mat) for e in parts],np.diff(offsets))
    return p,n,uv,ao,ids,tri
