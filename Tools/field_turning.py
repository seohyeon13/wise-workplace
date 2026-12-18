"""Machining hall close-up geometry. Units cm, spindle runs along X."""
from field_mesh import *
from field_graphics import feed_plate
from field_instruments import head,stock,legend,data_plate,plate_patch
from field_hardware import stud,bend,operator,hold_down,socket_end,bearing

def feed_controls():
    # The spindle speed table, lever discs and their index strokes share
    # the same coordinate frame on the casting.
    with local((-211.,63.5,185.),90):
        B('darkSteel',0,0,0,6.2,132.,92.,3.)
        B('light',3.,0,0,5.,129.7,89.2,1.88)
        B('rubber',5.68,0.,0.,.65,121.5,60.9,.2)
        plate_patch(stock('HL/900',feed_plate),6.05,120.,59.13)
        for y in [-58.9,58.9]:
            for z in (-28.3,28.3):head(6.095,y,z,.68,18.,cross=True)
        for j,(y,z,a) in enumerate(((-24.,7.5,65),(-45.7,7.5,0),(-24.,-14.6,-65),(-45.7,-14.6,65))):
            with local((6.05,y,z),a,0):
                X('rubber',.69,0,0,1.45,5.61,22)
                X('zinc',1.369,0,0,.94,5.29,22)
                X('tool',3.8,0,0,4.16,4.84,22,r2=4.4)
                X('rubber',6.,0,0,.95,4.5,24,r2=4.1)
                B('wire',7.9,0,-1.7,4.14,3.65,14.36,1.22)
                B('paper',10.,0,3.52,.12,.61,3.22)
                X('iron',10.,0.,-.5,.657,1.39,14)
                X('zinc',10.38,0.,-.5,.41,1.047,6)
        for i,c in enumerate(('emerald','red','wire','lemon')):
            operator(5.51,50-i*14.,-37.,2.97,c,'selector' if i==2 else 'round')
        for v in (-40.,-33.):B('abs',5.65,-27.,v,1.04,45.,3.,.46)
        legend('SF  /  HL-900',5.6,23.,36.,67.,9.,0,'black')
        for y in (-49.,-38.,-27.,-16.):
            X('rubber',6.,y,36.,2.,4.37,22)
            X('steel',7.25,y,36.,1.77,3.84,16)
            X('brass',8.42,y,36.,.79,2.53,16)
            X('wire',8.9,y,36.,.8,1.06,11)

def handfeed(x,y,z,r=15.,side=90,amount=22):
    # Offset curved spokes, graduated collar and a freely rotating grip.
    with local((x,y,z),side):
        X('tool',-9.,0.,0.,18.66,.498*r,24)
        X('wire',-4.,0.,0.,2.2,.624*r,32)
        X('chrome',-3.33,0,0,3.88,.603*r,32)
        for i in range(48):
            with local((-3.32,0,0),7.5*i,0):
                B('wire',0,0,.601*r,3.43 if i%4==0 else 1.73,.19,.236)
        with local((0,0,0),amount,0):
            arc('wire',(0,0,0),r,.136*r,0,41,10)
            arc('tool',(.088*r,0,0),r*.929,.037*r,0,41,7)
            X('darkSteel',.75,0,0,6.15,r*.318,21)
            X('nickel',3.62,0,0,1.32,r*.244,20)
            stud(4.18,0,0,1.29,0)
            for i in [0,120,240]:
                with local((0,0,0),i,0):
                    tube('tool',(1.78,0,0),(0,0,r),r*.146,9,r2=.107*r)
            X('nickel',r*.307,0,r,r*.62,r*.111,12)
            X('wire',.642*r,0,r,.796*r,r*.127,14,r2=r*.151)
            X('wire',1.081*r,0,r,.095*r,.145*r,14,r2=.104*r)

