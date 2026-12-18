"""Haijin yard production. Independent clocks keep track of a plate through
a marking bridge, a spool on turning rolls, and fitted structure under survey.
Positive Y faces the machinist. Distances are in cm, including roller pitch.
"""
from work_inspect import *
from work_gauge import dial_test

def guard(x,y,width,h=117.):
    for t in [48.,h]:
        X('saffron',x,y,t,width,3.1,11)
    for p in np.linspace(-width*.5,width*.5,int(width/189)+2):
        Z('rail',x+p,y,h*.5,h,4.49,11)
        for z in [24.,67.,101.]:
            Z('stripe',x+p,y,z,14.,4.66,11)
        B('wire',x+p,y,3.76,21.,21.,7.,1.)
        for side0 in [-1,1]:
            fastener(x+p+side0*7.,y-6.7,7.,1.2)
        Z('rubber',x+p,y,h+1.,4.,5.21,11)
    hit(x,y,h*.5,width,10,h+4,trace=2)

def mark_line(c):
    # A fixed bank of ink heads spans the width of the conveyor. The heads
    # are in one plane. Construction lines are only present downstream of it.
    process_panel(c,[(0.,'소재 감지','B 03',''),
        (2.39,'부재 번호 대조','268','번'),(4.51,'기준선 인쇄','34','%'),
        (5.73,'도면 대조','48','%'),(8.12,'기준선 인쇄','77','%'),
        (9.24,'문자 대조','88','%'),(11.93,'마킹 확인','완료','')],
        '마킹',2,'teal')
    x,y,z=-268.,-417.,103.
    with c.block('강판 이송대',5940):
        with local((x,y,0)):
            chart('machine',0,0,1060,342)
            hit(0.,0.,95.,1056.,340.,187.,trace=2)
            for s in (-1.,1.):
                for zz in [22.,82.]:
                    B('teal',0.,s*141.,zz,1041.,18.,21.)
                    B('foundry',0.,s*141.,zz-9.,1045.,24.,4.)
                X('nickel',0.,s*141.,112.,1045.,5.,12)
                for xx in np.linspace(-487.,487.,7):
                    B('iron',xx,s*143.,47.,17.,20.,85.)
                    B('teal',xx,s*142.,92.,23.,23.,40.,1.)
                    B('rail',xx,s*144.,5.,31.,31.,9.,.83)
                    Y('zinc',xx,s*155.,91.,7.,4.,6)
                # An opaque receiving tunnel at each side hides the streaming
                # boundary. Stock never jumps back within the player's view.
                B('foundry',s*459.,0.,138.,149.,312.,67.,2.)
                B('ocean',s*458.,0.,168.,154.,319.,14.,2.)
                B('rail',s*387.,0.,124.,14.,266.,34.)
                B('darkSteel',s*378.,0.,117.,12.,271.,21.)
                for q in (-1,1):
                    B('teal',s*459.,q*143.,98.,148.,22.,77.)
                    for j in range(7):B('iron',s*461.,q*157.,116.+j*5.,94.,2.,2.2)
            for j in range(27):
                xx=36.*(j-13)
                Y('iron' if j%4 else 'tool',xx,0.,86.2,278.,16.8,22)
                Y('rubber',xx,0.,86.2,317.,7.2,13)
                Y('zinc',xx,0.,86.2,323.,5.6,12)
            for d in (-1.,1.):
                B('darkSteel',0.,d*157.,7.,142.,64.,13.)
                B('teal',0.,d*158.,112.,61.,45.,212.,2.)
                B('foundry',0.,d*158.,172.,44.,50.,78.,1.4)
                B('turquoise',0.,d*159.,111.,74.,52.,19.,1.3)
                for xx in [-22.,22.]:
                    B('emerald',xx,d*183.,171.,5.,7.,84.)
                    for zz in (141.,176.,204.):Y('zinc',xx,d*187.,zz,6.,3.,6)
            B('teal',0.,0.,224.,78.,376.,51.,2.)
            B('turquoise',0.,0.,249.,82.,379.,5.1)
            B('slat',19.,0.,185.,18.,303.,19.)
            B('rail',-6.,0.,172.,31.,283.,33.4)
            Y('steel',-31.,0.,201.,361.,5.,15)
            for j in range(11):
                b=(j-5)*22.
                B('iron',0.,b,162.,42.,17.,49.,1.7)
                B('darkSteel',0.,b,126.,31.,16.,23.,1.28)
                B('rubber',0.,b,112.,6.,14.,9.)
                B('label',21.3,b,166.,1.,10.,6.)
                hose('wire',[(9.,b,148.),(29.,b,139.),(34.,b,165.),(26.,b,197.),(8.,b,205.)],1.9,7)
                X('brass',23.,b,183.,6.,3.,9)
            poster('강판 마킹   /   MK-31',0,194.,223.,278.,38.,90,'kelp')
            guard(0,214,1018.)
            hose('wire',[(456.,136.,76.),(465.,169.,34.),(434.,181.,9.),(285.,193.,8.),(275.,331.,32.)],2.7,9)
        B('slat',x+443,y+194,88.,117.,11.,56.)
        poster('배출    →',x+443,y+201.,88.,103.,44.,90,'ice')
    pitch=422.
    move=T*pitch/DURATION
    # Perimeter paint stripes on real rotating rollers reveal rate and direction.
    for k in range(-10,11,2):
        with c.part('이송 롤 '+str(k),(x+36.*k,y,86.2),ry(360.*4.*T/DURATION),cycle=False,freeze=False):
            B('zinc',0.,0.,16.8,2.6,254.,.29)
            B('stripe',0.,161.7,0.,10.,1.,2.44)
    for j in range(3):
        center=-633.+j*pitch+move
        def stock(a,b):
            l=np.clip(center+a,-477.,477.)
            r=np.clip(center+b,-477.,477.)
            return x+(l+r)*.5,np.maximum(.001,r-l)
        mid,wide=stock(-175.,175.)
        with c.part('선각 강판 '+str(j),V(mid,y,z+1.97),scale=V(wide,1,1),cycle=False,freeze=False):
            B('oxide',0.,0.,0.,1.,231.,3.94)
            B('darkSteel',0.,115.62,-.65,1.,.31,2.44)
        r=np.clip(center+153.,0.,461.)
        l=np.clip(center-153.,0.,461.)
        top=z+4.047
        with c.part('취부선 '+str(j),V(x+(l+r)*.5,y,top),scale=V(np.maximum(.001,r-l),1.,1.),
                       casts=False,cycle=False,freeze=False):
            for b in [-79.,33.,79.]:B('chalk',0.,b,0.,1.,1.07,.14)
        if j==0:continue
        for k in range(4):
            shift=-123.+k*82.
            line=center+shift
            show=ease(-1.,1.,line)*(1.-ease(436.,440.,line))
            with c.part('취부점 %d-%d'%(j,k),V(x+line,y,top+.13),scale=show,casts=False,cycle=False,freeze=False):
                B('chalk',0.,0.,0.,1.06,181.,.16)
                for p in [-79.,33.,79.]:
                    B('pvcWhite',0.,p,.11,22.,2.,.16)
                    B('pvcWhite',0.,p,.14,2.,16.,.17)
                if k==3:
                    with local((-25.,-32.,0.),90.,0):poster('B 03',0.,0.,0.,40.,24.,90,'ice',t=0)
    c.view((330.,311.,269.),(-234.,-321.,152.),71.,'MK-31-floor')
    c.view((78.,-204.,294.),(-126.,-413.,108.),62.,'MK-31-ink')
    c.view((-501.,-253.,166.),(-196.,-421.,149.),65.,'MK-31-head')

