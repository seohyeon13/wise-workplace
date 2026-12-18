"""F2 intake silo, bag store, flaking mill and bean-paste kitchen. Roof work is viewed from a separate protected platform."""
from field_units import *
from field_package import sack
def grain():
    with local((11168,-7973,0)):
        with surface('S10 · stores',4850):
            work_cells(10,-3,-61,2224,1058)
            for x in [-942,-27,907]:
                for y in [-364,17]:
                    carriage(x,y,0,302,18,292)
                    for i in [-1,1]:
                        for j in [-1,1]:
                            if x== -27 and y==17:continue
                            sack(x+i*68.,y+j*67.,18,0,'pvcWhite' if j==1 else 'sand',False)
                    hit(x,y,75,287,287,150,trace=2)
            for xx in [-542,497]:
                rack(xx,-344,0,2,2,276,139,151,0,'teal',False)
            for x in [-939,908]:
                for j in [0,1]:
                    sack(x-68+136*j,53,145,0,'ivory',False)
            for s in [-1,1]:crash((s*332,-467),(s*332,393))
            for x in (-94,42):
                for y in [-46,85]:
                    sack(x,y,18,0,'ivory')
            hit(-24,28,161,307,322,322,trace=2)
        with surface('S10 · overhang',3920,True,family(10,0,129)):
            sack(71,104,143,13.,'chalk')
            sack(-74,24,144,5.,'sand')
            sack(97,121,260,11.,'chalk')
            sack(128,151,379,18.,'ivory')
        with surface('S10 · stable',4080,True,family(10,1)):
            # Lower stacks on multiple bases rather than visually deleting the displaced bags.
            for j,m in enumerate(('ivory','chalk','chalk','sand')):
                sack(556-(j%2)*138,43+(j//2)*137,17,0,m)
        with surface('S10 · receiver base',4590):
            carriage(486,107,0,294,17,293)
            hit(493,107,14,292,286,28,trace=2)
        with surface('S10 · verified pallet',4290,True,family(10,1)):
            hit(493,107,73,292,286,146,trace=2)
            poster('하역 · 재적재 확인',43,172,93,188,31,90,'kelp')
        with surface('S10 · work stop',3760,True,family(10,128)):
            delim(-42,369,0,488,98,'적재 반경 출입 통제')
        station(10,-96,663,zone='F2   곡물 원료 창고')
        viewpoint('Bags',(-524,978,295),(74,-103,180),61.)
def roller_cover(xid):
    # Side mills produce through closed housings. Only the centre mill is
    # the exercise equipment. Adjacent feed train and protected drive run
    # independently once that specific motor is isolated.
    name='F2 · '+str(xid)+'호 압연기'
    B('teal',0,124,219,306,23,154,5.)
    B('iron',0,139,219,279,12,98,1.3)
    B('wire',0,148,219,254,9,83,1.)
    B('slat',0,164,173,258,7,7)
    for m in range(2):
        z=198.+m*43.1
        with surface(name+' · 구동 '+str(m),4330,True,motion=spin(0,(-1)**m*(138.+xid*8),(0,159.,z))):
            X('alu',0.,159.,z,245.,20.4,24)
            for b in range(0,360,36):
                with local((0,159.,z),b,0):
                    B('rail',0.,0.,20.17,242.,1.6,1.2)
                    if not b%72:B('stock',47.*(-1)**(b//72),0.,20.41,31.1,1.96,1.47)
    for u in [-1.,1.]:
        B('tool',0.,178.,219.+u*47.,258.,6.,12.)
        B('tool',u*127.,178.,219.,12.,7.,105.)
        B('rail',u*81.,183.,219.,5.,4.,84.)
        for k in [-1.,1.]:Y('nickel',u*116.,184.,219.+k*49.,6.,3.42,6)
    for u in range(11):
        B('steel',-118+u*23.6,180.,219.,2.,3.,73.)
    inspect_box(213,178,116,78,139,'slat',90,'RUN')
    for u in range(3):Y(['greenGlow','amber','signal'][u],211.+(u-1)*17.,189.,102.,4.,4.,15)
    B('wire',-209.,164.,112.,91.,13.,64.,4.)
    poster('운전   /   0'+str(xid),-209.,172.,114.,77.,23.,90,'kelp',t=1.8)
    B('paper',-114,142,312,53.,3.,33.)
    for q in range(3):B('slat',-114,144,320.-q*6.,41.,.6,2.)
    Z('slat',201.,-35.,398.,71.,3.1,12)
    for j in range(3):
        Z(['greenGlow','amber','signal'][j],201.,-35.,441.+j*17,16.,10.,14)
        Z('rubber',201.,-35.,449.+j*17,2.,11.,14)
    viewpoint('F2-RM'+str(xid),(268,724.,239.),(0.,101.,183.),64.)

def mixer_window(idx):
    # The contents are seen through an instrument window. The chamber
    # remains closed. Moving highlights follow the slow mixing arm.
    tag='F2 · KQ-'+str(idx)
    Y('rail',0.,187.,225.,54.,54.,33)
    Y('darkSteel',0.,213.,225.,9.,49.,31)
    Y('merlot',0.,219.,225.,3.,46.,27)
    ring('iron',(0.,225.,225.),41.,52.,22.,1,34)
    ring('nickel',(0.,236.,225.),43.,50.,4.1,1,39)
    for a in range(0,360,45):
        with local((0.,238.,225.),a,1):
            Y('darkSteel',0.,0.,46.,4.,3.15,6)
            Y('slat',0.,2.68,46.,2.,1.93,6)
    with surface(tag+' · 교반 흐름',4120,True,motion=motor(22,spin(1,(35.+idx*11.),(0.,222.,225.),23.*idx),128,0,2.43)):
        for a in range(0,360,120):
            with local((0,222.,225.),a,1):
                arc('auburn',(0.,0.,-5.),27.,3.7,1,13,7,-6.,86.)
                arc('oxide',(0.,0.,-5.),20.,1.31,1,10,6,-14.,80.)
                B('stemRed',17.,1.,14.,7.,1.72,2.41)
        Y('auburn',0.,0.,225.,3.,16.,19)
    for j in range(2):
        with surface(tag+' · 교반 날개 '+str(j),4240,True,
                     motion=motor(22,travel((45.,0.,0.),4.76+idx*.37,j*.5),128,0,2.43)):
            B('steel',-22.,226.,225.,4.1,4.,58.)
            B('merlot',-21.,228.,205.,7.,3.,21.)
            Y('nickel',-22.,228.,250.,4.,4.6,12)
    arc('alu',(0,233.,225.),38.,1.04,1,12,5,52.,122.)
    arc('pvcWhite',(0,234.,225.),35.6,.65,1,9,5,39.,76.)
    for a in range(0,360,30):
        with local((0,0,313.),a):
            Z('iron',180.,0.,0.,34.,6.,8)
            Z('zinc',180.,0.,17.,7.,9.,6)
            Z('shadow',180.,0.,21.,4.,3.,6)
    # Adjacent vessel numbers and service fittings.
    hose('steel',[(139.,83.,199.),(183.,124.,199.),(183.,131.,66.),(144.,140.,53.)],6.,11)
    Z('teal',183.,131.,132.,36.,12.,14)
    Z('tool',183.,131.,112.,8.,15.,13)
    Y('zinc',183.,151.,133.,38.,6.,12)
    ring('signal',(183.,174.,133.),13.,16.,4.,1,17)
    for a in range(0,180,60):
        with local((183.,174.,133.),a,1):B('signal',0.,0.,0.,26.,4.,3.)
    for y in [-195,-161.,-127.]:Z('tool',95.,y,357.,35.,8.,12)
    poster('교반조   KQ-0'+str(idx),0.,203.,143.,155.,24.,90,'kelp')
    viewpoint('KQ-0'+str(idx),(263.,739.,263.),(19.,121.,223.),52.)

def mill():
    with local((11174,-10556,0)):
        with surface('S15 · flaking mill',4840):
            work_cells(15,15,-106,2208,1244)
            for xx in [-658,0,670]:
                principal=xx==0
                with local((xx,0,0)):
                    solid('ice',0,-25,74,518,301,148,5.5)
                    B('mint',0,-26,49,524,317,37)
                    for x in [-204,204]:
                        B('ice',x,0,219,113,286,189,6.3)
                        for u in [-1,1]:
                            Y('steel',x,148,214+u*32,41,27,18)
                            Y('iron',x,169,214+u*32,12,14,11)
                    B('pvcWhite',0,-95,322,474,158,82,6.)
                    for yy in [-141,72]:
                        with local((0,yy,415),-27 if yy>0 else 27,0):B('alu',0,0,0,382,12,164)
                    B('slat',0,-31,493,422,397,28)
                    Z('nickel',0,-43,599,214,78,16)
                    for zz in [562,699]:Z('iron',0,-43,zz,16,85,16)
                    B('rail',0,-159,205,493,19,249)
                    B('motor',0,65,110,232,166,62)
                    poster('곡물 압연    '+('01' if xx<0 else '02' if not xx else '03'),0,159,78,114,19,90,'teal')
                    hit(0,-4,203,536,351,406,trace=2)
                    if not principal:
                        roller_cover(1 if xx<0 else 3)
                    else:
                        line_loto(15,210,191,119,90,1,2)
                        B('stock2',0,54,161,294,165,12)
                        led(15,207,-24,318,1)
                power(xx+236,-209,157,90,'mint',1.59)
            duct(0,-45,705,0,1816,75,'alu',347)
            for x in [-935,931]:
                for height in [467,531,592]:duct(x,-387,height,1,648,22)
            grille(8,266,-.12,525,135,13)
            crash((411,327),(1013,327))
            crash((-1036,327),(-396,327))
            for x in [-391,396]:cone(x,317,17,59)
            # The operator stands above the drain to reach the working side of the rolls.
            solid('iron',2,233,47,346,149,12,trace=8)
            for xx in [-146,146]:
                for yy in [174,298]:B('steel',xx,yy,21,9,9,42)
            for xx in np.arange(-162,166,14):B('nickel',xx,233,53.5,4,147,1.)
            B('saffron',2,309,51,348,6,6)
            steps(0,419,0,109,54,154,-90,'iron',())
        import field_residue as paste
        for k in range(2):
            axle=(0.,81.,184.+62.*k)
            with surface('S15 · roller %d'%k,3720,True,
                    motion=motor(15,spin(0,(-1)**k*paste.SPEED,axle),seconds=1.67)):
                with local(axle):paste.roller(k)
        info_window(15,1,-209,176,127,'청소 대기','동력 차단',90,92,27)
        station(15,-12,612,zone='F2   곡물 압연실')
        viewpoint('Mill',(-567,1043,321),(22,39,246),64.)
def kettle():
    with local((14487,-10573,0)):
        with surface('S22 · steam kitchen',5399):
            work_cells(22,-21,-142,2278,1461)
            divider(-1129,1094,-849,595,'pvcWhite','enzyme')
            for xx in [-603,-13,647]:
                with local((xx,-179,0)):
                    for x in [-114.,114.]:
                        for y in [-84,83]:
                            Z('zinc',x,y,62,123,13.,8)
                            Z('iron',x,y,8,16,21,11)
                    Z('nickel',0,0,97,92,52,24,r2=182)
                    Z('zinc',0,0,216,167,181,30)
                    Z('zinc',0,0,339,99,184,29,r2=71)
                    for z in [139,299,321]:Z('steel',0,0,z,9,193,27)
                    Z('tool',0,0,413,62,74,18)
                    Z('teal',0,0,513,137,59,16)
                    for a in range(0,360,30):
                        with local((0,0,505),a):B('enzyme',56,0,0,16,8,106)
                    Z('slat',0,0,589,21,65,16)
                    mixer_window(1 if xx< -200 else 3 if xx>100 else 2)
                    bezel(101,188,263,11.1,90,43+xx%61,'temp',54.)
                    Z('steel',-154,0,328,305,21,12)
                    Y('nickel',-154,-311,467,632,23,12)
                    wheel_valve(-129,185,162,17.7,shaft=79.)
                    Y('tool',0,164,92,137,19,12)
                    hit(0,0,207,344,398,414,trace=2)
            for z in [363,474,543]:duct(0,-746,z,0,2073,24,'zinc',272)
            for x in [-791,0,788]:
                grille(x,325,-.12,537,102,15)
            from field_pool import pool
            pool(-38.,347.,.55,238.,73.,phase=.63,rot=7.,thickness=.17)
            for j,(x,y,w) in enumerate([(-267.,389.,24.),(-241.,404.,6.),(-106.,434.,13.),
                                        (-57.,455.,21.),(139.,438.,7.5),(177.,426.,4.2)]):
                pool(x,y,.58,w,w*.53,phase=.4*j,rot=11.*j,thickness=.14)
            # Mobile low voltage washer has an independent circuit and cable reels.
            cart(264,214,0,176,137,'iron')
            B('saffron',266,209,71,131,109,89,7)
            B('wire',263,207,118,107,94,18,4)
            for yy in [199,229]:X('tool',259,yy,141,146,7,12)
        with surface('S22 · floor gun',4321):
            # Follow the floor on the outside of the technician's stance.
            cord('wire',[(306,273,87),(335,295,72),(362,322,27),(361,355,5.8),
                         (339,389,5.2),(272,418,5.2),(177,432,5.2),(82,398,5.2),
                         (27,364,6.4),(18,307,6.4),(26,253,5.2),(12,186,5.2),
                         (-86,144,12.),(-142,164,53),(-168,165,65)],4.6,10,104)
            B('rail',-208,181,69,114,21,27)
            X('nickel',-273,181,74,118,5,8)
        with surface('S22 · wash strip',5310):
            poster('이동식 세척기',261,275,74,123,26,90,'gold')
            solid('ice',693,182,148,192,67,296,2)
            inspect_box(734,238,168,84,128,'ash',90,'W-22')
            line_loto(22,648,243,145,90,1,1)
            info_window(22,4096,735,242,187,'운전 중','운전 정지',90,69,23)
            with surface('S22 · pump rotor',3800,True,motion=motor(22,spin(1,340,(222,267,101)),4096,seconds=1.73)):
                Y('iron',222,267,101,5,15,21)
                for k in range(5):
                    with local((222,271,101),72*k,1):
                        B('nickel',0,0,8,3.,2.,12.,.47)
                Y('zinc',222,271,101,3,4,13)
            for r in [7,13,17]:ring('darkSteel',(222,274,101),r-.6,r+.5,.81,1,22)
            led(22,643,196,297,4096)
            for c in [-570,558]:crash((c-307,471),(c+305,471))
        with surface('S22 · damaged insulation',3220,True,family(22,0,2)):
            tube('shadow',(296,252,71),(391,331,39),6.,10)
            tube('copper',(391,331,39),(432,327,37),4.5,8)
            tube('wire',(432,327,37),(659,237,93),6.,10)
            poster('절연 이상',286,286,118,131,28,90,'red')
        with surface('S22 · flex',3810,True,family(22,2)):
            cord('wire',[(288,259,65),(364,277,20),(468,269,12),(619,256,11),(667,235,101)],6,9)
            poster('절연 점검',272,287,118,122,23,90,'kelp')
        with surface('S22 · protection',3790,True,family(22,4)):
            B('chalk',721,246,91,76,22,64,2)
            for j in [-14,9]:B('slate',721+j,262,85,11,13,22,1)
            poster('접지 · 누전차단기',704,260,117,136,19,90,'kelp')
        station(22,55,715,zone='F2   팥앙금 조림실')
        viewpoint('Mixer',(905,1317,396),(59,-110,230),70.)
def farm():
    # A separate livestock service building sits across an outdoor sanitation break.
    # The visitor stays on the independent scaffold, never on the fragile roof.
    with local((15053,-5618,0)):
        with surface('S16 · livestock shed'):
            chart('hall',93,0,2431,1460,0,'','dark')
            pin('축사',18,-233,'teal')
            for s in [-1,1]:
                B('concreteDeck',90,s*628,59,2388,38,118)
                for x in np.linspace(-1090,1274,9):
                    B('iron',x,s*627,196,22,22,392)
                for z in [152,232,313]:B('rail',90,s*621,z,2364,11,9)
                B('slat',90,627*s,369,2441,37,72)
                for xx in [-1091,1256]:
                    tube_leg((xx,0,513),(xx,684*s,398),17,'rail')
                with local((89,s*333,467),-s*9.9,0):
                    # Leave a physical opening under the translucent bay.
                    if s>0:
                        for a,b in [(-1231.5,-368.),(-212.,1231.5)]:
                            B('slat',(a+b)*.5,0,0,b-a,743,11)
                        for a,b in [(-371.5,-288.),(218.,371.5)]:B('slat',-290.,(a+b)*.5,0,156,b-a,11)
                    else:B('slat',0,0,0,2463,743,11)
                    for q in np.arange(-1216,1211,62):
                        if s<0 or abs(q+290)>78.:B('ash',q,0,8,6,733,7)
                    if s<0:
                        for u in range(8):
                            B('solar',u*248-861,15,23,236,426,17)
                            for k in [-1,1]:
                                B('chrome2',u*248-861+k*117,15,31,6,429,8)
                                B('chrome2',u*248-861,15+k*211,31,238,6,8)
            B('wire',83,0,536,2467,94,24)
            for xx in [-843,-167,517,1101]:
                Z('slat',xx,0,589,103,48,14)
                Z('ash',xx,0,650,21,77,17)
                Z('rail',xx,0,623,18,61,16)
            for k in range(7):
                for p in [-1,1]:
                    rail((-1000+319*k,0),(-1000+319*k,602*p),151,'rail',0,False,False)
                    B('stock2',-831+k*319,p*412,38,235,204,76)
                    B('wheat',-831+k*319,p*412,79,240,202,9)
            hit(84,0,271,2373,1329,542,trace=2)
            # Viewing platform and approach stairs. The protected edge is fixed.
            solid('slat',57,879,379,2414,416,20)
            for t in range(-1113,1250,349):
                for v in [709,1045]:B('rail',t,v,192,14,14,384)
                tube_leg((t,1045,365),(t+279,1045,21),9,'iron')
            rail((-1143,1082),(1263,1082),117,'saffron',389)
            rail((-1143,691),(1263,691),106,'rail',389)
            rail((1258,689),(1258,1082),112,'saffron',389)
            for y in [706,1058]:
                B('stripe',58,y,372,2421,21,28)
            steps(-2008,877,0,859,389,222)
            poster('F2    부속 축사    /    태양광 공사',58,1104,286,393,52,90,'teal',t=5)
            chart('ground',-1600,877,892,242,0,'','pad')
            for j in range(4):
                with local((644+j*71,347,481),-9.9,0):
                    B('alu',0,0,22,18,544,19)
                    B('skyblue',0,0,31,23,546,5)
            for j in range(2):
                with surface('S16 · panel '+str(j),5983):
                    with local((-201+446*j,296,483),-9.9,0):
                        B('pvcWhite',0,0,6,164,516,12)
                        B('coolGlass',0,0,15,143,492,9)
        with surface('S16 · attachment line',4673,True,family(16,128)):
            for x in [-922,843]:B('rail',x,182,602,17,17,249)
            X('wire',-41,181,722,1773,3.7,10)
            for x in [-357,432]:
                arc('stripe',(x,181,722),15,3.6,0,12,6)
                Y('zinc',x,181,709,17.,6.3,14)
                Z('ocean',x,181,697,17.,4.6,14)
            poster('안전대 부착 위치',-883,193,645,162,41,90,'teal')
        station(16,-193,778,389,zone='F2   축사 태양광 공사 · 외부 발판',standby=(-663,88,0))
        route(16,(12666,-6732,0),(12661,-4741,0),(13009,-4741,0),(13878,-4741,389))
        viewpoint('Solar',(-1028,1752,971),(117,212,479),72.)
def harvest():
    shed('F2','곡물 가공',12839,-9394,6618,5208,997,'teal','teal',
         front=[(-1580,165,246,'F2   원료동'),(-179,629,453,'F2   위생 통로'),(1284,165,246,'포장동 출입')],
         back=[(-1681,631,406,'세척실'),(1231,644,462,'원료 반입')],light='pvcWhite',ridge=123)
    address('F2',12660,-6403,0,-90,'F2   곡물 가공 공장 · 위생 통로')
    entry('F2',[12660,-7179,0],[9752,-7530,16029,-6845],'곡물 가공동 남쪽 중앙 출입구로 들어가세요.',-90)
    with surface('F2 · raw material silos'):
        for t in range(4):
            px=9845+688*t
            storage(px,-5711,0,283,1096,'pvcWhite','원곡','G%02d'%(t+1))
            Z('teal',px,-5711,986,56,289,26,cap=False)
            Z('slat',px,-5711,1196,157,48,14)
        X('slat',10878,-5711,1288,2477,82,18)
        Y('slat',10906,-6244,1279,1092,91,16)
        B('rail',10906,-6697,635,122,89,1270)
        crash((9701,-5228),(12290,-5228))
        streetlight(9870,-4920,90)
        streetlight(13771,-6746,0)
        post_sign('곡물 가공동   ↑\n부속 축사   →',13092,-6597,254,75,90,'teal',226)
        strip((12661,-4690),(12661,-6922),177,.692)
        strip((12666,-4741),(13046,-4741),166,.768)
        for x in [12402,12916]:
            crash((x,-6289),(x,-5168))
        pin('저장',10904,-5816,'teal',0)
    with surface('F2 · product flow',7701):
        strip((12661,-6691),(12661,-11809),218,.752)
        strip((9847,-7051),(15940,-7051),171,.836)
        strip((9820,-9368),(15938,-9368),171,.836)
        for yy in [-8011,-9056,-11227]:arrow(12661,yy,-90,1.07,'chalk',.981)
        # A physical hygiene barrier separates bag storage and wet processing.
        divider(13093,14765,-11693,651,'pvcWhite','enzyme',90)
        divider(13181,15920,-8962,521,'ice','teal',0,622)
        divider(9704,12333,-8894,507,'ice','teal',0,560)
        poster('원료 보관',11027,-8873,371,219,43,90,'teal')
        poster('포장 · 출하',14580,-8934,392,219,43,90,'teal')
        for j in range(2):
            rack(14388,-8441+j*488,0,7,3,307,145,118,0,'teal')
        for j in range(3):locker(13539+134*j,-7356,0,122,'enzyme','위생복')
        for xx in [10736,14802]:marking('압연실' if xx<11242 else '조림실',xx,-9365,1.05,277,83,0,'kelp')
        for t in range(4):
            carriage(15453,-7382+t*99,0,232,16,88)
            tote(15459,-7388+t*99,17,215,87,97,True,'paper')
    grain()
    mill()
    kettle()
    farm()
    for n,x,y in [(10,11096,-7015),(15,11155,-9368),(22,14534,-9368)]:
        route(n,(12663,-7064,0),(12663,y,0),(x,y,0))
    viewpoint('Food',(12944,-3188,1363),(12431,-7719,611),77.)
    viewpoint('Intake',(14113,-3343,607),(11150,-5998,619),74.)