def leadscrew():
    # Thread crests are a single continuous helix, hidden in the apron.
    for x in [-263.,250.]:
        B('slate',x,81,105,16.,27.,32.,2.21)
        for z in [95.,115.]:
            X('tool',x,89,z,18.52,7.5,14)
            X('nickel',x,89,z,20.5,5.71,14)
        for p in [-6.,6.]:stud(x+p,94.6,105,1.29,1)
    X('steel',-6.5,89,115.,515.,3.56,24)
    X('chrome2',-6.,89,95.,511.,2.68,16)
    X('tool',-6,91.38,94.6,507.,.744,6)
    for x,length,count in ((-252.,317.,80),(178.,62.,16)):
        t=np.linspace(0,math.tau*count,count*10+1)
        dirs=np.stack([t*0.,np.sin(t),np.cos(t)],axis=-1)
        pts=np.stack((x+t*length/(math.tau*count),t*0.+89,t*0.+115.),axis=-1)
        rings=[pts+dirs*radius+[delta,0.,0.] for radius,delta in
               ((3.27,0.),(4.48,.53),(4.48,1.77),(3.27,2.28))]
        skin('nickel',rings[:2])
        skin('steel',rings[1:3],True)
        skin('nickel',rings[2:])
    X('rubber',-214.,89.,95.,46.,3.86,18)
    for i in range(10):X('wire',-236.+i*4.9,89,95.,2.2,4.3,16)
    B('teal',122,79.,125,110.,35.1,56.8,4.27)
    B('iron',122,97,123.,102.,2.07,44.,.84)
    B('teal',122,98.1,123.,100.,2.28,42.,.98)
    for x in (76.,168.):
        for z in (106.,140.):stud(x,99.24,z,1.61,1,1,True)
    handfeed(139.,114.,126.,17.,amount=143.)
    handfeed(95.,100.,165.,11.,amount=-32.)
    for x,angle in [(84.,-39.),(106.,37.)]:
        with local((x,100.,117.),angle,1):
            Y('zinc',0.,3.,0.,7.,5.,19)
            Y('iron',0.,8.,0.,5.4,4.6,16)
            tube('chrome2',(0,7.5,0),(0,13.,19.),1.27,11)
            Z('wire',0.,13.4,20.,7.,2.53,14)
            Z('wire',0.,13.4,24.,2.,2.52,14,r2=1.65)
    legend('X    Z    /   FEED',95.,99.32,106.,29.,5.,90,'metal')

