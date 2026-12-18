"""F3. Independent powder and wet-chemical production, an outside pipe rack and a gated power room."""
from field_units import *

def running_dial(key,n,brake,x,y,z,r=22.,angle=96.,phase=0.,decay=1.12):
    from field_instruments import live
    live(key,n,brake,x,y+4.5,z,r,angle,phase,decay,{8:'flow',9:'load',19:'rpm'}[n])

def trace_board(index):
    # The TR-04 door opens as one surface with its own integrated meter.
    # The pair of remote indicators to its left stays on the wall.
    with surface('S09 · 감시 패널 '+str(index),3730):
        B('rail',-18.,182.,305.,83.,15.,58.,1.)
        B('wire',-18.,190.,305.,79.,6.,55.,1.)
        B('iron',-18.,194.,305.,68.,3.,39.,.74)
        B('dark',-18.,196.,309.,62.,2.,23.,.57)
        poster('TR   %02d'%(index+1),-18.,198.,310.,49.,13.,90,'info',t=.63)
        for i in range(5):
            Y('tool',-37.+i*9.,198.,295.,2.,3.1,12)
            Y('wire',-37.+i*9.,200.,295.,3.,2.1,11)
        running_dial('S09 · 부하 '+str(index),9,0,69.,173.,309.,20.,87.+index*5.,index*.75)
        for x in [-91.,92.]:
            B('rail',x,165.,213.,6.,2.,131.)
            for z in [148.,279.]:
                Y('tool',x,168.,z,8.,3.56,8)
        for j in [-1,1]:
            B('iron',125*j,164.,180.,12.,9.,30.,1.25)
            Z('tool',125*j,171.,180.,35.,3.8,12)
        for k in range(2):
            B('dark',-88.+k*176.,164.,54.,36.,3.,27.,1.)
            for q in range(4):B('ash',-88.+k*176.,166.,45.+q*6.,31.,2.,2.)

def filter_feed():
    # Protected decoupled weigh feeder under each day silo.
    with surface('S19 · discharge collars',4760):
        for k,x in enumerate([-661.,-17.,634.]):
            for z in [114.,151.]:
                Z('rail',x,-157.,z,11.,55.,24)
                for a in range(0,360,45):
                    with local((x,-157.,z),a):Z('nickel',47.,0.,0.,16.,3.7,6)
            for j in [1,-1]:
                B('zinc',x+j*63.,-157.,116.,12.,98.,39.,.83)
                Z('tool',x+j*58.,-92.,105.,27.,9.,15)
            for y in [-331.,-34.]:
                X('slat',x,y,295.,324.,9.,12)
                tube_leg((x-149.,y,248.),(x-72.,y,293.),8.,'rail')
            if k!=1:
                for j in [-1,1]:
                    Z('rail',x+j*151.,-196.,509.,669.,6.,11)
                B('iron',x+105.,63.,371.,68.,14.,105.,1.)
                B('pvcWhite',x+105.,73.,371.,61.,7.,94.,1.)
                Z('darkSteel',x+105.,79.,369.,86.,9.,13)
                Z('amber',x+105.,80.,352.,53.,8.,12)
                for t in range(8):B('rail',x+88.,79.,333.+10.*t,12.,3.,2.)
        running_dial('S19 · 회전 표시',19,4096,-646.,153.,149.,22.,119.,.1,2.02)
        Z('rail',-646.,142.,102.,95.,7.,11)
        B('slat',-646.,119.,59.,19.,53.,14.)
        Y('wire',1031.,135.,90.,16.,26.,18)
        for r in [9,19,25]:ring('saffron',(1031.,151.,90.),r-1.2,r+1.,3.,1,21)
        for t in [0,60,120]:
            with local((1031.,153.,90.),t,1):B('saffron',0.,0.,0.,48.,2.,2.)
        viewpoint('PB-19-drive',(-1058.,641.,198.),(-624.,76.,105.),46.)
    with surface('S19 · return fan',3910,True,motion=motor(19,spin(1,-199.,(1031.,146.,90.)),4096,0,2.02)):
        for j in range(6):
            with local((1031.,146.,90.),60.*j,1):B('nickel',1.,0.,14.,6.,2.,20.,.51)
        Y('stripe',1031.,147.,90.,6.,6.,9)


