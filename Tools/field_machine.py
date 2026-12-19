"""B2 hydraulic cylinders, welded pipe assemblies, wooden export crates and a protected traffic lane."""
from field_units import *
import field_turning as lathe
import field_millwork as mill
def heads():
    with local((-14910,-269,0)):
        with surface('S14 · ways',4550):
            with local((-41.8,0,0)):
                g.basis*=.8
                lathe.lathe_base()
                lathe.saddle()
                with surface('S14 · leadscrew and selector chart',2830):
                    lathe.leadscrew()
                    lathe.feed_controls()
                inspect_box(-302.,79.,156.,55.,90.,'slat',90,'L-14')
                led(14,-247,-17,242)
            lathe.conduits()
            line_loto(14,-209,98,87,90)
            # Adjacent dedicated polishing machine is ready for a work-order transfer.
            with surface('S14 · dedicated grinder',3480):
                lathe.grinder()
            work_cells(14,247,-52,1721,569)
            grille(-14,148,2,476,103,12)
            solid('darkSteel',-31,139,13,262,139,26,2.,trace=8)
            for x in range(-149,88,17):B('rail',x,140,26.5,5,133,1.)
            steps(-25,268,0,63,26,161,-90,'iron',())
            hit(-41.8,0,125.,484.,153.,121.,trace=2)
        with surface('S14 · spindle',3650,True,motion=motor(14,spin(0,156,(-77,0,148.8)),seconds=1.94)):
            with local((-41.8,0,0)):
                g.basis*=.8
                lathe.spindle()
        with surface('S14 · abrasive roll',2220,True,family(14,0,4)):
            B('auburn',-75,44,112.37,47,7.,.41)
            ring('wood',(-123,40,119.42),5.,8.6,18,1,27)
        with surface('S14 · transfer ticket',2650,True,family(14,4)):
            cart(427,32)
            for yy in [-22,4,29,56]:X('sheet',415,yy,53,142,11,14)
            poster('연마 의뢰품',416,89,49,132,28,90,'kelp')
        station(14,-92,358,zone='B2   유압 실린더 가공')
        viewpoint('Lathe',(-417,544,226),(-16,8,134),57.)
        with surface('S14 · work in progress',4420):
            workbench(-33,-568,0,382,127,101,'iron','zinc')
            for i in range(5):X('sheet',-50,-604+i*23,113,275,10.7,16)
            for i in [0,1,2]:
                with local((-774,-654+251*i,0),90):
                    cart(0,0,0,167,107,'rail')
                    for yy in [-26,11,42]:X('alu',-6,yy,51,174,15,10)
            locker(571,-553,0,154)
def tubes():
    with local((-14394,-2277,0)):
        with surface('S13 · pipe inspection',5440):
            work_cells(13,-114,-120,2200,1325)
            for i,(u,dx,length,r) in enumerate([(0,0,948,223),(-647,-18,771,173),(612,-116,731,138)]):
                with surface('S13 · flanged spool '+str(i),5850):
                    mill.pipework(i,u,dx,length,r)
            workbench(483,516,0,232,149,88,'ocean','slat')
            B('dark',480,520,101,107,68,26,2)
            B('wire',479,485,149,107,14,73,1.4)
            for m,t in enumerate(('검사 영상\\n기록 대기','대기 평가\\n기록 확인')):
                with surface('S13 · bore monitor '+str(m),3800,False,family(13,4*m,4*(1-m))):
                    poster(t.replace('\\n','\n'),480,495,151,96,61,90,'kelp' if m else 'info')
            for i in range(4):arc('shadow',(478,522,118+3*i),31,1.7,2,16,5)
            with surface('S13 · Ar / 02',2970):
                mill.argon_cart()
            crash((-998,-428),(-998,457))
            crash((885,-428),(885,527))
        with surface('S13 · lock',3110,True,family(13,1)):
            poster('공급 밸브 잠금',-531,556,161,119,24,90,'red')
        blower(13,2,44,565,0,0,(18,-184,198))
        with surface('S13 · remote kit',3800,True,family(13,4)):
            B('saffron',529,560,115,29,24,54,2)
            poster('측정 완료',529,573,118,26,20,90,'info',t=.8)
            delim(-206,615,0,299,104,'외부 감시','kelp')
            for i in [-1,1]:
                tube_leg((-436+i*95,708,0),(-436,647,333),9,'stripe')
            tube_leg((-436,531,0),(-436,647,333),9,'stripe')
            Y('shadow',-436,653,313,15,18,12)
            Z('darkSteel',-439,650,171,260,1.6,6)
        info_window(13,4,477,600,67,'검사 대기','감시·구조계획 확인',90,181,38)
        station(13,-76,816,zone='B2   대구경 배관 검사장')
        viewpoint('Pipe',(-790,1452,391),(0,40,249),66.)