def spool(c,kind=0):
    # Diameter ratio 2:1. Two pairs of rolls drive the shell without slip.
    # The flange trolley indexes in the stopped part of a turn.
    role=['검사','맞춤','가공'][kind]
    names=['용접선 검사','플랜지 맞춤','관단 면가공']
    stages=[
        [(0.,'배관 번호 확인','S 04',''),(2.41,'이음부 추적','01','번'),
         (4.48,'원주 진행','25','%'),(5.81,'용접선 대조','49','%'),
         (7.3,'원주 진행','75','%'),(9.22,'원주 검사','완료',''),(11.,'기록 저장','01','건')],
        [(0.,'기준점 대조','F 02',''),(2.41,'회전대 분할','30','°'),
         (4.74,'축 정렬','02','번'),(5.81,'플랜지 접근','12','mm'),
         (7.35,'면 간격 확인','2.1','mm'),(9.22,'맞춤 대조','OK',''),(11.,'이송대 복귀','대기','')],
        [(0.,'스풀 확인','SP 12',''),(2.41,'관단 대조','01','번'),
         (4.07,'헤드 회전','48','rpm'),(5.81,'면가공 진행','35','%'),
         (8.28,'가공면 대조','95','%'),(9.22,'헤드 복귀','01','회'),(11.,'결과 기록','완료','')]][kind]
    process_panel(c,stages,role,kind+1,'apricot' if kind==2 else 'skyblue')
    x,y,z=[(-125.,-380.,148.),(174.,-369.,148.),(-218.,-380.,148.)][kind]
    coat=['apricot','stemRed','skyblue'][kind]
    with c.block('회전대 베드',5570):
        with local((x,y,0)):
            hit(0.,0.,113.,908.,299.,226.,trace=2)
            chart('machine',0.,0.,902.,293.)
            for s in [-1,1]:
                B('darkSteel',0,s*125,22.,918.,36.,38.,2.)
                B('iron',0,s*125,39.,923.,39.,11.,1.)
                B('steel',0,s*125,45.,923.,16.,3.)
                B('rail',s*436,0,21.,44.,294.,39.)
                for xx in (-421.,-305.,-143.,143.,305.,421.):
                    B('iron',xx,s*124.,4.,59.,57.,7.,1.6)
                    for k in [-1,1]:fastener(xx+17*k,s*144.,8.,2.47)
            for k,xx in enumerate([-230.,213.]):
                B(coat,xx,0.,57.,126.,277.,23.,2.)
                for side0 in [-1,1]:
                    B(coat,xx+51.*side0,0.,66.,23.,266.,27.,2.)
                    for v in [-1,1]:
                        X('rail',xx+62.*side0,v*65.74,76.,13.,15.,20)
                        X('tool',xx+69.*side0,v*65.74,76.,4.,10.,20)
                        X('iron',xx+73.*side0,v*65.74,76.,5.,6.,6)
                B('shadow',xx,112.,70.,107.,37.,8.)
                B('rail',xx,116.,70.,105.,21.,11.)
                B(coat,xx,124.,72.,143.,33.,8.)
                X('slat',xx,121.,92.,95.,17.,21)
                X('iron',xx-52.,121.,92.,16.,18.1,18)
                B(coat,xx+48,97.,87.,25.,79.,43.,2.)
                for j in range(13):X('darkSteel',xx-31.+j*4.5,121.,92.,2.,18.,18)
                poster(c.code,xx,144.,63.,52.,18.,90,'ice')
            guard(13.,189.,902.,113.)
            with local((0.,0.,0.),180):guard(-13.,182.,891.,106.)
            hose('wire',[(-219.,134.,80.),(-264,139.,47.),(-262.,151.,7.),(-256,189.,4.),(-x,231.,5.),(-x,-y-86.,43.)],2.7)
            for s in [-1.,1.]:
                B('slat',s*438.,150.,119.,11.,11.,162.)
                B('stripe',s*438.,150.,180.,16.,16.,21.,1.)
            poster(names[kind],-275.,193.,135.,193.,37.,90,'navy')
    r=65.
    if kind==0:
        turn=360.*ease(2.42,9.31)
    elif kind==1:
        turn=30.*ease(2.42,4.57)*(1.-ease(10.62,12.62))
    else:turn=60.*bell(.04,1.8,10.62,12.62)
    with c.part('스풀 회전',(x,y,z),rx(turn),cycle=False,freeze=False):
        # Short arcs of different surface finish show the circumferential
        # movement even when looking straight at the tube mouth.
        ring('tool',(0.,0.,0.),59.,r,685.,0,48)
        for side0 in (-1.,1.):
            ring('nickel',(side0*337.,0.,0.),58.91,65.12,11.2,0,48)
            ring('iron',(side0*310.,0.,0.),64.9,65.59,7.,0,48)
        ring('zinc',(0.,0.,0.),64.9,65.97,8.,0,48)
        for k in range(24):
            with local((0.,0.,0.),k*15.,0):
                B('darkSteel',.7,0.,65.95,6.,.73,1.)
                if k%2==0:B('chalk',22.,0.,65.43,13.,1.08,1.16)
                if k%6==0:
                    B('stripe',-107.,0.,65.35,164.,2.13,1.)
                    B('chalk',164.,0.,65.38,196.,.92,1.)
                    B('pvcWhite',122.,0.,65.61,2.,18.,1.)
                if k==18:
                    poster(['SP  04-2','FL  02-2','SP  12-1'][kind],-94.,65.54,12.,78.,21.,90,'ice',t=0.)
        if kind==1:
            ring('steel',(-339.,0.,0.),57.,83.,12.,0,48)
            shaft_bolts(-345.3,0,0,73.,0,12,3.,-1)
    for k,xx in enumerate([-230.,213.]):
        for v in [-1,1]:
            with c.part('고무 롤 %d %d'%(k,v),(x+xx,y+v*65.74,76.),rx(-2.*turn),cycle=False,freeze=False):
                X('rubber',0.,0.,0.,72.,32.5,24)
                for j in (-32.,32.):
                    X('darkSteel',j,0.,0.,4.,32.76,24)
                    X('slat',j*1.18,0.,0.,8.,27.,28)
                for j in range(0,360,60):
                    with local((0.,0.,0.),j,0):B('iron',0.,0.,32.45,53.,.91,.32)
                B('stripe',0.,0.,32.61,41.,3.32,.54)
    if kind==0:
        with c.block('광학 헤드 가이드',5580):
            with local((x,y,0)):
                for yy in (-133.,133.):
                    solid('teal',0.,yy,158.,36.,29.,232.,1.5,trace=2)
                    B('foundry',0.,yy,76.,62.,38.,61.,1.4)
                    B('slat',0.,yy,253.,41.,35.,31.,1.2)
                    for t in [-1,1]:
                        Y('nickel',t*11.,yy+17.,250.,4.,4.,6)
                B('teal',0.,0.,278.,51.,318.,37.,2.)
                B('darkSteel',0.,0.,261.,29.,115.,16.)
                B('rail',0.,0.,316.,34.,72.,42.)
                Z('wire',0.,0.,294.,63.,14.,18)
                poster('용접선 추적',0.,162.,279.,158.,26.,90,'kelp')
        engage=bell(1.62,2.37,9.39,10.54)
        with c.part('이음부 추적기',V(x,y,248.-24.*engage),freeze=False):
            Z('chrome',0.,0.,21.,33.,9.,20)
            B('foundry',0.,0.,3.,38.,42.,16.,1.3)
            B('darkSteel',0.,0.,-6.,13.,24.,5.)
            B('day',0.,0.,-8.61,3.,15.,1.)
            Y('emerald',0.,21.,5.,4.,3.,12)
        with c.part('검사 조명',V(x,y+1.,z+65.72),scale=engage,casts=False,freeze=False):
            B('day',0.,0.,.77,2.,28.,.42)
            B('greenGlow',0.,21.,-2.,2.,11.,1.)
    else:
        flange=kind==1
        feed=bell(5.78,7.,9.4,11.1) if flange else bell(3.01,5.51,8.53,9.72)
        origin=V(x+389.-feed*(38. if flange else 42.),y,z)
        with c.part('대향 이송대',origin,freeze=False):
            B(coat,52.,0.,-91.,104.,291.,21.,1.56)
            B('foundry',54.,0.,-56.,64.,96.,81.,2.)
            X(coat,53.,0.,0.,69.,63.,33)
            X('iron',59.,0.,0.,74.,41.,32)
            X('steel',15.,0.,0.,21.,61.,36)
            for yy in [-91.,91.]:
                B(coat,52.,yy,-44.,88.,24.,89.,1.6)
                B('darkSteel',51.,yy,0.,81.,28.,9.,1.2)
        spin=30.*ease(2.42,4.57)*(1.-ease(10.62,12.62)) if flange else 1800.*ease(2.,10.92)
        with c.part('면판',origin,rx(spin),cycle=False,freeze=False):
            if flange:
                ring('zinc',(0.,0.,0.),57.,83.,12.,0,48)
                shaft_bolts(-6.2,0,0,73.,0,12,3.,-1)
            else:
                X('darkSteel',9.,0.,0.,19.,72.,38)
                ring('tool',(-1.,0.,0.),52.,71.,7.,0,48)
                for i in range(0,360,90):
                    with local((0.,0.,0.),i,0):B('nickel',-1.,0.,55.,12.,14.,34.,.8)
                shaft_bolts(-4.,0,0,60.,0,8,2.76,-1)
            B('stripe',0.,0.,77. if flange else 71.,7.,27.,3.)
    c.view((435.,191.,241.),(x,-291.,136.),66.,c.code+'-turn')
    c.view((x-377.,y+211.,303.),(x,y,168.),61.,c.code+'-rolls')
    c.view((x+218.,y+172.,285.),(x+343.,y,151.),57.,c.code+'-end')