def dispense():
    with local((14842,308,0)):
        with surface('S08 · enclosed fill',5100):
            work_cells(8,2,-163,2083,1272)
            for i in range(3):
                x=-652+666*i
                storage(x,-619,0,159,444,'pvcWhite','약액 공급','T0'+str(i+1))
                for px in [-93,27]:
                    Y('teal',x+px,-335,373,549,16,13)
                    Z('teal',x+px,-144,318,131,16,13)
                solid('light',x,-6,54,475,309,108,3.)
                B('slat',x,-5,331,476,314,44,2.)
                for s in [-1,1]:
                    for t in [-1,1]:B('alu',x+s*222,t*139,221,14,14,241)
                    B('marineGlass',x+s*217,0,202,5,260,202)
                    B('iron',x,146,204+s*98,444,14,9)
                B('slat',x,-134,216,397,9,224)
                for k in [-1,1]:
                    with local((0.,39. if i==1 and k==1 else 0.,0.)):
                        B('dark',x+k*69,0,115,118,161,15)
                        from field_liquid import dosing_vessel
                        with local((x+k*69,0.,0.)):
                            dosing_vessel(i*2+int(k>0),i==1 and k==1)
                if i!=1:
                    for k in [-1,1]:
                        B('coolGlass',x+k*102,142,211,192,13,183)
                        B('slat',x+k*102,152,211,6,7,182)
                    inspect_box(x+94,172,67,77,89,'slat',90,'대기')
                poster('약액 충전    /    0'+str(i+1),x,158,331,302,32,90,'teal')
                poster('TMAH   취급 주의',x-77,158,67,203,39,90,'gold')
                hit(x,0,202,487,307,403,trace=2)
            duct(36,-381,669,0,2328,76,'alu',355)
            for xx in [-642,12,679]:
                duct(xx,-319,552,2,195,42,'alu')
            # The worker inspects from the aisle before crossing this boundary.
            crash((-1110,441),(1109,441),118,'saffron',True,193)
            crash((-1106,430),(-1106,-681))
            crash((1109,430),(1109,-661))
            for x in [-962,961]:
                poster('관계자 외 출입 금지',x,455,95,239,52,90,'red')
            solid('pvcWhite',-419,214,172,139,116,344,4.)
            inspect_box(-419,291,220,120,146,'ice',90,'충전  02')
            line_loto(8,-418,466,132,90,1,64,0)
            B('slat',-418,439,123,65,32,89,1.)
            Y('iron',-418,355,110,156,9,15)
            for z in [97,124]:Y('teal',295,313,z,285,8.,14)
            for j in (-1,1):
                Y('iron',295,430+j*19,124,6,12.,15)
            B('slat',295,443,93.,15.,14.,172.)
            Y('brass',295,463,125.,46.,8.71,15)
            with surface('S08 · inlet valve',3870,True,family(8,0,8192),pivot=(295,488,125)):
                wheel_valve(295,488,125.,12)
            with surface('S08 · valve seated',3870,True,family(8,8192)):
                with local((295,488,125.),127,1):wheel_valve(0,0,0,12)
            with surface('S08 · dosing rotor',3820,True,motion=motor(8,spin(1,177,(321,189,67)),4096,seconds=1.88)):
                Y('iron',321,189,67.,26.,27.,17)
                for j in range(5):
                    with local((321,205,67.),j*72.,1):B('nickel',0,0,12.,6.,3.56,24.,.84)
                Y('stripe',321,209,67.,8.,7.,11)
            for r in [12.,21.,28.]:ring('rail',(321,215,67),r-.57,r+.58,1.,1,25)
            # Bracket and return line remain bolted to the supply block.
            Z('slat',343.,182.,155.,149.,5.34,12)
            Y('iron',343.,199.,198.,48.,9.1,13)
            running_dial('S08 · 충전 유량',8,4096,343.,224.,198.,26.,107.,.1,1.88)
            viewpoint('PL-08-drive',(579.,423.,199.),(338.,192.,116.),47.)
            led(8,-421,214,347,4096)
            for j in [-1,1]:grille(j*466,345,3,781,66,16)
            for q in [0,1]:
                wheel_valve(295,181,247-q*91,23,90,'signal')
                Z('teal',295,141,171,333,21,13)
            B('darkSteel',295,146,29,117,123,55)
        from field_liquid import fitting,live_drops
        with surface('S08 · cracked fitting',3553,True,family(8,0,4)):
            fitting()
            B('rail',60.,154.,300.,139.,6.,26.,1.21)
            poster('연결부 확인',60.,158.,300.,126.,21.,90,'red',t=1.4)
        live_drops()
        with surface('S08 · service union',3956,True,family(8,4)):
            Z('steel',82,39,258,26,23,24)
            for z in (246.,269.):
                Z('nickel',82,39,z,4.4,26.,22)
                Z('iron',82,39,z+1.7,1.1,26.6,22)
            for j in (-1,1):
                with surface('S08 · clamp %d'%j,3557,True,family(8,4)):
                    for i in range(12):
                        a=math.radians(15.*i-82.5)
                        with local((82.+24.*j*math.cos(a),39.+24.*math.sin(a),258.),math.degrees(a)*j):
                            B('teal',0,0,0,4.7,6.74,15.5,.52)
                    for v in (-1,1):
                        B('slat',82.+j*4.1,39.+v*29,258.,6.2,11.9,17.,.8)
                        for h in (254.,262.):
                            X('zinc',82.+j*4.72,39.+v*30.62,h,10.,2.16,9)
                            X('alu',82.+j*8.31,39.+v*30.62,h,3.,3.4,6)
            poster('밀폐 점검',83,165,146,107,22,90,'teal')
        with surface('S08 · barrier',3880,True,family(8,2)):
            for k in [-1,1]:
                with surface('S08 · shutter '+str(k),3880,True,family(8,2)):
                    B('coolGlass',14+k*102,142,211,192,13,182)
                    B('slat',14+k*102,152,211,6,7,182)
                    B('iron',14+k*11,157,227,7,14,43)
                    for u in [-1,1]:B('zinc',14+k*102+u*95,145,211,6,14,187)
            poster('연동 차폐문 확인',25,169,207,227,34,90,'kelp')
        info_window(8,4096,-416,301,193,'확인 요청','사용 금지',90,109,24)
        with surface('S08 · specialist',3670,True,family(8,64)):
            from field_items import latched_lock
            Y('zinc',301.,486.,116.8,9.8,.85,10)
            latched_lock(301.,490.,113.)
            poster('전문팀 격리 확인',304,225,175,167,24,90,'navy')
        station(8,-27,722,zone='F3   약액 충전실 외부 통로')
        viewpoint('Liquid',(-535,1426,301),(71,41,177),62.)
