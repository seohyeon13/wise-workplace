"""Site perimeter, covered entrance, foot routes, lights and directional signs."""
from campus_office import *
GATE_SPAWN=[-738.,6885.,95.]
def enclosure(a,b,h=206.,gap=267.,m='mint',base=32.,mesh=True):
    le=math.dist(a,b)
    n=math.ceil(le/gap)
    with local([a[0],a[1],0.],math.degrees(math.atan2(b[1]-a[1],b[0]-a[0]))):
        if mesh:
            # A depth-tested punched panel in 2.3 metre sections.
            for j in range(n):
                u,v=j*le/n,(j+1)*le/n
                patch('chain_',[(u,0.,base),(u,0.,h),(v,0.,h),(v,0.,base)],[(0,(h-base)*.01),(0,0),((v-u)*.01,0),((v-u)*.01,(h-base)*.01)])
        if base>0:B('cement',le/2,0.,(base-13.)*.5,le,27.,base+13.)
        for i in range(n+1):
            u=i*le/n
            B(m,u,0.,h*.5,8.,9.,h)
            B('rail',u,0.,h,10.,11.,4.)
        for z in [base+7.,h-7.]:B(m,le*.5,0.,z,le,6.,8.)
def edge():
    for side,seg in {
        'WestFence':[((-9070.,-8240.),(-9070.,7240.))],
        'EastFence':[((9070.,-8240.),(9070.,7240.))],
        'NorthFence':[((-9070.,-8240.),(9070.,-8240.))],
        'GateFence':[((-9070.,7240.),(-1120.,7240.)),((1724.,7240.),(9070.,7240.))]
    }.items():
        with layer(side,'solid',True,'Boundary',False):
            for a,b in seg:enclosure(a,b,221.,265.,'mint',39.)
    with layer('FrontGates','solid',True,'G1',False):
        # A closed boundary has substantial visible geometry, even at both paths.
        for x,x1 in [(-1120.,-406.),(-406.,0.),(0.,406.),(406.,1724.)]:
            w=x1-x
            with local([(x+x1)*.5,7240.,-6.]):
                for a in (-1,1):
                    B('dark',a*w*.5,0.,151.,25.,29.,314.)
                    B('alu',a*w*.5,0.,315.,33.,35.,9.)
                for i in range(int(w/17.)):
                    B('baydark',-w/2+12.+i*17.,0.,121.,6.,7.,225.)
                for v in (25.,185.,229.):
                    B('rail',0.,0.,v,w,9.,12.)
                B('bay',0.,0.,111.,w,17.,39.)
                if w<565.:badge('Exit',0.,-14.,110.,129.,41.,-90.,'dark',7.)
        for x in (-1148.,1726.):
            B('rail',x,7240.,185.,85.,90.,370.)
            B('frost',x,7240.,371.,94.,101.,24.)
            Z('day',x,7240.,398.,29.,19.,10)
def sign_board(x,y,yaw=90.,s=1.,name=''):
    # 1.25:1 real directory texture. The raised pin uses the very same world
    # transform as the raster street plan in campus_directory.py.
    from campus_directory import uv
    u,v=uv(x,y)
    w=245.*s;h=196.*s;z=54.+h*.5
    with local([x,y,0.],yaw):
        for sign in (-1.,1.):
            B('baydark',0.,sign*w*.536,.5*z+.25*h,14.,12.,z+h*.5)
            B('rail',0.,sign*w*.536,5.,41.,27.,10.)
            B('street',0.,sign*w*.536,z+6.,14.5,12.6,17.)
        B('baydark',0.,0.,z,14.,w+15.,h+19.,1.5)
        B('ash',8.,0.,z,4.,w+7.,h+7.)
        patch('plan_',[(10.4,w*.5,z-.5*h),(10.4,w*.5,z+.5*h),(10.4,-w*.5,z+.5*h),(10.4,-w*.5,z-.5*h)],
            [(0.,1.),(0.,0.),(1.,0.),(1.,1.)])
        X('chalk',10.9,(.5-u)*w,z+(.5-v)*h,1.,4.1*s,12)
        X('signal',11.55,(.5-u)*w,z+(.5-v)*h,1.,3.2*s,12)
        B('baydark',6.,0.,z+.5*h+10.,51.,w+48.,7.)
        B('day',24.,0.,z+.5*h+6.,11.,w*.85,2.)
        badge('Logo',-11.,0.,z,w*.87,h*.25,180.,'dark',4.)
    db.setdefault('boards',[]).append(dict(x=x,y=y,yaw=yaw,name=name,scale=s))
