"""One active building dock, travelling gantry and two quayside luffing cranes."""
from field_ship import *
from field_pier import fixed_portal,pedestal_details
DOCK=-12900.
def hook(x,y,z,width=112,shade='saffron',sz=1.):
    with local((x,y,z)):
        B('rail',0,0,47*sz,width*.81,width*.65,149*sz)
        for s in [-1,1]:B(shade,0,s*width*.366,62*sz,width*.97,width*.175,121*sz)
        for j in range(-1,2):
            for s in [-1,1]:
                with local((width*j*.289,s*width*.461,62*sz),21,1):
                    B('wire',0,0,0,width*.133,6,116*sz)
        Z('iron',0,0,-52*sz,79*sz,29*sz,11)
        arc('dark',(39*sz,0,-125*sz),62*sz,18*sz,1,19,8,156,466)
def heavy_rail(x,y,z,d):
    for q in [-1,1]:
        B('darkSteel',x+q*96,y,z+13,43,d,26)
        B('nickel',x+q*96,y,z+29,28,d,9)
    for yy in [y-.5*d,y+.5*d]:
        solid('saffron',x,yy,z+59,269,99,117)
        B('wire',x,yy,z+119,265,109,15)
def goliath(x,y,h=6872,w=9680,m='apricot'):
    # Rail-mounted double beam crane. One leg is fixed and one is braced.
    with local((x,y,0)):
        with surface('Dock · gantry'):
            for sign in [-1,1]:
                xx=sign*w*.5
                B('shadow',xx,0,310,421,3321,327)
                for v in [-1272,-518,518,1272]:
                    B(m,xx,v,217,491,668,253)
                    B('oxide',xx,v,384,507,698,111)
                    for q in [-199,12,209]:
                        X('darkSteel',xx,v+q,125,432,92,11)
                hit(xx,0,226,515,3377,452,trace=2)
                for yy in [-1377,1377]:
                    top=(sign*(w*.5-391),yy*.176,h-287)
                    base=(xx,yy,398)
                    tube_leg(base,top,349 if sign>0 else 411,m)
                    if sign<0:tube_leg((xx-167,yy,403),(top[0]-163,top[1],top[2]),168,'stemRed')
                    for j in np.arange(.13,1.,.179):
                        mid0=np.array(base)*(1-j)+np.array(top)*j
                        mid1=np.array(base)*(1-j-.014)+np.array(top)*(j+.014)
                        tube_leg(mid0,mid1,368 if sign>0 else 439,'pvcWhite')
                tube_leg((xx-sign*158,-883,h*.439),(xx-sign*158,883,h*.439),171,m)
                if sign<0:
                    B('ice',xx-411,426,h*.446,233,284,h*.873)
                    for k in range(8):
                        B('darkSteel',xx-408,433,621+k*739,322,356,72)
                        B('blueGlass',xx-404,587,821+k*739,149,57,246)
                else:
                    tube_leg((xx,-1100,841),(xx-309,758,h*.679),125,'cargo')
                    tube_leg((xx,1100,841),(xx-309,-758,h*.679),125,'cargo')
            top=w+1476
            B('oxide',0,0,h-307,top+44,1117,249)
            for sy in [-1,1]:
                B('stemRed',0,399*sy,h+18,top,389,813)
                B(m,0,399*sy,h+106,top+116,429,681)
                B('pvcWhite',0,399*sy,h+449,top+157,543,91)
                B('steel',0,399*sy,h+507,top,51,41)
                B('stripe',0,631*sy,h-361,top+57,81,74)
                for u in np.linspace(-top*.483,top*.483,18):
                    B('orange',u,617*sy,h+17,25,47,689)
                poster('해 진 조 선',-1485,676*sy,h+49,3622,594,90*sy,'orange',t=29)
                poster('HAEJIN    01',2467,673*sy,h+41,2511,482,90*sy,'orange',t=29)
                B('pvcWhite',top*.45*sy,2,h+648,531,947,231)
                lantern(top*.45*sy,192,h+774,'tail')
            for t in range(10):
                B('stripe',3472,-349,h-832+t*64,129,56,8)
            B('slat',3896,-603,h-683,391,352,502)
            B('marineGlass',3902,-604,h-795,402,377,209)
            B('ice',3896,-603,h-926,429,417,58)
            for s in [-1,1]:
                rail((-5130,698*s),(5147,698*s),113,'pvcWhite',h-372,False,False)
            chart('machine',0,0,9271,342)
            pin('골리앗',-1344,385,'orange',0)
        # Load-free travel. The beam, rails, ropes and two sheaves move as one.
        with surface('Dock · traversing trolley',0,True,None,travel((3930,0,0),89,.036,2)):
            with local((-2138,0,0)):
                B('darkSteel',0,0,h+549,1233,1145,154)
                B('ice',0,0,h+782,1067,856,339)
                B('rail',0,0,h+965,1146,917,37)
                for xx in [-314,310]:
                    Y('rail',xx,0,h+551,1083,113,14)
                    for sy in [-1,1]:
                        X('darkSteel',xx,588*sy,h+609,147,82,11)
                    for s in [-1,1]:
                        Z('wire',xx+s*55,0,h-1957,4366,6,7)
                    Y('iron',xx,0,h-4033,134,88,12)
                B('saffron',0,0,h-4122,922,248,173)
                for xx in [-316,316]:hook(xx,0,h-4332,201,'saffron',1.42)
                rail((-587,513),(597,513),113,'stripe',h+653,False,False)
        with surface('Dock · travelling gear',7480):
            for s in [-1,1]:
                for uu in [-1389,1389]:
                    for j in range(12):
                        B('nickel',s*(w/2.+238),uu,152+j*31,17,134,9)
                    B('stripe',s*(w/2.+236),uu-84,407,18,19,623)
                    B('stripe',s*(w/2.+236),uu+84,407,18,19,623)
                poster('주행 구간   /   접근 금지',(w/2+215)*s,0,326,708,96,0 if s>0 else 180,'gold')
