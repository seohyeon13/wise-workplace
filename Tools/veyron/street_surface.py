"""Bake the public-road material in world centimetres and position its kerbs.

Run from the project root with python -m veyron.street_surface (Tools on PYTHONPATH).
Sun vector matches Campus_Sun. The atlas and the geometry are authored in one space.
"""
from pathlib import Path
from functools import lru_cache
import math
import numpy as np
import cv2 as cv
from PIL import Image, ImageDraw, ImageFont
from .geometry import ROOT

ART=ROOT/'SourceArt/Field/Boulevard'
SURFACES=ROOT/'SourceArt/Field/Surfaces'
SIZE=4096
PITCH=3.75
X0,Y0=-11940.,7000.
GROUND=2560
X1,Y1=X0+SIZE*PITCH,Y0+GROUND*PITCH
SLOPE=(-.730,-.549)
# Perspective-correct UV coordinates come from the same locations as the raster.
def road_uv(x,y):return ((x-X0)/(PITCH*SIZE),(y-Y0)/(PITCH*SIZE))
def xy(x,y):return (round((x-X0)/PITCH),round((y-Y0)/PITCH))
def col(x):return int(round((x-X0)/PITCH))
def line(y):return int(round((y-Y0)/PITCH))
def grid(x,y):return np.column_stack([np.broadcast_arrays(x,y)[0].ravel(),np.broadcast_arrays(x,y)[1].ravel()])

# Avoid a one-pixel border in the far mips when architectural panels meet.
TILES={
 'wall':(0,2560,1024,640), 'shutter':(1024,2560,512,640), 'cement':(1536,2560,512,640),
 'cladding':(2048,2560,1024,640),'panes':(3072,2560,1024,384),
 'curb':(3072,2944,512,256),'metal':(3584,2944,512,256),
 'yard':(0,3200,1024,896),'soil':(1024,3200,512,512),'bricks':(1536,3200,512,512),
 'siding':(2048,3200,512,512),'rust':(2560,3200,512,512),'gate':(3072,3200,1024,512),
 'line':(1024,3712,1024,192),'dock':(1024,3904,1024,192),
 'caution':(2048,3712,512,192),'number':(2560,3712,512,192),
 'service':(2048,3904,512,192),'stores':(2560,3904,512,192),
 'slow':(3072,3712,384,384),'stop':(3456,3712,384,384),
 'pip':(3840,3712,256,384)
}
def tile_uv(tile,s,t):
    x,y,w,h=TILES[tile];pad=4
    return (x+pad+(w-pad*2)*s)/SIZE,(y+pad+(h-pad*2)*t)/SIZE

# Name, position, scale, horizontal aspect. Never place a trunk in the drivable lanes.
def plants():
    rng=np.random.default_rng(190732)
    result=[]
    def add(species,x,y,z,r,ratio=1.,pitch=0.):
        result.append((species,[round(float(k),3) for k in [x,y,z,rng.uniform(-180,180),r*ratio,r,r*rng.uniform(.91,1.12),pitch,0.]]))
    for side in (-1,1):
        for x in np.arange(1035.,11700.,857.):
            x=side*(x+rng.uniform(-96.,96.))
            if abs(x+3212.)<259. or abs(x+5664.)<215.:x+=310.
            # The trees stay behind a sidewalk, a curb and a metal barrier.
            add(rng.choice(['Plane','Lime','Elm']),x,7730.+rng.uniform(-40,40),10.,rng.uniform(.87,1.28),rng.uniform(.88,1.14),rng.uniform(-3.1,3.1))
        for start,end,y in ((910.,9431.,7726.),(1240.,11290.,9970.)):
            for x in np.arange(start,end,83.):
                k=side*x
                if y>9000 and -7770.<k<-2580.:continue
                if rng.random()<.65:
                    add('Holly' if rng.random()<.76 else 'Hazel',k+rng.uniform(-9.,9.),y+rng.uniform(-52,52),7.,rng.uniform(.51,1.01))
                if rng.random()<.56:add('Fescue',k,y+rng.uniform(-73,73),7.,rng.uniform(.71,1.2))
    for start,end in [(-11590.,-7821.),(-2519.,-1050.),(1020.,8070.)]:
        for x in np.arange(start,end,770.):
            add(rng.choice(['Plane','Elm','Lime']),x,10011.,6.,rng.uniform(.70,.99),pitch=rng.uniform(-4.,4.))
    # Overlapping canopies give the foothills a finer silhouette.
    for a,b,y,count,z in [(-20700,-11000,11200.,16,-19.),(4920,17210,10214.,14,-19.),
                          (-12010,5120,18330.,28,-24.),(-23050,-19820,8240.,8,-20.),(17240,20700,9230.,8,-20.)]:
        for x in np.linspace(a,b,count):
            add(rng.choice(['Lime','Plane','Fir','Elm']),x+rng.uniform(-169,169),y+rng.uniform(0,840),z,rng.uniform(1.14,2.08))
    for s in [-1.,1.]:
        for y in np.arange(10960.,16230.,612.):
            add(rng.choice(['Fir','Lime','Plane']),s*rng.uniform(724.,874.),y,1.,rng.uniform(.84,1.21))
            for i in range(2):add(rng.choice(['Holly','Hazel']),s*rng.uniform(672.,795.),y+i*212.,3.,rng.uniform(.81,1.22))
    for xc in (-9450.,-2190.,-8482.,-1630.):
        for i in range(7):
            add('Fescue',xc+i*49.,10490.+rng.uniform(-24.,36.),5.,rng.uniform(.67,1.04))
    # Keep the wooded ridge well behind the docked ship, and preserve the
    # first sightline from G1 to the name on the visitor gate.
    for _,p in result:
        if 18290.<p[1]<19300. and p[2]==-24.:
            p[1]+=4870.
            p[4:7]=[round(k*.81,3) for k in p[4:7]]
        if p[1]==10011. and p[0] in (-2519.,-1749.):
            scale=.44 if p[0]==-2519. else .65
            p[4:7]=[round(k*scale,3)for k in p[4:7]]
    return result

