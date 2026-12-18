"""Contiguous outdoor walking surface. Negative Y is north on the posted plan."""
from campus_mesh import *
from shapely.geometry import LineString,Polygon,box as rect,Point
from shapely.ops import unary_union
ROAD_Z=-5.0
paths=[]
def deck(m,x0,y0,x1,y1,z=0.,h=13.):
    transform_box(m,x0,y0,x1,y1,z-h,z)
def green(a,b,w=137,m='greenLane',z=.57):
    # Flat strips with a white edge. Keep the intersections continuous.
    x,y=a;dx=b[0]-x;dy=b[1]-y
    l=math.hypot(dx,dy)
    paths.append([a,b,w])
    with local([x,y,z],math.degrees(math.atan2(dy,dx))):
        flat(m,0,-w/2,l,w/2,0.)
        for s in (-1,1):
            flat('chalk',0,s*w/2-3.4,l,s*w/2+3.4,.18)
def curb(a,b,breaks=(),wide=18.,z=9.,gap=140.):
    x,y=a;dx=b[0]-x;dy=b[1]-y;le=math.hypot(dx,dy)
    with local([x,y,0],math.degrees(math.atan2(dy,dx))):
        intervals=[0.]+[v for pair in breaks for v in pair]+[le]
        for left,right in zip(intervals[::2],intervals[1::2]):
            if right-left<10.:continue
            n=math.ceil((right-left)/gap)
            pitch=(right-left)/n
            for i in range(n):
                B(tint('cement',.95+.092*((i*37)%7)/7),left+pitch*(i+.5),0,z-8.,pitch-1.1,wide,16.,.9)
def crossings(x,y,yaw=0.):
    with local([x,y,ROAD_Z],yaw):
        for i in range(-6,7):flat('chalk',i*57.-16.,-126,i*57.+16.,126,.89)
        for s in (-1,1):
            flat('chalk',s*185.-157,s*207.-12.,s*185.+157,s*207.+12.,.76)
def divide(a,b):
    x,y=a;dx=b[0]-x;dy=b[1]-y;dist=math.hypot(dx,dy)
    coord=math.degrees(math.atan2(dy,dx))
    with local([x,y,ROAD_Z],coord):
        for side in (-1,1):
            flat('street',0,side*7.-4.7,dist,side*7.+4.7,.56)
        if dist>520:
            arrow(dist*.5-99,-179,0,.94,'chalk',.77)
            arrow(dist*.5+99,179,180,.94,'chalk',.77)
def drain(x,y,yaw=0.):
    with local([x,y,-4.15],yaw):
        B('rail',0,0,0,79.,32.,.8)
        B('shadow',0,0,.27,73.,28.,.71)
        for i in range(-7,8):B('tool',i*4.95,0,.62,1.93,27.,.64)
        B('steel',0,0,.8,75.,1.7,.65)
def cover(x,y,z=0.):
    Z('rail',x,y,z+.49,.7,33.,20)
    Z('shadow',x,y,z+.81,.57,30.,20)
    Z('tool',x,y,z+1.11,.33,27.,20)
    ring('rail',(x,y,z+1.56),20.,22.,.41,2,20)
    for j in (-1,0,1):
        for i in (-1,0,1):B('dark',x+i*9.,y+j*9.,z+1.43,7.,2.3,.5)
