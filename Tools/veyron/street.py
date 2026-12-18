"""Street-level civil works and the shipyard perimeter. Units in centimetres.

The renderer batches by finish, not by object. Only tangible roadside
obstacles have collision. Paint, bolts, cables and the skyline never block
a vehicle. The surface UVs share their world coordinates with street_surface.
"""
import json
from collections import defaultdict
import math
import numpy as np
from .district import row
from .geometry import DATA,unit
from .street_surface import (UTILITY,LAMPS,COVERS,DRAINS,APRON,SECTIONS,
                             X0,Y0,X1,Y1,road_uv,tile_uv,plants)
from math import sin,cos,pi
Z=-3.53
TOP=10.
BLUE=(.052,.192,.285)
STEEL=(.55,.63,.69)
BRONZE=(.463,.314,.195)
DARK=(.086,.127,.145)
BLACK=(.022,.028,.034)
YELLOW=(2.54,1.27,.089)
WHITE=(1.65,1.67,1.69)
RED=(1.93,.092,.04)
GREEN=(.061,.361,.287)

def roadside_plants(doc):
    """Append to existing HISM groups. Repeating the export is idempotent."""
    out=[]
    for species,item in plants():
        x,y=item[:2]
        far=species in ('Plane','Lime','Fir','Elm') and (y>=17000. or abs(x)>12100.)
        cull=4350 if species=='Fescue' else 10100 if species in ('Holly','Hazel') else (34200 if far and species!='Fir' else 25100)
        target=next(i for i in doc['grove'] if i['type']==species and i['cull']==cull)
        key=item[:2]
        if not any(abs(a[0]-key[0])<.09 and abs(a[1]-key[1])<.09 for a in target['plants']):
            target['plants'].append(item)
            out.append(key)
    return len(out)

def refresh():
    file=DATA/'Main.json'
    doc=json.loads(file.read_text('utf8'))
    n=roadside_plants(doc)
    if n:
        value=json.dumps(doc,ensure_ascii=False,separators=(',',':'),allow_nan=False)
        assert json.loads(value)==doc
        temp=file.with_suffix('.street-temp')
        temp.write_text(value,'utf8')
        temp.replace(file)
    print('Added',n,'roadside plants')

def norm(v):return v/max(.00001,np.linalg.norm(v))
class Set:
    def __init__(self):
        self.layers=defaultdict(list)
    def face(self,corners,tile='metal',color=(1.,1.,1.),mat=-.22,rough=.57,solid=False,uv=None,shade=None,tag=None):
        points=np.asarray(corners,'f')
        a,b=points[1]-points[0],points[3]-points[0]
        normal=np.cross(a,b)
        if np.dot(normal,normal)<.0001:return
        normal=norm(normal)
        if uv is None:uv=[tile_uv(tile,u,v) for u,v in ((0,0),(1,0),(1,1),(0,1))]
        if shade is None:shade=(1.,1.,1.,1.)
        pack=np.empty((4,15),'f')
        pack[:,:3]=points;pack[:,3:6]=normal;pack[:,6:8]=uv
        pack[:,8:11]=color;pack[:,11]=shade
        pack[:,12:]=[mat,rough,1.]
        self.layers[tag or ('Verge' if solid else 'Streetscape')].append(pack)
    def top(self,x,y,z,w,d,tile='metal',color=(1.,1.,1.),**kw):
        a,b=x-w*.5,x+w*.5
        p,q=y-d*.5,y+d*.5
        self.face([(a,p,z),(b,p,z),(b,q,z),(a,q,z)],tile,color,**kw)
    def panel(self,x,y,z,w,h,angle,tile='metal',color=(1.,1.,1.),**kw):
        t=math.radians(angle)
        a,b=sin(t)*w*.5,-cos(t)*w*.5
        self.face([(x-a,y-b,z+h),(x+a,y+b,z+h),(x+a,y+b,z),(x-a,y-b,z)],tile,color,**kw)
    def box(self,x,y,z,w,d,h,tile='metal',color=(1.,1.,1.),solid=False,mat=-.19,rough=.52,low=.67,tag=None,under=False):
        if min(w,d,h)<.02:return
        kw=dict(tile=tile,color=color,solid=solid,mat=mat,rough=rough,tag=tag)
        self.top(x,y,z+h,w,d,**kw)
        if under:
            a,b=x-w*.5,x+w*.5;p,q=y-d*.5,y+d*.5
            self.face([(a,p,z),(a,q,z),(b,q,z),(b,p,z)],shade=(low,)*4,**kw)
        for u,v,size,angle in [(w/2,0.,d,0.),(-w/2,0.,d,180.),(0.,-d/2,w,-90.),(0.,d/2,w,90.)]:
            self.panel(x+u,y+v,z,size,h,angle,shade=(1.,1.,low,low),**kw)
    def shaft(self,start,end,r,color=STEEL,r2=None,n=7,cap=True,tile='metal',solid=False,mat=-.31,rough=.48):
        p=np.asarray(start,'f');q=np.asarray(end,'f')
        v=norm(q-p)
        if not np.any(v):return
        ref=(0.,1.,0.) if abs(v[2])>.98 else (0.,0.,1.)
        u=norm(np.cross(ref,v));w=np.cross(v,u)
        t=np.arange(n+1)*2.*pi/n
        ring=u*np.cos(t[:,None])+w*np.sin(t[:,None])
        left=p+ring*r;right=q+ring*(r if r2 is None else r2)
        for j in range(n):
            self.face([left[j],left[j+1],right[j+1],right[j]],tile,color,mat,rough,solid)
            if cap:self.face([q,right[j],right[j+1],right[j+1]],tile,color,mat,rough,solid)
    def cylinder(self,x,y,z,r,h,*args,**kw):
        self.shaft((x,y,z),(x,y,z+h),r,*args,**kw)
    def cable(self,origin,end,sag=48.,radius=1.4,steps=11,color=BLACK):
        path=np.linspace(origin,end,steps+1)
        t=np.linspace(0.,1.,steps+1)
        path[:,2]-=4.*t*(1.-t)*sag
        # Two closed ribbons keep one-pixel wires stable against sky and trees.
        for a,b in zip(path,path[1:]):
            for v in (np.array([0.,0.,radius]),np.array([0.,radius,0.])):
                self.face([a-v,b-v,b+v,a+v],'metal',color,0.,.79)
                self.face([a+v,b+v,b-v,a-v],'metal',color,0.,.79)
    def rows(self):
        for tag,group in self.layers.items():
            if not group:continue
            assert len(group)*4<270000,tag
            yield row(tag,212,np.asarray(group,'f'))