def track(c):
    """Three targets on the actual turn of the bilge, not screen coordinates."""
    process_panel(c,[(0.,'BJ 19 대조','03','점'),(2.38,'좌측 표점','+0.8','mm'),
        (5.69,'중앙 표점','+1.3','mm'),(9.14,'우측 표점','-0.4','mm'),
        (10.84,'실측표 대조','완료','')],'치수',1,'teal')
    # The angled side of BJ19 is described by four straight runs of plating.
    samples=[(8470.,.33,0),(8928.,.63,1),(9482.,.86,1)]
    section=[(.216,178.),(.384,515.45),(.46,699.66)]
    center=np.array([8524.,2601.,175.])-c.base
    starts=[]
    with c.block('블록 검측 표점',5320):
        for j,(xx,q,s) in enumerate(samples):
            yy,zz=np.array(section[s])*(1.-q)+np.array(section[s+1])*q
            pos=np.array([xx,1790.+1017.*yy+20.,zz])-c.base
            starts.append(pos-center)
            with local(pos):
                B('iron',0,-12.,0,28.,32.,28.,.82)
                B('ice',0.,5.,0.,26.,2.8,26.,.63)
                for a in [-1,1]:B('darkSteel',6*a,6.67,6*a,11.,1.1,11.)
                Y('slat',0,7.,0,4.,5.71,22)
                Y('day',0,9.,0,1.2,4.29,18)
                poster('BJ   19 - %02d'%(j+1),0.,4.2,-23.,87.,15.,90,'maroon',t=1.7)
        with local((center[0],center[1],0.)):
            for a in range(0,360,120):
                with local((0,0,0),a):
                    tube_leg([38.,0.,8.],[9.,0.,126.],5.7,'saffron')
                    tube_leg([41.,0.,1.],[34.,0.,35.],3.5,'chrome')
                    B('wire',41.,0.,3.,8.,11.,6.)
                    tube_leg([21.,0.,78.],[16.,0.,98.],6.4,'iron')
                    tube_leg([24.,0.,57.],[0.,0.,65.],2.4,'zinc')
            Z('rail',0.,0.,91.,83.,4.,16)
            Z('iron',0.,0.,129.,15.,16.,24)
            Z('stripe',0.,0.,137.,3.,17.,22)
            Z('wire',0.,0.,143.,11.,15.,24)
            Z('alu',0.,0.,147.,5.,11.,24)
            hit(0,0,88,64,64,176,trace=2)
            hose('wire',[(-12.,0.,123.),(-36.,17.,58.),(-47.,18.,5.),(-149.,7.,6.),(-232.,-21.,7.),(-244.,-58.,77.)],1.35,8)
    a,b,d=starts
    direction=through((0,a),(2.89,a),(5.2,b),(6.56,b),(8.61,d),(10.39,d),(12.86,a))
    yaw=np.degrees(np.arctan2(direction[:,0],-direction[:,1]))
    pitch=-np.degrees(np.arctan2(direction[:,2],np.linalg.norm(direction[:,:2],axis=1)))
    with c.part('회전 가대',center,rz(yaw),freeze=False):
        Z('slat',0.,0.,-24.,9.,18.,28)
        B('shadow',0.,0.,-18.,35.,21.,6.,1.33)
        for p in [-1.,1.]:
            B('saffron',15.*p,0.,-2.,7.,19.,31.,1.9)
            X('darkSteel',p*18.,0.,.1,5.,7.64,20)
            X('zinc',p*21.,0.,.1,2.,4.81,17)
        B('rail',0.,0.,14.,37.,11.,3.,1.)
    with c.part('광학 검측기',center,rz(yaw)@rx(pitch),freeze=False):
        X('rubber',0.,0.,0.,23.,11.,20)
        Y('iron',0.,0.,0.,28.,10.1,24)
        Y('tool',0.,-14.,0.,4.,9.,24)
        Y('marineGlass',0.,-16.5,0.,2.,7.06,19)
        Y('day',0.,-18.,0.,2.,2.47,16)
        Y('teal',0.,13.7,0.,3.,10.18,20)
        Y('greenGlow',0.,15.6,0.,1.8,2.23,11)
    c.view((626.,380.,260.),(236.,-180.,246.),61.,'BJ-19-line')
    c.view((361.,136.,192.),(251.,-45.,176.),37.,'BJ-19-eye')

