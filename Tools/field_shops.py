"""Visited parts of the civilian yard, from the badge office to assembly.
The shipyard is its own continuous world. +y is toward the visitors' car park."""
from field_dock import *

def badge_office():
    with surface('Y1 · covered gate'):
        # Visitor check-in is on a separate pad between the two truck lanes.
        for u in [-1211,-89,462,1497,1986,3073]:
            B('cement',u,13093,11,104,871,21)
            for v in [12752,13494]:
                solid('ice',u,v,268,58,68,536)
                B('skyblue',u,v,115,61,73,229)
                for h in [43,113,183]:B('foundry',u,v,h,63,75,24)
        B('pvcWhite',931,13088,534,4719,1093,63)
        B('foundry',931,13088,586,4706,1065,116)
        B('turquoise',931,13088,652,4731,1086,18)
        B('day',931,13637,527,4629,12,9)
        for x,label in [(-677,'출차    EXIT'),(2514,'입차    IN')]:
            poster(label,x,13573,588,490,96,90,'navy')
            for y in [12830,13241]:
                B('rail',x,y,493,198,42,14)
                B('day',x,y,484,179,39,7)
            B('saffron',x-358,13125,58,47,46,116)
            B('ice',x-39,13137,96,635,14,16)
            for t in range(8):B('red',x-307+77*t,13137,96,31,15,17)
            hit(x-31,13137,56,703,20,106,trace=3)
        for x,tag in [(192,'방문증 발급'),(1742,'안내소')]:
            solid('ash',x,13092,169,398,623,338)
            B('foundry',x,13092,72,411,638,143)
            B('blueGlass',x,13092,212,404,628,135)
            B('cladding',x,13092,324,438,685,59)
            for t in [-1,1]:
                for yy in [-303,7,303]:B('ice',x+201*t,13092+yy,210,9,12,140)
            B('rail',x,13408,139,386,39,9)
            poster(tag,x,13438,323,306,44,90,'cobalt')
        poster('해진조선     HAEJIN   SHIPBUILDING',1009,13647,589,1784,125,90,'navy')
        for s in [-1,1]:
            x=995+s*224
            solid('darkSteel',x,13219,54,67,166,108)
            B('nickel',x,13218,111,73,171,14)
            B('dark',x,13259,121,53,68,12)
            B('emerald',x,13257,128,43,51,3)
            poster('방문 등록',x,13305,72,57,24,90,'info')
            crash((x,13124),(x,12663),94,'rail')
            for y in [12787,13269]:B('day',x, y,497,195,19,11)
        B('darkSteel',993,13362,434,386,34,72)
        for u in [-146,146]:B('darkSteel',993+u,13362,485,13,15,119)
        poster('Y1    방문자 통로     ↑',993,13384,433,369,58,90,'kelp')
        poster('정문    /    본단지 셔틀',993,13341,434,369,58,-90,'navy')
        person('방문 안내',575,13462,0,49,'Clerk',0,1,'Dock')
        chart('hall',968,13091,4719,1004,0,'Y1','navy')
        pin('정문',998,13277,'navy')
        vehicle('CarMarine',364,14269,90,1.075,1.)
        person('협력사 셔틀',682,14187,0,1,'Clerk',0,1,'Dock',1.008)
        post_sign('본단지   /   셔틀 승차장',401,13855,218,41,90,'navy',194)
        rim(365,14265,357,699,'chalk',.94,6)
        for sx in [-1,1]:
            fence((sx*2170+931,13092),(18720 if sx>0 else -7398,13092),209)
    with surface('Y1 · administration'):
        # Office frontage and continuous strip windows overlook the visitor plaza.
        with local((7835,14666,0)):
            w=5456
            solid('cladding',0,0,1002,w,1700,2004)
            chart('hall',0,0,w,1700,0,'지원동','cobalt')
            for j in range(6):
                z=201+j*323
                B('marineGlass',0,0,z,w+19,1722,177)
                B('rail',0,0,z-104,w+56,1761,32)
                for xx in np.arange(-2674,2675,355):B('ice',xx,0,z,18,1737,186)
            for dx in [-2212,-546,2250]:B('pvcWhite',dx,0,1031,225,1820,2062)
            B('skyblue',92,0,2024,w+141,1826,109)
            B('foundry',-2446,0,1754,673,1894,655)
            poster('해진조선',-2784,0,1749,1564,247,180,'navy')
            for dx in [-1887,-1060,331,1603]:
                B('rail',dx,144,2168,463,511,312)
                for t in [-105,105]:Z('wire',dx+t,144,2323,29,86,16)
            B('blueGlass',-2768,0,190,121,1166,378)
            B('foundry',-2909,0,398,535,1307,51)
            poster('방문지원센터    /    본관',-3178,0,396,577,64,180,'cobalt')
            for yy in [-564,564]:solid('nickel',-3100,yy,195,19,19,399)
            pin('지원동',0,255,'cobalt')
        for x in [-6946,-3430,12521,16090]:
            green(x,15643,2988,429,6,abs(x))
            for j in range(7):
                xx=x+j*393-1179
                rim(xx,14559,365,625,'chalk',.78,6)
                if (x+j)%4:vehicle(['CarQuartz','CarGraphite','CarCloud','CarMarine','CarGarnet'][(x+j)%5],xx,14522,90,1.)
        for x in [-5031,14517]:green(x,13446,4288,404,8,abs(x-1))
        green(3679,14879,477,1811,4,873)
        for x in [-5448,4182,7734,16082]:
            streetlight(x,15382,-90)
    with surface('Y1 · orientation'):
        post_sign('↑    의장 안벽   Q1',1375,-5360,199,41,90,'kelp',211)
        # One visitor map on the verge, clear of the middle of the walkway.
        x=576
        B('pvcWhite',x,11242,151,382,26,302)
        B('skyblue',x,11242,288,401,47,55)
        poster('해진조선   /   사업장 안내',x,11270,287,394,51,90,'navy')
        for j,label in enumerate(['01     의장 자재창고     P1    ←','02     선각 제관 공장    S1    ←','03     대조립 공장       S2    →','04     의장 안벽         Q1    ↑']):
            poster(label,x,11259,229-49*j,359,43,90,'ice')
        hit(x,11242,152,377,39,304,trace=2)
    viewpoint('Welcome',(1374,14805,205),(903,13084,343),76)
    viewpoint('Badges',(-1403,14310,748),(1442,13081,301),76)