# All dimensions below are shared with the street furniture generator.
UTILITY=[(-1110.,7458.),(-4320.,7458.),(-7940.,7458.),(-10962.,7458.),(1940.,7458.)]
LAMPS=[(x,y) for y,xs in [(8245.,[-10455.,-8186.,-4949.,-2021.,1584.]),(9962.,[-11010.,-7827.,-2570.,1150.])] for x in xs]
DRAINS=[(x,y) for x in [-11164.,-8567.,-5290.,-2174.,1400.,2910.] for y in [8476.,9777.] if not(y>9600 and -8000.<x<-2640.)]
COVERS=[(-1522.,8933.,72.),(-5497.,9394.,69.),(-8100.,8824.,63.),(-414.,7720.,66.),(-6966.,10992.,72.),(-1451.,9460.,60.),(-3155.,10771.,51.),(1273.,8997.,65.)]
APRON=[(-8130.,10604.),(-5125.,11128.),(-1887.,11242.)]
SECTIONS=[(-11920.,-7830.),(-2568.,-588.),(580.,3370.)]

@lru_cache(None)
def scan(name):
    p=ART/(name+'_diff_1k.jpg')
    if not p.exists():p=SURFACES/p.name
    raw=cv.imread(str(p),cv.IMREAD_GRAYSCALE)
    if raw is None:raise FileNotFoundError(p)
    return raw
def sample(name,x,y,scale=510.,angle=.0):
    raw=scan(name);s=raw.shape[0]/scale
    u=(x+angle*y)*s; v=(y-angle*x)*s
    u,v=np.broadcast_arrays(u,v)
    return cv.remap(raw,np.ascontiguousarray(u,'f'),np.ascontiguousarray(v,'f'),cv.INTER_LINEAR,borderMode=cv.BORDER_WRAP).astype('f')
def texture(name,size,base,contrast=1.,grain=2.):
    w,h=size
    tex=cv.resize(scan(name),(w,h),interpolation=cv.INTER_AREA).astype('f')
    return np.asarray(base,'f')+((tex-float(np.mean(tex)))*contrast+np.random.default_rng(w+h).normal(0.,grain,(h,w)))[:,:,None]
def stretch(a):return np.clip(a,0.,1.)
def taper(x,a,b):
    t=stretch((b-x)/(b-a))
    return t*t*(3.-2.*t)