def powders():
    with local((11008,279,0)):
        filter_feed()
        with surface('S19 · day silos',5609):
            work_cells(19,0,-194,2327,1322)
            for j,x in enumerate([-661,-17,634]):
                for sx in [-1,1]:
                    for sy in [-1,1]:
                        B('rail',x+sx*158,-158+sy*144,182,21,21,364)
                        B('zinc',x+sx*158,-158+sy*144,9,42,42,18)
                Z('ice',x,-157,241,256,45,23,r2=211)
                Z('pvcWhite',x,-157,612,487,211,26)
                Z('alu',x,-157,886,76,214,24,r2=48)
                for zz in [373,517,698,847]:Z('slat',x,-157,zz,14,219,22,cap=False)
                Z('iron',x,-157,92,72,44,12)
                Z('teal',x,-157,54,22,72,15)
                X('slat',x,-157,52,651,32,11)
                for s in [-1,1]:X('darkSteel',x+s*176,-157,52,12,37,13)
                poster('S - 0'+str(j+1)+'\n코팅제 원료',x,61,553,259,113,90,'maroon')
                Y('iron',x,63,418,39,46,15)
                if j!=1:Y('steel',x,79,418,16,41,16)
                else:
                    Y('wire',x,80,418,17,39,16)
                    with surface('S19 · access cap',4303):
                        Y('steel',x,88,418,16,41,16)
                        Z('iron',x-44,91,418,83,5,10)
                        for j0 in range(10):
                            a=j0*pi*.2
                            Y('tool',x+33.*cos(a),99,418+33.*sin(a),7,3.44,6)
                        for k in [-1,1]:Y('iron',x+19,106,418+9*k,19,2.,7)
                        Z('zinc',x+19,114,418,22,2.2,9)
                hit(x,-156,426,431,419,852,trace=2)
            duct(0,-155,945,0,1801,41,'iron')
            for x in [-659,-17,633]:
                Z('zinc',x,-154,921,129,32,17)
                Y('slat',x,-446,716,618,45,13)
                Y('steel',x,-641,716,9,49,14)
            storage(-906,-707,0,105,647,'teal','집진기','EX')
            solid('slat',-246,226,104,161,116,208,3.)
            inspect_box(-283,304,149,81,105,'ice',90,'정비')
            line_loto(19,-211,305,113,90,1,1)
            led(19,-249,257,207,4096)
            # The east opening aligns with the foot of the real stairs.
            crash((-1101,390),(-311,390))
            crash((311,390),(609,390))
            crash((1013,390),(1120,390))
            wheel_valve(-17,18,154,29)
            # Walkable grating at the same elevation as the manway. Separate
            # rail collisions stop an operator without retracting the camera.
            B('rail',-10,194,268,402,187,18.)
            hit(-10,194,269.,402,187,24.,trace=8)
            for t in range(-196,181,17):B('nickel',t,195,279,9,179,4)
            for t in range(114,279,16):B('iron',-10,t,277,394,2,4)
            for sx in [-182,159]:
                for sy in [114,272]:
                    B('iron',sx,sy,139,13,13,278)
                    B('steel',sx,sy,5,26,26,10)
            # Keep ground movement out of the underside of the landing.
            hit(-10,194,121,398,183,242,trace=3)
            rail((-208,286),(183,286),108,'stripe',281)
            rail((-209,97),(-209,286),108,'stripe',281)
            rail((-208,97),(-105,97),108,'stripe',281)
            rail((84,97),(183,97),108,'stripe',281)
            hit(-10,98,316,190,8,69,trace=3)
            steps(735,192,0,552,281,190,180,'rail')
            for x in [-740,925]:
                power(x,68,90,0,'skyblue',1.47)
                solid('cement',x+36,68,20,228,117,40,2.)
                B('rail',x+36,68,44.4,211,103,9,1.2)
                # Gearbox, enclosed coupling and discharge elbow into the auger.
                B('foundry',x+107,68,90,72,86,82,5)
                X('stripe',x+69,68,90,41,25,18)
                X('darkSteel',x+68,68,90,23,26,18)
                Y('slat',x+106,100,90,30,29,19)
                Y('foundry',x+106,117,90,7,24,19)
                for i in range(8):
                    a=i*math.pi*.25
                    Y('zinc',x+106+23*math.cos(a),121,90+23*math.sin(a),5.4,2.8,6)
                Y('steel',x+106,-63,89,193,24,18)
                for yy in [-101,-15]:Y('rail',x+106,yy,89,8,32,18)
                Z('darkSteel',x+106,-157,71,77,31,17)
                X('slat',x+68,-157,52,85,29,18)
                for bx in [x-56,x+123]:
                    for dy in [-42,42]:Z('nickel',bx,dy+68,51.5,6.,4,6)
                hit(x+36,68,92,216,94,87,trace=2)
            lane_stop(-14,347,0,201)
            marking('점검 계단',836,454,.77,241,65,0,'kelp')
            for x in [678,990]:
                rim(x,322,13,239,'stripe',.62,3.)
        with surface('S19 · dust collector',3804,True,family(19,2)):
            # The cart and its hose belong to the west service bay. The
            # original position coincided with the fourth stair tread.
            cart(-483,207,0,199,146,'iron')
            Z('nickel',-477,207,108,162,57,17)
            for z in [53,112,177]:Z('iron',-477,207,z,8,61,18)
            B('darkSteel',-480,205,207,135,111,51,3.)
            poster('방폭 집진기',-476,275,152,117,32,90,'teal')
            cord('wire',[(-481,170,111),(-454,92,58),(-300,51,42),(-113,45,53),(-13,16,148)],12.,9)
            hit(-477,207,109,122,131,218,trace=2)
            cord('wire',[(-474,260,117),(-441,310,98),(-465,377,95),(-474,414,54),(-477,445,54)],7.,11)
        info_window(19,4,-264,303,43,'허가 대기','허가 조건 검토',90,129,24)
        station(19,-134,734,zone='F3   코팅제 분말 사일로')
        viewpoint('Powder',(-744,1451,270),(89,-63,384),73.)