def lathe_base():
    for u in [-192.,173.]:
        B('iron',u,0,13,151,144,24,2.3)
        for s in [-1,1]:
            for t in [-1,1]:
                hold_down(u+s*61,65*t,0,41.,33.,7.,'darkSteel',2.36,False,True)
        B('mint',u,0,54,145,137,87,5.1)
        B('wire',u,69,54,132,2.71,64,.91)
        B('teal',u,71,54,130,3.1,62,1.02)
        for q in (33.,76.):
            Z('darkSteel',u-62.,73.,q,13.,1.95,12)
            Z('steel',u-62.,73.,q,6.,2.,12)
        if u>0:
            for k in range(7):
                B('void',u-9.,73.,35.+k*5.64,72.,.99,2.56)
                with local((u-9.,74.,36.29+k*5.64),22.,0):
                    B('teal',0,0,0,73.,2.89,1.48,.48)
            bend('nickel',[(u+48.,71.,46.),(u+48.,80.,46.),(u+48.,80.,78.),(u+48.,71.,78.)],1.46,4.,10)
        else:
            B('teal',u-17.,92.5,69.,51.,42.,80.,2.15)
            data_plate('14B','수동 선반',[('제작 번호','HL9 / 014'),('라인','B2 / 14'),('공정','CYLINDER'),('구분','2026')],u+35,72.69,59,42.)
    # One continuous steel chip tray below the slide instead of open air.
    B('ice',-4.,-8.,28.,262.,143.,8.,1.84)
    B('iron',-4.,-8.,32.2,258.,139.,1.19)
    B('zinc',-4.,62.,37.,262.,4.,15.,.76)
    B('slat',-4.,-77.,53.,277.,4.,53.,.71)
    B('tool',-4.,64.8,37.4,75.,2.7,4.5,1.01)
    B('iron',-4.,61.,19.,245.,9.,12.,1.52)
    B('teal',-4.,40.,9.,263.,24.,16.,2.)
    for u in [-112.,30.]:
        for j in range(5):
            B('iron',u+j*21.,-7.,64.,5.64,118.,63.,.89)
    for i in range(17):
        x=-106+(41*i+7*i*i)%178
        y=-43+(i*71)%96
        with local((x,y,34.4),i*44):
            arc('steel' if i%3 else 'brass',(0,0,0),1.4+i%3,.52,2,11,4,i*23,273.+i*23)
    B('ice',0,0,104,564,148,34,2.7)
    B('darkSteel',0,0,125,554,121,15,1.5)
    for v in [-49,-21,17,47]:
        B('tool',0,v,133.,548.,12.6,9.,1.6)
        B('nickel',0,v,137.4,548.,10.,1.76,.655)
    B('light',0,-66.,193.,553.,26.,135.,5.)
    B('slat',14.,-52.85,197,512,3.7,91,1.66)
    for x in [-231,9,262]:
        B('iron',x,-50.,198.,4.,3.,85.,.6)
    for u in (-211,205):
        B('iron',u,-71.,265.,32.,9.,13.,1.3)
        for dx in (-10.,10.):stud(u+dx,-66.,266.,1.4,1)
    B('teal',-211,0,183,147,122,112,6.7)
    B('teal',-211,0,239.,149.,122.,8.3,3.)
    B('wire',-211.,0.,235.76,147.,122.,1.2)
    X('dark',-136,0,186,25,40,42)
    X('tool',-132.,0,186,12,42,41)
    # Control cabinet is supported on the outer side with separate conduits
    # from both underside gland nuts of the actual disconnect.
    B('iron',-298.,33.,178.,30.,21.,57.,3.2)
    Z('tool',-302.,37.,149.,101.,7.99,16)
    Y('darkSteel',-302.,46.,163.,39.,7.02,16)
    bend('wire',[(-306.07,69.,106.),(-307.,69.,71.),(-307.,11.,66.),(-263.,11.,66.)],1.81,16.,10)