def paving(b):
    # Coplanar paint used to alias against the base road. Markings now have
    # mip levels and are physically the same road surface the tyres rest on.
    left,right=X0+19.,X1-19.
    bottom,end=7256.,Y1-28.
    for x0,x1 in [(left,-9700.),(-9700.,-7730.),(-7730.,-5710.),(-5710.,-2640.),(-2640.,-580.),(-580.,580.),(580.,right)]:
        for y0,y1 in zip((bottom,8400.,9810.,11480.,12800.),(8400.,9810.,11480.,12800.,end)):
            corners=[(x0,y0,Z),(x1,y0,Z),(x1,y1,Z),(x0,y1,Z)]
            uv=[road_uv(x,y)for x,y,z in corners]
            b.face(corners,'yard',mat=1.,rough=.77,uv=uv,solid=True)
    for a,c in [(left,-585.),(585.,right)]:
        # Rain gutter, utilities, the walking surface and a planted buffer.
        m=.5*(a+c)
        w=c-a
        for x,y,w0,d,z,h,tile,col in [(m,7466.,w,397.,-5.,14.,'siding',(.85,.86,.85)),
                (m,7732.,w,221.,-6.,14.,'soil',(1.,1.,.98)),
                (m,7864.,w,38.,-5.,17.,'curb',(1.,1.,.92)),
                (m,8131.,w,497.,-5.,15.,'siding',(.95,1.,.97)),
                (m,8412.,w,57.,-5.,16.,'curb',(.83,.86,.83))]:
            blocks=max(1,round(w0/580.));length=w0/blocks
            for i in range(blocks):
                cx=x-w0*.5+length*(i+.5)
                b.box(cx,y,z,length-.42,d,h,tile,col,mat=.16,rough=.84,low=.36)
        blocks=max(1,round(w/117.));length=w/blocks
        for i in range(blocks):
            x=a+length*(i+.5)
            b.box(x,8433.,-5.,length-.82,21.,17.,'curb',(.97,.97,.89),mat=.22,rough=.79)
            b.top(x,8371.,11.58,length-.44,28.,'bricks',(1.41,1.14,.44),mat=.19,rough=.81)
    for a,c in SECTIONS:
        n=round((c-a)/510.);w=(c-a)/n
        for i in range(n):
            x=a+(i+.5)*w
            b.box(x,9910.,-4.,w-.4,206.,13.,'soil',(.96,1.03,1.),mat=.24,rough=.88)
            b.box(x,10114.,-5.,w-.5,204.,14.,'bricks',(.92,1.,1.),mat=.24,rough=.87)
            b.box(x,9815.,-4.,w-.5,20.,17.,'curb',(.78,.77,.74),mat=.15,rough=.74)
            b.box(x,10003.,-4.,w-.5,20.,17.,'curb',(.91,.95,.88),mat=.15,rough=.74)
    for side in (-1.,1.):
        for i in range(14):
            b.box(side*810.,10122.+i*468.,-6.,511.,467.,10.,'soil',(.97,.97,.86),mat=.23,rough=.86)
            b.box(side*1106.,10122.+i*468.,-6.,90.,467.,11.,'siding',(.82,.82,.81),mat=.18,rough=.86)
    # Broad shoulders right up to the end caps. The existing tarmac carries the
    # central ribbons under the distant barriers at the road closures.
    for x0,x1 in [(-19900.,left),(right,19900.)]:
        n=round((x1-x0)/1870.)
        for i in range(n):
            width=(x1-x0)/n
            cx=x0+(i+.5)*width
            for y0,y1,tile in [(7290.,8429.,'siding'),(9805.,13640.,'yard')]:
                b.top(cx,.5*(y0+y1),Z-2.,width,y1-y0,tile,(.84,.88,.89),mat=.52,rough=.86)
    # Utility covers, joint rings and curb inlets stay flush with the pavement.
    for x,y in DRAINS:
        b.top(x,y,Z+.29,91.,42.,'metal',DARK,mat=-.41)
        b.top(x,y,Z+.46,84.,37.,'metal',BLACK)
        for i in range(12):
            b.top(x+(i-5.5)*6.83,y,Z+.58,3.7,34.,'metal',(.4,.43,.41))
        b.top(x,y,Z+.62,82.,3.,'metal',STEEL)
    for x,y,d in COVERS:
        for k,col in enumerate([DARK,(.64,.62,.54),(.127,.129,.117),(.33,.31,.28)]):
            b.cylinder(x,y,Z+.07+k*.18,d*.5-2.*k,.15,col,n=22)
        for s in range(-3,4):
            chord=2.*math.sqrt(max(0.,(.33*d)**2-(s*.09*d)**2))
            b.top(x,y+s*.09*d,Z+.88,chord,2.2,'metal',DARK)
        for side in [-1.,1.]:b.top(x+side*d*.32,y,Z+1.,2.8,7.,'metal',BLACK)


