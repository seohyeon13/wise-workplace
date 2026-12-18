"""SF manufacturing campus. All procedures use the floor's UE centimetre frame."""
import json,math,sys,os
from contextlib import contextmanager
from pathlib import Path
import numpy as np
import flow_geo as g
from flow_geo import local,box,B,X,Y,Z,tube,arc,cord,hose,ring,skin,face,bolt,rot,palette
from math import sin,cos,pi,radians,sqrt
from campus_atlas import index,atlas_rect
ROOT=Path(__file__).resolve().parents[1]
ART=ROOT/'SourceArt/Press/Campus'
CACHE=ROOT/'Saved/FlowData/Campus'
for p in (ART,CACHE):p.mkdir(parents=True,exist_ok=True)
def read(p):return json.loads(p.read_text('utf8'))
def write(p,data):p.write_text(json.dumps(data,ensure_ascii=False,indent=1),'utf8')
def lerp(m,u,t):
    a=palette[m] if isinstance(m,str) else m
    b=palette[u] if isinstance(u,str) else u
    return tuple(x*(1-t)+t*y for x,y in zip(a,b))
def tint(m,s):
    a=palette[m] if isinstance(m,str) else m
    return tuple(min(1.,x*s) for x in a[:3])+tuple(a[3:])

# The last value selects the shader for nonstandard materials at export.
palette.update(
    bay=(.044,.139,.228,.18,.392), baydark=(.025,.076,.121,.19,.415),
    mint=(.014,.204,.212,.11,.35),sea=(.011,.353,.361,.09,.37),
    cargo=(.76,.268,.038,.11,.39),saffron=(.937,.492,.013,.045,.37),
    slat=(.429,.497,.545,.156,.487),ash=(.292,.365,.408,.17,.435),
    frost=(.692,.738,.762,.079,.458),plaster=(.588,.578,.528,.02,.692),
    cladding=(.568,.636,.674,.141,.425),shadow=(.016,.022,.028,.26,.577),
    dark=(.037,.057,.075,.23,.395),rail=(.134,.175,.214,.396,.402),
    motor=(.038,.083,.102,.5,.36),chrome2=(.518,.534,.538,.68,.274),
    grayz=(.37,.411,.435,.17,.57),sand=(.568,.484,.355,.013,.66),
    cement=(.354,.356,.345,.013,.785),walk=(.451,.431,.385,.011,.754),
    chalk=(.803,.829,.801,.013,.609),street=(.797,.463,.038,.02,.56),
    path=(.024,.239,.158,.011,.631),pathblue=(.033,.157,.281,.03,.558),
    stem=(.109,.067,.037,.01,.88),bark=(.085,.054,.036,.017,.828),
    sod=(.081,.156,.036,.016,.936),beech=(.155,.265,.040,.011,.86),
    ivy=(.03,.108,.026,.01,.85),lime=(.172,.308,.049,.012,.886),
    soil=(.107,.082,.046,.02,.95),brick=(.228,.083,.039,.02,.674),
    tap=(.617,.61,.538,.17,.385),fir=(.024,.086,.051,.016,.819),
    pale=(.609,.72,.829,.12,.353),alu=(.354,.421,.453,.736,.356),
    shutter=(.376,.434,.46,.3,.457),brass=(.392,.225,.045,.55,.38),
    amberGlass=(.112,.075,.051,.28,1.41),blueGlass=(.022,.08,.13,.36,1.32),
    marineGlass=(.02,.072,.082,.31,1.25),nightGlass=(.009,.019,.032,.28,1.38),
    carGlass=(.014,.032,.045,.135,1.22),coolGlass=(.101,.168,.187,.31,1.46),
    day=(.95,1.,.956,0.,2.7),tail=(.974,.016,.006,0.,2.2),
    orangeGlow=(1.,.34,.01,0.,2.4),greenGlow=(.04,.845,.373,0.,2.35),
    yellowGlow=(.94,.79,.432,0.,2.67),
    road=(.078,.087,.098,0.,3.66),slab=(.293,.307,.297,.2,3.81),
    paved=(.376,.366,.341,.4,3.64),lawn=(.113,.194,.052,.6,3.81),
    greenLane=(.021,.21,.138,.8,3.61),tar=(.046,.053,.062,.03,3.79),
    print_=(.5,.5,.5,.02,4.62),sky_=(.5,.5,.5,.0,5.62),
    mask_=(.5,.5,.5,.0,6.89),horizon_=(.5,.5,.5,.0,7.8),
    chain_=(.5,.5,.5,.0,8.7),plan_=(.5,.5,.5,.0,9.5),clear_=(.052,.144,.157,.0,10.27),
)
SLOTS=['YardPaint','YardGlass','YardLamp','YardPaving','YardPrint','YardSky','YardLeaf','YardRange','YardNet','YardPlan','YardPane']
SITE=(-9070.,-8240.,9070.,7240.)
GATE=[607.,4990.,91.]
scope={}
db={}
def begin(rev):
    global db
    scope.clear()
    db.clear()
    db.update(name='세이프팩토리 산업단지',revision=rev,plot=SITE,road=dict(x=2430,y=[-4730,3460],width=780),
            area=(SITE[2]-SITE[0])*(SITE[3]-SITE[1])/10000,entry=GATE,objects={},meshes={},routes={},doors={},assets={})
    return db