def supply():
    with local((14893,-2226,0)):
        with surface('S09 · switchgear',4270):
            work_cells(9,0,-207,2424,1013)
            for i,x in enumerate(range(-960,980,292)):
                with local((x,-157,0)):
                    solid('ash',0,0,207,282,239,414,2.)
                    B('rail',0,121,200,277,14,361)
                    B('wire',0,129,213,245,16,344)
                    for j in range(3):
                        B('copper',j*72-76,142,172,22,6,194)
                        B('dark',j*72-76,144,176,41,16,39)
                    poster('TR - %02d'%(i+1),0,135,389,160,32,90,'navy')
                    if i!=3:
                        panel_door(0,155,False,False)
                        trace_board(i)
                    B('wire',0,0,9,276,263,18)
            for c in [-1,1]:
                duct(c*554,-405,535,2,357,49,'iron')
                B('rail',c*554,-345,411,171,261,38)
            B('darkSteel',0,-248,491,1997,163,47)
            poster('수변전실   /   관계자 외 출입 금지',-69,-132,511,797,84,90,'red')
            B('zinc',-69,-177,458,11,18,93)
            crash((-1102,369),(1004,369),115)
            crash((1003,363),(1003,-291))
            crash((-1102,363),(-1102,-291))
            poster('접근 금지',-92,377,92,221,52,90,'red')
            solid('pvcWhite',-704,178,128,156,90,256,2)
            inspect_box(-749,242,192,79,117,'ash',90,'TR-4')
            line_loto(9,-682,394,139,90,64,64)
            B('ash',-663,378,136,97.,11.,72,2.)
            Y('iron',-682,296,137,153,7.,13)
            X('nickel',-658,385,126,91.,4.,11)
            for i in [-1.,1.]:Y('rail',-625+8*i,394,136,21,4.,15)
            running_dial('S09 · TR-04 외부 부하',9,4096,-679.,253.,205.,22.,112.,3.13,.89)
            viewpoint('TR-04-volts',(-455.,644.,212.),(-690.,265.,176.),48.)
            info_window(9,64,-624,398,153,'대기','검전 확인',90,33,9)
            for i in range(3):
                with surface('S09 · TR current '+str(i),3700,True,family(9,0,4096)):
                    Y('tail',-178+87*i,2,345,15,7.,11)
        for i in range(2):
            with surface('S09 · door position'+str(i),3700,True,family(9,i,1-i)):
                panel_door(-84,-2,not i,True)
        with surface('S09 · wet',3910,True,family(9,0,2)):
            from field_pool import pool
            pool(-42.,141.,.63,253.,109.,phase=1.82,rot=.8,thickness=.179)
            for j,(x,y,a,b) in enumerate([(-339.,99.,11.,6.),(-173.,267.,14.,6.),(-155.,274.,3.,4.),
                    (28.,271.,5.,4.),(118.,248.,12.,6.),(193.,213.,24.,14.),(259.,178.,12.,7.),
                    (260.,137.,4.,3.),(212.,241.,7.,4.),(-268.,244.,9.,4.),(-241.,252.,4.,2.)]):
                pool(x,y,.71,a,b,phase=.4*j,rot=21.*j,thickness=.13)
        # Physical cones stand outside the collection area and remain full
        # size as the damp film recedes.
        with surface('S09 · drain cones',3910):
            for x in [253,352]:cone(x,219,19,71)
        with surface('S09 · inspected',3302,True,family(9,2)):
            poster('건조 확인',158,377,91,166,32,90,'kelp')
        info_window(9,64,-706,246,63,'확인 대기','무전압 확인',90,131,31)
        station(9,-29,627,zone='F3   수변전실 안전 통로')
        viewpoint('Power',(-45,772,212),(-53,-28,179),71.)