def furniture(b):
    # Galvanised W beam, with the recessed channel between the two stiffeners.
    # This follows the collision rail exported from gate.approach.
    for side in (-1.,1.):
        for j in range(56):
            x=side*(1066.+j*320.)
            for y,sgn in ((8452.,1.),(9798.,-1.)):
                if sgn<0 and (abs(x+6800.)<1190 or abs(x+3609.)<1020):continue
                if x>5200. or x<-14700.:continue
                for i,((h,d),(h2,d2)) in enumerate(zip(
                        [(36.,7.),(43.,13.),(47.,13.),(55.,8.),(63.,13.),(67.,13.)],
                        [(43.,13.),(47.,13.),(55.,8.),(63.,13.),(67.,13.),(72.,7.)])):
                    b.face([(x+sgn*a,y+sgn*c,z) for a,c,z in
                        [(160.,d,h),(-160.,d,h),(-160.,d2,h2),(160.,d2,h2)]],
                        'metal',(.91,.98,1.) if i%3 else (.52,.63,.67),-.51,.46)
                b.box(x,y+sgn*11.,43.,4.,9.,4.,'metal',DARK)
                b.box(x,y+sgn*11.,64.,4.,9.,4.,'metal',DARK)
                if j%3==1:b.box(x,y+sgn*9.,74.,7.,5.,13.,'metal',YELLOW)
    for x,y in LAMPS:
        s=1. if y<9000 else -1.
        b.box(x,y,5.,43.,43.,14.,'cement',solid=True,mat=.1)
        b.cylinder(x,y,15.,18.,8.,DARK,n=8)
        b.cylinder(x,y,20.,11.2,559.,(.53,.59,.603),6.1,9,False,solid=True)
        b.cylinder(x,y,22.,12.,63.,(.178,.205,.23),n=8)
        b.cylinder(x,y,80.,12.5,8.,YELLOW,n=8)
        b.cylinder(x,y,92.,11.7,6.,WHITE,n=8)
        # A smoothly swept tapered gooseneck, shoe, LED cover and fixture.
        path=[(0.,574.),(2.,603.),(8.,619.),(17.,631.),(30.,641.),
              (46.,648.),(64.,652.),(96.,656.),(159.,657.)]
        for (d,h),(d2,h2) in zip(path,path[1:]):
            b.shaft((x,y+s*d,h),(x,y+s*d2,h2),6.,STEEL,n=7,cap=False)
        for w,d,z,h,tint,ofs in [(28.,68.,649.,14.,DARK,182.),(34.,78.,650.,5.,STEEL,184.),
                                 (27.,57.,646.,5.,WHITE,189.),(22.,42.,660.,7.,STEEL,174.)]:
            b.box(x,y+s*ofs,z,w,d,h,'metal',tint,under=True)
        for u in (-1.,1.):
            for v in (-1.,1.):b.box(x+u*13.,y+v*13.,19.,4.,4.,6.,'metal',DARK)
    # The poles stand on the campus side of the road. Sag depends on span.
    anchors=sorted(UTILITY)
    for k,(x,y) in enumerate(anchors):
        b.cylinder(x,y,5.,21.,972.,(.91,.96,.94),10.,10,True,'cement',solid=True,mat=.0,rough=.76)
        b.cylinder(x,y,7.,22.,121.,BLACK,n=9)
        for z in [38.,75.,112.]:b.cylinder(x,y,z,22.6,14.,YELLOW,n=9,cap=False)
        for z in [355.,615.,797.,915.]:b.cylinder(x,y,z,18.,5.,DARK,n=9,cap=False)
        for z,arm in [(816.,100.),(928.,124.)]:
            b.box(x-15.,y,z,12.,arm*2+21.,12.,'metal',(.51,.54,.45))
            for s in [-1.,1.]:
                b.shaft((x-13.,y,z-69.),(x-15.,y+s*88.,z),3.9,STEEL,n=4,cap=False)
            contacts=(-arm,0.,arm) if z>900 else (-arm,arm)
            for d in contacts:
                b.cylinder(x-15.,y+d,z+8.,4.6,28.,DARK,n=5,cap=False)
                for u in [14.,23.,32.]:
                    b.cylinder(x-15.,y+d,z+u,8.4,5.6,(.36,.42,.37),4.5,6,False)
                if k:
                    p,_=anchors[k-1]
                    b.cable((p-15.,y+d,z+37.),(x-15.,y+d,z+37.),(x-p)*.016,1.05)
        if k:
            p,_=anchors[k-1]
            for h,r,s in ((715.,2.35,.028),(688.,1.26,.022)):
                b.cable((p,y+16.,h),(x,y+16.,h),(x-p)*s,r,16)
        if k in (1,3):
            b.box(x-18.,y,607.,72.,189.,13.,'metal',DARK)
            for d in (-47.,47.):
                b.cylinder(x-24.,y+d,620.,31.,84.,STEEL,n=10)
                for dz in (619.,693.,704.):b.cylinder(x-24.,y+d,dz,33.,4.,DARK,n=10)
                for i in (-1.,1.):b.cylinder(x-24.,y+d+i*10.,704.,6.,19.,(.28,.18,.101),n=6)
                b.cable((x-24.,y+d,723.),(x-16.,y+d*2.,845.),28.,1.6,6)
    for x,y,z,angle,tile in [(-1026.,8310.,159.,0.,'slow'),(-749.,7955.,162.,-90.,'stop'),
                                 (-7621.,10112.,149.,-90.,'slow'),(-2690.,10043.,154.,180.,'slow')]:
        t=math.radians(angle)
        f=np.array([cos(t),sin(t),0.])
        u=np.array([sin(t),-cos(t),0.])
        up=np.array([0.,0.,1.])
        b.cylinder(x,y,5.,5.,z+56.,STEEL,solid=True,n=7)
        b.cylinder(x,y,4.,11.,12.,DARK,n=8)
        centre=np.array([x,y,z+42.])
        count=28 if tile=='slow' else 8
        angles=np.linspace(pi/count,2.*pi+pi/count,count+1)
        r=40. if tile=='slow' else 43.
        b.shaft(centre+f*4.,centre-f*3.,r+1.,STEEL,n=count)
        for a,c in zip(angles,angles[1:]):
            points=[]
            uv=[]
            for sx,sy in [(0.,0.),(cos(a),sin(a)),(cos(c),sin(c)),(cos(c),sin(c))]:
                points.append(centre+f*6.+r*(u*sx+up*sy))
                uv.append(tile_uv(tile,.5+sx*.496,.5-sy*.496))
            b.face(points,tile,uv=uv,mat=0.,rough=.37)
    # Chevron bollards at the ends of the island and local drainage boxes.
    for x,y in [(-631.,8320.),(631.,8320.),(-610.,9918.),(610.,9918.),(-7856.,9864.)]:
        b.box(x,y,9.,39.,38.,6.,'metal',DARK)
        b.cylinder(x,y,15.,11.,77.,BLACK,8.,8,True,solid=True)
        for z in (30.,61.):b.cylinder(x,y,z,11.1,15.,YELLOW,n=8)