def way(x,y,yaw,signs):
    with local([x,y,0.],yaw):
        B('dark',0.,0.,143.,11.,13.,285.)
        B('rail',0.,0.,5.,29.,29.,10.)
        B('street',0.,0.,48.,12.,14.,11.)
        for j,(k,a) in enumerate(signs):
            z=261.-48.*j
            B('dark',9.,0.,z,9.,195.,47.)
            badge(k,14.3,-22.5,z,145.,43.,0.,thick=0)
            if a:badge(a,14.3,74.,z,43.,43.,0.,thick=0)
def barrier(x,y,s):
    with local([x,y,-5.]):
        B('cement',0.,0.,8.,51.,54.,17.,2.)
        B('saffron',0.,0.,66.,37.,38.,111.,3.)
        B('dark',0.,0.,118.,39.,41.,19.,3.)
        Y('rail',0.,0.,112.,56.,13.,10)
        Y('ash',0.,s*28.,112.,5.,11.,10)
        Z('orangeGlow',0.,0.,144.,24.,7.,12)
        for a in (-1.,1.):
            B('rail',0.,a*20.,47.,26.,3.,46.)
            for j in range(4):B('shadow',0.,a*22.,36.+7.*j,18.,1.6,2.6)
        with local([0.,s*24.,114.],s*7.,1):
            B('frost',s*159.,0.,0.,346.,6.,11.)
            for j in range(6):B('signal',s*(24.+53*j),0.,0.,26.,6.6,11.6)
            B('shadow',s*167.,0.,-7.,336.,3.,3.)