def panel_door(x,y,ajar,mark):
    with local((x-132,y,0),74 if ajar else 0):
        B('ice',132,0,204,256,16,332,2.)
        B('rail',126,12,304,128,16,75)
        if mark:
            poster('TR    04',127,24,306,110,54,90,'info')
            for g in range(2):
                Y('iron',32.+195.*g,13.,302.,15.,25.,21)
                Y('pvcWhite',32.+195.*g,22.,302.,6.,20.,21)
                B('shadow',32.+195.*g,26.,312.,1.55,1.,24.)
        else:
            B('darkSteel',127.,18.,306.,96.,5.,51.)
        for u in [-1,1]:B('iron',132+u*52,12,195,11,8,44)
        if mark:
            for u in [-1.,1.]:
                Y('zinc',145.+24.*u,17.,136.,17.,4.,13)
                Z('wire',145.+24.*u,25.,136.,29.,2.95,14)
                for end in [-1.,1.]:Z('zinc',145.+24.*u,25.,136+end*14.,4.,3.4,8)
        for h in range(6):B('ash',133,9,63+12*h,129,6,5)
        for j in range(3):Y('signal' if not j else 'emerald',77+j*45,12,242,16,8,10)
        poster('고전압',128,14,151,86,31,90,'gold')
def reroute():
    # The player remains on a fixed, guarded walkway. The neighbouring rack has a distinct maintenance opening.
    with local((11078,-2261,0)):
        with surface('S05 · utility header'):
            chart('hall',0,-131,2631,1317,0,'','pad')
            pin('배관',0,-584,'teal',0)
            for x in [-1141,-584,0,601,1117]:
                for yy in [-594,52]:
                    B('rail',x,yy,388,23,27,776)
                    B('slat',x,yy,16,46,49,32)
                    hit(x,yy,348,28,33,696,trace=2)
                for z in [195,483,769]:
                    B('darkSteel',x,-273,z,29,861,32)
                for yy in [-587,52]:
                    tube_leg((x,yy,344),(x,yy+(151 if yy<0 else -151),485),17,'rail')
            for j,yy in enumerate([-575,-317,-74]):
                for k,h in enumerate([294,572,853]):
                    m=['pvcWhite','turquoise','slat'][(j+k)%3]
                    duct(0,yy,h,0,2633,59-9*k,m,374)
            for xx in [-1250,1123]:
                Z('pvcWhite',xx,-426,103,186,101,14)
                Z('rail',xx,-426,202,32,114,14)
            for k in [-1,1]:
                x=k*586
                B('iron',x,216,287,726,333,29)
                for xx in np.arange(x-339,x+341,42):
                    B('zinc',xx,213,305,31,329,7)
                for shift in [-307,311]:
                    B('rail',x+shift,319,143,16,18,286)
                rail((x-354,389),(x+354,389),113,'stripe',303,False)
                hit(x,215,154,728,332,308,trace=2)
            # The branch line has been opened here for a new run. Its end
            # stops inside the exposed gap and below the future cover plate.
            X('turquoise',-404,147,253,817,25,19)
            X('zinc',-9,147,253,18,27,20)
            X('darkSteel',2,147,253,6,22,16)
            B('darkSteel',0,69,264,1968,14,21.)
            B('darkSteel',0,376,264,1968,14,21.)
            for x in [-893,936]:
                wheel_valve(x,56,586,48)
            # This is the protected bypass used by the player.
            solid('slat',-69,742,282,2355,514,33)
            for c in range(6):
                x=-1177+c*425
                B('iron',x,958,141,18,18,282)
                B('iron',x,511,141,18,18,282)
                if c<5:tube_leg((x,961,291),(x+425,961,21),13,'rail')
            rail((-1234,490),(1096,490),110,'stripe',298)
            rail((-1234,991),(1096,991),111,'stripe',298)
            rail((-1234,490),(-1234,991),109,'stripe',298)
            steps(1766,793,0,668,298,192,180)
            marking('우회 통로',464,829,299,247,71,0,'kelp')
        with surface('S05 · missing section',5614,True,family(5,0,1)):
            B('shadow',0,0,106,441,214,12)
            poster('출입 통제',-502,463,349,187,48,90,'red')
            B('rail',-501,449,271,11,16,185)
        station(5,-131,593,298,zone='F3   공정 배관 우회 통로',standby=(844,233,0))
        route(5,(12974,-937,0),(12953,-1432,0),(12797,-1467,0),(12111,-1471,298))
        viewpoint('Pipes',(712,1219,685),(-19,153,319),62.)