def packing():
    with local((-11086,-2280,0)):
        with surface('S20 · joinery',4820):
            work_cells(20,-32,-113,1766,1303)
            divider(-1196,1153,-677,604,'sand','rail')
            divider(-944,435,616,559,'stock2','rail',-90)
            poster('수출 목재   /   연마실',0,-645,537,318,49,90,'navy')
            # Ducted belt sanding machine and wood rails.
            solid('teal',-181,-40,60,404,193,120,3.)
            B('nickel',-185,-43,122,487,213,12,1.5)
            B('ice',-164,-78,188,332,124,121,7)
            # The front roller journals sit behind the bolted toe rail.
            # The board travels on the bed and the lower web follows its top.
            for xx in [-285.,-47.]:
                Y('rail',xx,-4.,181.,91.,21.,24)
                with surface('S20 · contact wheel '+str(xx),4800,True,motion=motor(20,spin(1,-291,(xx,22.,181.)),128,0,1.42)):
                    Y('auburn',xx,22.,181.,78.,38.,31)
                    Y('rubber',xx,38.,181.,53.,35.,26)
                    Y('tool',xx,49.,181.,35.,32.,29)
                    Y('iron',xx,61.,181.,15.,12.,20)
                    for p in np.arange(0,360,45):
                        with local((xx,67.,181.),p,1):
                            B('darkSteel',0,0,22.,5.4,2.,15.)
                            Y('zinc',0,1.,9.,3.,2.2,6)
                B('slat',xx,73.,182.,14.,7.,98.,2.)
                Y('iron',xx,69.,181.,21.,13.4,16)
                Y('zinc',xx,78.,181.,7.,7.,6)
            for v in (144.,218.):
                B('auburn',-166.,22.,v,238.,78.,3.6)
            B('dark',-164,2.,181.,193.,45.,45.)
            B('alu',-168.,30.,232.,346.,106.,17.,2.)
            for z in [156.,206.]:
                B('stripe',-166.,74.,z,333.,7.,9.,1.)
                for x in (-318.,-47.,-285.,-13.):Y('iron',x,78.,z,3.,2.12,6)
            mill.timber_feeder()
            viewpoint('WD-20-feed',(-628.,526.,238.),(-172.,32.,147.),59.)
            power(-357,-162,172,0)
            with surface('S20 · extraction return',3960):
                mill.cyclone()
            inspect_box(-321,69,84,91,73,'ice',90,'SD-01')
            workbench(188,-495,0,651,125,104,'iron','stock2')
            for j in range(8):
                B('wood2' if j%2 else 'stock2',201,-504+26*(j%4),113+(j//4)*14,536,24,14)
            for j in range(8):
                B('wood',-639,-296,9+j*21,215,459,20,1.23)
                B('fold',-652,-296,20+j*21,169,421,3)
            hit(-639,-296,90,219,459,179,trace=2)
            from field_hardware import drypowder
            drypowder(31.,330.,s=1.12)
            drypowder(77.,330.,sign=False,s=1.12)
            grille(301,175,4.,314,230,15)
        # The closed stove stays behind the physical barrier. Marking a spot
        # on the floor does not remove equipment or create a collision wall.
        with surface('S20 · old heater',2890,True,family(20)):
            import field_stove as stove
            with local((322.,179.,0.)):stove.closed()
            hit(322,181,96,136,143,192)
        with surface('S20 · thinner',2590,True,family(20,0,1)):
            B('iron',772,-101,115,30.,6.,16.)
            poster('위 험',772,-96,115,28.,12.,90,'gold',t=1.)
        station(20,75,608,zone='B2   수출 목재 연마실')
        viewpoint('FinishWood',(-532,1112,333),(83,-92,140),69.)
def outbound():
    with local((-11128,114,0)):
        with surface('S03 · dispatch',4930):
            roller('B2',1443,82,719,406,90,'수출   /   상차')
            for yy in [-570,913]:
                for i in range(4):
                    x=506+i*219
                    carriage(x,yy,0,190,15,182)
                    tote(x,yy,16,175,161,137+i%2*41,i%3==1)
                    hit(x,yy,83,189,164,166)
            rack(-807,-346,0,2,3,248,121,132,0,'rail')
            rack(794,-948,0,4,3,232,105,113)
            cart(-841,235)
            tote(-835,231,31,131,89,106,True)
            for edge in [-287,342]:
                surface_xy('stripe',94,edge,.643,2520,8)
            for x in [-840,1051]:
                arrow(x,33,0,1.34,'stripe',.849)
            marking('지게차 통로',225,-61,.919,444,100,0,'gold')
            surface_xy('path',-845,539,.459,748,220)
            surface_xy('path',1131,539,.459,452,220)
            for j in [-1,1]:
                surface_xy('chalk',-845,539+j*102,.663,742,7)
                surface_xy('chalk',1131,539+j*102,.663,450,7)
            crash((-1221,377),(-512,377))
            crash((903,377),(1363,377))
            chart('road',102,36,2622,629)
            pin('출하',96,33,'dark',0)
        # The west and east sections share a fixed painted path. Only the
        # missing near-side tape is applied by the marking cart.
        with surface('S03 · crossing',4730):
            surface_xy('path',217.5,539,.71,1383.,220.)
            surface_xy('chalk',217.5,437,.879,1383.,7.)
            arrow(374,539,0,.94,'chalk',1.16)
            marking('보행 전용',47,543,1.14,278,78,0,'kelp')
            start=cm((-474.,539.,0.))
            finish=cm((909.,539.,0.))
            world.d['paths'].append([start[:2],finish[:2],217.])
        # The moving line and extensible barrier have their own colliders
        # and state in action_lane and action_barrier.
        station(3,-131,823,zone='B2   완제품 출하 피킹')
        viewpoint('Outbound',(-742,1312,411),(100,161,79),71.)
def industrial_hall(through=False):
    # Hall length 66 m. A central circulation lane links working and export bays.
    shed('B2','산업기계 · 수출',-12900,-655,6600,5310,1040,'foundry','navy',
        front=[(-2200,165,246,'B2   가공실'),(130,729,486,'B2   중앙 통로'),(1998,165,246,'B2   출하실')],
        back=[(-198,258,287,'보행자 통로')] if through else None,
        right=[(-2260,252,287,'보행자 통로')] if through else None,
        left=[(-195,555,425,'자재 반입')],light='cladding',ridge=183,hoist=True)
def metalshop():
    industrial_hall()
    address('B2',-12770,2629,0,-90,'B2   산업기계 공장 · 중앙 통로')
    entry('B2',[-12770,1540,0],[-16080,1245,-9710,1813],'산업기계 공장의 남쪽 출입구로 들어가세요.',-90)
    with surface('B2 · marked aisles',7950):
        strip((-12770,2070),(-12770,-3081),246,.72)
        strip((-16019,1623),(-9811,1623),161,.84)
        strip((-15982,-960),(-9981,-960),144,.86)
        strip((-15616,794),(-13214,794),162,.845)
        for yy in [-2571,-1654,-315,1091]:arrow(-12770,yy,-90,1.,'chalk',.93)
        for x,txt in [(-14729,'선반 가공'),(-11211,'출하 · 포장')]:
            marking(txt,x,1610,1.12,421,84,0,'navy')
        for x,txt in [(-14517,'배관 검사'),(-11177,'목재 연마')]:
            marking(txt,x,-961,1.12,384,83,0,'navy')
        for px in [-15820,-13730]:
            rack(px,1243,0,2,2,251,131,117,0,'bay',True)
        for c in range(5):
            locker(-13475+c*131,-3117,0,118,'ocean','지급품')
        for i in range(3):
            drum(-15796,716-i*76,0,'teal')
        person('포장재 출고 담당',-11470,1452,0,-128,'Check',0,3)
        for t in [-12124,-13834]:
            crash((t,-3027),(t,-2602))
    heads()
    packing()
    tubes()
    outbound()
    for n,x,y in [(14,-15000,783),(13,-14400,-958),(20,-11022,-966),(3,-11235,1601)]:
        route(n,(-12771,1652,0),(-12770,y,0),(x,y,0))
    viewpoint('Machine',(-12843,1618,313),(-12800,-1765,150),84.)
    viewpoint('B2',(-10625,4718,511),(-13066,1900,511),74.)