def supply():
    shed('P1','의장 자재창고',-4180,9130,5120,4660,900,'ocean','cobalt',
         front=[(-619,672,424,'의장품 하역'),(1992,165,246,'P1   출입문')],right=[(-612,668,422,'조명 공사   /   자재 입고')])
    with surface('P1 · inbound stores',8140):
        strip((-5161,9742),(-1277,9742),203,.86)
        strip((-4799,11311),(-4799,9881),217,.78)
        for y in [7350,8099,9102,10550]:
            rack(-2742,y,0,5,3,279,139,155,0,'skyblue',y in [8099,10550])
            chart('machine',-2742,y,1391,147)
        for x in [-6330,-5630]:
            rack(x,9868,0,5,4,299,135,128,90,'ocean')
            chart('machine',x,9868,140,1501)
        for col in range(3):
            for row in range(2):
                x=-4079+col*285;y=10713+row*272
                carriage(x,y,1,168,14,146)
                tote(x,y,15,162,139,145,True)
                hit(x,y,83,166,139,166,trace=2)
        locker(-3803,7043,0,129,'ash','조명 자재')
        locker(-3962,7043,0,129,'rail','공구 대여')
        cart(-3595,10541)
        vehicle('SupplyVan',-5920,12036,178,.96)
        # See IN-06 and QC-18 in the production layer.
    with local((-4551,8124,0)):
        with surface('P1 · lamp store',5137):
            # Low enclosed electrical stock room. The underside is exactly 240 cm above the slab.
            divider(-1740,902,-978,243,'cladding','slat')
            for xx in [-1740,902]:
                solid('cladding',xx,-279,120,16,1406,240)
                B('foundry',xx,-279,36,18,1410,72)
                B('steel',xx,415,130,19,17,261)
            B('cladding',-419,-279,251,2659,1419,22)
            B('ocean',-419,437,287,2678,41,99)
            for xx in [-844,521,-1269]:
                B('ice',xx,412,125,28,25,251)
                hit(xx,412,124,28,25,251)
            for u in [-334,77,480]:
                B('alu',u,-231,236,14,1379,8)
                B('slat',u,-798,230,841,17,13)
                if u!=77:
                    B('slat',u,4,231,145,28,9)
                    B('day',u,4,226,137,22,4)
            rack(-1203,-675,0,3,2,208,89,104,0,'slat',True)
            rack(-544,-775,0,2,2,204,99,104,0,'skyblue')
            for x in [26,132]:
                B('tool',x,6,234,8,48,12)
                Z('rail',x,6,226,8,3.7,7)
            B('alu',78,6,224,153,21,8)
            B('wire',78,6,219,138,6,2)
            cord('wire',[(113,4,232),(132,9,213),(105,8,196),(96,4,223)],1.3,6,5)
            workbench(-493,-119,0,229,92,85,'teal')
            B('day',-492,-121,89,138,16,6)
            B('motor',-476,-80,88,169,9,7)
            B('skyblue',-534,-142,101,86,26,31,2)
            B('wire',-534,-142,117,45,8,6)
            cart(487,-292,0,157,88)
            tote(489,-281,30,118,54,63,False)
            rim(21,3,478,341,'stripe',.8,6)
            for a in [-1,1]:
                crash((323*a,-231),(323*a,311),98)
            delim(12,314,0,597,88,'조명 공사  /  출입 통제')
            cone(-332,437,18,63)
            cone(322,432,18,63)
            chart('machine',0,98,618,427)
            info_window(6,1,34,-682,153,'설치 준비','발판 점검 기록',90,204,39)
            B('ash',34,-697,132,221,16,124)
            for xx in [-56,119]:B('rail',xx,-695,57,12,12,113)
        def ladder(px,py):
            with local((px,py,0),19):
                for s in [-1,1]:
                    for p in [-1,1]:
                        tube_leg((s*31,p*47,5),(s*31,p*6,146),5.7,'alu')
                        B('wire',s*31,p*47,4,8,11,7)
                    B('slat',s*31,0,77,4,56,5)
                    for j in range(5):B('zinc',0,s*(41-7*j),23+j*25,63,11,4)
                B('skyblue',0,0,147,72,24,11,2)
                B('stripe',0,0,153,68,23,2)
                hit(0,0,73,68,88,146,trace=3)
        with surface('P1 · stepladder',3430,True,family(6,0,1),pivot=(-38,8,0)):
            ladder(-38,8)
        with surface('P1 · stored ladder',3430,True,family(6,1)):
            ladder(-158,-288)
        from field_items import stage_center,stage_outer
        for other in [0,1]:
            condition=family(6,1+32*other,0 if other else 32)
            width=61.-other*22.
            x0=74.+other*61.
            with surface('P1 · working floor %d'%other,3430,True,condition):
                with local((x0,9,.3)):stage_center()
                hit(x0,9,20.,106.+width*2.,105.,40.,trace=3)
                poster('발판 점검 완료',x0,60.,34.,48,10,90,'kelp',t=1.1)
            for side in [-1,1]:
                with surface('P1 · side %d/%d'%(other,side),3430,True,condition):
                    with local((x0,9,.3)):stage_outer(side,width)
        station(6,-19,666,zone='해진조선   /   P1 신축 의장 자재창고')
        viewpoint('Lamp',(-347,677,178),(69,26,111),66.)
        viewpoint('LowRoom',(259,251,139),(-74,-62,138),76.)
    route(6,(991,11608,0),(764,9753,0),(-1251,9742,0),(-2239,9731,0),(-4498,9741,0))
    viewpoint('Stock',(-2226,10333,424),(-5100,8348,213),78.)