def vehicle(b,x,y,cab,loader=False):
    """A parked cab-over service truck. The front faces the street."""
    def box(dx,dy,z,w,d,h,tint,tile='metal',**kw):
        b.box(x+dx,y+dy,z,w,d,h,tile,tint,**kw)
    glass=(.081,.141,.188)
    rim=(1.02,1.03,.99)
    box(0.,0.,39.,147.,476.,37.,DARK,solid=True)
    box(0.,-172.,70.,202.,157.,71.,cab,solid=True)
    # Front quarters narrow into the roof, keeping a round edge on both sides.
    cross=[(-1.,.8),(-1.,-.74),(-.961,-.928),(-.83,-1.),(.83,-1.),(.961,-.928),(1.,-.74),(1.,.8),(.92,1.),(-.92,1.)]
    def belt(z,w,d,c):return np.array([(x+u*w,y+c+v*d,z) for u,v in cross])
    sections=[(62.,102.,84.,-173.),(105.,103.,84.,-173.),
         (133.,102.,83.,-172.),(192.,99.,71.,-161.),(205.,96.,68.,-160.),(211.,87.,60.,-158.)]
    rings=[belt(*a)for a in sections]
    for j,(low,high) in enumerate(zip(rings,rings[1:])):
        for i in range(len(low)):
            h=(i+1)%len(low)
            window=j==2 and i in (0,2,3,4,6)
            b.face([high[i],high[h],low[h],low[i]],'metal',glass if window else cab,
                   mat=-.31 if window else -.16,rough=.2 if window else .41,
                   shade=(1.32,1.32,.44,.44) if window else (1.,1.,.89,.89))
    box(0.,-161.,205.,176.,121.,7.,cab)
    box(0.,-215.,198.,188.,42.,6.,cab,under=True)
    box(0.,-247.,43.,206.,37.,36.,(.34,.38,.4))
    box(0.,-261.,48.,151.,14.,17.,BLACK)
    box(0.,-258.,84.,132.,6.,37.,BLACK)
    for z in [86.,95.,104.,113.]:box(0.,-262.,z,121.,2.,2.,STEEL)
    box(0.,-264.,99.,14.,2.,11.,WHITE)
    box(0.,-269.,47.,47.,2.,14.,(.96,1.36,.68))
    for s in [-1.,1.]:
        for h,d,light in [(89.,21.,WHITE),(110.,8.,(2.6,.95,.08))]:
            box(s*85.,-254.,h,27.,9.,d,light,mat=-.27,rough=.22)
        b.shaft((x+s*90,y-232,190.),(x+s*125,y-213,173.),2.5,DARK,n=5)
        box(s*124,-212.,137.,13.,19.,37.,BLACK)
        box(s*124,-202.,139.,11.,2.,33.,STEEL)
        box(s*104,-119.,113.,3.,17.,5.,DARK)
        box(s*103,-106.,53.,10.,38.,7.,STEEL)
        b.shaft((x+s*68.,y-255.,136.),(x+s*13.,y-255.,141.),1.45,BLACK,n=4)
        b.shaft((x+s*100.,y-173.,134.),(x+s*99.,y-163.,194.),1.8,DARK,n=4)
        for axle in (-184.,166.):
            hub=y+axle
            def drum(t,depth,r,col,rough=.68,n=16):
                b.shaft((x+s*t,hub,35.),(x+s*(t+depth),hub,35.),r,col,n=n,rough=rough)
            drum(73.,30.,38.,BLACK,.85)
            drum(103.,3.,33.5,(.06,.065,.063),.78)
            drum(106.,1.,23.1,rim,.32)
            drum(107.,1.4,18.2,STEEL,.42)
            drum(108.,2.4,8.9,DARK,.52,8)
            for angle in np.arange(0.,2*pi,.25*pi):
                box(s*110.,axle+cos(angle)*13.,32.+sin(angle)*13.,2.,4.,4.,BLACK)
            box(s*91.,axle+42.,13.,27.,5.,52.,BLACK)
        box(s*84.,-5.,36.,34.,104.,34.,STEEL)
        box(s*107.,0.,39.,5.,139.,6.,DARK)
    box(0.,88.,72.,221.,342.,12.,STEEL,solid=True)
    # A small ribbed box body and a low flat-bed have different silhouettes.
    if loader:
        box(0.,91.,84.,218.,335.,151.,(.962,1.,1.12),'wall',solid=True,mat=-.08)
        box(0.,91.,231.,222.,337.,6.,rim)
        b.panel(x,y-77.,148.,188.,36.,-90.,'line',mat=0.)
        for s in (-1.,1.):
            b.panel(x+110.*s,y+86.,144.,212.,40.,90.-s*90.,'line',mat=0.)
            for v in [-77.,254.]:box(s*108.,v,84.,5.,7.,152.,STEEL)
            box(s*109.,91.,93.,3.,331.,6.,BLUE)
    else:
        box(0.,94.,83.,209.,304.,76.,(.149,.316,.36),'cladding',solid=True)
        for s in (-1.,1.):
            box(s*108.,87.,82.,6.,333.,43.,cab)
            for v in range(-71,257,53):box(s*112.,v,82.,3.,5.,44.,STEEL)
            box(s*112.,88.,118.,4.,335.,4.,STEEL)
            for v in range(-28,219,80):
                b.shaft((x+s*112.,y+v,104.),(x+s*102.,y+v,162.),2.,BRONZE,n=4)
        for v in (-80.,256.):box(0.,v,81.,216.,8.,42.,cab)
    for s in (-1.,1.):
        box(s*86.,258.,54.,37.,6.,14.,RED)
        for shift in (-93.,57.,197.):box(s*111.,shift,75.,4.,16.,6.,YELLOW)
    box(0.,253.,31.,208.,8.,12.,DARK)

