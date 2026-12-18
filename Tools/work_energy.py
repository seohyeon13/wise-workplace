"""F3 separated instrument bays, with local meters and remote readback.
Motions in this module illustrate the plant. The trainee's actions remain at
the surveyed, accessible points described by actions_chem."""
from work_bench import *
from work_inspect import process_panel, cable
from work_samples import sample_test

def infrared(c):
    # A thermographer outside the switchgear perimeter. The viewer and the
    # wall monitor sample the same inspection image at the same time.
    c.set([(0.,'촬영 대기','IR',''),(1.68,'좌측 반 조회','32.5','°C'),(3.29,'상단 열화상','34.8','°C'),
           (5.23,'중앙부 대조','35.3','°C'),(7.68,'우측 반 조회','33.1','°C'),
           (9.21,'기록 검토','04','컷'),(11.49,'전송 완료','OK','')])
    with c.block('열화상 기록대',3930):
        B('iron',-51.,-69.,83.,7.,7.,162.)
        B('slat',-51.,-69.,5.,42.,37.,8.,1.)
        B('rail',-51.,-69.,89.,47.,47.,12.,.81)
        B('slat',-42.,-46.,107.,38.,25.,18.,1.32)
        paddle(-30.,-32.,108.,'teal')
        B('iron',-54.,-27.,108.,17.,14.,19.,1.27)
        B('pvcWhite',-55.,-19.,112.,10.,.5,7.)
        hose('wire',[(-48,-52,111),(-53,-46,89),(-51,-65,76),(-51,-61,36)],1.43,7)
        instruction_hook(-88.,-61.,127.,c.code,c.job,['대상 번호 확인','기록 일치','장비 상태','측정값 전달'])
        B('iron',-64.,-68.,188.,7.,8.,75.)
        poster('상태 감시     /     열화상',-64.,-66.,214.,163.,26.,90,'navy')
        hit(-57.,-59.,84.,56.,44.,165.,trace=3)
        rubber_mat(0.,0.,101.,85.)
        c.mark_body(z=2.45)
    c.monitor(-55.,-51.,154.,62.,108.,'rail',pole=False)
    up=bell(.64,1.68,8.71,9.86)
    left=bell(1.36,2.28,3.75,5.04)
    right=bell(5.82,7.31,8.1,9.21)
    check=bell(8.47,9.64,11.4,12.49)
    tap=bell(9.72,10.07,10.31,10.62)+bell(10.81,11.08,11.3,11.58)
    spin=-18.*left+21.*right
    aim=V(22.+up*(-9.+.62*spin),-16.-20.*up,91.+39.4*up+5.62*left-2.2*right)
    w=Human('Quality',(0.,0.,2.45),-90.,lean=3.7+4.4*up+6.58*check,twist=spin*.62-11.31*check,low=1.42*check,
            gaze=mix(mix(V(37.,-319.,204.),aim+V(0.,-19.,11.),up),V(-53.,-74.,147.),check))
    palm=w.hand(1,aim,1.,'driver',normal=(1.,0.,0.),aim=(0.,-.94,-.16))
    w.hand(-1,V(-26.4,-18.2-7.88*tap,108.+(1.-tap)*3.2),check,'buttons',aim=(0.,-1.,-.07))
    turn=rz(spin)@rx(11.*(1.-up)-10.3*left+1.4*right)
    with c.part('열화상 카메라',palm,turn):
        B('wire',0.,0.,0.,5.,5.,17.,1.2)
        B('iron',0.,0.,-9.,7.,6.,4.,.63)
        B('darkSteel',0.,0.,11.,17.,12.,13.,1.44)
        B('saffron',0.,-4.,11.,17.5,6.,13.4,1.72)
        Y('wire',0.,-9.,11.,9.,5.69,19)
        Y('tool',0.,-14.,11.,2.3,5.2,16)
        Y('shadow',0.,-15.,11.,3.,4.2,18)
        Y('marineGlass',0.,-16.6,11.,.64,3.1,16)
        B('shadow',0.,6.,10.8,15.,1.68,10.,.8)
        for k in range(5):B('slat',-5.+2.5*k,6.21,5.34,1.43,.78,1.0)
    import work_core as work
    for i,(start,label,amount,unit0) in enumerate(c.states):
        end=13.09 if i+1==len(c.states) else c.states[i+1][0]
        with c.part('열화상 화면 '+str(i),palm,turn,start=start,stop=end,casts=False):
            with local((0.,6.94,10.94),90.):
                work.screens.patch(work.screens.tile(c.title,label,max(1,round(8.*(i+1)/len(c.states))),c.code,amount,unit0),13.51,8.03)
    checker_lamp(c,(-55.,-19.,105.),tap,'전송 표시')
    c.cast(w,'전기')
    c.view((-176.,91.,174.),(-4.,-39.,140.),53.)
    c.view((119.,98.,163.),(-6.,-37.,136.),46.,'TH-09-camera')
    c.view((316.,119.,211.),(-105.,-287.,176.),63.,'TH-09-hall')