def curve_section(x,y,base,w=1333,d=642,h=478,shade='oxide',yaw=0,ident=''):
    """Separated double-bottom units with frames and an open, stiffened turn of bilge."""
    with local((x,y,base),yaw):
        for q in [-1.,1.]:
            xx=w*q*.315
            B('darkSteel',xx,0,38,93,d+7,76)
            B('sand',xx,0,81,105,d+16,10)
        for s in [-1,1]:B(shade,0,s*d*.32,117,w-45,13,65)
        B(shade,0,0,98,w,d,24)
        for j in range(4):
            at=d*(.48-.177*j)
            B('auburn',0,at,144,w,14,54)
            B(shade,0,at,172,w,43,8)
        ys=[-.043*d,-.216*d,-.384*d,-.46*d,-.47*d]
        zs=[133,178,.61*h,.828*h,h]
        for j in range(4):
            t=ys[j],zs[j];v=ys[j+1],zs[j+1]
            a,b=[np.asarray([w*p,*t]) for p in [-.5,.5]]
            c,e=[np.asarray([w*p,*v]) for p in [.5,-.5]]
            face(shade,[a,b,c,e]);face(shade,[e,c,b,a])
            B('auburn',0,*v,w,22,21)
        frames=np.linspace(-w*.49,w*.49,max(5,int(w/177)+1))
        for xx in frames:
            B('auburn',xx,.184*d,201,12,.63*d,95)
            B(shade,xx,.184*d,241,39,.63*d,14)
            for j in [1,2,3]:
                tube_leg((xx,ys[j]+46,zs[j]+58),(xx,ys[j+1]+46,zs[j+1]+34),24,shade)
                tube_leg((xx,ys[j],zs[j]),(xx,ys[j]+46,zs[j]+58),15,'auburn')
            B('auburn',xx,-d*.071,199,23,d*.192,69)
        if ident:poster(ident,0,d*.5+6,160,233,73,90,'maroon')
        hit(0,0,h*.49,w,d,h*.97,trace=2)
        chart('machine',0,0,w,d)

def welder(x,y,yaw=0,num=21,shade='skyblue'):
    with local((x,y,0),yaw):
        # Wire feeder, guarded gas bottle, torch loom, power source and separate supply cabinet.
        cart(0,0,1,138,86,'darkSteel')
        B(shade,4,-3,68,109,65,73,2)
        B('shadow',3,30,71,96,3,59,2)
        B('rail',1,33,81,81,3,29)
        for j in range(6):B('rail',-4,32,42+j*3,56,2,1.)
        for xx in [-12,14]:
            Y('wire',xx,37,77,9,6.3,12)
            Y('saffron',xx,41,77,2,3.2,10)
        B('signal',33,36,81,7,6,10)
        poster('본체 OFF',-6,37,91,43,9,90,'ice',t=1.)
        B('nickel',-4,-6,111,54,29,13)
        B('foundry',-6,-8,131,62,35,29,2.)
        for m,r,l in [('rail',21,23),('auburn',18,24),('wire',7,26),('zinc',2.8,29)]:
            Y(m,-22,-1,132,l,r,16)
        B('slat',35,-8,125,14,19,26,1)
        cord('wire',[(38,-8,132),(89,-27,125),(117,-24,27),(131,16,19),(92,76,35),(31,68,64),(37,28,62)],2.8,9,4)
        B('darkSteel',-87,-33,84,48,58,161)
        Z('teal',-86,-18,75,137,17,16)
        Z('teal',-86,-18,148,13,17,12,r2=6)
        Z('nickel',-86,-18,159,17,4.5,9)
        Z('saffron',-86,-18,169,4,8.4,9)
        for zz in [52,109]:Z('slat',-86,-18,zz,6,18,14)
        Y('rail',-87,-4,158,15,6,12)
        Y('chalk',-87,4,158,1.,4.6,12)
        poster('CO₂',-86,3,91,26,12,90,'navy',t=1.4)
        cord('wire',[(-86,-15,155),(-68,-24,169),(-47,-19,155),(-57,-34,123),(33,-29,123)],1.1,6,4)
        hit(-88,-27,86,46,58,171,trace=2)
        if num:
            B('ash',234,-55,104,103,47,208,2.)
            B('darkSteel',234,-31,108,96,4,186)
            B('pvcWhite',234,-27,110,87,4,173)
            poster('용접기 1차측',234,-21,183,83,17,90,'cobalt')
            line_loto(num,234,-14,132,90,secured=4096,label=2,code='W')
            Y('wire',232,-19,52,12,10.5,12)
            cord('wire',[(54,-19,63),(66,-36,54),(93,-28,12),(168,-49,12),(189,-15,12),(219,7,21),(232,5,46),(232,-18,53)],3.2,8,5)
            hit(234,-56,104,102,47,208,trace=2)
            info_window(21,4,239,-20,79,'검전   미확인','검전 기록 확인',width=82,height=18)
            B('darkSteel',296,-32,118,34,16,47,2)
            B('ash',296,-22,118,32,9,43,1.)
            for x0 in (-6,6):Y('wire',296+x0,-16,116,6,3.45,14)
            poster('확인부',296,-15,132,24,6,90,'navy',t=1.)
            with surface('S21 · meter case',2679,True,family(21,4)):
                B('saffron',296,-19,118,26,16,42,2)
                poster('기록',296,-10,125,21,12,90,'info',t=.8)
                Y('wire',296,-8,108,8,6,10)
                cord('red',[(295,-14,97),(297,-6,67),(286,-19,63),(277,-25,83)],.86,5,3)