def filters(c):
    # Isolated observation aisle on the clean side of the closed booth.
    process_panel(c,[(0.,'도장동 계통','02','실'),(2.39,'배기 풍량','127','㎥/분'),
       (5.75,'필터 차압','108','Pa'),(9.14,'덕트 풍량','122','㎥/분'),
       (11.0,'교대 기록','완료','')],'환경',3,'teal')
    x,y=287.,-126.
    with c.block('급배기 여과반',5940):
        with local((x,y,0)):
            solid('rail',0.,0.,13.,309.,184.,26.,2.,trace=2)
            hit(0.,0.,151.,315.,173.,297.,trace=2)
            B('iron',0.,-13.,97.,285.,121.,138.)
            B('pvcWhite',0.,-22.,229.,296.,127.,161.,1.4)
            B('teal',0.,-23.,296.,302.,132.,26.)
            for u in (-1.,1.):
                xx=u*72.
                B('slat',xx,41.,216.,137.,6.,116.)
                B('ash',xx,45.,216.,128.,5.,109.,1.)
                for j in range(4):
                    B('iron',xx+55.,49.,172.+j*27.,11.,6.,8.)
                    Y('nickel',xx+55.,52.,172.+j*27.,3.,2.2,6)
                for p in [-1.,1.]:
                    Y('iron',xx-52.,53.,231.+p*15.,14.,3.,11)
                Z('wire',xx-52.,61.,231.,34.,2.,12)
                Y('foundry',xx,22.,92.,91.,63.,35)
                Y('iron',xx,48.,92.,34.,53.,35)
                for r in [13.,24.,35.,44.,54.]:
                    ring('slat',(xx,75.,92.),r,r+1.24,3.,1,36)
                for a in range(0,180,30):
                    with local((xx,76.,92.),a,1):B('iron',0.,0.,0.,109.,2.,1.33)
                Y('wire',xx,75.,92.,5.,10.,18)
                Y('nickel',xx,78.,92.,3.,6.,8)
                B('slat',xx,-16.,323.,113.,111.,27.,2.)
                B('alu',xx,-16.,378.,102.,98.,105.,1.5)
                B('iron',xx,-16.,432.,113.,109.,12.,1.4)
                B('alu',xx,-165.,486.,102.,399.,103.,2.)
                for j in range(9):
                    B('zinc',xx,34.-j*42.,486.,105.,7.,106.)
                for j in range(3):B('tool',xx,-16.,371.+j*25.,106.,104.,3.)
                B('teal',xx,-141.,617.,12.,12.,165.)
                B('teal',xx,-141.,432.,123.,16.,9.)
                poster('급기' if u<0 else '배기',xx,48.,250.,72.,22.,90,'navy',t=1.)
            for yy in [24.,-61.]:
                for v in (-1.,1.):Z('teal',147.*v,yy,175.,288.,5.,12)
            poster('필터실  /  02',0.,46.,297.,179.,27.,90,'kelp')
            hose('wire',[(-143.,39.,152.),(-169.,33.,68.),(-181.,32.,8.),(-219.,36.,9.),(-274.,36.,52.)],2.,9)
    for j in range(2):
        xx=x+(-1)**(j+1)*72.
        rate=360.*(17.+j*2)/DURATION
        with c.part('급배기 팬 '+str(j),(xx,y+66.,92.),ry((-1)**j*(rate*T+12.*sin(T*TAU*3/DURATION))),freeze=False,cycle=False):
            Y('iron',0.,0.,0.,8.,11.9,18)
            for a in range(0,360,60):
                with local((0.,0.,0.),a,1):
                    with local((0.,0.,31.),22.):
                        B('teal' if j==0 else 'skyblue',0.,0.,0.,16.,4.,39.,1.16)
                        B('steel',7.2,0.,1.,2.,4.,36.,.52)
        dial(c,xx+9.,y+54.,208.,22.,-8.+23.*sin((1.6+j*.53)*T)+54.*bell(2.37,3.51,8.48,11.23),'차압 '+str(j))
    c.view((447.,264.,175.),(147.,-98.,171.),68.,'AH-02-duct')
    c.view((385.,117.,196.),(285.,-73.,134.),53.,'AH-02-fan')

