"""F2. All four risk sequences are staged at the actual locations in the game."""
from film_core import *
import film_fall as ff
def bags():
    from field_food import sack
    s=Scene(10,(11168,-7973,0),(49,168,239),[
        [0.,'원료 창고 한쪽에 곡물 포대가 네 단으로 쌓여 있습니다.'],
        [3.16,'아래 포대의 모양이 변하면서 위쪽 포대가 통로로 기웁니다.'],
        [6.04,'작업자가 적재물 바로 옆에서 포장 끈을 줍습니다.'],
        [9.14,'맨 위 포대가 미끄러지며 하적단이 작업자 쪽으로 무너집니다.']
    ],9.61,'fall')
    s.cut(0,(-719,1046,352),(-7,131,241),64,(-501,921,327),(47,112,246),56)
    s.cut(3.16,(524,539,365),(122,126,372),43,(548,355,284),(127,132,311),44)
    # Keep the observer on the stack side of the signal post at (212,400).
    s.cut(6.04,(-147,403,137),(132,295,86),57,(-113,367,116),(133,278,55),55)
    show=ff.fall_clock(s,9.174,1.713,.569)
    # The high shot follows the top load. At hand height, cut just
    # inside the aisle so the dropped strap and the last step both read.
    s.cut(8.57,(883,463,292),(122,239,197),67,(739,429,236),(118,254,136),65)
    ff.follow(s,(10.074,(-282,436,188),(119,315,104),61),
                (10.554,(-268,461,169),(122,329,76),56),
                (10.976,(-257,483,137),(122,357,41),54),
                (11.425,(-226,525,148),(119,382,29),51),
                (13.,(-187,561,164),(119,375,31),52))
    s.suppress('S10 · overhang')
    with s.prop('두 번째 단',(-74,24,144)):sack(0,0,0,5.,'sand')
    shift=ease(1.86,5.61)
    run=ease(7.74,9.23)
    # One lower bag compresses and the next tips against it. The upper
    # one clears them and settles at the worker's legs in the aisle.
    for j,(x,y,z,theta,c) in enumerate([(71.,104.,143.,13.,'chalk'),
                 (97.,121.,260.,11.,'chalk'),(128.,151.,379.,18.,'ivory')]):
        start=[9.714,9.387,9.098][j]
        t=np.clip(T-start,0.,.915)
        drop=ease(start-.237,start+.814)
        slide=ease(8.181,9.271)
        pitch=theta+.84*j*shift+3.71*drop
        initial=V(x,y,z)+apply(ang(0,theta),[0.,0.,61.])
        p=initial+V(-1.78*shift*j-6.1*run*j-6.31*drop*j,
            (1.6+6.36*j)*shift+4.29*run*j+4.27*j*slide,
            -1.36*shift*j-1.31*run*j)
        strain=ease(start+.64,start+1.143)
        if j==0:
            p+=V(-8.*drop,5.*drop,-5.*drop)
            roll=-3.1*drop
        elif j==1:
            p+=V(-18.*drop,12.*drop,-4.*drop-11.*strain-4.4+2.7*bell(8.87,9.2,9.953,10.564)+3.*bump(10.406,.146)-3.91*ease(10.39,10.8))
            pitch-=8.*drop
            roll=-1.4*shift-6.51*run-12.*drop
        else:
            p+=V(-9.*drop,through((9.046,0.),(9.232,39.2),(9.468,96.8),(9.72,106.),
                               (9.984,112.5),(10.247,111.34)),
                 -490.5*t*t-4.)
            pitch-=21.*drop
            roll=-2.8*shift-13.*run-51.*drop-23.2*ease(9.885,10.252)
            # The filled bag compresses against its side, then recovers
            # slightly as it comes to rest across the dropped strap.
            sit=ease(9.933,10.266)
            p+=V(2.6*sit,-21.5*sit-1.72*bump(10.129,.055),0.)
            pitch-=2.33*sit
        rot=ang(-1.1*j*shift+7.62*drop,pitch,roll)
        scale=V(1.+.0121*shift,1.-.05*strain,1.-.027*shift-.102*strain)
        if j==2:
            scale+=V(.063*sit,-.046*sit-.11*bump(10.075,.084),.03*sit)
            # Support height for the rounded corners of the stitched sack.
            h=np.array([0.,1.82,7.6,32.,53.,74.,96.,107.,110.1,115.4,118.9])
            radius=np.array([44.,52.2,55.1,57.6,58.7,58.3,56.4,54.2,52.8,40.7,10.])
            down=rot[:,2]*scale
            contact=np.linalg.norm(down[:,:2],ord=1./(1.-.418),axis=1)
            bottom=(contact[:,None]*radius-down[:,2,None]*(h-61.)).max(1)
            p[:,2]=np.maximum(p[:,2],bottom+.37+1.83*bump(10.013,.038))
        with s.prop('톤백 '+str(j+2),p,rot,scale):
            sack(0,0,-61.,0,c)
    pick=bell(6.34,7.835,8.19,9.285)
    flinch=ease(9.386,9.92)
    w=Human('Packing',(141,318,0),-99.,7.+55.*pick-19.*flinch,1.+46.*pick+8.*flinch,
            turn=-9.+9.*run+21.*flinch,tilt=22.-48.*run+10.*flinch,twist=-7.*pick+13.*flinch,toe=7.)
    hold=w.hand(1,mix(V(151.,256.,9.),V(167.,285.,134.),flinch),pick+.94*flinch,'driver')
    w.hand(-1,mix(V(98.,274.,53.),V(112.,282.,143.),flinch),.82*pick+.98*flinch,'steady')
    knock=V(-18.*ease(9.588,10.04),34.*ease(9.553,9.976)+8.7*ease(9.965,10.164),0.)
    sounds=ff.backward(w,9.403,-99.,time=.806,reach=1,catch=True,
                       turn=14.,veer=-9.,slide=knock)
    s.cast(w)
    lift=ease(7.732,7.93)
    lost=ease(9.348,9.71)
    band=mix(V(151.,256.,6.37),hold,lift)
    released=band[round(9.377*30.)]
    elapsed=np.maximum(0.,T-9.377)
    loose=V(released[0]+41.*elapsed,released[1]-.61*elapsed,
            np.maximum(4.,released[2]+11.*elapsed-490.5*elapsed**2))
    band=mix(band,loose,ease(9.377,9.423))
    with s.prop('포장용 끈',band,ang(-11.+47.*lost,53.*run-48.*lost)):
        arc('saffron',(11,0,-3),15.,1.54,2,18,6,38,363)
        B('saffron',-8,1,-1,20,3,2,.76)
    s.cues=[('cloth',2.5,5.34),('cloth',7.62,8.34),('cloth',9.06,10.04),
            ('land',show(9.94),show(10.25))]
    s.cues.extend((k,show(a),show(b)) for k,a,b in sounds)
    s.cloud((124,274,149),9.729,4,6,(5.,102.,13.),69.,.063,22.,1.55)
    s.shaking=.867
    s.end()

