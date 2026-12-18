"""B2. Turned parts, pipe inspection, export labelling and timber preparation."""
from work_bench import *
from work_gauge import dial_test
from work_inspect import scan_head, process_panel, cable

def box_label(x,y,z):
    # Top face of the consignment label points towards the pack-out aisle
    with local((x,y,z),90,0):
        barcode(0,0,0,18.4,11.8,'EX   0317')
        B('paper',0,.02,8.,18.44,.32,5.26)
        poster('B2 · EXPORT',0,.21,8.05,16.,3.75,90,'ice',t=0.)

def line_base(c,l,r,y,z,w,paint='foundry',pitch=9.5):
    shift=.5*(l+r)
    for s in (-1,1):
        yy=y+s*(w*.5-2.)
        B(paint,shift,yy,z-8.,r-l,5.2,17.,.58)
        B('stainless' if 'stainless' in palette else 'zinc',shift,yy,z-.65,r-l,5.63,1.93)
        X('alu',shift,yy,z+8.,r-l,1.57,9)
        for xx in np.linspace(l+8.,r-8.,int((r-l)/153)+2):
            B('rail',xx,yy,z*.5,7.,7.,z+12.)
            B('darkSteel',xx,yy,4.,16.,13.,5.,.55)
            for d in [-1,1]:fastener(xx+5.5*d,yy,6.51,1.19)
            B(paint,xx,y,z*.311,6.,w-2.,5.)
            B('slat',xx,yy,z+5.,6.3,7.,11.,.63)
            Y('zinc',xx,yy+2.6*s,z+6.,4.,1.62,6)
        B('slat',shift,yy,z*.32,r-l,6.,6.)
    for i,x in enumerate(np.arange(l+pitch*.5,r,pitch)):
        Y('steel' if i%4 else 'tool',x,y,z-pitch*.46,w-4.,pitch*.457,13)
        Y('darkSteel',x,y,z-8.1,w+3.,2.51,10)
        if i%3==0:Y('nickel',x,y,z-8.1,w+4.,1.59,6)
    chart('machine',shift,y,r-l,w+4.)
    hit(shift,y,z*.51,r-l,w+5,z+13.,trace=2)