def shift():
    with cell(0,'MK-31','선각 강판의 부재 번호와 취부 기준선 마킹 확인','강판 마킹',(-5256,2200,0),extent=6330) as c:
        mark_line(c)
    with cell(0,'UT-04','배관 회전대에서 원주 이음부와 표식 대조','이음부 검사',(14181,10468,0),extent=5310) as c:
        spool(c)
    with cell(0,'FL-72','의장 배관 플랜지 정렬 및 맞춤 간격 대조','플랜지 정렬',(15296,9719,0),180.,extent=5310) as c:
        spool(c,1)
    with cell(0,'SP-12','배관 단부 면가공과 이송대 위치 확인','관단 가공',(16406,10468,0),extent=5310) as c:
        spool(c,2)
    with cell(0,'IN-06','의장 자재 입고 상자 두 개의 라벨·수량 대조','의장 자재 입고',(-2802,9410,0),-6.) as c:
        scan(c,0)
    with cell(0,'QC-18','브래킷 면 높이 측정 및 검수표 기록','입고 검사',(-4039,10291,0),177.) as c:
        dial_test(c,'브래킷 높이',2)
    with cell(0,'WS-21','제관용 플랜지와 보강재 입고표 확인','제관 자재',(-2919,1475,0),4.) as c:
        scan(c,1)
    with cell(0,'BJ-03','블록 취부용 볼트·브래킷 품번과 수량 대조','취부 자재',(5041,2519,0),-4.) as c:
        scan(c,0)
    with cell(0,'BJ-19','대조립 블록 기준점 세 곳의 위치 오차 계측','블록 형상 대조',(8300.,2718.,0.),extent=5870) as c:
        track(c)
    with cell(0,'AH-02','도장실 외부에서 급배기 팬과 필터 차압 감시','도장동 환기',(7382.,9034.,0.),extent=5550) as c:
        filters(c)