def fabrication():
    shed('S1','선각 제관 공장',-4180,1595,5120,6250,1346,'foundry','navy',
         front=[(693,1136,813,'선체 소조립품 반출'),(-2011,165,246,'S1   출입문')],right=[(-1275,688,497,'선각 제관   /   용접 구역')],
         back=[(1444,892,767,'제관 자재 반입')],hoist=True)
    with surface('S1 · arc bays',8710):
        strip((-1210,2870),(-6201,2870),212,.81)
        strip((-4131,2751),(-4131,1617),188,.72)
        for j in range(2):
            for xx in [-5688,-2561]:
                curve_section(xx,-872+j*1368,0,1249,776,482,'oxide' if j==0 else 'auburn',0,'H268   /   %02d'%(j+1))
            curve_section(-5412+j*2415,3856,0,1482,745,487,'oxide',180)
        B('rail',-4131,630,639,4997,293,125)
        B('stripe',-4131,649,639,4886,285,119)
        poster('선각 제관     /      A',-4115,786,638,457,94,90,'navy')
        for p in [-1,1]:
            B('cargo',-4180,483+p*251,923,4958,125,159)
            B('saffron',-4180,483+p*251,991,4981,144,28)
        B('rail',-5420,485,991,682,826,84)
        for xx in [-5451,-5389]:Z('wire',xx,476,773,429,4.3,7)
        hook(-5420,476,518,67,'saffron',.63)
        for x,y in [(-5881,1250),(-2420,1287),(-5685,2081),(-2592,2237)]:welder(x,y,0,0,'apricot')
        for x in [-6039,-2621]:
            duct(x,473,732,1,3604,51)
            for y in [-107,1181]:
                duct(x,y,483,2,525,42)
                Z('darkSteel',x,y,222,74,107,8,r2=42)
        for y in [1783,3267]:
            for x in [-5524,-2669]:
                if y==1783 and x==-5524:continue  # MK-31 in work_yard
                solid('darkSteel',x,y,52,991,215,104)
                for k in range(5):
                    B('iron',x,y,104+k*9,953,197,8)
                for p in [-1,1]:B('rail',x+p*317,y,123,13,201,53)
        locker(-6399,395,0,149,'ash','보호구')
        for j in [-1,1]:
            B('darkSteel',-4180+2214*j,3654,284,487,494,557)
            B('ash',-4180+j*2214,3654,353,492,495,288)
            duct(-4180+j*2214,3654,1033,2,1247,67)
            Z('darkSteel',-4180+j*2214,3654,1654,28,91,13)
    with local((-4149,725,0)):
        with surface('S1 · power and relocation',5148):
            welder(-84,-78)
            work_cells(21,10,-74,748,611)
            B('foundry',0,-336,175,1046,31,349)
            B('slat',0,-320,69,1051,8,139)
            B('darkSteel',0,-324,341,1061,49,21)
            for i in [-1,1]:
                B('rail',i*516,-319,177,16,46,352)
                B('darkSteel',i*14,-314,112,5,9,211)
                crash((i*464,-340),(i*464,207))
                hit(i*516,-319,177,21,58,352,trace=2)
            hit(0,-340,175,1046,31,349,trace=2)
            B('ash',149,-341,307,91,43,129)
            duct(149,-178,286,1,307,14)
            duct(149,-137,249,2,99,13)
            for xx in [-387,369]:cone(xx,266,21,75)
            delim(-3,187,0,495,76,'전기 작업    /   출입 제한')
            workbench(-628,48,0,222,108,87)
            B('saffron',-638,21,101,94,43,23,2)
            B('tool',-637,21,115,53,11,6)
            poster('검전 장비',-631,45,101,78,17,90,'navy',t=1.5)
            tote(-552,59,87,58,44,47,False)
        station(21,0,492,zone='해진조선   /   S1 선각 제관 공장')
        viewpoint('Weld',(-406,527,218),(13,-118,128),71.)
        viewpoint('Cable',(96,144,116),(-16,-86,96),76.)
    route(21,(1002,11529,0),(996,5896,0),(1009,2870,0),(-1288,2869,0),(-4083,2869,0))
    viewpoint('SteelShop',(-2170,3326,498),(-4294,1047,161),80.)