def checkin(b):
    vehicle(b,*APRON[0],(1.75,1.8,1.79),True)
    vehicle(b,*APRON[2],(.13,.38,.76))
    x,y=APRON[1]
    # A sentry booth between the check-in lanes, behind the cross-hatched island.
    b.box(x,y,0.,257.,431.,21.,'cement',solid=True,mat=.15)
    b.box(x,y,16.,228.,373.,198.,'wall',(.82,.94,.97),solid=True)
    b.box(x,y,34.,231.,375.,48.,'gate',(.51,.84,.93))
    b.box(x,y,101.,233.,378.,82.,'panes',(.96,1.,1.12),rough=.29)
    for s in (-1.,1.):
        for v in (-1.,1.):b.box(x+s*115.,y+v*188.,17.,8.,8.,211.,'metal',WHITE)
        b.box(x+s*118.,y+5.,16.,7.,87.,183.,'metal',STEEL)
        b.box(x+s*123.,y+4.,101.,5.,79.,76.,'panes')
        b.box(x+s*124.,y-27.,73.,7.,6.,19.,'metal',DARK)
        b.box(x+s*115.,y-89.,93.,37.,93.,6.,'metal',STEEL)
    b.box(x,y,210.,316.,463.,18.,'metal',(.067,.361,.331),under=True)
    b.box(x,y,228.,314.,465.,9.,'metal',(.96,1.,1.))
    b.box(x,y+67.,237.,111.,92.,44.,'shutter',WHITE)
    b.panel(x,y-188.,43.,148.,54.,-90.,'caution',mat=.0)
    b.panel(x,y-192.,185.,173.,32.,-90.,'line',mat=.0)
    for k in [-1.,1.]:
        u=x+k*176.
        b.box(u,y-100.,-1.,52.,53.,39.,'cement',solid=True)
        b.cylinder(u,y-100.,31.,6.4,251.,STEEL,n=7,solid=True)
        b.shaft((u,y-100.,277.),(u,y-147.,288.),4.,STEEL,n=6)
        b.box(u,y-146.,283.,20.,41.,15.,'metal',WHITE)
        b.box(u,y-167.,283.,17.,4.,13.,'metal',BLACK)
        b.box(u,y-100.,134.,36.,20.,52.,'metal',DARK)
        b.shaft((u,y-109.,161.),(u,y-115.,161.),9.,(.12,1.59,.58),n=10)