def security():
    with layer('G1Entrance','solid',True,'G1'):
        # Single long canopy, with a bridge-width gap clear of the street.
        for x in (-1069.,-471.,476.,1129.):
            for y in (5380.,6144.):
                B('rail',x,y,310.,51.,50.,619.)
                B('cement',x,y,64.,81.,83.,127.,3.)
                B('bay',x,y,368.,62.,65.,511.)
                B('street',x,y,475.,63.,66.,17.)
                with local([x,y,559.],45 if x<0 else -45,1):B('baydark',0.,0.,0.,224.,21.,23.)
        B('baydark',31.,5764.,628.,2399.,925.,96.)
        B('slat',31.,5764.,686.,2415.,957.,38.)
        B('rail',31.,5764.,708.,2289.,867.,16.)
        for i in range(24):B('ash',-1077.+96.*i,5764.,720.,5.,882.,11.)
        for i in range(-8,9):B('alu',i*133.,5764.,579.,9.,879.,5.)
        for i in range(-2,3):
            for j in (-1,1):B('day',i*394.,5764.+j*293.,576.,36.,185.,7.)
        for s in (-1.,1.):
            y=5764.+s*468.
            B('baydark',32.,y,666.,2413.,39.,197.)
            B('mint',34.,y+s*18.,579.,2424.,13.,19.)
            B('street',36.,y+s*24.,760.,2428.,12.,11.)
            badge('Gate',0.,y+s*24.,666.,786.,145.,90.*s,'baydark',7.)
            badge('Mark',-818.*s,y+s*23.,666.,313.,151.,90.*s,'baydark',6.)
            badge('G1',845.*s,y+s*23.,666.,412.,127.,90.*s,'baydark',6.)
            for x,k in ((-202.,'DoorOut'),(204.,'DoorIn')):
                for sign in (-1,1):B('slat',x+sign*119.,y-sign*3.,541.,6.,6.,93.)
                B('dark',x,y,498.,352.,25.,77.)
                badge(k,x,y+s*13.,498.,263.,62.,90.*s,thick=0)
                Z('alu',x+150.,y,503.,46.,19.,12)
                Y('tail' if s*x<0 else 'greenGlow',x+150.,y+s*17.,501.,22.,15.,12)
        # Dark recesses and a real walkable door into the guard cabin.
        with local([850.,5755.,0.]):
            with local([-244.,0.,0.],180.):
                pane(641.,-64.,True)
                badge('G1',21.,0.,263.,263.,63.,0.,'dark',5.)
            for u in (-1.,1.):
                with local([0.,320.*u,0.],90.*u):
                    sheet(487.,0.,339.,0.,18.,'cladding',101.)
                    glass(0.,171.,433.,151.,3,x=5.,m='marineGlass')
                    with local([-20.,0.,0.],180.):glass(0.,171.,412.,150.,3,x=5.,m='coolGlass')
                    badge('Guard',26.,0.,296.,275.,71.,0.,'dark',8.)
            with local([244.,0.,0.]):
                span(-320.,-273.,341.,'bay')
                span(-121.,320.,341.,'bay')
                span(-273.,-121.,341.,'bay',245.)
                with local([0.,-197.,0.]):opening(152.,22.,1.,'Guard','bay',0.,247.,False)
                glass(96.,173.,342.,145.,3,x=6.,m='blueGlass')
                badge('Visit',14.,101.,275.,235.,65.,0.,'dark',7.)
                B('rail',37.,99.,104.,78.,401.,11.)
                with local([-21.,98.,0.],180.):glass(0.,170.,299.,141.,3,x=3.,m='coolGlass')
                badge('Notice',17.,208.,168.,92.,58.,0.,'rail',3.)
                B('paper',43.,201.,111.,32.,41.,3.)
                B('baydark',47.,166.,117.,18.,18.,23.,1.)
                badge('Button',57.,166.,119.,14.,9.,0.,'dark',1.)
            B('bay',0.,0.,345.,634.,767.,39.)
            B('frost',0.,0.,369.,660.,791.,17.)
            roofvent(2.,98.,379.,122.,95.)
            B('day',0.,33.,322.,41.,187.,5.)
            for x in (-167.,144.):B('plaster',x,82.,39.,91.,346.,78.,2.)
            for x in (-165.,146.):B('wood',x,83.,81.,94.,349.,8.,1.3)
            counter_pc(-173.,-37.,86.,0.)
            counter_pc(141.,125.,86.,180.)
            staffchair(-71.,56.,178.)
            staffchair(57.,138.,5.)
            planter(-169.,-233.,.77)
        for s in (-1,1):
            barrier(366.*s,5874.+s*159.,-s)
            Z('dark',303.*s,6285.,78.,156.,6.,11)
            B('dark',303.*s,6285.,166.,51.,41.,56.)
            badge('Off' if s==-1 else 'On',303.*s,6308.,166.,44.,31.,90.,'rail',3.)
        for u in (492.,-483.):
            for v in (5110.,6331.,6565.):bollard(u,v,98.,8.)
        stand('Limit',516.,6804.,189.,88.,88.,90.,'dark',1)
        stand('Stop',-483.,4836.,183.,93.,88.,-90.,'dark',1)
        for u in (5621.,5798.,6080.):
            bollard(1560.,u,78.,6.)
    db['doors']['Gatehouse']=[1094.,5558.,76.]
    db['entry']=GATE_SPAWN
    with layer('Plaza','solid',True,'G1'):
        # A three-dimensional monolith at the front planting bed.
        with local([-2258.,5818.,0.],90.):
            B('cement',0.,0.,21.,227.,1094.,44.,5.)
            B('rail',0.,0.,43.,191.,1015.,36.,3.)
            B('baydark',0.,0.,159.,116.,979.,197.,3.)
            B('mint',9.,0.,263.,123.,991.,21.)
            for i in range(8):
                B('ash',55.,443.-i*23.,158.,23.,11.,184.)
            B('dark',-7.,-388.,292.,127.,262.,481.,3.)
            B('mint',-7.,-388.,541.,132.,265.,27.)
            badge('Mark',64.,-388.,423.,245.,157.,0.,'dark',8.)
            badge('G1chip',63.,-388.,188.,206.,164.,0.,'dark',6.)
            badge('Gate',65.,4.,163.,505.,131.,0.,'dark',5.)
            badge('Logo',-75.,0.,167.,522.,132.,180.,'dark',7.)
            for v in (-372.,-182.,81.,219.):B('day',96.,v,64.,20.,53.,7.)
        for x in (-1244.,1193.):planter(x,6367.,1.17)