def saddle():
    B('tool',129.,0,146,143.,137.,21.,2.3)
    B('nickel',102.,5.,159.,81.,137.,9.,1.75)
    B('rubber',103.,32.,163.,71.,117.,2.02,.88)
    B('steel',100.,33.,169.,73.,120.,12.6,1.64)
    Z('tool',96.,38.,177.,7.4,27.91,24)
    Z('nickel',96.,38.,180.,2.5,27.97,24)
    for n in range(21):
        with local((96.,38.,181.32),n*6.+31.):
            B('iron',25.,0,0,5.52 if n%5==0 else 3.05,.421,.21)
    with local((96.,38.,0.),-6.):
        B('iron',0.,0,184.,41.,40.,7.52,1.11)
        B('iron',0,0,193.,23.,24.,17.,1.1)
        B('tool',0.,0.,201.,41.4,40.4,7.22,1.53)
        B('darkSteel',-32.,-11.,191.,76.,8.4,6.21,.44)
        B('wheat',-70.,-11.,191.9,5.,8.4,4.31,.38)
        for u,v in [(-14,-13),(-14,-.5),(-14,13),(14.,-13.),(14.,-.5),(14.,13.),(0.,13.),(0.,-13.)]:
            Z('iron',u,v,199.,18.,2.49,12)
            for hh in [196,198,206,208]:Z('steel',u,v,hh,.96,2.72,12)
            Z('wire',u,v,210.,5.,3.86,6)
            Z('tool',u,v,212.5,.85,3.73,6,r2=3.15)
        Z('darkSteel',0,0,212.,17.,8.13,21)
        Z('iron',0,0,221.,3.2,7.9,21,r2=6.39)
        Z('nickel',0,0,222.,4.,4.,6)
        tube('tool',(0,0,217.),(37.,14.,226.),2.04,14)
        tube('wire',(31.,11.7,224.55),(46.,17.5,228.18),3.49,14,r2=4.14)
    # Tailstock with graduated quill, clamping lever, oil cups and centre.
    B('teal',225.,-1.,148.,95.,105.,21.,3.1)
    B('teal',226.,-1.,168.,83.,74.,40.,5.)
    X('teal',226.,-1.,186.,88.,25.,32)
    X('teal',191.,-1.,186.,15.,26.,32)
    X('teal',265.,-1.,186.,13.,26.,32)
    X('wire',182.,-1.,186.,4.,19.,21)
    X('nickel',182.,0.,186.,45.,13.26,24)
    for k in range(12):
        X('tool',160.+1.75*k,0.,186.,.35,13.41,22,cap=False)
    X('tool',154.,0.,186.,16.,1.13,24,r2=13.25)
    X('chrome',278.,-1.,186.,34.,5.,18)
    handfeed(298.,-1.,186.,20.,0.,97.)
    for x in (191.,254.):
        for y in (-44.,42.):stud(x,y,158.,2.43,full=True)
    Y('tool',211.,22.,193.,15.,5.21,14)
    tube('chrome',(211.,29.,193.),(222.,34.,218.),1.81,12)
    tube('wire',(220.,33.,213.5),(226.,36.,227.),3.14,16)
    for x in (201.,257.):
        Z('brass',x,-1.,212.,4.83,2.21,8)
        Z('red',x,-1.,214.4,1.28,2.32,12)
    # Folded back chuck shield, deliberately open for the S14 incident.
    ring('ice',(-111.,0.,186.),51.,54.,56.,0,28,139.,55.)
    for u in (-138.,-84.):
        ring('teal',(u,0.,186.),48.5,54.6,3.2,0,30,139.,55.)
    B('teal',-111.,30.,229.,57.,4.3,3.21,1.)
    bend('chrome2',[(-129.,29.,229.),(-129.,36.,238.),(-96.,36.,238.),(-96.,29.,229.)],1.64,5.3,10)
    X('iron',-111.,-53.,179.,66.,4.,14)
    # Articulated task light has a cable loop at both joints.
    a=(54.,-54.,260.);b=(63.,-58.,313.);c=(-6.,-41.,296.)
    B('tool',54.,-54.,260.,22.,23.,4.,.72)
    for p,q in [(a,b),(b,c)]:
        tube('darkSteel',p,q,3.4,14)
        Y('wire',*p,11.,6.34,19)
        Y('nickel',*p,11.5,3.89,8)
    hose('wire',[a,(43,-53,268),(55,-54,298),(52,-52,303),(0,-42,292),c],1.,8)
    with local(c,-18.,0):
        Z('tool',0,0,-7.,15.,6.48,22)
        Z('ocean',0,0,-17.,11.,16.1,24,r2=6.41)
        Z('wire',0,0,-22.7,1.85,16.67,24)
        Z('light',0,0,-23.6,1.33,14.6,24)
    # Segmented coolant line behind the working cylinder.
    pts=[(17.,-48.,220.),(17.,-32.,229.),(13.,-22.,231.),(5.,-13.,223.),(-1.,-10.,213.)]
    Y('brass',17.,-50.,220.,11.,4.,6)
    for i,(p,q) in enumerate(zip(pts,pts[1:])):
        for t in range(3):
            a=np.asarray(p)+(np.asarray(q)-p)*t/3.
            b=np.asarray(p)+(np.asarray(q)-p)*(t+1.2)/3.
            tube('skyblue' if i<3 else 'orange',a,b,3.11,11,r2=1.99)
    tube('apricot',pts[-1],(-3.,-9.,209.),2.21,12,r2=1.35)