def facade(b,x,y,h,number,accent,near=True):
    """Replace the blank street elevations, maintaining each original roof line."""
    # A ribbed, weather-sealed envelope. Window ribbons are broken into bays
    # and backed with the cool grey of the reflected sky.
    colors=[(.91,.95,.966),(.856,.92,.951),(.948,.962,.97),(.881,.91,.929)]
    for j in range(6):
        u=x+(j-2.5)*552.
        for z0,z1,tile,col in ((-5.,104.,'cement',(.71,.738,.763)),(104.,244.,'gate',accent),
             (244.,h-349.,'wall',colors[j%4]),(h-349.,h-169.,'panes',(.93,.96,1.11)),
             (h-169.,h-33.,'wall',colors[j%4])):
            b.panel(u,y-38.,z0,552.,z1-z0,-90.,tile,col,mat=-.17 if z0>=104 else .08,
                    rough=.28 if tile=='panes' else .6,shade=(1.,1.,.76,.76))
        b.box(u-276.,y-45.,3.,11.,19.,h-43.,'metal',(.94,1.,1.))
    for z,sz,c in [(94.,10.,DARK),(242.,14.,STEEL),(h-361.,14.,DARK),(h-172.,9.,DARK),
                   (h-43.,26.,(.06,.16,.211)),(h-13.,14.,STEEL)]:
        b.box(x,y-43.,z,3340.,28.,sz,'metal',c)
    # Main and secondary door frames, reveals, roll-up panels and weather hoods.
    dh=min(547.,h-345.)
    for s in [-1.,1.]:
        a=x+s*865.
        b.box(a,y-50.,-5.,630.,28.,dh+54.,'metal',DARK,solid=near)
        b.panel(a,y-65.,1.,572.,dh,-90.,'shutter',(.94,1.04,1.09),
                shade=(.342,.342,.792,.792),mat=-.34,rough=.54)
        for zz in [1.,dh-10.]:b.box(a,y-69.,zz,586.,17.,14.,'metal',DARK)
        for d in (-307.,307.):
            b.box(a+d,y-66.,-5.,36.,43.,dh+32.,'metal',STEEL)
            b.box(a+d,y-77.,-4.,43.,52.,132.,'metal',BLACK)
            for z in (13.,54.,95.):b.box(a+d,y-77.,z,44.,53.,18.,'metal',YELLOW)
        b.box(a,y-117.,dh+30.,699.,174.,14.,'cladding',(.43,.57,.606),under=True)
        b.box(a,y-204.,dh+15.,707.,12.,24.,'metal',DARK)
        for dx in [-259.,0.,259.]:
            b.shaft((a+dx,y-46.,dh+133.),(a+dx,y-201.,dh+31.),3.8,DARK,n=4,cap=False)
            b.box(a+dx,y-113.,dh+17.,8.,161.,14.,'metal',DARK)
        if s<0:continue
        for d in (-1309.,1309.):
            u=x+d
            b.box(u,y-52.,56.,29.,28.,h-99.,'metal',(.91,.924,.889))
            for z in range(92,int(h)-55,193):b.box(u,y-54.,z,38.,32.,8.,'metal',DARK)
            b.cylinder(u,y-65.,-4.,23.,138.,DARK,n=7)
            b.cylinder(u,y-65.,76.,24.,26.,YELLOW,n=7)
    b.box(x,y-51.,-5.,3252.,22.,85.,'cement',(.35,.4,.45),solid=near)
    b.box(x,y-73.,max(334.,h-489.),437.,17.,162.,'metal',DARK)
    b.panel(x,y-82.,max(334.,h-489.)+4.,427.,154.,-90.,number,mat=.0)
    b.box(x,y-50.,-3.,166.,38.,239.,'metal',DARK)
    b.box(x,y-70.,-2.,143.,14.,221.,'metal',(.38,.53,.54),solid=near)
    b.box(x,y-80.,95.,94.,11.,94.,'panes',(.96,1.,1.15))
    b.box(x+49.,y-80.,72.,24.,9.,6.,'metal',WHITE)
    b.box(x,y-107.,232.,244.,148.,16.,'metal',STEEL,under=True)
    b.box(x-319.,y-53.,66.,127.,9.,194.,'metal',STEEL)
    b.panel(x-319.,y-59.,69.,122.,188.,-90.,'pip',mat=0.)
    if number=='number' or number=='stores':
        b.box(x,y-41.,h-149.,676.,18.,124.,'metal',DARK)
        b.panel(x,y-52.,h-146.,664.,117.,-90.,'line',mat=0.)
    if not near:return
    # Steel-clad side walls, gutters and tall intake grilles.
    for s in [-1.,1.]:
        xx=x+s*1681.
        angle=90.-s*90.
        for k in range(6):
            dy=y+329.+k*658.
            for z,top,tile,tint in [(-5.,115.,'cement',(.71,.733,.74)),(115.,235.,'gate',accent),
                             (235.,h-351.,'wall',colors[k%4]),(h-351.,h-171.,'panes',(.96,1.,1.08)),
                             (h-171.,h-40.,'wall',(.92,.96,.99))]:
                b.panel(xx,dy,z,658.,top-z,angle,tile,tint,shade=(1.,1.,.761,.761))
        for k in range(7):b.box(xx,y+k*658.,8.,23.,16.,h-37.,'metal',STEEL)
        for z in (110.,239.,h-359.,h-174.,h-53.):
            b.box(xx,y+1976.,z,31.,3960.,19.,'metal',DARK)
        for k in [1,4]:
            u=y+328.+k*658.
            b.box(xx,u,277.,38.,344.,157.,'metal',DARK)
            for z in range(282,431,20):b.box(xx+s*21.,u,z,17.,340.,6.,'metal',STEEL)
    # Roof safety walk, a service stair and two extraction cowls.
    for d in [-1.,1.]:
        a=x+1321.*d
        b.cylinder(a,y+614.,h+55.,77.,223.,STEEL,n=10)
        for z in [h+102.,h+161.,h+215.,h+275.]:b.cylinder(a,y+614.,z,82.,9.,DARK,n=9)
        b.cylinder(a,y+614.,h+284.,107.,26.,STEEL,51.,10)
        for dx in (-32.,32.):
            b.box(x+1510.*d+dx,y-93.,72.,7.,7.,h+98.,'metal',YELLOW)
        for i in range(97,int(h)+156,41):
            b.box(x+1510.*d,y-93.,i,66.,7.,6.,'metal',(.91,.91,.84))
        for xx in range(760,1610,161):b.cylinder(x+d*xx,y+62.,h+46.,3.7,125.,YELLOW,n=5)
        for dz in [104.,167.]:b.box(x+d*1162.,y+62.,h+dz,817.,6.,7.,'metal',YELLOW)