def road_network():
    paths.clear()
    with layer('Platforms','floor',False,'Ground',False):
        # Continuous asphalt under the aprons, 5 cm below the shop floor.
        deck('road',-9310,-8500,9310,7480,ROAD_Z)
        deck('slab',-2040.,-4340.,2040.,-3500.)
        deck('paved',-2040.,2000.,2040.,3070.)
        deck('slab',-2040.,-3500.,-1200.,2000.)
        deck('slab',1200.,-3500.,2040.,2000.)
        deck('slab',-9050.,-8150.,-2820.,3100.)
        deck('slab',2820.,-8150.,9050.,3100.)
        deck('slab',-2820.,-8150.,2820.,-5120.)
        deck('paved',-9060.,3850.,-430.,7210.)
        deck('paved',430.,3850.,9060.,7210.)
        deck('paved',-8990.,3100.,-8310.,3850.)
        deck('paved',8150.,3100.,8990.,3850.)
        deck('slab',-9060.,-8230.,9060.,-8150.)
        deck('road',-1150.,7240.,1150.,18300.,ROAD_Z)
        deck('road',-23100.,8420.,23100.,9810.,ROAD_Z+.13)
    with layer('Curbs','floor',True,'Ground',True,dist=6700):
        for s in (-1.,1.):
            curb((s*2037,-4340),(s*2037,3070),
                 [(67,487),(2002,2372),(5300,5590),(6970,7330)])
            curb((s*2825,-5120),(s*2825,3100),
                 [(1242,1622),(2440,2910),(3530,4750),(6070,6430),(7610,8160)])
            curb((s*2820,-5123),(s*170,-5123),[(777,1110)])
        curb((-2040,3060),(2040,3060),[(1100,1520),(2560,2980)])
        curb((-2038,-4338),(2038,-4338),[(139,499),(3442,3762)])
        for s in (-1,1):
            curb((s*450,3858),(s*8170,3858),[(81,448),(2590,2920),(4620,5500)])
            curb((s*436,4050),(s*436,7130),[(80,501)])
    with layer('RoadPaint','none',False,'Ground',False,dist=10500):
        for s in (-1.,1.):
            x=s*2430
            for a,b in ((-4240,-2370),(-1970,850),(1350,2960)):
                divide((x,a),(x,b))
            for y in (1100.,-2160.):
                crossings(x,y)
            for dx in (-355.,355.):
                for a,b in ((-4270,-2320),(-1975,913),(1288,3010)):
                    if dx*s>0 and a==-1975:
                        line('chalk',(x+dx,-310),(x+dx,b),7.,ROAD_Z+.58)
                    else:line('chalk',(x+dx,a),(x+dx,b),7.,ROAD_Z+.58)
            crossings(s*736.,3460.,90.)
            divide((s*965.,3460.),(s*1940.,3460.))
            for dy in (-352,352):
                line('chalk',(s*919,3460+dy),(s*2050,3460+dy),7.,ROAD_Z+.58)
            divide((s*3010.,3460.),(s*7400.,3460.))
            for dy in (-324,324):
                line('chalk',(s*3080.,3460.+dy),(s*7640.,3460.+dy),7.,ROAD_Z+.58)
            crossings(s*3230.,3460.,90.)
            for y in (-4254.,2907.):
                pavement_text('Limit',s*2430.-(186 if y<0 else -188),y,ROAD_Z+.85,174.,197.,0 if y<0 else 180.)
            crossings(s*1703.,-4730.,90.)
        divide((-1420,-4730),(1420,-4730))
        for dy in (-351,351):line('chalk',(-1961,-4730+dy),(1961,-4730+dy),7.,ROAD_Z+.59)
        for y0,y1 in [(3900.,5380.),(5430.,7335.)]:
            divide((0,y0),(0,y1))
        for s in (-1.,1.):
            line('chalk',(s*390,3910),(s*390,7170),9.,ROAD_Z+.58)
            line('chalk',(s*31,5180.),(s*365,5180.),18.,ROAD_Z+.6)
            line('chalk',(s*30,6580.),(s*365,6580.),18.,ROAD_Z+.6)
        pavement_text('Limit',196.,6725.,ROAD_Z+1.0,183.,214.)
        for x in range(-17500,17600,390):
            for y in (8740,9430):
                flat('chalk',x,y,x+182,y+12,ROAD_Z+1.2)
        for y in (9098.,9124.):
            flat('street',-23000.,y,23000.,y+11.,ROAD_Z+.75)
    with layer('GreenWalk','none',False,'Ground',False,dist=9100):
        for s in (-1,1):
            green((s*1210.,1100.),(s*2040.,1100.),144)
            green((s*2821.,1100.),(s*3738.,1100.),150)
            green((s*741.,3852.),(s*741.,5150.),152)
            green((s*741.,3068.),(s*741.,2490.),154)
            green((s*1701.,2490.),(s*1701.,-4330.),149,z=.89)
            green((s*1700.,-5115.),(s*1700.,-5935.),145)
            green((s*1701.,-2160.),(s*2041.,-2160.),135,z=.51)
            green((s*2819.,-2160.),(s*3730.,-2160.),139)
            for y in (1684.,-109.,-1362.,-3115.):
                arrow(s*1701.,y,-90 if y<0 else 90,.535,'chalk',1.36)
            for x in (1457,1946,3037):
                arrow(s*x,1100.,0 if s>0 else 180,.44,'chalk',1.46)
        green((-1702.,2480.),(1702.,2480.),146,z=.8)
        green((-1702.,-4055.),(1702.,-4055.),150,z=.83)
        green((1201.,-2160.),(1664.,-2160.),122,z=.51)
        green((3242,-2160),(3242,3096),141,z=.88)
        green((-3235,-4445),(-3235,3096),148,z=.89)
        green((741,4158),(3862,4158),136,z=.86)
        green((-741,4158),(-3472,4158),136,z=.86)
        green((3231,4158),(3231,3850),138,z=.59)
        green((-3231,4158),(-3231,3850),138,z=.59)
        green((1392,4625),(1392,7203),146,z=.81)
        green((741,5070),(1392,5070),146,z=.64)
        green((1392,6240),(3697,6240),143,z=.62)
        green((-741,5070),(-1460,5070),146,z=.64)
        green((-1460,4660),(-1460,6980),146,z=.91)
        green((-739,5064),(-739,7085),146,z=.86)
        green((-3205,-3875),(-6024,-3875),144,z=.65)
        green((-5493,-3880),(-5493,-4850),143,z=.73)
        green((3540,-2180),(7825,-2180),145,z=.58)
        green((3670,-2182),(3670,-2817),136,z=.89)
        for x,y,yaw in [(741,4750,-90),(-741,2860,90),(741,2860,-90),(1392,6485,-90),(1392,5409,-90),(-3235,190.,90),(3242,1819,-90)]:
            arrow(x,y,yaw,.61,'chalk',1.24)
    with layer('Drainage','none',False,'Ground',False,dist=5300):
        for y in (-3410.,-1600.,427.,2132.):
            for x in (-2794.,-2068.,2068.,2794.):drain(x,y,90)
        for x in (-1540.,-380.,864.,1604.):
            drain(x,-4370.)
            if abs(x)>465:drain(x,3816.)
        for x,y in [(-2676,555),(-2290,-1290),(2389,1485),(2231,-3491),(-1022,3355),(1109,3570),(-121,-4718)]:
            cover(x,y,-5.)
        for x,y in [(1910,1604),(-1845,-804),(-2984,-1929),(2921,663),(-1188,3025),(1810,4434),(3822,-1403)]:
            cover(x,y,.15)
    db['paths']=paths[:]