def spindle():
    X('steel',-109,0,186,37,41,56)
    X('iron',-91.,0,186,5.,40.74,48,r2=39.1)
    X('nickel',-88.,0,186,1.43,38.22,56)
    X('tool',-87.,0,186,1.3,31.,46)
    for u in [-123.,-97.,-94.]:X('iron',u,0,186,1.03,41.13,48,cap=False)
    for r in [19.,23.,27.,34.,36.]:
        ring('darkSteel',(-86.78 if r<33 else -87.1,0,186),r-.435,r,.91,0,42)
    for alpha in [0,120,240]:
        with local((-83.,0.,186.),alpha,0):
            B('shadow',-4.,0.,26.,4.7,16.,27.,.56)
            for k in range(3):
                B('tool',-1.+k*4.,0.,25.-k*2.85,9.,12.6,23.-k*4.,.71)
            for y in (-6.22,6.22):
                for j in range(5):B('steel',0.,y,15.+j*4.2,9.5,1.46,1.74)
            for z in (17.,26.):stud(9.,0,z,1.9,0)
            with local((-6,0,0),60,0):
                Z('darkSteel',-18,0,40.,3.2,6.,19)
                Z('wire',-18.,0.,41.63,.49,4.76,14)
                B('tool',-18.,0.,41.92,4.23,4.23,.24)
                stud(2.,0,32.,2.5,0,1,True)
    X('nickel',34.,0,186.,243.,13.,42)
    for u in [-5.,37.,78.,127.]:
        X('steel',u,0.,186.,15.,16.,36)
        for t in (-1,1):
            tube('nickel',(u+t*7.,0,186.),(u+t*8.68,0,186.),16.,36,r2=14.53,cap=False)
            X('tool',u+6.64*t,0,186.,.71,16.12,32,cap=False)
    for u in [-24.,-20.,62.,65.,68.,99.,102.,143.]:
        X('iron',u,0.,186.,.69,13.16,32,cap=False)
    X('nickel',-47.,0,186.,42.,13.273,38,cap=False)
    X('steel',-62.,0.,186.,2.18,13.48,32,cap=False)
    for k in range(5):X('tool',-70.+k*1.27,0.,186.,.37,13.616,32,cap=False)

def conduits():
    B('teal',-209,89.2,87,38.5,7.8,49.8,1.4)
    for j,x in enumerate((-215.3,-202.7)):
        u=-234.-j*9.
        bend('wire',[(x,96,59.8),(x,96,41.-j*6.2),(u,96.,41.-j*6.2),(u,57.,41.-j*6.2)],1.87,11.,10)
        Y('tool',u,58.,41.-j*6.2,7.,3.03,9)
    for p in [-192,173]:
        hit(p*.8-41.8,0.,43.2,116.,109.6,86.4)
    hit(-210.6,0.,146.4,117.6,97.6,89.6)
    for x in (-245.,163.):
        B('rail',x,-104.,112.,4.4,94.,6.,.61)
        B('rail',x,-144.,171.,4.4,4.4,117.,.5)
        tube('rail',(x,-67.,184.),(x,-144.,243.5),2.36,8)
    B('rail',-41,-147.,242.,421.,5.,5.,.79)