@contextmanager
def layer(name,physics='solid',casts=True,group='Site',ao=True,at=None,dist=0,mesh=None):
    if g.parts or scope:raise RuntimeError(('overlap',name,scope))
    assert physics in ('solid','floor','none')
    scope.update(name=name)
    try:
        yield
        if not g.parts:raise RuntimeError('empty '+name)
        stage(name,physics,casts,group,ao,at,dist,mesh)
    finally:
        g.parts=[];scope.clear()

def merge():
    p=np.vstack([v[0] for v in g.parts])
    start=np.cumsum([0]+[len(v[0]) for v in g.parts[:-1]])
    q=np.vstack([v[1]+i for i,v in zip(start,g.parts)]).astype('i')
    c=np.vstack([v[2] for v in g.parts])
    keys=np.repeat([int(v[2][0,4]) for v in g.parts],[len(v[1]) for v in g.parts])
    sm=np.repeat([v[4] for v in g.parts],[len(v[1]) for v in g.parts])
    assert np.isfinite(p).all() and np.isfinite(c).all()
    uv=np.zeros((len(c),2),'f')
    textured=(c[:,4]>=4) & ((c[:,4]<7)|((c[:,4]>=8)&(c[:,4]<10)))
    uv[textured]=c[textured,:2]
    c[textured,:3]=.8
    c[:,4]%=1
    faceIds,ids=np.unique(keys,return_inverse=True)
    slots=[SLOTS[j] for j in faceIds]
    attr=np.column_stack([c[:,:3],np.ones(len(c),'f'),c[:,3:]])
    return dict(p=p,q=q,ids=ids.reshape(-1).astype('i'),sm=sm,slots=np.asarray(slots),a=attr,uv=uv,keys=keys.astype('u1'))
def stage(name,physics,casts,group,ao,at,dist,mesh):
    data=merge()
    p=data['p']
    lo,hi=p.min(0),p.max(0)
    origin=np.array(at if at is not None else [*np.round(((lo+hi)*.5)[:2]),0.],'f')
    data['p']=p-origin
    rev=REVISION_OVERRIDES.get(name,db['revision'])
    mesh=mesh or 'SM_Park_'+name+'_'+rev
    if mesh in db['meshes']:raise RuntimeError(mesh)
    np.savez(CACHE/(mesh+'.raw.npz'),**data)
    db['meshes'][mesh]=dict(slots=data['slots'].tolist(),ao=ao,vertices=len(p),quads=len(data['q']),pivot=origin.tolist(),
                           localBounds=np.stack([lo-origin,hi-origin]).astype(float).round(3).tolist())
    if name in db['objects']:raise RuntimeError(name)
    db['objects'][name]=dict(mesh=mesh,group=group,at=origin.tolist(),physics=physics,cast=casts,distance=dist,
                            yaw=0,scale=[1.,1.,1.])
    return name

REVISION_OVERRIDES={k:'Y02' for k in ['A1East','A1West','D1East','B1Hall','B1Trusses','D2Distribution']}

def instance(name,src,xyz,yaw=0.,s=1.):
    assert name not in db['objects']
    a=[float(s)]*3 if np.isscalar(s) else list(map(float,s))
    db['objects'][name]=dict(db['objects'][src],at=list(map(float,xyz)),scale=a,yaw=float(yaw))