def dispatch(c):
    c.set([(0.,'포장물 유입','00','건'),(2.31,'라벨 인쇄','0317','LOT'),(3.06,'상단 부착','01','장'),
           (4.27,'포장물 이송','0317','LOT'),(6.04,'바코드 읽기','···',''),(7.56,'출고 대조','일치',''),
           (9.58,'출고 기록','01','BOX'),(10.8,'적재 구간 이송','OK','')])
    with c.block('출하 컨베이어',4690):
        line_base(c,-369.,266.,-79.,82.,72.,'ocean')
        for x in (-312.,214.):
            # Through tunnel with a dark back plate. A full carton, not a
            # scale animation, travels inside the hood at the repeat seam.
            B('wire',x+math.copysign(52.,x),-79.,111.,4.,71.,59.)
            B('wire',x,-79.,133.,107.,68.,7.)
            for dy in (-1.,1.):
                B('wire',x,-79.+31.*dy,109.,103.,4.,49.)
            B('slat',x,-79.,142.,109.,88.,11.,1.46)
            for side0 in [-1,1]:
                B('slat',x,-79.+38*side0,110.,108.,5.,69.,.63)
            B('iron',x,-39.,113.,95.,4.,42.,1.)
            for j in range(4):B('steel',x,-36.,101+j*6,68.,3.2,3.6)
            B('stripe',x,-36.6,131.,86.,3.,7.6)
            hit(x,-79.,116.,111.,88.,68.,trace=2)
        B('foundry',-204.,-84.,68.,75.,66.,54.,2.3)
        for x in [-239.,-164.]:
            B('iron',x,-125.,114.,7.,7.,217.,.6)
            B('steel',x,-123.,6.,25.,22.,8.,1.4)
            B('zinc',x,-73.,214.,5.,111.,8.,.69)
        B('iron',-176.,-74.,179.,173.,36.,81.,3.)
        B('slat',-176.,-54.,179.,171.,8.,78.,1.1)
        B('shadow',-160.,-37.,166.,58.,27.,48.,2.1)
        B('foundry',-160.,-25.,166.,54.,5.,43.,1.2)
        B('wire',-160.,-21.,165.,49.,4.,25.)
        for r in range(4):B('iron',-160.,-18.8,157+r*5.1,40.,1.,2.78)
        B('emerald',-158.,-19.9,185.,34.,3.,6.)
        for j in range(4):Y('nickel',-170.+j*8.,-17.,185.,3.,1.28,9)
        poster('LB-03   /   인쇄기',-160,-48.8,204,50.,11.,90,'navy',t=1.)
        X('chrome',-170.,-86.,220.,165.,2.3,13)
        B('slat',-105.,-79.,199.,29.,22.,68.,2.)
        for xx in (-116.,-94.):
            Z('darkSteel',xx,-79.,179.,52.,3.6,14)
            Z('steel',xx,-79.,180.,55.,2.56,14)
        B('rubber',-105.,-79.,215.,26.,26.,20.,1.)
        for xx,zz in [(-192.,171.),(-182.,140.),(-154.,138.)]:
            Y('zinc',xx,-40.,zz,18.,4.2,14)
            Y('darkSteel',xx,-29.,zz,3.,2.,12)
        tube_leg((-228,-40.,170.),(-191,-40,167.),1.3,'paper')
        tube_leg((-183,-40.,135.),(-227,-40.,130.),1.3,'paper')
        hose('wire',[(-234.,-121.,97.),(-236.,-131.,208.),(-166.,-120.,236.),(-112.,-91.,236.),(-105.,-81.,219.)],2.16,8)
        hose('ocean',[(-227.,-83.,199.),(-157.,-101.,241.),(-124.,-99.,244.),(-109.,-81.,223.)],1.47,8)
        B('iron',58.,-114.,140.,6.,6.,131.)
        B('iron',58.,-83.,200.,7.,67.,7.)
        B('dark',58.,-69.,194.,17.,11.,12.,1.31)
        Z('steel',58.,-69.,186.,5.,6.,13)
        Z('shadow',58.,-69.,183.,3.,4.,18)
        rubber_mat(0,6.,115.,80.)
        c.mark_body(z=2.4)
        B('rail',-49.,-36.,62.,7.,7.,117.)
        B('steel',-49.,-36.,5.,24.,26.,6.)
        B('darkSteel',-42.,-32.,116.,48.,17.,21.,2.)
        paddle(-25.,-22.,116.)
        instruction_hook(113.,-36.,123.,c.code,c.job,['수출 라벨','표시 상태','포장 단위','출하 수량'])
        B('iron',113,-42.,92.,4.,7.,83.)
        hit(-44,-37.,72.,36,14,144.,trace=3)
        for xx in (-80.,161.):
            B('rail',xx,-129.,125.,7.,7.,249.)
            B('iron',xx,-129.,4.,18.,19.,7.)
        poster('B2    수출 라벨 검사',39.,-128.,237.,258.,32.,90,'kelp')
    c.monitor(-46.,-38.,153.,53.,109.,'slat',False)
    # The same feed clocks label stock and the web rolls. There is only
    # one transfer between the moving pad and the lid, at plunger contact.
    draw=ease(1.67,2.61)
    for j,(x,z,r) in enumerate([(-226.,197.,26.),(-227.,148.,18.)]):
        with c.part('용지 릴 '+str(j),(x,-36.,z),ry((1 if j else -1)*360.*draw),freeze=False):
            Y('alu',0.,-7.,0.,5.,r+3.,30)
            Y('stock2' if j else 'paper',0.,0.,0.,14.,r,28)
            Y('tool',0.,8.,0.,4.,r*.42,19)
            Y('shadow',0.,12.,0.,7.,r*.23,16)
            Y('chrome',0.,17.,0.,3.2,r*.193,8)
            for a in range(3):
                with local((0,0,0),a*120,1):
                    B('nickel',0,8.81,r*.62,2.6,2.74,r*.79,.42)
                    Y('iron',0.,10.,r*.88,3.,1.51,6)
    box=V(-318.+213.*ease(.05,2.32)+123.*ease(4.19,6.)+194.*ease(10.78,12.94),-79.,82.34)
    with c.part('출고 상자',box,cycle=False,freeze=False):
        B('stock2',0.,0.,20.,58.,51.,40.,1.09)
        B('tape',0.,0.,40.,58.4,8.,.62)
        for v in [-1,1]:B('tape',v*29.,0.,34.,.81,8.,12.)
        barcode(-8.,25.6,21.,22.,14.,'B2  0317')
        for xx in (9.,16.):
            Z('foundry',xx,25.45,23.,8.,.93,6)
            Z('foundry',xx,25.42,28.,4.,2.51,6,r2=.05)
    down=bell(2.66,3.32,3.59,4.22)
    press=V(-105.,-79.,150.-26.99*down)
    with c.part('라벨 부착 실린더',press,freeze=False):
        B('rubber',0.,0.,1.66,26.,26.,3.31,.61)
        B('zinc',0.,0.,4.,25.,26.,2.11,.55)
        for xx in (-7,7):Z('chrome',xx,0.,26.,42.,2.31,14)
    label=mix(press-V(0.,0.,.143),box+V(0.,0.,40.54),ease(3.33,3.55))
    with c.part('출고 라벨',label,cycle=False,freeze=False,start=2.4):box_label(0,1.85,0.)
    yellow_tower(c,150.,-108.,83.,bell(7.55,7.72,10.77,11.))
    checker_lamp(c,(-46.,-22.,116.),bell(7.4,7.61,9.67,9.82))
    up=bell(5.49,6.39,8.21,9.28)
    reach=bell(8.32,9.21,10.48,11.51)
    confirm=bell(9.23,9.52,9.76,10.05)
    aim=V(21.-10.7*up,-9.-14.*up,91.+17.6*up)
    w=Human('Runner',(0.,0.,2.47),-90.,lean=4.3+6.99*up+4.3*reach,low=1.9*up,twist=-9.*reach,turn=-9.,
        gaze=mix(mix(V(-105.,-79.,145.),box+V(0.,28.,21.),ease(3.5,5.96)),V(-42.,-39.,153.),bell(7.73,8.5,10.69,12.24)))
    palm=w.hand(1,aim,1.,'driver',normal=(1.,.31,0),aim=(0.,-.93,-.26))
    w.hand(-1,V(-21.45,-13.21-3.9*confirm,116.+(1.-confirm)*2.1),reach,'buttons',aim=(0,-1.,-.22))
    with c.part('출하 스캐너',palm,rx(6.8*up)):scan_head('skyblue')
    c.cast(w,'출하')
    c.view((143.,199.,170.),(-80.,-56.,135.),67.)
    c.view((-56.,21.,148.),(-126.,-69.,135.),64.,c.code+'-pad')
    c.view((121.,64.,153.),(8.,-55.,119.),53.,c.code+'-read')
    c.view((-123.,172.,216.),(-106.,-70.,138.),76.,c.code+'-wide')