def rolls():
    s=Scene(15,(11174,-10556,0),(-34,162,203),[
        [0.,'곡물을 누르는 두 롤러가 서로 맞물려 회전합니다.'],
        [3.07,'아래쪽 롤러 표면에 반죽 찌꺼기가 붙어 있습니다.'],
        [6.14,'작업자가 회전하는 롤러에 천을 대고 닦습니다.'],
        [9.12,'물려 들어간 천을 따라 손이 두 롤러 사이로 끌려갑니다.']
    ],9.15,'machine')
    s.cut(0,(-731,954,318),(13,62,237),67,(-605,697,298),(-37,102,219),66)
    s.cut(3.07,(-122.,147.,179.),(-60.,108.,184.),53.,(-121.,143.,207.),(-48.,105.,188.),54.)
    s.cut(6.14,(125,308,249),(-23,151,207),49,(96,249,218),(-35,144,201),54)
    s.cut(8.35,(37,193,203),(-31,107,201),47,(19,169,210),(-31,102,209),44)
    s.cut(10.83,(105.,277.,237.),(-32.,114.,207.),45,(193.,355.,258.),(-36.,136.,205.),51.)
    root=V(-61.,177.,54.)
    rub=bell(6.13,6.84,8.68,8.969)
    reach=ease(4.85,6.204)
    pull=ease(8.976,9.495)
    draw=ease(8.773,9.29)
    theta=.422+.131*sin(5.814*T)*rub+.545*pull
    x=-31.+18.74*sin(4.65*T)*rub
    goal=V(x,81.+33.71*cos(theta),184.+33.71*sin(theta))
    w=Human('Line',root,-89,8.+7.*reach+12.5*pull,1.+2.*reach+4.*pull,
            gaze=goal,twist=-2.76+4.*sin(4.65*T)*rub-7.*pull,roll=-3.*pull)
    # Palm facing the roller, fingers along the upper-right diagonal.
    normal=V(0.,cos(theta),sin(theta))
    along=unit(V(.49,-sin(theta),cos(theta)))
    grip=w.hand(1,goal,.209+.791*reach,'offcut',aim=along,normal=normal,
                elbow=(.59,.29,-1.17),grasp=(0.,-1.94,-10.34),
                hold_frame=(plane(-along,normal),reach),arc=3.9)
    w.hand(-1,(-140.,144.,183.),.51*reach+.442*pull,'steady',
           normal=(0.,0.,1.),aim=(-.74,-.71,-.2))
    s.cast(w)
    from film_cloth import draw_in
    draw_in(s,grip,goal,theta,rub,draw)
    # Lens and roll angles come from one clock, including replay and slow
    # motion. The baked flakes are part of the same roller in live play.
    from field_residue import SPEED
    for k in range(2):
        axle=(0.,81.,184.+k*62.)
        s.affect('S15 · roller %d'%k,axle,rx((-1)**k*SPEED*(T-4.01)),pivot=axle)
        s.channel[-1]['incidentOnly']=True
    s.cues=[('motor',0.,10.43),('cloth',6.34,9.38)]
    s.end()