def at(name,xyz,yaw=0.,s=1.):
    ob=db['objects'][name]
    ob.update(at=list(map(float,xyz)),yaw=float(yaw),scale=[float(s)]*3 if np.isscalar(s) else list(map(float,s)))
def line(m,a,b,w,z=.52,h=.2):
    x,y=a;dx=b[0]-x;dy=b[1]-y
    le=math.hypot(dx,dy)
    if le<=.1:return
    with local([x,y,z],math.degrees(math.atan2(dy,dx))):
        B(m,.5*le,0,0,le,w,h)
def path_line(m,pts,w,z=.52,h=.2):
    for a,b in zip(pts,pts[1:]):line(m,a,b,w,z,h)
def patch(m,points,uv):
    g.add(m,points,[[0,1,2,3]],uv=uv)
def flat(m,x0,y0,x1,y1,z):
    assert x1>x0 and y1>y0,(x0,y0,x1,y1)
    face(m,[(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)])
def badge(key,x,y,z,w,h,yaw=90.,metal='dark',thick=3.4,outset=.156):
    with local([x,y,z],yaw):
        if thick:
            B(metal,0,0,0,thick,w+1.,h+1.)
        print_face(key,thick*.5+outset,0,0,w,h)
def print_face(key,x,y,z,w,h):
    # The origin is the middle of the sign. Viewed head on, screen right is local -Y.
    u0,v0,u1,v1=atlas_rect(key)
    patch('print_',[(x,y+w*.5,z-h*.5),(x,y+w*.5,z+h*.5),(x,y-w*.5,z+h*.5),(x,y-w*.5,z-h*.5)],
          [(u0,v1),(u0,v0),(u1,v0),(u1,v1)])
def pavement_text(key,x,y,z,w,h,yaw=0):
    u0,v0,u1,v1=atlas_rect(key)
    with local([x,y,z],yaw):
        patch('print_',[(-w/2,h/2,0),(-w/2,-h/2,0),(w/2,-h/2,0),(w/2,h/2,0)],[(u0,v1),(u0,v0),(u1,v0),(u1,v1)])
def stand(key,x,y,z,w,h,yaw=90.,m='dark',poles=2):
    with local([x,y,0],yaw):
        for s in ((-1,1) if poles==2 else (0,)):
            Z('zinc',0,s*w*.38,z/2,z,4.7,10)
            Z(m,0,s*w*.38,13.,26.,7.,9)
            B('rail',0,s*w*.38,2.7,23.,23.,5.4)
        badge(key,8,0,z,w,h,0,m,6.)
def bollard(x,y,h=85.,r=7.,m='saffron'):
    Z('dark',x,y,4.,8.,r+3.,10)
    Z(m,x,y,h/2,h,r,12)
    for hh in [.31,.81]:Z('shadow',x,y,hh*h,h*.15,r+.18,12)
    Z('chalk',x,y,.91*h,3.3,r+.12,12)
    Z(m,x,y,h+1.4,3.,r,12,r2=r*.61)
def postrail(a,b,h=100,m='saffron',gap=167):
    x,y=a;dx=b[0]-x;dy=b[1]-y
    le=math.hypot(dx,dy)
    if le<14:return
    with local([x,y,0],math.degrees(math.atan2(dy,dx))):
        for v in np.linspace(0,le,max(2,math.ceil(le/gap)+1)):
            B('rail',v,0,3,15.,15.,6.)
            Z('dark',v,0,h/2,h,3.9,8)
            Z(m,v,0,h*.8,h*.19,4.1,8)
            Z('rail',v,0,h+2,4.,4.5,8)
        for z in (.53*h,.963*h):X(m,le/2,0,z,le,3.05,8)
def arrow(x,y,yaw=0,size=1.,m='chalk',z=.61):
    with local([x,y,z],yaw):
        flat(m,-76*size,-7*size,23*size,7*size,0)
        for k in (1,-1):
            q=[(23.,-29.),(49.,-14.5),(75.,0.),(23.,0.)]
            face(m,[(a*size,b*size*k,0.) for a,b in q[::k]])
def transform_box(m,x0,y0,x1,y1,z0,z1,b=0):
    B(m,(x0+x1)/2.,(y0+y1)/2.,(z0+z1)/2.,x1-x0,y1-y0,z1-z0,b)