def harbour_crane(code,x,y,yaw=0,height=3150,span=4390,style='skyblue',near=True):
    fixed_portal(code,x,y,height,style,near)
    with local((x,y,0),yaw):
        with surface('Pier · '+code):
            pedestal_details(height,span,style,near)
            B('ice',-169,0,height*.497,1139,1007,217)
            B(style,-447,0,height*.634,663,613,height*.267)
            for s in [-1,1]:
                poster(code,-448,324*s,height*.66,463,177,90*s,'cobalt',t=17)
                tube_leg((-427,s*197,height*.628),(-187,133*s,height*1.193),111,style)
                tube_leg((325,239*s,height*.475),(-187,133*s,height*1.193),99,style)
                tube('wire',(-189,131*s,height*1.173),(span*.93,63*s,height*.973),6.,6)
            B('slat',392,133,height*.665,356,384,485)
            B('marineGlass',422,139,height*.697,337,414,232)
            B('pvcWhite',411,134,height*.697+139.,428,481,51)
            a=np.array([374,0,height*.585]);b=np.array([span,0,height])
            for side in [-1,1]:
                tube_leg(a+[0,163*side,-133],b+[0,60*side,-83],56,style)
            tube_leg(a+[0,0,193],b+[0,0,88],61,style)
            for j in range(16):
                p=j/16;f=(j+1)/16
                a1=a*(1.-p)+b*p; b1=a*(1.-f)+b*f
                for s in [-1,1]:
                    dx=[0,(1-p)*88*s+51*s,-107]
                    tube_leg(a1+dx,b1+[0,0,(1-f)*128+95],32,style)
                    tube_leg(a1+[0,0,(1-p)*128+95],b1+dx,32,style)
            Y('saffron',*b,306,103,12)
            for q in [-1,1]:
                Z('shadow',span+47*q,0,height-652,1323,5,7)
            hook(span,0,height-1363,129,'saffron',1.14)
            if near:chart('machine',0,0,1186,784)
def build_dock():
    with local((DOCK,0,0)):
        with surface('Dock · civil works'):
            chart('dock',0,1366,6114,20831,0,'','dock')
            solid('slipway',0,1425,-1006,6004,20852,112)
            solid('ash',0,11623,-474,6057,253,947)
            for sign in [-1,1]:
                solid('slipway',sign*2945,1396,-474,146,20768,947)
                B('saffron',sign*2892,1396,2,29,20779,12)
                for y in range(-8722,11571,654):
                    B('rail',sign*2866,y,-417,116,47,911)
                    B('steel',sign*2852,y,-297,121,71,53)
                    B('rail',sign*2763,y,-618,111,58,81)
                for z in [-737,-328]:
                    B('slat',sign*2831,1386,z,137,20669,41)
                    B('skyblue',sign*2777,1391,z+69,31,20664,49)
                rail((sign*2997,-8949),(sign*2997,11570),133,'saffron',0)
                heavy_rail(sign*4832,1292,0,19172)
            rail((-2990,11666),(2993,11666),128,'saffron',0)
            solid('darkSteel',0,-8736,-381,5969,457,1236,9)
            B('rail',0,-8725,261,6145,484,44)
            for xx in np.arange(-2797,2954,454):B('skyblue',xx,-8498,-346,125,52,1219)
            poster('제 1 건조 도크',0,-8413,-32,1631,266,90,'navy',t=28)
            for xx in range(-1592,1611,795):
                for yy in range(-7231,10867,650):
                    B('darkSteel',xx,yy,-848,305,272,191)
                    B('wood2',xx,yy,-721,343,299,82)
            pin('1 도크',625,9133,'orange')
            for i in range(8):
                for side in [-1,1]:
                    post_sign('추락 주의',side*3051,-7284+i*2468,144,51,0 if side>0 else 180,'gold',113)
        from field_dock_blocks import blocks
        with local((0.,8700.,-678.),-90.):
            with surface('Dock · hull blocks'):blocks()
        with surface('Dock · erection boards',6590):
            # Rail-mounted diagram at the open frames on the bow end.
            for y in [-3242.,-3025.]:
                B('slat',3038.,y,129.,13.,13.,204.)
                for h in [74.,122.]:B('zinc',3017.,y,h,62.,19.,12.)
            poster('D 16   /   04',3048.,-3134.,191.,269.,77.,0,'navy',t=7.)
            for j in range(4):
                B('chalk',3051.,-3213+53*j,142.,8.,25.,8.)
    goliath(DOCK,1750)
    viewpoint('Goliath',(-2294,15053,2655),(-12771,2715,2659),73.)
    viewpoint('Keel',(-9027,-7096,1244),(-12841,4455,534),76.)
    viewpoint('DryDock',(-2499,14243,10216),(-12875,1270,830),63.)