def district(b):
    # The warehouse fronts are taken directly from the Main engineering district.
    for x,y,h,tile,tint in [(-10289.,12814.,843.4,'number',(.62,1.,1.14)),
            (-3700.,13154.,1187.3,'service',(.72,.83,.95)),
            (-14332.,11299.,1327.9,'stores',(.97,1.07,.81)),
            (5883.,11299.,1195.,'service',(.95,1.,.99))]:
        facade(b,x,y,h,tile,tint,-12000.<x<0)
    # Gate administration, on the right of the approach. Three floors of steel,
    # sun shades over the glazing, copper parapets and roof plant.
    x,y=2487.,11472.
    b.box(x,y+1445.,-7.,2421.,2890.,1004.,'cladding',(.76,.83,.86),solid=True)
    for angle in (-90.,180.):
        for k in range(5):
            def place(t,off=0.):
                if angle==-90.:return x+(k-2)*482.,y-off
                return x-1211.-off,y+241.+482.*k
            a,c=place(2.)
            for level in range(3):
                z=level*311.
                b.panel(a,c,z,482.,93.,angle,'cement',(.866,.854,.78))
                b.panel(a,c,z+93.,482.,213.,angle,'panes',(.86,.933,1.11),rough=.23)
                dx,dy=place(23.)
                b.box(dx,dy,z+305.,482. if angle==-90. else 60.,60. if angle==-90. else 482.,13.,'metal',STEEL)
            w,v=place(4.)
            b.panel(w,v,938.,482.,64.,angle,'gate')
    b.box(x,y-5.,970.,2566.,81.,38.,'metal',DARK)
    b.box(x,y-28.,715.,1024.,33.,195.,'metal',DARK)
    b.panel(x,y-46.,718.,1017.,185.,-90.,'line',mat=0.)
    for k in (-1.,1.):b.box(x+635.*k,y+576.,990.,430.,617.,157.,'shutter',(.98,1.,1.))
    # Packaged stock in the storage bay, and vent pipes along the fence.
    for k,(x,y) in enumerate([(-11880.,10795.),(-10710.,10805.),(-1585.,12885.)]):
        b.box(x,y,6.,651.,248.,247.,'gate',[(.81,.81,.88),(1.,.74,.41),(.87,1.1,.96)][k],solid=True)
        for z in [0.,247.]:b.box(x,y,z,658.,255.,12.,'metal',DARK)
        for s in (-1.,1.):
            b.box(x+s*323.,y,0.,14.,256.,263.,'metal',DARK)
            b.panel(x+s*333.,y,8.,244.,228.,90.-s*90.,'shutter')
            for d in [54.,105.,-54.,-105.]:
                b.cylinder(x+s*337.,y+d,7.,3.5,241.,STEEL,n=5,cap=False)
        b.panel(x+105.,y-126.,119.,269.,51.,-90.,'line')

    # The outer shipyard reuses the Port crane without its expensive machinery.
    # Reinstate the lifting capacity and the shipyard markings on the bridge.
    angle=math.radians(7.)
    for dx,dy,w,tile in [(-323.,-338.,1474.,'dock'),(1036.,-339.,814.,'line')]:
        u=-7690.+dx*cos(angle)-dy*sin(angle)
        v=16150.+dy*cos(angle)+dx*sin(angle)
        b.panel(u,v,3119.,w,240. if tile=='dock' else 168.,-83.,tile,mat=-.12)
    # Contact shadows under the parked tyres use the same shading and road
    # coordinates as the street. No dynamic shadow or translucent decals.
    for x,y in (APRON[0],APRON[2]):
        for ax in [-184.,166.]:
            for side in (-1.,1.):
                m=x+side*91.
                n=y+ax
                dx=[-44.,-19.,19.,44.]
                dy=[-57.,-15.,15.,57.]
                for i in range(3):
                    for j in range(3):
                        corn=[(i,j),(i+1,j),(i+1,j+1),(i,j+1)]
                        points=[(m+dx[a],n+dy[c],Z+.55)for a,c in corn]
                        shades=[.23 if a in [1,2] and c in [1,2] else 1. for a,c in corn]
                        b.face(points,'yard',mat=1.,rough=.77,uv=[road_uv(a,c) for a,c,_ in points],shade=shades)


def generate():
    b=Set()
    paving(b)
    furniture(b)
    checkin(b)
    district(b)
    return list(b.rows())

if __name__=='__main__':
    refresh()