def bore(c):
    # The small carriage inspects the separate left spool from the pipe toe.
    # All displacements are in the camera station's frame. Wheel speed is
    # distance/radius and camera tilt is coupled to the two inspection stops.
    process_panel(c,[(0.,'검사 위치 대기','00.0','cm'),(2.42,'주행 시작','0.0','cm'),(3.17,'관내 촬영','44.0','cm'),
                     (4.39,'하부 비드 확인','86.0','cm'),(5.83,'측벽 검사','2 / 2','위치'),
                     (7.52,'기록 저장','완료',''),(9.33,'카메라 복귀','86.0','cm'),(11.99,'주행 대기','00.0','cm')],'관검사',2,'foundry')
    # X = -15041, pipe muzzle at -1909.5, inner invert at z=108.0
    ax=327.
    with c.block('내시경 릴'):
        B('iron',ax,-399.,43.,111.,94.,83.,2.)
        for x in [ax-42,ax+42]:
            B('foundry',x,-411.,97.,5.,68.,55.,1.)
            B('steel',x,-409.,116.,5.,53.,16.)
            B('slat',x,-479.,91.,6.,97.,7.)
        B('tool',ax,-475.,100.,96.,87.,14.,1.)
        X('darkSteel',ax,-404.,122.,94.,6.,12)
        poster('PI-13  /  케이블 릴',ax,-351.,57.,93.,18.,90,'navy',t=2.)
        for x in (-47,47):
            B('stripe',ax+x,-457.,58.,5.,108.,7.)
            B('iron',ax+x,-392.,78.,6.,86.,8.)
        B('iron',ax,-359.,35.,91.,5.,6.)
        hit(ax,-433,76,112,149,151,trace=3)
        hose('wire',[(0,-79,32),(62,-114,7),(223,-389,7),(269,-388,43)],1.85,8)
    scan=bell(2.43,4.36,9.27,11.98)
    move=86.*scan
    with c.part('영상 케이블 권취축',V(ax,-404.,122.),rx(-np.rad2deg(move/25.)),freeze=False):
        X('iron',0,0,0,74.,23.,31)
        for q in (-1,1):
            X('ocean',q*33.,0.,0.,5.,32.,29)
            X('slat',q*36.,0.,0.,4.,11.,21)
            for b in (0.,60.,120.):
                with local((q*35.,0,0),b,0):B('darkSteel',0.,0.,0.,2.,5.,57.)
        for k in range(15):ring('rubber',((k-7)*4.,0.,0.),21.9,25.,3.6,0,24)
        B('brass',0.,3.,24.65,56.,7.,2.)
    # Thin copper umbilical remains attached as the unit travels.
    base=V(ax,-534.-move,109.6)
    cable(c,'영상선',V(ax,-404.,147.),base+V(0.,25.,13.2),1.96,'saffron',False)
    with c.part('관내 주행대',base,freeze=False):
        B('foundry',0,0,15.,35.,55.,16.,2.1)
        B('zinc',0,0,23.3,34.,53.,3.,1.)
        B('iron',0,1.,29.,18.,28.,9.,1.1)
        Y('nickel',0,25.,15.,11.,4.3,15)
        Y('brass',0,29.,15.,5.,3.77,12)
        for j in [-1,1]:
            X('darkSteel',0,j*16.,12.,54.,4.4,15)
            B('steel',j*11.,-16.,34.,6.,23.,21.,1.1)
            X('iron',j*12.,-16.,42.,12.,7.71,13)
            fastener(13*j,20.,25.,1.54)
            B('stripe',0.,j*18.,25.,19.,6.,.82)
    for j in (-1,1):
        with c.part('구동 바퀴 '+str(j),base+V(0.,16.*j,12.),rx(np.rad2deg(move/12.)),freeze=False):
            for sign in (-1,1):
                X('rubber',sign*23.,0.,0.,12.2,12.,19)
                X('nickel',sign*29.,0.,0.,3.6,7.6,14)
                X('shadow',sign*30.8,0.,0.,2.,4.,6)
                for a in range(0,180,24):
                    with local((sign*23,0,0),a,0):B('wire',0.,0.,0.,12.51,2.4,24.4)
    head=base+V(0.,-16.,42.)
    tilt=18.*bell(4.28,4.84,5.46,5.95)-46.*bell(6.,6.67,7.44,8.61)
    turn=46.*bell(5.74,6.79,7.56,8.56)
    with c.part('관내 회전 카메라',head,rz(turn)@rx(tilt),freeze=False):
        Y('zinc',0,-8.,0.,27.,8.5,20)
        Y('shadow',0,-21.,0.,4.,7.93,18)
        Y('marineGlass',0,-24.,.2,4.,3.7,13)
        Y('skyblue',0,7.68,0.,8.,6.3,14)
        for s in (-1,1):
            for q in (-1,1):
                Y('day',s*4.52,-23.5,q*4.47,2.3,1.61,10)
            Y('iron',s*11.2,-12.,0.,12.,5.22,13)
            Y('day',s*11.2,-18.2,0.,1.79,4.11,12)
    c.view((604.,82.,244.),(158.,-263.,185.),60.,c.code+'-pipe')
    c.view((188.,-285.,205.),(327.,-492.,138.),53.,c.code+'-reel')
    c.view((363.,-749.,172.),(329.,-587.,135.),62.,c.code+'-lens')

def shift():
    with cell(14,'QC-14','실린더 로드 외경 검사','샤프트 외경',(-15733,240,0),0) as c:
        dial_test(c,'로드 외경',0)
    with cell(13,'PI-13','대구경 배관 내부 원격 촬영','관내 카메라',(-15368,-1393,0)) as c:
        bore(c)
    with cell(20,'WD-20','포장 목재 두께 대조','포장재 규격',(-11661,-1437,0),8) as c:
        dial_test(c,'목재 두께',1)
    with cell(3,'LB-03','수출 상자 라벨 부착과 출고 확인','수출 라벨',(-11488,-413,0)) as c:
        dispatch(c)