def washdown():
    s=Scene(22,(14487,-10573,0),(-11,156,148),[
        [0.,'팥앙금을 만든 뒤 진공 교반기 주변을 세척하고 있습니다.'],
        [3.14,'옆에 놓인 이동식 고압세척기의 전원선이 손상돼 있습니다.'],
        [6.11,'바닥이 젖은 상태에서 작업자가 세척건을 다시 들어 올립니다.'],
        [9.04,'고압세척기에서 전기가 새어 세척건을 쥔 작업자가 감전됩니다.']
    ],9.04,'arc')
    s.cut(0,(-386,1071,384),(13,147,221),72,(-246,921,336),(62,171,188),66)
    s.cut(3.14,(304,445,214),(319,309,66),67,(394,423,123),(410,329,40),53)
    s.cut(6.11,(208,517,205),(-27,234,115),52,(117,423,177),(-33,226,136),49)
    s.cut(8.37,(-237,239,131),(-53,228,131),45,(-196,247,126),(-66,204,114),48)
    ff.follow(s,(9.261,(-438,365,141),(-56,269,74),60),
                (9.69,(-452,359,169),(-63,276,63),55),
                (10.084,(-441,379,186),(-79,306,38),51),
                (10.57,(-419,401,163),(-95,323,22),50),
                (13.,(-379,464,149),(-106,321,23),49))
    s.suppress('S22 · floor gun')
    lift=1.-bell(2.27,4.09,6.01,7.52)
    pull=ease(9.02,9.26)
    drop=ease(9.485,9.895)
    arc=3.61*sin(4.9*T)*lift
    hand=V(-51+arc,234.+11.*pull,89.+27.*lift+8.*pull-27.*drop)
    aim=V(-23.+31.*cos(2.86*T),43.,56.+55.*lift+3*arc)
    off=unit(aim-hand)
    w=Human('Press',(-70,268,0),-79.,25.-14.*lift-13.*pull+18.*drop,12.-10.*lift+28.*drop,roll=14*drop,
            twist=8+6.*lift-23.*pull,tilt=12.+12.*(1-lift)-8.*pull)
    g=w.hand(1,hand,1.-drop,'driver',normal=(.86,.36,.21))
    # A single rigid wash lance. The tip, the grip and the hose socket
    # stay the same distance apart after the hands let go.
    across=unit(np.cross(V(0.,0.,1.),off))
    tool=np.stack([off,across,unit(np.cross(off,across))],axis=-1)
    support=g+apply(tool,[14.,0.,12.8])
    w.hand(-1,support,1.-ease(9.131,9.533),'driver',normal=(-.99,-.13,.15),
           elbow=(-.91,.061,-.74),aim=(.82,-.41,.28))
    sounds=ff.backward(w,9.217,-79.,time=1.173,reach=-1,catch=True,
                       distance=4.,veer=-11.,turn=-21.,extra=.59)
    s.cast(w)
    t=9.232
    dt=np.maximum(T-t,0.)
    a=ease(t,t+.542)
    release=ease(t,t+.059)
    at=g[round(t*FPS)]
    end=ang(-117.,0.,-90.)
    r=steer(tool,end,ease(t,t+.48))
    z=np.maximum(5.43,at[2]-12.*dt-490.5*dt*dt)
    z+=2.8*bell(9.715,9.787,9.787,9.87)
    travel=1.-np.maximum(0.,1.-dt/.645)**1.82
    start=mix(g,V(at[0]+8.*travel,at[1]-74.*travel,z),release)
    n=start+apply(r,[82.,0.,13.])
    socket=start+apply(r,[-4.,0.,-6.])
    with s.prop('세척기 분사관',start,r):
        Z('wire',0.,0.,2.4,23.,2.32,14)
        Z('zinc',0.,0.,-7.,4.,2.79,10)
        B('darkSteel',-4.,0.,-6.,8.,5.,5.,.81)
        X('rail',7.,0.,13.,32.,5.,14)
        X('tool',14.,0.,13.,12.,5.28,14)
        X('nickel',52.,0.,13.,62.,2.15,10)
        X('wire',77.,0.,13.,9.,3.2,10)
    path=[np.array([306.,273.,87.]),(351,356,16),(24,351,5),(9.,216.,5.)]
    for j in range(3):s.link('호스%d'%j,path[j],path[j+1],3.61,'wire')
    prev=path[-1]
    for j in range(1,10):
        u=j/9.
        dest=mix(frames(path[-1]),socket,u)+V((21.-11.*a)*math.sin(u*math.pi),
                  -(10.+43.*a)*math.sin(u*math.pi),-15.*math.sin(u*math.pi)*(1.-a))
        dest[:,2]=np.maximum(4.13,dest[:,2])
        s.link('곡선'+str(j),prev,dest,3.61,'wire')
        prev=dest
    for j in [0.,1.31,7.49]:
        s.curtain(n,j,(-1.,-81.,-63.),.6,12,.27)
        s.cues.append(('air',j,j+1.15))
        s.link('물줄기'+str(j),n,aim,1.43,'coolGlass',j,j+1.08,False)
    s.electric((-50.,234.,116.),9.079,68.)
    s.cues.extend([('motor',0.,9.21),('metal',9.716,10.06),*sounds])
    s.end()