def grinder():
    # Bed is open for the jig handover. Stops on both rails and a separate
    # head drive leave a clear path for the visitor's hands over the shelf.
    from field_hardware import induction
    from field_instruments import gauge
    with local((753.,-41.,0.)):
        solid('ocean',0.,0.,59,258,227,118,5.)
        B('slate',0.,0.,8.,262.,231.,16.,2.73)
        B('light',0.,0.,100.,260.,229.,61.,2.32)
        B('teal',0.,0.,73.,261.,230.,5.2,1.1)
        for s in (-1.,1.):
            hold_down(114.*s,100.,0.,49.,53.,6.,'steel',2.4)
            hold_down(114.*s,-100.,0.,49.,53.,6.,'steel',2.4)
            B('tool',98.*s,115.,99.,48.,2.,52.,.71)
            B('light',98.*s,116.,99.,46.,2.,50.,.66)
            handfeed(98*s,130,99,18.,amount=42-90*s)
            B('iron',102.*s,114.,42.,26.,2.6,38.,.75)
            for z in range(29,60,5):
                B('ocean',102.*s,115.8,z,24.,2.3,3.23,.71)
        B('steel',0,1.,130.,276.,231.,7.64,1.26)
        for v in (-31.,42.,78.):
            B('darkSteel',0,v,137.,267.,14.,9.,1.)
            B('nickel',0,v,141.,267.,12.,2.82,.7)
        B('slate',0,31.,147.,233.,118.,12.,1.15)
        B('steel',0.,31.,153.28,233.,116.,3.2,.97)
        for v in [81.,72.,19.,-11.]:
            B('shadow',0.,v,154.9,232.,1.87,.41)
        # Headstock, tail centre and small tubular coolant shields.
        B('light',-87.,44.,169.,61.,56.,28.,1.57)
        induction(-87.,44.,196.,0,'light',.61,False)
        X('darkSteel',-57.,44.,196.,19.,12.8,18)
        X('steel',-42.,44.,196.,19.,9.,18)
        X('iron',-32.,44.,196.,6.,8.5,22,r2=2.)
        B('light',82.,44.,169.,57.,52.,29.,2.6)
        B('light',82.,44.,185.,47.,35.,37.,2.72)
        X('light',82.,44.,196.,53.,15.,26)
        X('tool',64.,44.,196.,67.,8.,18)
        X('zinc',28.,44.,196.,13.,1.,20,r2=8.)
        handfeed(124.,44.,196.,14.,0.,116.)
        B('light',25.,-56.,157.,145.,104.,57.,4.)
        B('slate',25.,-56.,188.,145.,104.,11.,2.)
        induction(63.,-15.,210.,180,'slat',.75,False)
        X('darkSteel',20.,-15.,210.,38.,12.,18)
        X('stone',2.,-15.,210.,32.,39.,38)
        X('nickel',0.,-15.,210.,42.,16.,27)
        X('tool',0.,-15.,210.,49.,8.,16)
        ring('oxide',(2.,-15.,210.),42.,45.,41.,0,34,249.,21.)
        for x in [-17.,21.]:
            ring('orange',(x,-15.,210.),24.,44.33,3.,0,33,247.,21.)
            for t in [42.,95.,159.,212.,253.]:
                with local((x,-15.,210.),t,0):stud(1.54 if x>0 else -1.54,36.,0,1.86,0,1 if x>0 else -1)
        B('ice',0.,-111.,184.,281.,11.,105.,2.)
        B('light',0.,-111.,238.,284.,15.,6.,1.7)
        for i in [-1,1]:
            points=[(i*21.,-14.,252.),(i*27.,14.,254.),(i*23.,34.,229.),(i*21.,34.,217.)]
            for a,b in zip(points,points[1:]):
                for j in range(5):
                    p=np.asarray(a);q=np.asarray(b)
                    tube('orange' if b==points[-1] else 'skyblue',p+(q-p)*j*.2,p+(q-p)*(j+.99)*.2,3.37,11,r2=2.11)
        Z('rail',-106.,-62.,202.,151.,8.,16)
        Y('iron',-106.,-37.,240.,51.,5.2,16)
        B('slat',-106.,-22.,248.,112.,54.,63.,3.6)
        B('light',-106.,6.,248.,112.,7.,61.,2.19)
        B('wire',-123.,10.,258.,64.,3.7,31.,1.12)
        poster('X      0.000\nZ      0.000',-123.,12.25,258.,60.,27.,90,'info',t=.7)
        for k,c in enumerate(('wire','wire','emerald','lemon','signal','wire')):
            operator(-146.+k*16.,9.5,230.,3.77,c,'selector' if k<2 else 'round',front=90)
        Y('iron',-70.,10.,258.,4.1,14.,23)
        gauge(-70.,17.,258.,11.4,90,-135)
        for x in (-144.,-75.):
            bend('wire',[(x,-15.,219.),(x,-15.,187.),(x,-104.,174.),(x,-104.,156.)],1.86,21.,9)
        legend('CG-14  /  원통 연마기',5.,114.59,116.,105.,17.,90,'black')
        B('wire',0.,114.,49.,143.,3.67,27.,1.79)
        for i in (0,1):
            with surface('S14 · jig transfer screen '+str(i),3150,False,family(14,i*4,(1-i)*4)):
                poster('공정 이관 확인    /    CG-14' if i else '지그 인수 대기    /    CG-14',0.,116.45,49.,136.,21.,90,'info' if i else 'navy',t=1.)
        data_plate('CG-14','원통 연마기',[('설비','SF-CG'),('작업 폭','H 380'),('형식','GRINDING'),('모델','14-02')],-129.3,16.,39.,56.,180.)