def lift_load(x,y):
    with local((x,y,0)):
        with surface('S2 · slings and foundations',8321):
            work_cells(17,0,-23,1171,940)
            for s in [-1,1]:
                crash((s*614,-493),(s*614,457),108)
                Z('saffron',s*575,448,71,142,7,8)
                B('darkSteel',s*575,448,140,23,23,18)
                for j in [-1,1]:
                    B('wood',s*211,j*82,21,103,66,42)
                    B('sand',s*211,j*82,47,103,66,10)
            crash((-614,-483),(614,-483))
            # The player always remains outside of the load path.
            hit(0,-8,131,1162,891,257,trace=3)
            surface_xy('path',0,226,.82,1116,149)
            for p in [-1,1]:surface_xy('chalk',0,226+p*68,.87,1119,11)
            for u in [-392,0,392]:arrow(u,226,0,.87,'chalk',1.15)
            B('darkSteel',-483,141,121,16,21,242)
            B('ash',-483,141,216,189,18,196)
            poster('인양 계획    17',-483,153,293,178,36,90,'navy')
            info_window(17,1,-483,153,247,'정격   미확인','줄걸이   확인',width=178,height=35)
            info_window(17,64,-483,153,202,'인양 중','받침   안착',width=178,height=35)
            info_window(17,2,-483,153,157,'통제선   점검','통제선   확보',width=178,height=35)
            for xx in [-692,692]:
                lane_stop(xx,419,0,160)
            for j in [-1,1]:
                B('darkSteel',611*j,351,148,104,83,12)
                B('rail',611*j,389,86,16,16,123)
                B('saffron',611*j,348,163,13,73,21)
            B('rail',617,411,201,12,12,402)
            inspect_box(617,459,123,74,102,'stripe',90,'17   /   인양')
            # The fixed returns are always present. Only the moving
            # accordion span covers the opening. Keep both hand-over and
            # signalling positions free whichever action is chosen first.
            crash((-565,413),(-422,413),106)
            for dx in (475,540):
                B('saffron',dx,430,52.,6.,6.,104.)
            X('saffron',514.,430,84.,112.,3.4,12)
            X('saffron',514.,430,44.,112.,3.4,12)
            for side in [-1,1]:
                B('iron',side*575.,448.,156.,15.,16.,15.,2.)
                Y('wire',side*575.,457.,156.,4.1,6.36,14)
                Y('rubber',side*575.,459.44,156.,1.42,5.3,16)
        with surface('S2 · path closed',5770,True,family(17,2)):
            for side in [-1,1]:
                Y('signal',side*575.,461.,156.,2.22,5.25,16)
        # In the problem state a small transverse movement is visible. Work
        # suspension freezes it; the lift only rests on the crib after dispatch.
        for j in range(4):
            state,motion,h,ok=[
                (family(17,256,128|64),travel([16,0,0],3.93,.128),161.,False),
                (family(17,128,64),None,161.,False),
                (family(17,64,1),None,52.,False),
                (family(17,1),None,52.,True)][j]
            with surface('S2 · hoist stage %d'%j,7297,True,state,motion):
                for xx in [-23,23]:Z('wire',xx,0,(h+523+1228)*.5,1228-h-523,3.1,7)
                hook(0,0,h+485,84,'saffron',.676)
                B('darkSteel',0,0,h+392,128,36,28)
                for p in [-1,1]:
                    B('saffron',p*54,0,h+369,16,35,61)
                    for q in [-1,1]:
                        x0=p*224;y0=q*106
                        B('saffron',x0,y0,h+114,16,17,33)
                        X('dark',x0,y0,h+120,22,6,9)
                        ta=np.array([54*p,11*q,h+362])
                        tb=np.array([x0,y0,h+119])
                        cord('teal' if ok else 'wheat',[ta,tb],4.7,9)
                        for a in [.041,.933]:
                            u=ta*(1.-a)+tb*a
                            tube_leg(u,u+(tb-ta)*.063,12,'rail' if ok else 'sand')
                        if ok:
                            u=ta*.736+tb*.264
                            if q==1:poster('점검',u[0],u[1]+5,u[2],29,13,90,'kelp',t=1.8)
                        else:
                            for k in range(7):
                                v=ta*.416+tb*.584
                                u=v+(tb-ta)*(.015*k)
                                tube_leg(u,u+[sin(k)*9+4*q,cos(k)*10,7+k],1.45,'sand')
                            v=ta*.405+tb*.595
                            tube_leg(v,v+(tb-ta)*.045,10,'auburn')
                for xx in [-211,211]:
                    for yy in [-82,82]:
                        B('darkSteel',xx,yy,h+48,22,22,96)
                        B('rail',xx,yy,h+5,49,42,10)
                    i_beam((xx,86,h+56),(xx,-86,h+56),21,20)
                for s in [-1,1]:
                    i_beam((-228,s*95,h+78),(228,s*95,h+78),27,35,'foundry')
                    B('saffron',0,s*115,h+109,467,6,12)
                    for k in range(12):B('wire',k*38-214,s*115,h+109,16,7,13)
                B('iron',0,0,h+99,472,233,14)
                grille(0,0,h+107,455,208,12)
        station(17,7,763,zone='해진조선   /   S2 대조립장 천장크레인')
        viewpoint('Sling',(-272,893,252),(0,0,326),67.)
        viewpoint('Rope',(343,319,311),(118,51,405),62.)
        viewpoint('Landed',(-419,762,215),(0,0,181),66.)
        viewpoint('Hook',(552,1226,647),(-63,38,717),75.)