def skylight():
    s=Scene(16,(15053,-5618,0),(-206,336,528),[
        [0.,'축사 지붕 위에서 태양광 패널을 고정할 자재를 옮깁니다.'],
        [3.21,'이동 경로 앞에 지붕보다 약한 채광창이 있습니다.'],
        [6.07,'작업자가 자재를 든 채 채광창 쪽으로 발을 내딛습니다.'],
        [9.17,'하중을 견디지 못한 채광창이 깨지며 작업자가 아래로 떨어집니다.']
    ],9.17,'fall')
    show=ff.fall_clock(s,9.076,2.,.599)
    s.cut(0,(-1251,1442,1236),(-182,13,462),69,(-1110,1150,955),(-291,101,534),67)
    s.cut(3.21,(132,864,946),(-434,218,545),55,(-86,791,809),(-372,203,554),58)
    s.cut(6.07,(-82,636,721),(-365,205,587),57,(-104,629,676),(-281,208,582),55)
    ff.follow(s,(8.17,(48,514,927),(-229,223,551),57.),
                (9.33,(84,501,905),(-202,222,558),54.),
                (9.99,(55,433,878),(-201,205,454),56.))
    # The second camera is inside the shed looking up between two rails.
    ff.follow(s,(9.99,(-102,-227,416),(-201,204,460),68),
                (10.32,(-93,-230,339),(-192,197,351),68),
                (10.586,(-87,-217,234),(-190,183,218),66),
                (10.914,(-82,-183,153),(-181,182,76),65),
                (11.265,(-96,-147,127),(-172,139,12),55),
                (13.,(-126,-121,135),(-162,119,4),49))
    # Alternating contacts in the flats between the standing seams.
    # Both boots turn across the actual pitch. The last two steps lift
    # onto the raised light panel rather than walking through its rim.
    pitch=math.radians(9.9);m=math.tan(pitch)
    height=467.+5.5/math.cos(pitch)+m*(333.-202.)
    top=483.+19.5/math.cos(pitch)+m*(296.-202.)
    times=np.r_[np.linspace(.12,7.33,13),8.15,9.01]
    steps=[-986.]+[-985.+62.*j for j in range(1,11)]+[-349.,-307.,-232.,-201.]
    xpos=through((.1,-983.),*[(times[j],(steps[j]+steps[j-1])*.5)
                  for j in range(1,len(steps))],(9.18,-208.))
    rise=ease(7.791,8.704)
    phase=np.interp(T,times,np.arange(len(times)))*math.pi
    gait=sin(phase)*bell(.12,.34,8.8,9.08)
    root=V(xpos,202.,height+(top-height)*rise)
    offsets={}
    for j in (-1,1):
        ankle=V(-985.+4.*j,202.+j*10.,height-j*10.*m+.26)
        for a in range(1+(j>0),len(steps),2):
            high=a>=13
            u=ease(times[a-1]-.023,times[a]+.03)
            z=(top if high else height)-j*10.*m+.34
            dz=(25.3 if high else 15.)*sin(math.pi*u)**.60
            v=ease(times[a-1]-.023,times[a]-.551) if high else u
            ankle=mix(ankle,[steps[a],202.+10.*j,z],u)+V(0.,0.,dz+(v-u)*(z-ankle[:,2]))
        offsets[j]=ankle-root-[0.,10.*j,0.]
    q=ease(8.65,9.28)
    w=Human('Assembly',root,0.,7.3+8.*q,2.4+2.1*rise+5.*q,
            turn=-9.+19.*q,tilt=15.+15.*q,roll=3.*q,twist=12.,gait=gait,
            sway=-2.5*gait,width=10.,toe=0.,sole_shift=offsets)
    beam=w.ch['vest'][0]+V(10.,31.,8.)
    carry=ang(2.+1.4*sin(3.1*T),-3.5+3.2*q,0)
    for j in [-1,1]:
        part='boot'+side(j)
        p,r=w.ch[part];w.ch[part]=p,rx(-9.9)@rz(j*2.1)
        point=beam+apply(carry,[8.-16.*j,4.*j,16.5])
        w.hand(j,point,1.,'driver',normal=(0.,j,.14),aim=(.09,-j*.17,-1.),
               elbow=(-.65,.97,-.25) if j>0 else (.93,-.42,-.33))
    # Split along the length of the panel. The outer edges stay hung
    # on the purlins, the leaves rotate away from the centre line.
    k=ease(9.127,9.416)
    s.affect('S16 · panel 0',end=9.125)
    for j in [-1,1]:
        r=rx(-9.9)@ry(-j*(92.*k-5.*ease(9.447,9.724)))
        with s.prop('채광창 파손 '+str(j),(-201.+82.*j,296.,483.),r,1.,9.125):
            B('pvcWhite',-j*41,0,6,82,516,12)
            B('coolGlass',-j*37,0,15,69,492,9)

    # The long section bridges the opening after the hands let go.
    # Its ends land on the roof and slide downhill together.
    t=np.maximum(T-9.155,0.)
    u=1.-np.maximum(1.-t/1.36,0.)**2
    release=ease(9.146,9.294)
    bx,by,bz=beam[round(9.16*FPS)]
    floor=467.+(11.5+5.5)/math.cos(pitch)+m*(333.-by-99.*u)
    z=np.maximum(floor,bz-490.*t**2-32.*t)
    z+=2.8*bell(9.617,9.669,9.669,9.741)
    rest=rx(-9.9)@rz(1.+5.*u)
    held=mix(beam,V(bx+24.*u,by+99.*u,z),release)
    with s.prop('태양광 하부 프레임',held,steer(carry,rest,ease(9.15,9.594))):
        for sgn in (-4.,4.):
            B('alu',0,sgn,0,251,7.,11,.71)
            B('skyblue',0,sgn,6.,250,7.1,2.)
            B('rail',124,sgn,0,2.,4.,6.)

        for j in (-1,1):
            for dx in (-10.,10.):
                Z('alu',8.-16.*j+dx,4.*j,11.6,10.,1.3,10)
            X('wire',8.-16.*j,4.*j,16.5,22.,1.85,14)

    # Waist follows the ballistic path until contact. The worker recoils
    # from the material, one arm up and the other out for balance.
    dt=np.clip(T-9.141,0.,1.08)
    spin=through((9.12,0.),(9.48,-8.),(9.822,-29.),(10.217,-56.),(10.51,-57.))
    spine=ff.keys((9.13,-211,202,600,3,15,4,12,22,4),
                  (9.41,-205,198,558,-3,3,-8,-12,25,-5),
                  (9.71,-200,191,421,2,-5,-12,-19,22,12),
                  (9.934,-196,186,265,-7,9,0,-5,11,1),
                  (10.158,-190,181,73,4,28,13,6,8,23),
                  (10.216,-186,175,43,21,44,11,8,8,31),
                  (10.32,-176,160,29,49,68,4,6,-6,51),
                  (10.43,-171,151,15.1,76,91,5,4,9,67),
                  (10.522,-169,149,17.,75,87,4,2,-1,62),
                  (10.641,-169,149,15.,79,91,3,1,6,69))
    free=1.-ease(10.129,10.199)
    spine[0]=mix(spine[0],-211.+21.*dt,free)
    spine[1]=mix(spine[1],202.-21.*dt,free)
    spine[2]=mix(spine[2],600.3-25.*dt-490.*dt**2,free)
    left=ff.keys((9.155,-8,3,44,-2,2,0),(9.416,-21,8,52,3,4,30),
                 (9.736,-18,11,18,2,5,22),(9.945,-35,21,17,13,16,20),
                 (10.091,-40,24,61,20,14,51),(10.179,-15,26,105,12,13,94),
                 (10.26,39,21,107,11,21,109),(10.443,79,23,108,17,27,134),
                 (10.622,79,21,99,18,21,126))
    right=ff.keys((9.15,-32,4,17,-1,2,0),(9.415,-19,5,11,2,3,8),
                  (9.643,-47,8,32,5,6,14),(9.859,-18,16,11,9,7,12),
                  (10.029,-26,13,16,10,8,25),(10.144,-22,12,67,14,13,78),
                  (10.19,6,9,99,9,17,105),(10.34,58,9,104,7,16,119),
                  (10.456,81,10,101,7,18,126),(10.59,79,10,96,7,16,125))
    near=ff.keys((9.15,-58,-28,-39,-46,3,1),(9.316,-51,18,-74,-14,32,7),
                 (9.575,-146,30,-174,1,-26,2),(9.738,-157,28,-184,-2,-6,11),
                 (9.962,-123,39,-151,1,-27,2),(10.148,-48,45,-75,-4,-76,6),
                 (10.314,31,44,-55,-16,-89,4),(10.444,63,41,-89,3,-92,4),
                 (10.596,62,46,-91,5,-93,5))
    far=ff.keys((9.16,88,51,-21,0,-23,6),(9.296,42,36,-113,6,-62,11),
                (9.605,-98,35,-155,-4,-35,5),(9.876,-153,27,-169,5,-31,11),
                (10.122,-72,37,-103,5,-56,6),(10.26,-42,44,-56,-21,-83,2),
                (10.387,-66,50,-79,-31,-91,6),(10.46,-76,47,-85,-24,-88,3),
                (10.63,-75,47,-82,-21,-90,2))
    ff.pose(w,spin,ease(9.14,9.318),spine,(left,right),(near,far),
            arms_in=(ease(9.124,9.401),ease(9.129,9.39)),
            legs_in=(ease(9.184,9.42),ease(9.167,9.412)))
    ff.shade(w,[(-.1,0.)]*3)
    ff.floor_fit(w,10.,snap=(10.14,10.213))
    s.cast(w)
    s.cues=[('step',a-.036,a+.15) for a in times[1:]]+[
        ('metal',9.131,9.53),('cloth',9.229,10.78),('metal',show(9.625),show(9.85)),
        ('knee',show(10.17),show(10.398)),('land',show(10.391),show(10.712)),
        ('settle',show(10.553),show(10.762))]
    s.end()