def source_colors():
    rng=np.random.default_rng(3943)
    out=np.empty((GROUND,SIZE,3),'uint8')
    X=(np.arange(SIZE,dtype='f')+.5)*PITCH+X0
    Y=(np.arange(GROUND,dtype='f')+.5)*PITCH+Y0
    # Each band is small enough to work while the editor is closed on an 8 GB laptop.
    for j in range(0,GROUND,128):
        x=X[None,:]; y=Y[j:j+128,None]
        s1=sample('asphalt_01',x,y,1317.,.29)
        s2=sample('road_damaged_clean',x,y,746.,-.162)
        dirt=(sample('worn_asphalt',x,y,323.,.67)-60.)*.292
        var=(s1-82.)*1.36+(s2-61.)*.84+dirt
        var+=rng.normal(0.,2.14,var.shape)
        # A short reach of older macadam lies under the visitor checkpoint.
        apron=stretch((y-9800.)/269.)*stretch((-x-601.)/233.)*stretch((x+11810.)/360.)
        junction=taper(abs(x),369.,712.)*taper(abs(y-9117.),568.,836.)
        value=73.+var*.91+apron*9.2-junction*4.7
        # Roller seams, crowns and rubber-polished tracks. These follow lanes,
        # not the camera or the position of the player.
        drift=np.sin(x/311.+.81)*2.1+np.cos(x/749.)*6.5
        lane=taper(abs(y-9116.),629.,699.)
        for center in [8635.,8924.,9303.,9604.]:
            f=abs(y-center-drift)
            value+=lane*(5.9*taper(abs(f-79.),5.,54.)-4.4*taper(f,25.,96.))*stretch(abs(x)/1090.)
        for z in [8514.,8739.,9095.,9437.,9710.]:
            value+=(1.-junction)*(-6.1*taper(abs(y-z-drift*.44),2.,11.)+1.85*taper(abs(y-z),5.,22.))
        for xc in (-6800.,-3609.,0.):
            z=x-xc+np.sin(y/204.)*3.2
            weight=stretch((y-9540.)/701.) if xc else 1.-lane
            for dist in ((-180.,180.)if not xc else (0.,)):
                f=abs(z-dist)
                value+=weight*(5.7*taper(abs(f-80.),4.,49.)-3.8*taper(f,5.,95.))
        for z in (8425.,9810.):
            value+=(1.-junction)*(-14.*taper(abs(y-z),8.,115.)+11.*taper(abs(y-z),41.,210.))
        value-=5.9*(np.sin(y*.0136+x*.0067)>.8)*apron
        # Grey binder with desaturated blue in the worn wheel paths.
        out[j:j+128]=np.clip(value[:,:,None]+np.asarray([-.4,1.7,3.45],'f'),14.,201.).astype('uint8')
    return out