def assembly():
    shed('S2','대조립 공장',7150,1680,7200,6920,1738,'skyblue','cobalt',
        front=[(-2283,165,246,'S2   출입문'),(616,1671,943,'대조립품 반출')],
        left=[(1311,791,672,'대조립장   /   인양 작업')],right=[(-1287,1748,1065,'가공 블록 입고')],hoist=True)
    with surface('S2 · overhead crane',11143):
        # Paired runway girders are part of the portal-frame shell.
        for y in [-72,308]:
            B('apricot',7150,y,1339,6913,168,182)
            B('stripe',7150,y,1412,6932,186,29)
            B('auburn',7150,y,1252,6921,184,27)
            for x in [3710,10590]:
                B('cargo',x,y,1457,126,728,78)
                X('darkSteel',x,y+112,1471,161,56,16)
            for x in np.arange(3950,10521,543):B('cargo',x,y,1324,17,181,144)
        poster('HJ    /    대조립   17',6489,406,1345,355,62,90,'navy')
        B('darkSteel',6530,111,1453,679,731,59)
        Y('rail',6530,111,1552,417,83,15)
        power(6736,104,1552,0,'skyblue',2.93)
        B('stripe',6530,111,1247,105,111,67)
        for u in [-1,1]:
            with local((6530+1209*u,415,0)):
                B('stripe',0,0,1287,303,106,25)
                for q in [-97,97]:
                    B('shadow',q,0,1251,64,54,51)
                    B('day',q,0,1223,53,42,7)
        B('saffron',4221,314,1187,343,435,231)
        B('marineGlass',4221,313,1199,354,450,122)
        B('saffron',4221,313,1313,388,487,26)
    with surface('S2 · frame fixtures',8438):
        strip((3196,2992),(10219,2992),203,.88)
        strip((6544,2734),(6544,1347),196,.78)
        for j in range(3):
            x,y=5212+j*1924,4199
            curve_section(x,y,0,1633,1008,655,'oxide',180,'S2-D%02d'%(j+3))
        for y in [-1026,1790]:
            curve_section(4854,y,0,1661,921,683,'auburn',0,'BJ 03')
            curve_section(9175,y,0,2131,1017,845,'oxide',180,'BJ 19')
        for k in range(6):
            i_beam((8380,83,26+49*k),(9757,83,26+49*k),146,49,'rail')
        hit(9062,83,147,1376,146,294,trace=2)
        curve_section(4598,202,0,1311,711,509,'oxide',180)
        for xx in [4076,7878]:locker(xx,1028,0,168,'skyblue','보호구')
        for xx in [4198,7788,9683]:welder(xx,2417,0,0,'skyblue')
        for xx in [5483,9152]:workbench(xx,2368,0,294,113,131,'darkSteel','iron')
    lift_load(6530,111)
    route(17,(995,11662,0),(990,5939,0),(951,2991,0),(3218,2991,0),(6541,2991,0))
    viewpoint('HighBay',(4327,3296,802),(7034,347,621),83.)

def transporter(x,y,rot=0,ident='T 02',carrying=False):
    """Self-propelled modular yard transporter on low, independently paired axles."""
    with local((x,y,0),rot):
        B('foundry',0,0,83,1602,504,54)
        B('saffron',0,0,139,1636,544,76)
        B('darkSteel',0,0,183,1608,530,21)
        hit(12,0,98,1652,534,197,trace=2)
        for xside in [-1,1]:
            B('wire',816*xside,0,123,12,546,28)
            for iy in np.arange(-231,245,76):B('saffron',825*xside,iy,123,4,37,27)
        for s in [-1,1]:
            for j in range(12):
                xx=-719+131*j
                for t in [159,223]:
                    Y('rubber',xx,t*s,46,51,46,11)
                Y('wire',xx,245*s,46,23,32,11)
                Y('zinc',xx,257*s,46,11,18,10)
                B('slat',xx,231*s,104,21,48,53)
                B('auburn',xx,276*s,148,41,8,19)
            poster(ident,0,s*285,133,189,54,90*s,'navy')
            for xx in [-767,767]:
                Y('day',xx,s*273,137,26,11,8)
                B('apricot',xx,s*246,198,14,16,31)
            for t in [-427,427]:
                B('wood',t,0,213,288,573,42)
        B('cargo',868,-69,93,241,228,132,4)
        B('skyblue',871,-69,104,212,212,93)
        grille(883,-69,162,172,165)
        for w in [-1,1]:
            B('wire',991,w*90-69,86,15,41,68)
            B('day',1004,w*90-69,98,13,31,21)
        hit(918,-69,71,185,232,142,trace=3)
        Z('wire',942,-163,192,121,12,7)
        Z('saffron',942,-163,266,27,14,8)
        if carrying:curve_section(0,0,232,1889,783,592,'oxide',0,'HJ   /   418')
        chart('machine',0,0,1860,527)
def spool_bay():
    shed('P2','배관 제작소',15580,8990,4520,4420,965,'teal','kelp',
         front=[(1212,857,541,'배관 출고'),(-1589,165,246,'P2   출입문')],
         left=[(117,756,561,'배관 제작   /   반입')])
    with surface('P2 · spools',6911):
        strip((12815,9107),(17143,9107),246,.877)
        for j in range(2):
            for k in range(3):
                x=14090+1431*k;y=7278+j*816
                with local((x,y,0)):
                    B('darkSteel',0,0,53,1128,491,106)
                    for e in [-1,1]:
                        B('saffron',e*424,0,95,50,539,71)
                    for i in range(4):
                        u=(i-1.5)*117;col=['iron','zinc','ocean','teal'][(j+i+k)%4]
                        X(col,-96,u,183,954,52,13)
                        for xx in [-571,386]:
                            X('slat',xx,u,183,23,64,14)
                            X('shadow',xx+(.71*19 if xx>0 else -.71*19),u,183,11,43,14)
                        if (j+i+k)%2:
                            X('rail',459,u,183,158,49,13)
                            Z('rail',495,u,237,171,48,12)
                            Z('nickel',495,u,324,27,63,14)
                            Z('dark',495,u,339,4,39,14)
                    hit(0,0,128,1117,491,256,trace=2)
                    chart('machine',0,0,1117,499)
                poster('배관   '+str(1+j*3+k),x,y+260,77,173,39,90,'kelp')
        # The three staffed pipe stands are built by work_yard.shift().
        rack(17432,9809,0,3,2,243,123,143,90,'ocean',True)
        for t in range(4):
            B('rail',14581+t*712,8523,546,14,26,824)
        B('saffron',15644,8523,393,2221,48,34)
        for y in [7282,8067]:
            B('apricot',15548,y,665,4337,133,171)
            B('saffron',15548,y,723,4349,149,29)
        B('iron',16182,7683,762,371,1094,116)
        for dx in [-27,27]:
            Z('wire',16182+dx,7683,587,297,3,7)
        hook(16182,7683,404,84,'saffron',.611)
    viewpoint('Piping',(13787,9466,401),(16497,7805,236),71.)
    with surface('P2 · staging area',11115):
        for i in range(2):
            vehicle('TruckLine',9861,7584+i*909,0,1.033)
        for x in [9255,10927]:
            for y in [9976,10515]:
                rack(x,y,0,3,2,286,136,137,0,'skyblue',True)
        for t in range(4):
            drum(10492,9921+t*111,1,'teal')
        cone(10511,10503)
        post_sign('배관 출고   /   차량 대기',9997,10994,439,64,90,'navy',247)