def process():
    # The two clean rooms share a covered entrance, not a common processing bay.
    shed('F3P','분말 소재',11011,512,2810,2882,1141,'damson','maroon',
        front=[(72,678,437,'분말 원료'),(-994,165,246,'점검자 출입')],
        right=[(372,519,358,'분말동 연결')],ridge=121)
    shed('F3L','고순도 약액',14899,512,3061,2882,929,'teal','teal',
        front=[(186,612,425,'약액 충전'),(-1056,165,246,'약액동 출입')],
        left=[(-373,522,372,'충전동 연결')],ridge=133)
    shed('F3E','수변전실',14881,-2229,3023,1651,796,'foundry','navy',
        front=[(0,557,394,'전기실 외부 통로')],left=[(-539,165,246,'안전 점검')],ridge=91)
    address('F3',12925,2602,0,-90,'F3   화학소재 · 중앙 연결 통로')
    entry('F3',[12931,1612,0],[9766,1212,16281,1819],'화학소재 공장 중앙 통로나 생산동으로 들어가세요.',-90)
    with surface('F3 · central gallery'):
        pin('F3',12912,1613,'maroon')
        for sign in [-1,1]:
            x=12905+sign*376
            for yy in [1864,64,-882]:
                B('darkSteel',x,yy,362,41,41,724)
                B('stripe',x,yy,82,47,47,164)
                hit(x,yy,358,44,44,716,trace=2)
            B('rail',x,526,691,81,2893,72)
        for yy in [1793,1052,313,-274,-872]:
            B('iron',12924,yy,734,1053,41,81)
            B('day',12924,yy,682,252,28,19)
        B('slat',12932,491,797,1079,3081,55)
        for x in range(12627,13249,149):B('coolGlass',x,497,797,110,2849,58)
        poster('F3   화학소재 공장',12924,1951,650,545,104,90,'maroon',t=17)
        poster('←  분말 소재     약액 충전  →',12911,2013,452,338,54,90,'ice')
        strip((12912,2667),(12912,-2794),174,.74)
        for dy in [1622.,-1160.]:strip((9771,dy),(16129,dy),157,.819)
        for yy in [1776,599,-539]:arrow(12912,yy,-90,1.08,'chalk',1.12)
        for xx,tx in [(10917,'배관'),(14812,'점검 통로')]:
            marking(tx,xx,-1160,1.21,222,76,0,'navy')
        for x in [10091,16235]:
            streetlight(x,2312,23.)
        for yy in [792,27]:
            B('rail',12893,yy,498,760,41,31)
        for xx in [12660,12795]:
            duct(xx,49,566,1,3824,28,'slat',447)
        for x in [-1,1]:B('rail',12921+288*x,1974,558,14,19,220)
        for k in [-911,1912]:
            for xx in [12799,12660]:Z('slat',xx,k,242,482,28,11)
    dispense()
    powders()
    supply()
    reroute()
    for n,x,y in [(8,14813,1629),(19,10874,1622),(9,14881,-1146)]:
        route(n,(12912,1617,0),(12912,y,0),(x,y,0))
    viewpoint('Chemical',(12809,5313,673),(12884,978,451),73.)
    viewpoint('Link',(12918,2704,242),(12910,187,324),77.)