def seal(pixels):
    rng=np.random.default_rng(1044)
    def linework(mask,pts,k,w):
        cv.polylines(mask,[np.int32([xy(*v) for v in pts])],False,int(k),w,cv.LINE_AA)
    def rectangle(mask,x,y,w,h,k):
        cv.rectangle(mask,xy(x-w/2.,y-h/2.),xy(x+w/2.,y+h/2.),int(k),-1,cv.LINE_AA)
    # Low-contrast saw cuts around trench repairs. Offset the repair itself
    # from its perimeter so the dark sealant remains visible at glancing angles.
    mask=np.zeros((GROUND,SIZE),'uint8')
    for cx,cy,w,h in [(-2388.,8950.,618.,256.),(-9130.,9487.,267.,384.),
                       (-4371.,8667.,296.,134.),(-155.,11137.,426.,351.),
                       (-3266.,9482.,171.,119.),(-6216.,8795.,137.,341.),
                       (-7111.,11052.,142.,383.),(-7766.,9006.,498.,175.),
                       (1323.,9090.,224.,1247.),(298.,7751.,134.,360.)]:
        u,v=xy(cx-w/2,cy-h/2);m,n=xy(cx+w/2,cy+h/2)
        a=pixels[v:n,u:m].copy()
        pixels[v:n,u:m]=np.clip(a.astype('f')*rng.uniform(.77,.91)+rng.uniform(-3.,8.),0,255)
        p=[(u+2,v),(m-4,v+1),(m,v+3),(m-1,n-3),(m-4,n),(u,n-2),(u+1,v)]
        cv.polylines(mask,[np.int32(p)],True,91,1,cv.LINE_AA)
    def crack(origin,yaw,length,width,branch):
        x,y=origin;direction=yaw
        points=[(x,y)]
        for j in range(int(length/12)):
            direction=.62*direction+.38*yaw+rng.uniform(-.89,.89)
            l=rng.uniform(6.,19.)
            x+=math.cos(direction)*l
            y+=math.sin(direction)*l
            points.append((x,y))
            if branch and rng.random()<.065:
                crack((x,y),yaw+rng.choice([-1,1])*1.1,rng.uniform(49.,201.),1,False)
        if len(points)>1:linework(mask,points,rng.uniform(47.,136.) if branch else rng.uniform(41.,97.),width)
    for k in range(119):
        p=(rng.uniform(X0+50.,X1-200.),rng.uniform(8405.,9810.))
        if k%6==0:p=(rng.uniform(-7200.,-6440.),rng.uniform(10110.,13155.))
        if k%9==0:p=(rng.uniform(-485.,450.),rng.uniform(7511.,16300.))
        crack(p,rng.uniform(0.,math.pi*2.),rng.uniform(68.,518.),1 if k%11 else 2,True)
    cv.subtract(pixels,cv.merge([mask//4]*3),dst=pixels)
    # Directional abrasion. Softened arcs have the same radius as the turn
    # into the visitor gate, with different lateral positions for each axle.
    mask.fill(0)
    for x,y,r,amin,amax in [(-848.,8150.,690.,0.,90.),(-6094.,9546.,706.,180.,270.),
                            (-2860.,9780.,592.,180.,270.)]:
        for dx in [-79.,79.]:
            for i in range(19):
                radius=r+dx+rng.normal(0.,19.)
                beg=amin+rng.uniform(-21.,39.)
                steps=np.radians(np.linspace(beg,beg+rng.uniform(15.,77.),42))
                linework(mask,list(zip(x+radius*np.cos(steps),y+radius*np.sin(steps))),rng.uniform(24,137),rng.integers(1,5).item())
    mask=cv.GaussianBlur(mask,(9,9),1.45)
    cv.subtract(pixels,cv.merge([mask//7]*3),dst=pixels)
    # Settled dust and local oil spotting are concentrated near the stop lines.
    mask.fill(0)
    for i in range(322):
        if i<162:x,y=rng.uniform(-11260.,2620.),rng.choice([8448.,9780.])+rng.normal(0.,42.)
        else:x,y=rng.choice([-6800.,-3609.])+rng.normal(0.,86.),rng.choice([11100.,11745.,12100.])+rng.normal(0.,201.)
        r=rng.uniform(.51,3.6)
        cv.circle(mask,xy(x,y),int(r),int(rng.uniform(6,27)),-1,cv.LINE_AA)
    grey=cv.GaussianBlur(mask,(5,5),.86)
    cv.subtract(pixels,cv.merge([grey]*3),dst=pixels)

def paint(pixels):
    mask=np.zeros((GROUND,SIZE),np.uint8)
    rng=np.random.default_rng(9013)
    def band(x1,y1,x2,y2,opacity=255):
        # Supersample even when a centre line spans only three texels.
        a,b,c,d=[round(v*16.) for v in ((x1-X0)/PITCH,(y1-Y0)/PITCH,(x2-X0)/PITCH,(y2-Y0)/PITCH)]
        cv.rectangle(mask,(a,b),(c,d),opacity,-1,cv.LINE_AA,4)
    def poly(pts,k=255):
        cv.fillPoly(mask,[np.int32([xy(x,y)for x,y in pts])],k,cv.LINE_AA)
    def mark(color,fade=.94):
        ys,xs=np.nonzero(mask)
        if not len(xs):return
        base=pixels[ys,xs].astype('f')
        grain=scan('concrete_layers')[(ys*2)%1024,(xs*2)%1024].astype('f')
        t=mask[ys,xs]/255.
        worn=(.83+.15*rng.random(len(ys)))*fade
        worn*=np.clip((base[:,1]-28.)*.029,.22,1.)
        worn*=np.clip(.95+.023*(grain-99.),.33,1.)
        wear=scan('worn_asphalt')[(ys*5)%1024,(xs*5)%1024]
        worn[wear<38]*=.5
        out=base+(np.asarray(color)-base)*(t*worn)[:,None]
        pixels[ys,xs]=np.uint8(np.clip(out,0.,255.))
        mask.fill(0)
    # Smooth cyan paint links the marked crossing to the real quay path.
    band(-8389.,13516.,-5645.,13662.)
    mark((37.,141.,106.))
    for a,b in ((-13000.,-7552.),(-6048.,-4361.),(-2857.,-814.),(826.,4300.)):
        for y in (9098.,9124.):band(a,y,b,y+10.)
    for x in [-7.,7.]:
        band(x-4.,7240.,x+4.,8340.)
        band(x-4.,9855.,x+4.,16615.)
    for lane in (-6800.,-3609.):
        for side in (-1.,1.):
            x=lane+side*440.
            band(x-4.,9954.,x+4.,12430.)
        for j in range(8):
            v=13740.+239.*j
            band(lane-4.,v,lane+4.,v+135.)
    for i in range(13):band(-8610.+238.*i,13148.,-8455.+238.*i,13159.)
    for k in range(13):
        x=-5950.+k*111.
        poly([(x,10568.),(x+18.,10568.),(x+240.,10296.),(x+222.,10296.)])
    band(-5957.,10290.,-4360.,10303.)
    mark((244.,177.,38.))
    for a,b in ((-13000.,-806.),(806.,4400.)):
        band(a,8498.,b,8510.)
    for a,b in ((-13000.,-7370.),(-2958.,-848.),(840.,4300.)):
        band(a,9738.,b,9750.)
    for y in (8740.,9430.):
        for x in np.arange(-11980.,4210.,390.):
            if abs(x+91.)<902. or abs(x+6891.)<721. or abs(x+3700.)<644.:continue
            band(x,y,x+182.,y+11.,234)
    for sign in (-1.,1.):
        x=sign*390.
        band(x-5.,7250.,x+5.,8340.)
        band(x-5.,9858.,x+5.,16605.)
    band(-377.,8168.,-26.,8191.)
    band(26.,10015.,377.,10038.)
    for i in range(-6,7):
        for v,h in ((8275.,145.),(9836.,106.)):band(i*56.-16.,v,i*56.+16.,v+h)
    def arrow(x,y,yaw,scale=1.,bent=0):
        a=math.radians(yaw)
        def part(p):
            poly([(x+scale*(u*math.cos(a)-v*math.sin(a)),y+scale*(u*math.sin(a)+v*math.cos(a))) for u,v in p])
        if bent:
            part([(-149,-12),(15,-12),(15,12),(-149,12)])
            part([(-10,9),(15,9),(15,72),(-10,72)])
            part([(-44,66),(49,66),(2,146)])
        else:
            part([(-144,-14),(41,-14),(41,14),(-144,14)])
            part([(36,-57),(137,0),(36,57)])
    arrow(-175,7778,90,1.,1)
    arrow(-1920,8865,180,.92)
    arrow(-4170,8865,180,.92)
    for xc in [-5530.,-6103.]:
        band(xc,8860.,xc+157.,8884.)
        band(xc-24.,8860.,xc,8974.)
        poly([(xc+43.,8962.),(xc-12.,9035.),(xc-68.,8962.)])
    for lane in (-6800.,-3609.):
        for j in (-1.,1.):
            x=lane+j*400.
            band(x-6.,9850.,x+6.,12684.)
            x=lane+j*343.
            band(x-6.,12645.,x+6.,12976.)
            band(x-6.,13692.,x+6.,15776.)
        for i in range(-5,6):
            x=lane+i*68.
            band(x-18.,10037.,x+18.,10182.)
        for i in range(-4,5):
            x=lane+i*68.
            band(x-18.,13508.,x+18.,13654.)
        band(lane-362.,11422.,lane+362.,11450.)
    arrow(-6800.,10693.,90.,1.33)
    arrow(-3609.,10693.,-90.,1.12)
    for y in (13500.,13668.):band(-8390.,y,-5650.,y+9.)
    for x in (-10290.,-9230.,-2090.,-1250.,1630.):
        for j in [-1.,1.]:
            band(x+j*161.,10300.,x+j*161.+8.,10884.)
        band(x-161.,10882.,x+169.,10892.)
    mark((223.,225.,216.))

def occlusion(pixels):
    """Cast the fixed objects into a single penumbra and a sharper contact pass."""
    rng=np.random.default_rng(28012)
    mask=np.zeros((GROUND,SIZE),'uint8')
    def rectangle(a,b,c,d,level):
        cv.rectangle(mask,xy(a,b),xy(c,d),level,-1,cv.LINE_AA)
    def shade(amount,sigma):
        soft=cv.GaussianBlur(mask,(0,0),sigma)
        for j in range(0,GROUND,128):
            w=soft[j:j+128].astype('f')*(amount/255.)
            # The overcast sky fills the blue channel of the shaded side.
            pixels[j:j+128]=pixels[j:j+128].astype('f')*(1.-w[:,:,None]*np.array([1.,.948,.813],'f'))
        mask.fill(0)
    def project(x,y,h):
        return xy(x+h*SLOPE[0],y+h*SLOPE[1])
    def prism(cx,cy,w,d,h,k=246):
        p=[project(cx+w*dx,cy+d*dy,z)for z in (0,h)for dx,dy in ((-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5))]
        cv.fillConvexPoly(mask,cv.convexHull(np.int32(p)),k,cv.LINE_AA)
    def rod(a,b,width,k=219):
        cv.line(mask,project(*a),project(*b),k,max(1,round(width/PITCH)),cv.LINE_AA)
    def oval(x,y,w,h,k=225):
        cv.ellipse(mask,xy(x,y),(max(1,round(w/PITCH)),max(1,round(h/PITCH))),0.,0.,360.,k,-1,cv.LINE_AA)
    # Depth at the bottom of the yard buildings and beneath the covered gate.
    rectangle(-7310.,11790.,-2900.,12790.,131)
    rectangle(-5880.,11484.,-4550.,13110.,188)
    for x in (-7359.,-6272.,-5783.,-4748.,-4197.,-3075.):
        rectangle(x-51.,11788.,x+51.,12760.,213)
    for x in [-10289.,-3700.,1838.]:
        rectangle(x-1660.,12810.,x+1660.,15840.,228)
    for x in (-8099.,-5820.):rectangle(x-126,14560.,x+126,15760.,217)
    for x,y in APRON:
        rectangle(x-148,y-267,x+146,y+219,205)
    shade(.52,29.)
    # Fixed architectural shadows use the light direction from campus_install.
    for x,y,w,d,h in [(-10289.,14790.,3380.,4075.,1180.),(-3700.,15130.,3392.,4052.,1098.),
                      (1838.,13275.,3364.,4052.,1093.),(-8099.,15155.,256.,1170.,260.),(-5820.,15155.,256.,1170.,260.)]:
        prism(x,y,w,d,h)
    rectangle(-7424.+SLOPE[0]*511,11672.+SLOPE[1]*511,-2867.+SLOPE[0]*511,12831.+SLOPE[1]*511,232)
    for x in (-7359.,-6272.,-5783.,-4748.,-4197.,-3075.):
        prism(x,12240.,112.,816.,501.)
    prism(-5252.,12240.,1150.,1388.,285.)
    for x,y in APRON:prism(x,y,246.,549.,231.,219)
    for x in (-5670.,-5430.,-5190.,-4950.,-4710.):
        prism(x,10742.,20.,20.,86.)
    for x,y in LAMPS+[(s*631.,v) for s in (-1.,1.)for v in (8120.,10480.,13480.,16480.)]:
        h=610. if (x,y) in LAMPS else 521.
        rod((x,y,0.),(x,y,h),17.,222)
        dy=151.*(1. if y<9000 else -1.)
        if (x,y) in LAMPS:
            rod((x,y,h),(x,y+dy,h+55.),13.)
            rod((x,y+dy,h+55.),(x,y+dy*1.46,h+55.),33.)
    for x,y in UTILITY:
        rod((x,y,0),(x,y,977.),28.)
        for z in (816.,928.):rod((x,y-125.,z),(x,y+125.,z),12.)
    for x,y,b,w,h in [(-226.,8046.,519.,597.,452.),(-3212.,8537.,212.,571.,361.),(-5664.,8538.,233.,528.,468.),(-7457.,10633.,0.,492.,277.)]:
        a=(0.,1.) if w in (571.,528.)else (1.,0.)
        base=(x-a[0]*b,y-a[1]*b)
        rod((*base,0.),(*base,h),16.)
        hull=[project(x+w*a[0]*k,y+w*a[1]*k,h+w*f) for k,f in ((-.5,-.125),(.5,-.125),(.5,.125),(-.5,.125))]
        cv.fillConvexPoly(mask,np.int32(hull),231,cv.LINE_AA)
        rod((*base,h-w*.125),(x,y,h-w*.125),15.)
    shade(.246,2.24)
    # Tree shadows are mottled leaf clusters, never a solid disc.
    for species,(x,y,z,yaw,sx,sy,sz,*_) in plants():
        if species in ('Holly','Hazel','Fescue') or abs(x)>13370. or y>17620:continue
        fir=species=='Fir'
        h=(596. if fir else 494.)*sz
        rod((x,y,0.),(x,y,h*.69),16.*sx,211)
        r=(106. if fir else 181.)*sx
        for i in range(21):
            a=(i*.618)%1.*math.tau
            spread=math.sqrt(i/21.)*r*rng.uniform(.58,1.06)
            dh=h*rng.uniform(.62,.98)
            cx=x+spread*math.cos(a)+dh*SLOPE[0]
            cy=y+spread*math.sin(a)+dh*SLOPE[1]
            size=r*rng.uniform(.28,.47)
            oval(cx,cy,size,size*.73,195)
            for k in range(18):
                u,v=rng.normal(0.,size*.68,2)
                oval(cx+u,cy+v,rng.uniform(4.,21.),rng.uniform(4.,24.),int(rng.uniform(76,245)))
    mask[:]=np.multiply(mask,rng.uniform(.65,1.03,mask.shape).astype('f'),dtype='f').clip(0,255).astype('uint8')
    shade(.288,1.84)
    for y in (8452.,9798.):
        for side in (-1.,1.):
            for j in range(39):
                x=side*(1066.+j*320.)
                if y>9300 and (abs(x+6800.)<1190 or abs(x+3609.)<1020):continue
                rod((x-160.,y,54.),(x+160.,y,54.),29.)
                rod((x,y,0.),(x,y,91.),12.)
    for sx in (-1,1):
        for a,b in ((7325.,8340.),(9860.,16588.)):
            rod((sx*509.,a,56.),(sx*509.,b,56.),27.)
    for x in (-6800.,-3609.):
        for side in [-1.,1.]:
            prism(x+502.*side,10949.,43.,1367.,20.)
    shade(.267,1.1)
    for x in (-6800.,-3609.):
        for side in [-1.,1.]:
            k=x+502.*side
            rectangle(k-29.,10243.,k+29.,11677.,243)
            for h in (10362.,11260.,11705.):oval(k,h,33.,33.)
    # Flush drains, kerb seams and bases are readable even with dynamic shadows disabled.
    for x,y in LAMPS+UTILITY:oval(x,y,50.,48.,240)
    for x,y in DRAINS:oval(x,y,55.,21.,198)
    for x,y in APRON:rectangle(x-114,y-232,x+114,y+216,255)
    for x in (-7359.,-6272.,-5783.,-4748.,-4197.,-3075.):
        rectangle(x-79.,11778.,x+79.,12744.,255)
    for x in (-8099.,-5820.):rectangle(x-148.,14534.,x+148.,15728.,255)
    for x in (-11002.,-8950.,-7630.,-5280.,-3170.,-1890.):
        oval(x,10050.,74.,46.,233)
    for a,b in SECTIONS:rectangle(a,9797.,b,9828.,186)
    for a,b in ((X0,-583.),(583.,X1)):rectangle(a,8397.,b,8432.,211)
    for s in (-1.,1.):
        for a,b in [(7260.,8323.),(9860.,16582.)]:
            rectangle(s*518.-14.,a,s*518.+14.,b,214)
    shade(.459,4.1)

def build_tiles(sheet):
    """UV islands for wall panels, drainage, galvanized fittings and signs."""
    rng=np.random.default_rng(935)
    for key,(x0,y0,w,h) in TILES.items():
        dest=sheet[y0:y0+h,x0:x0+w]
        sz=w,h
        x,y=np.meshgrid(np.arange(w,dtype='f'),np.arange(h,dtype='f'))
        wall=lambda n,base,k=1.:texture(n,sz,base,k)
        def ridge(x,p,t=1.):
            u=np.mod(x,p)
            return (-27.*(u<1.4)+21.*((u>1.4)&(u<2.8))-9.*((u>2.8)&(u<5.2)))*t
        def age(length):
            dust=rng.random((1,w),dtype='f')
            dust=cv.GaussianBlur(dust,(9,1),3.0)
            stain=(8.+30.*dust)*np.exp(-y/length)
            stain+=51.*np.exp((y-h)/(length*.47))
            stain+=(dust-.5)*31.
            return stain
        if key=='wall':
            p=wall('box_profile_metal_sheet',(170,177,176),.72)
            p+=(ridge(x,18.)+ridge(x,252.,1.2)-age(56.))[:,:,None]
            p+=(4.*np.sin(x*.016)+3.*np.cos(y*.012))[:,:,None]
            for j in [31,305,594]:
                for i in range(14,w,36):cv.circle(p,(i,j),2,(68.,78.,83.),-1)
        elif key=='cladding':
            p=wall('factory_wall',(150,156,158),.81)
            p+=(ridge(x,28.,.57)+ridge(y,128.,.87)-age(91.))[:,:,None]
        elif key=='cement':
            p=wall('concrete_layers',(144,144,132),1.2)
            p-=age(82.)[:,:,None]
            for xx in (55,w-55):
                for yy in range(79,h,158):
                    cv.circle(p,(xx,yy),5,(107.,104.,98.),-1)
                    cv.circle(p,(xx,yy-2),4,(55.,52.,51.),-1)
        elif key=='shutter':
            p=wall('rusty_metal_shutter_02',(110,124,134),.84)
            p+=(ridge(y,14.,.8)-age(47.)-31.*np.exp(-np.minimum(x,w-x)/16.))[:,:,None]
        elif key=='rust':
            p=wall('rusty_metal_shutter_02',(134,107,88),1.33)
        elif key=='metal':
            p=wall('concrete_layers',(151,160,166),.66)
            p+=(5.*np.sin(y*.08)-15.*np.exp(-y/31.))[:,:,None]
        elif key=='panes':
            p=wall('asphalt_01',(62.,79.,99.),.65)
            p+=((1.-y/h)*37.+7.*np.cos(x*.013))[:,:,None]
            for i in range(12):
                a,b=round(i*w/12.),round((i+1)*w/12.)
                p[:,a:b]*=rng.uniform(.57,1.12)
                p[int(h*.61):,a:b]*=rng.uniform(.6,1.24)
                if rng.random()<.45:
                    height=int(rng.integers(50,294))
                    p[:height,a:b]=p[:height,a:b]*.68+38.
                    p[:height:6,a:b]-=14.
                p[:,a:a+6]=[42,52,56]
                p[:,a+6:a+8]=[166,175,179]
            for j in [6,223,h-9]:
                p[j:j+8]=[42,52,56]
                p[j:j+2]=[123,135,138]
            p-=(32.*np.exp(-y/37.))[:,:,None]
        elif key=='curb':
            p=wall('concrete_layers',(149.,149.,143.),1.2)
            p+=(ridge(x,169.,1.61)-age(11.))[:,:,None]
        elif key=='bricks':
            p=wall('interlocking_concrete_pavers',(159.,137.,120.),1.55)
        elif key=='soil':
            p=.42*wall('withered_grass',(137,123,83),1.14)+.58*wall('brown_mud_leaves_01',(84,82,53),1.17)
        elif key=='siding':
            p=wall('concrete_pavement',(150.,149.,140.),1.52)
        elif key=='yard':
            p=wall('road_damaged_clean',(78.,80.,81.),.95)
            p+=(rng.normal(0.,2.,(h,w))+5.*np.cos(y*.031)+2.*np.sin(x*.019+y*.026))[:,:,None]
        elif key=='gate':
            p=wall('box_profile_metal_sheet',(23.,84.,97.),.55)
            p+=(ridge(x,36.,.86)-age(62.)+7.*np.sin(y*.04))[:,:,None]
        else:
            from os import environ
            normal=Path(environ.get('WINDIR','C:/Windows'))/'Fonts/malgunbd.ttf'
            stage=Image.new('RGB',sz,'#193446')
            pen=ImageDraw.Draw(stage)
            def text(label,size,px,py,fill='#f6f9f8'):
                font=ImageFont.truetype(str(normal),size)
                pen.text((px,py),label,font=font,fill=fill,anchor='mm')
            if key=='line':
                pen.rectangle((0,0,w,h),'#123346')
                pen.polygon([(28,129),(76,41),(167,41),(113,129)],'#23bca8')
                pen.polygon([(85,129),(128,61),(182,61),(141,129)],'#8ddbed')
                text('해 진 조 선',81,426,89); text('HAEJIN SHIPBUILDING',32,813,100)
            if key=='dock':
                pen.rectangle((0,0,w,h),'#df8416')
                text('H A E J I N',119,361,87,'#1d303c'); text('350 t',71,871,100,'#263444')
            if key in ('caution','number','service','stores'):
                fill,fg,title,subtitle={
                    'caution':('#f6bf2e','#24272a','대형차량 주의','CAUTION     HEAVY TRUCKS'),
                    'number':('#11505a','#f5f8f6','S1   선체 조립동','HULL ASSEMBLY     01'),
                    'service':('#243e4a','#f2f6f8','지원센터   02','TECHNICAL  SERVICES'),
                    'stores':('#154574','#f9fcfa','자재 창고   03','MATERIAL  STORAGE')
                }[key]
                pen.rectangle((0,0,w,h),fill)
                pen.rounded_rectangle((11,11,w-12,h-12),6,outline=fg,width=4)
                text(title,52,w//2,67,fg)
                text(subtitle,26,w//2,137,fg)
            if key in ('slow','stop'):
                pen.rectangle((0,0,w,h),'#353e43')
                if key=='slow':
                    pen.ellipse((9,9,375,375),'#cb2f21')
                    pen.ellipse((49,49,335,335),'#f4f4ec')
                    text('20',157,191,172,'#1a2127')
                else:
                    pen.regular_polygon((192,192,188),8,fill='#e9efef')
                    pen.regular_polygon((192,192,171),8,fill='#b43222')
                    text('정지',92,191,128)
                    text('STOP',56,191,239)
            if key=='pip':
                pen.rectangle([0,0,w,h],'#e4ded3')
                pen.rectangle([0,0,w,92],'#2b6975')
                text('안전제일',44,w//2,43)
                text('+',183,w//2,196,'#278054')
                text('SAFETY FIRST',29,w//2,323,'#2f484e')
            p=np.asarray(stage,'f')+rng.normal(0.,2.13,(h,w,1))
        dest[:]=np.clip(p,3.,250.).astype('uint8')
        # Guarantee a gutter before downsizing so panels never borrow a bright neighbour.
        dest[:4]=dest[4];dest[-4:]=dest[-5];dest[:,:4]=dest[:,4:5];dest[:,-4:]=dest[:,-5:-4]

def build():
    cv.setNumThreads(1)
    sheet=np.empty((SIZE,SIZE,3),np.uint8)
    street=source_colors()
    seal(street)
    paint(street)
    occlusion(street)
    sheet[:GROUND]=street
    del street
    build_tiles(sheet)
    Image.fromarray(sheet).save(ART/'T_Approach_diff_4k.png',compress_level=2)
    print('Baked',SIZE,'street atlas with',len(TILES),'tiles,',len(plants()),'plant instances.')
if __name__=='__main__':build()