def navigation():
    with layer('Directories','solid',True,'Wayfinding',dist=7800.):
        for args in [(1112.,4816.,29.,1.,'G1 정문'),(-1206.,4560.,21.,.88,'G1 주차장 방향'),
                     (-336.,2197.,90.,.96,'A1 남측 광장'),(1465.,762.,33.,.86,'A1 동문'),
                     (-1465.,1465.,-146.,.86,'A1 서문'),(-3584.,-1575.,5.,.96,'B1 조립동'),
                     (3560.,1729.,180.,.85,'C1 기술사무동'),(1531.,-3782.,-65.,.91,'D1 물류동'),
                     (2957.,-1976.,24.,.8,'D2 물류센터'),(4674.,4445.,144.,1.,'R1 휴게공원')]:
            sign_board(*args)
    with layer('Directions','solid',True,'Wayfinding',dist=6860.):
        for x,y,yaw,signs in [
              (-1118.,3937.,90.,[('A1','Front'),('B1','Left'),('C1','Right')]),
              (1014.,3927.,90.,[('A1','Front'),('D2','Right'),('R1','Right')]),
              (1052.,2260.,90.,[('A1','Right'),('C1','Right'),('B1','Left')]),
              (-1052.,2260.,90.,[('A1','Left'),('B1','Left'),('B2','Left')]),
              (1957.,1413.,90.,[('A1','Left'),('C1','Right'),('D1','Front')]),
              (-1962.,1433.,90.,[('A1','Right'),('B1','Left'),('B2','Front')]),
              (1962.,-1852.,90.,[('D1','Left'),('D2','Right'),('E1','Front')]),
              (-1956.,-1854.,90.,[('B1','Left'),('B2','Left'),('E1','Front')]),
              (-2951.,-3503.,90.,[('B2','Left'),('E1','Right')]),
              (3438.,-1350.,90.,[('D2','Front'),('D1','Left')]),
              (3464.,1378.,-90.,[('C1','Left'),('A1','Right'),('Main','Front')]),
              (-3477.,1445.,-90.,[('A1','Left'),('B1','Right'),('Main','Front')]),
              (1959.,2851.,-90.,[('Main','Front'),('R1','Left')]),
              (-1942.,2821.,-90.,[('Main','Front'),('P1','Right')]),
              (2734.,4510.,0.,[('A1','Right'),('Main','Front')])
        ]:way(x,y,yaw,signs)
        for s in (-1,1):
            for x,y,a in ((1874.,1297.,90.),(1893.,-1962.,90.),(2931.,904.,-90.),(2984.,-2345.,-90.)):
                stand('Cross',x*s,y,189.,104.,53.,a,'rail',1)
    with layer('WalkRails','solid',True,'Wayfinding',dist=8150.):
        for s in (-1,1):
            for a,b in [(-3723.,-2452.),(-1816.,-453.),(-145.,741.),(1668.,2392.)]:
                postrail((s*2005.,a),(s*2005.,b),85.,'saffron',205.)
            for a,b in [(-1889.,-350.),(-160.,725.),(1456.,2637.)]:
                postrail((s*2868.,a),(s*2868.,b),85.,'saffron',205.)
            postrail((s*468.,3915.),(s*468.,4543.),91.,'mint',185.)
            postrail((s*942.,3020.),(s*1810.,3020.),88.,'saffron',190.)
            postrail((s*58.,3020.),(s*527.,3020.),88.,'saffron',190.)
            for x,y in [(615.,3019.),(861.,3019.),(617.,3889.),(868.,3889.),(3110.,3042.),(3368.,3042.)]:
                bollard(s*x,y,89.,6.)
        # A natural end to the marked path at the north wall of D1.
        for s in (-1.,1.):postrail((s*693.,-4285.),(s*1360.,-4285.),91.,'mint',227.)
def street_lights():
    with layer('CampusLight','solid',True,'Lighting',at=[0.,0.,0.],dist=8890.):
        Z('cement',0.,0.,18.,36.,22.,12)
        Z('dark',0.,0.,39.,12.,17.,12)
        Z('zinc',0.,0.,356.,626.,11.,12,r2=6.)
        Z('rail',0.,0.,81.,79.,13.,9)
        Z('street',0.,0.,116.,8.,14.,9)
        Z('dark',0.,0.,612.,16.,9.,9)
        tube('alu',(0.,0.,628.),(66.,0.,673.),4.2,8)
        X('zinc',97.,0.,673.,77.,4.2,8)
        B('rail',168.,0.,673.,112.,32.,15.,4.)
        B('frost',175.,0.,667.,85.,30.,9.,3.)
        B('day',179.,0.,662.,72.,28.,3.)
        for j in range(4):B('dark',132.+6.*j,0.,682.,3.,26.,6.)
    lights=[(s*1930.,y,0. if s>0 else 180.) for s in (-1.,1.) for y in (-3945.,-2741.,-715.,433.,2100.)]
    lights+=[(s*2912.,y,180. if s>0 else 0.) for s in (-1.,1.) for y in (-3191.,-1166.,343.,1830.)]
    lights+=[(x,2945.,90.) for x in (-7610.,-5800.,-3865.,-1345.,151.,1488.,3829.,6068.,7666.)]
    lights+=[(x,3973.,-90.) for x in (-7682.,-4271.,-2289.,2263.,5523.,7554.)]
    lights+=[(x,-5298.,90.) for x in (-2031.,-380.,1437.,2480.)]
    lights+=[(s*535.,y,0. if s<0 else 180.) for s in (-1.,1.) for y in (4650.,7020.)]
    for i,(x,y,yaw) in enumerate(lights):
        if i:instance('CampusLight%02d'%i,'CampusLight',[x,y,0.],yaw)
        else:at('CampusLight',[x,y,0.],yaw)
def entry():
    edge();security();navigation();street_lights()