def water_skid(c):
    process_panel(c,[(0.,'순환 계통 조회','01','호기'),(2.43,'순환 유량','38.5','L/min'),
           (5.8,'여과 차압','21.7','kPa'),(9.37,'표시값 기록','01','건'),(11.1,'다음 계측','대기','')],'배관',2,'skyblue')
    with c.block('여과 순환 장치',4820):
        solid('iron',205.,-114.,12.,243.,167.,22.,1.7,trace=2)
        B('zinc',205.,-114.,24.,241.,164.,2.)
        for s in [-1,1]:
            for u in [-1,1]:
                Z('iron',205+u*91.,-109.+s*62.,101.,156.,4.41,12)
                B('darkSteel',205+u*91.,-109.+s*62.,30.,21.,24.,9.)
            B('rail',205.,-114.+s*76.,176.,236.,8.,11.,1.)
            B('rail',205.+s*110.,-113.,176.,10.,144.,11.)
        hit(205.,-114.,124.,247.,167.,199.,trace=2)
        Z('tool',171.,-117.,76.,103.,59.,32)
        Z('steel',171.,-117.,155.,63.,61.,35)
        Z('nickel',171.,-117.,197.,23.,61.,29,r2=23.)
        for zz in [31.,117.,184.]:Z('zinc',171.,-117.,zz,5.,64.,28)
        Z('wire',171.,-117.,211.,9.,21.,16)
        Z('skyblue',171.,-117.,236.,44.,15.,21)
        for angle in range(0,360,30):
            with local((171.,-117.,239.),angle):
                B('ocean',15.,0.,0.,4.,2.,39.)
        Z('rail',171.,-117.,261.,11.,15.6,19)
        Y('slat',171.,-56.,124.,18.,23.,23)
        Z('teal',263.,-113.,141.,132.,28.,23)
        Z('nickel',263.,-113.,201.,38.,30.,24,r2=13.)
        for z in [88.,149.,169.]:
            Z('slat',263.,-113.,z,5.,32.,29)
        for k in [0,1]:
            x=148.+82*k
            B('iron',x,-52.,32.,56.,38.,14.,1.6)
            Y('saffron',x,-54.,57.,57.,22.,18)
            Z('saffron',x,-54.,83.,42.,18.,21)
            Z('tool',x,-54.,106.,7.,18.4,16)
            for z in range(4):Z('amber',x,-54.,73.+7*z,2.,19.,15)
            Y('iron',x,-25.,57.,8.,18.1,19)
            ring('rail',(x,-19.,57.),13.4,18.,7.,1,21)
            for a in range(0,180,36):
                with local((x,-14.,57.),a,1):B('zinc',0.,0.,0.,31.,1.91,1.23)
            hose('nickel',[(x,-38.,57.),(x+36.,-32.,57.),(x+36.,-32.,141.+31.*k),(x+36.,-93.,141.+31.*k)],3.66)
            for z in [69.,121.]:
                Z('rail',x+36.,-32.,z,8.,6.73,11)
                Z('brass',x+36.,-32.,z,3.4,7.34,13)
        X('steel',160.,-154.,169.,335.,5.4,11)
        Z('tool',323.,-154.,220.,106.,5.4,13)
        Y('iron',323.,-378.,272.,457.,5.42,13)
        hose('wire',[(125.,-49.,55.),(107.,-78.,32.),(92.,-81.,4.),(61.,-78.,39.)],2.,8)
        poster('순환수    /    여과 장치',194.,-29.,187.,205.,23.,90,'navy')
    dial(c,171.,-45.,124.,17.3,21.*sin(2.61*T)-16.+38.*bell(3.,4.,8.,9.5),'순환 유량')
    for j in [0,1]:
        with c.part('냉각 팬 '+str(j),(148.+j*82.,-19.,57.),ry((-1)**j*T*7.*360./DURATION),freeze=False,cycle=False):
            for u in range(0,360,72):
                with local((0.,0.,0.),u,1):B('darkSteel',0.,0.,6.,5.,3.,15.,.71)
            Y('zinc',0.,2.4,0.,4.,4.,10)
            Y('stripe',0.,2.12,10.,2.,2.,10)
    c.view((390.,369.,196.),(132.,-62.,126.),63.,'PC-05-filter')

def shift():
    with cell(5,'PC-05','공정 순환수 유량과 차압 계측','순환 계측',(9479,-2182,0),90.) as c:
        water_skid(c)
    with cell(19,'PB-19','밀봉된 분말 시료 계량','시료 대조',(9916,1113,0),-7.) as c:
        sample_test(c,3,[(0.,'시료 확인','01','호기'),(1.77,'영점 대조','0.0','g'),
             (4.01,'밀봉 용기 계량','427.7','g'),(5.51,'배치 번호 대조','01','LOT'),
             (7.1,'기록 저장','완료',''),(11.,'시료 반환','01','개')])
    with cell(8,'PL-08','충전 구역 외부에서 약액 공급반 감시','충전부 감시',(15788,1082,0),-13.) as c:
        process_panel(c,[(0.,'공급반 감시','02','호기'),(2.47,'펌프 운전','38','Hz'),
            (5.81,'회수부 표시','02','구역'),(9.34,'원격 기록','01','건'),
            (11.2,'충전 이력','02','호기')],'충전',0,'teal')
        with c.block('외부 점검 표시판'):
            B('slat',0.,-86.,206.,8.,8.,61.)
            poster('약액동   /   외부 감시',0.,-86.,225.,216.,29.,90,'teal')
            hose('wire',[(43.,-70.,49.),(82.,-69.,28.),(88.,-111.,5.),(88.,-339.,5.)],1.8,8)
        c.view((-204.,478.,191.),(-256.,-398.,217.),64.,'PL-08-bay')
    with cell(9,'TH-09','수배전반 외부 열화상 대조','수배전반 열화상',(15576,-1559,0),0.) as c:
        infrared(c)