def coating():
    # A closed process line with a separate observation aisle and filter gallery.
    shed('P3','블록 도장동',5923,9145,4738,3738,1099,'turquoise','teal',
         front=[(1081,913,632,'검사  /  반출'),(-1702,165,246,'P3   출입문')],
         back=[(1414,967,634,'소조립품  /  입고')],left=[(170,516,438,'검사 통로')])
    with surface('P3 · spray building',8504):
        for k in [0,1]:
            x=4892+2071*k;y=8128
            with local((x,y,0)):
                solid('ash',0,0,341,1573,1147,681)
                B('foundry',0,0,115,1584,1162,228)
                B('teal',0,0,641,1591,1169,98)
                poster('블라스팅' if k==0 else '도장 · 건조',0,593,647,442,68,90,'kelp')
                roller('P3',-172,576,849,530,0,'가동 중   /   출입 제한')
                for xx in [367,611]:
                    B('darkSteel',xx,584,208,165,31,145)
                    B('marineGlass',xx,606,208,144,16,122)
                inspect_box(481,623,118,117,101,'ice',90,'집진 확인')
                for i in [-1,1]:
                    duct(i*511,-165,812,2,296,82)
                    duct(i*511,36,944,1,467,74)
                    B('slat',i*511,224,938,177,186,217)
                chart('machine',0,0,1512,1142)
        strip((3288,9314),(7827,9314),218,.784)
        locker(7963,8851,0,129,'slat','보호구')
        for j in [0,1]:
            curve_section(5141+j*1741,10376,0,1314,731,467,'merlot' if j else 'bay',180,'K 08')
        for xx in [4574,6621]:
            Z('rail',xx,8079,1196,468,83,15)
            Z('ice',xx,8079,1431,33,105,14)
            for j in [1284,1355]:Z('cargo',xx,8079,j,24,84,14)
            Z('wire',xx,8079,1453,16,69,12)
    viewpoint('Coat',(4113,9665,326),(6362,8291,323),78.)

def bundle(x,y,yaw=0,col='iron',cap=False,tag='',plates=13):
    with local((x,y,0),yaw):
        for s in [-1,1]:
            B('darkSteel',s*443,0,26,87,465,51)
            for t in [-1,1]:B('skyblue',s*443,t*221,131,48,54,226)
        if cap:
            for i in range(4):
                for j in range(3):
                    X('zinc' if j%2 else col,-16,(i-1.5)*95,94+81*j,1411,41,9)
                    X('dark',-16,(i-1.5)*95,94+81*j,1414,35,9)
        else:
            for i in range(plates):
                B(col if i%3 else 'rail',0,0,56+11*i,1321,401,10)
        top=296 if cap else 62+11*(plates-1)
        for xx in [-414,399]:
            B('saffron',xx,0,(top+49.)*.5,16,406,top-48.)
            if not cap:B('saffron',xx,0,top+.52,16,407,2.9)
        if tag and not cap:
            # Bundle ticket at the actual stack, legible from the receiving aisle.
            poster(tag+'   /   %02d장'%plates,183,205,top-30,127,43,90,'navy',t=2.7)
            B('paper',283,204,top-33,44,1.7,53)
            for j in range(8):B('slat',278+(j%2)*4,205,top-18-4.8*j,27-5*(j%3),.86,1.3)
            for j in range(2):
                B('zinc',131+j*107,204,top-8,7,8,22)
                B('zinc',131+j*107,196,top+1,7,23,2)
        hit(0,0,115,1393,465,221,trace=2)
        chart('machine',0,0,1359,433)
def heavy_yard():
    with surface('HJ · plate receiving',11383):
        for j in range(3):
            yy=-5171+j*745
            bundle(-2846,yy,0,'slat' if j%2 else 'iron',j==1)
            bundle(-5413,yy,0,'oxide',j==0,'P %02d'%(10+j),8 if j==2 else 13)
        for x in [-3921,-6724]:
            post_sign('강재 적치장',x,-3789,264,51,90,'navy',219)
            for t in [-112,119]:cone(x+t,-3672)
        # Two rows flank a straight block-carrier aisle. Temporary trestles face the dock.
        curve_section(4750,-4665,0,2271,1391,1011,'oxide',0,'B 054')
        curve_section(9317,-4661,0,2492,1427,1027,'merlot',0,'B 056')
        # End frame identification and support reference visible to BA-56.
        poster('B 056',8061,-4389,207,264,91,180,'navy',t=7)
        for v in [-4501,-4277]:
            B('foundry',8084,v,207,42,12,78.)
        for q in [-1,1]:
            poster('B 056   /   '+('1' if q<0 else '2'),9317+q*785,-3936,49,122,39,90,'kelp',t=4)
        for t in range(6):
            x=6441+(t%2)*518;y=-5363+(t//2)*688
            for sign in [-1,1]:
                i_beam((x+sign*181,y-131,12),(x+sign*111,y-74,415),44,47,'skyblue')
                i_beam((x+sign*181,y+131,12),(x+sign*111,y+74,415),44,47,'skyblue')
                tube_leg((x-167,y+sign*127,69),(x+122,y+sign*97,344),23,'stripe')
            B('foundry',x,y,416,331,199,57)
            hit(x,y,206,339,261,416,trace=2)
        pin('강재',-4131,-4342,'cobalt',0)
        pin('선체',7236,-4392,'maroon',0)
    with surface('HJ · pre-erection',13122):
        strip((13036,-5531),(13036,4861),184,.73)
        for j in range(4):
            y=3965-j*2504
            for k in range(2):
                x=14441+k*2137
                rim(x,y,1873,1912,'stripe',.794,8)
                if j==0 and k==0:
                    transporter(14421,y,90,'TR   21',False)
                elif k==1 and j==2:
                    transporter(x,y,90,'TR   27',True)
                elif j==3 and k==0:
                    for k0 in range(3):bundle(x,y-620+k0*620,0,'rail',k0==2)
                else:
                    curve_section(x,y,0,1584,1284,891 if j!=3 else 1120,'oxide' if k else 'auburn',-90 if k else 90,'HJ   /   B%d'%(j*2+k+1))
                marking('B-%02d'%(j*2+k+1),x,y+875,1.1,261,84,0.,'navy')
        for i in range(1):
            for s in [-1,1]:
                x=15503+2201*s
                B('rail',x,-974,10,51,9557,19)
                B('zinc',x,-975,23,17,9561,9)
                for y in [4123,-1332]:
                    B('darkSteel',x,y,137,141,759,161)
                    for j in [-1,1]:
                        X('rail',x,y+j*241,86,131,63,11)
                        tube_leg((x,y+224*j,221),(x,y+76*j,2195),125,'turquoise')
                    B('saffron',x,y,211,166,799,59)
                    hit(x,y,625,156,711,1249,trace=2)
        for j,y in enumerate([4123,-1332]):
            for s in [-1,1]:
                B('teal',15503,y+89*s,2291,4782,168,271)
                B('pvcWhite',15503,y+89*s,2419,4819,172,27)
            B('rail',16109,y,2468,489,589,48)
            for xx in [-25,25]:
                Z('wire',16109+xx,y,2027,748,3.6,7)
            hook(16109,y,1593,77,'saffron',.775)
            poster('선행 의장     /     G 0'+str(2+j),15503,y+192,2292,379,76,90,'kelp')
            B('ice',13402,y-216,1989,251,252,296)
            B('marineGlass',13402,y-216,2032,267,264,142)
        post_sign('선행 의장   /   블록 반출',14188,5121,543,86,90,'navy',313)
        pin('선행 의장',15199,-808,'teal')
        person('운반 동선 연락',15823,2922,0,-31,'Tablet',0,0,'Dock')
        for n in range(2):
            vehicle(['TruckWing','SupplyVan'][n],14427+1963*n,-5318,-1,1.)
            post_sign('TR %02d   /   배차 대기'%(11+n),14462+1963*n,-5053,218,52,90,'navy',161)
    with surface('HJ · dock support',11974):
        transporter(-12765,14971,0,'TR   04',True)
        for k in range(2):
            for j in range(3):
                x=(-16239 if k==0 else -9241)
                y=14961
                if j==0:post_sign('도크 지원   /   자재 적치',x,y-841,527,73,-90,'kelp',231)
                bundle(x,y-514+j*566,0,'iron',j==2)
        # Narrow inspection path clear of the rail trolley envelope.
        strip((-9364,12479),(-9364,-7374),188,.76)
        strip((-9458,12289),(-7341,12289),161,.81)
        for y in [9903,5424,-2739,-6428]:
            for x in [-16826,-8752]:
                B('darkSteel',x,y,141,126,159,281)
                B('light',x,y,147,138,154,119)
                B('emerald',x,y+81,152,48,12,44)
                poster('DOCK',x,y+84,191,98,34,90,'teal')
                hit(x,y,142,137,154,282,trace=2)
    # These patrols use recorded foot plants along a 3.3 m by 28 m aisle,
    # from origin + (-220,-415) through (+100,+2370) in local coordinates.
    for n,(x,y,heading_) in enumerate([(495,2049,0),(1035,-5001,0),(13055,-152,0),(-9084,3203,0),(-3042,-7641,90),(6476,-7571,-90)]):
        person('순회 점검   HJ-%02d'%(n+1),x,y,0,heading_,'Patrol',0,n,'Dock',.977+.008*(n%4))
    viewpoint('BlockYard',(12545,-3753,2851),(15847,555,702),71.)
    viewpoint('Trans',(12796,2938,295),(14832,4427,219),68.)
    viewpoint('Plates',(-6542,-2604,551),(-2465,-5171,137),76.)
    viewpoint('GateDock',(-6679,13079,446),(-12667,4662,1290),69.)

def facilities():
    badge_office()
    supply()
    fabrication()
    assembly()
    spool_bay()
    coating()
    heavy_yard()
