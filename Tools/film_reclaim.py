"""Recycling works. Clean-up, the welded deck, electrical leakage, and residues."""
from film_core import *
import film_fall as ff
def belt():
    s=Scene(2,(-14477,-7116,0),(782,144,121),[
        [0,'재활용 선별 벨트 끝에 휘어진 철근 한 조각이 걸렸습니다.'],
        [3.16,'벨트 속도는 줄었지만 덮개가 없는 풀리는 계속 회전합니다.'],
        [6.23,'작업자가 오른손으로 철근을 잡아 빼려 합니다.'],
        [9.17,'철근이 안으로 끌려가며 소매가 벨트와 풀리 사이에 물립니다.']
    ],9.16,'machine')
    s.cut(0,(1271,916,341),(429,61,151),64,(1167,717,259),(626,91,142),62)
    s.cut(3.16,(684,359,154),(801,107,133),58,(709,273,161),(821,128,125),53)
    s.cut(6.23,(1037,268,175),(818,211,137),55,(987,179,141),(831,178,121),56)
    s.cut(9.17,(577,363,208),(806,185,132),50,(636,295,186),(806,178,135),47)
    reach=ease(6.05,7.72)
    pull=ease(9.07,9.412)
    pin=V(858-37*pull,156-16*pull,106+8*pull+2.633*sin(T*33)*bell(6.,7.1,8.98,9.21))
    worker=Human('Runner',(829,221,0),-92.,9.+9.*reach+15.*pull,1.+7*reach+14*pull,
        roll=5*pull,tilt=23+5.*reach,turn=7-11*reach,twist=4.-8.*reach-16.*pull)
    grip=worker.hand(1,pin,reach,'driver')
    worker.hand(-1,(777,151,142),.62*reach+.38*pull,'steady',normal=(0,0,1))
    s.cast(worker)
    s.suppress('S02 · exposed')
    with s.prop('확인 표찰',(574,135,115)):poster('이물질 확인',0,0,0,145,31,90,'red')
    with s.prop('휘어진 철근',pin,ang(-3.-23*pull,17*pull,3*sin(T*15))):
        tube('auburn',(-91,-140,68),(-35,-36,5),2.8,7)
        tube('auburn',(-35,-36,5),(18,14,-8),2.9,8)
        for j in range(7):
            u=j/6.
            tube_leg((-32+47*u,-31+44*u,7-12*u),(-29+47*u,-34+44*u,3-12*u),4,'rust')
    s.cues=[('motor',0.,9.39),('metal',3.98,4.434),('metal',9.09,9.59)]
    s.end()

def deck():
    import screen_hatch as hatch
    s=Scene(4,(-14512,-10226,0),(212,157,229),[
        [0.,'작업자가 2.1 m 높이의 분쇄선별기 점검 발판에 올라섭니다.'],
        [3.06,'설비 안쪽을 보려고 그레이팅을 들어 옆으로 밀어 둡니다.'],
        [6.14,'발판을 비워 둔 채 위쪽 구동부로 시선을 옮깁니다.'],
        [9.04,'다음 발이 빈 곳을 디디며 작업자가 아래로 떨어집니다.']
    ],9.04,'fall')
    s.cut(0.,(594,742,489),(121,118,302),59,(419,651,441),(132,108,299),57)
    s.cut(2.74,(295,411,353),(178,152,250),54,(314,376,345),(192,151,254),53)
    s.cut(5.31,(479,514,506),(210,141,269),56,(400,430,363),(158,101,319),56)
    # Hold the same visual line through the planted heel and the missed step.
    show=ff.fall_clock(s,9.047,2.,.327)
    ff.follow(s,(7.37,(267,543,383),(153,153,287),61),
                (8.87,(269,526,362),(183,151,294),60),
                (9.33,(272,535,370),(199,151,266),61),
                (9.86,(278,549,383),(213,150,236),65),
                (10.53,(297,549,420),(229,150,166),65))
    # Match the descending helmet across the cut to a floor-level view.
    ff.follow(s,(10.53,(293,574,107),(232,146,164),70),
                (10.85,(298,571,107),(249,146,121),68),
                (11.11,(311,563,103),(277,146,54),61),
                (11.47,(335,519,95),(302,145,27),50),
                (13.,(362,484,91),(304,144,30),47))
    s.suppress('S04 · lifted panel')
    lift=ease(3.18,4.08)
    push=travel_curve(3.98,5.61,.26)
    pivot,deckR=hatch.travel(lift,push,ease(4.33,5.44))
    with s.prop('그레이팅',pivot,deckR):hatch.grid()

    # Site-space heel paths. Each shoe stays planted while the opposite
    # foot swings. In the last stride only the right boot misses the deck.
    def step(initial,moves):
        at=frames(initial)
        for t,b,x,y in moves:
            u=ease(t,b)
            at=mix(at,[x,y,210.],u)+V(0.,0.,7.8*sin(math.pi*u))
        return at
    foot_l=step([39.,137.,210.],[(.18,.73,105.,137.),(1.27,1.86,142.,137.),
                                  (6.56,7.15,82.,136.),(7.83,8.42,148.,136.)])
    foot_r=step([52.,158.,210.],[(.72,1.3,128.,159.),
                                 (5.97,6.55,100.,159.),(7.28,7.85,111.,158.)])
    swing=ease(8.41,9.11)
    missed=ease(8.92,9.4)
    foot_r+=V(103.*swing+7.*missed,5.4*swing,
              10.*sin(math.pi*swing)-40.*missed)
    # The rear foot peels off the fixed edge only after weight transfer.
    peel=ease(9.09,9.49)
    foot_l+=V(65.*peel,.8*peel,18.2*sin(math.pi*peel)-9.4*peel**2)
    bend=bell(1.92,3.13,3.98,5.1)
    inspect=bell(4.14,5.38,5.78,6.57)
    reach=bell(2.04,3.03,4.24,4.71)
    trip=ease(8.99,9.48)
    x=through((0.,45.),(.75,78.),(1.53,128.),(1.91,135.),(3.02,135.),
              (4.31,143.),(5.6,136.),(6.93,91.),(7.41,94.),(8.33,134.),
              (8.68,155.),(9.06,185.),(9.46,220.))
    root=V(x,148.+4.4*trip,210.)
    shift={-1:foot_l-root-[0.,-11.,0.],1:foot_r-root-[0.,11.,0.]}
    look=V(199.,148.,225.)+V(95.*push,8.,-25.*inspect)
    look=mix(look,V(263.,-42.,397.),bell(6.08,7.24,8.88,9.22))
    look=mix(look,V(251.,165.,123.),missed)
    gait=.81*(sin((T-.18)*math.pi/.55)*bell(.13,.33,1.64,1.88)+
              sin((T-7.28)*math.pi/.57)*bell(7.14,7.34,8.89,9.18))
    w=Human('Line',root,0.,lean=5.+54.*bend+27.*inspect+24.*trip,
            low=1.54+44.*bend+11.*inspect+13.*trip,roll=8.*trip,
            twist=-9.*bend+8.*inspect-14.*trip,gaze=look,width=11.,toe=0.,
            gait=gait,sway=2.13*gait,sole_shift=shift)
    for side in [-1,1]:
        target=pivot+apply(deckR,[-115.5,23.*side,27.37])
        target=np.minimum(target,[220.,199.,270.])
        startle=ease(8.86+side*.027,9.36)
        flail=w.ch['vest'][0]+V(30.+(9.-18.*side)*trip,side*(40.+17.*trip),-12.+55.*trip)
        w.hand(side,mix(target,flail,ease(5.,8.75)),reach+startle,
               'driver',arc=4.,normal=(0.,side,-.33))
    # The toe of the trailing boot rolls off the lip. Tuck that knee
    # until it clears the cross-member, then let the legs separate.
    dt=np.clip(T-9.13,0.,.65)
    spine=ff.keys((9.,179,148,286,2,7,2,-7,21,0),
                  (9.14,191,149,272,2,10,4,-11,33,1),
                  (9.37,213,152,222,-4,6,11,-6,23,-8),
                  (9.56,229,155,138,1,7,9,1,17,-9),
                  (9.68,239,155,68,6,17,6,7,15,-6),
                  (9.74,247,156,46,19,37,-5,8,7,-16),
                  (9.85,265,157,33,49,64,-11,3,-5,-34),
                  (9.96,277,157,17,77,86,-4,-7,-6,-61),
                  (10.016,280,157,15.1,81,92,-1,-6,6,-66),
                  (10.084,281,157,16.,78,88,-4,-7,-1,-61),
                  (10.25,282,157,15.,80,91,-3,-7,8,-65))
    free=1.-ease(9.666,9.758)
    spine[0]=mix(spine[0],190.8+87.*dt,free)
    spine[2]=mix(spine[2],273.8-94.*dt-490.*dt**2,free)
    rear=ff.keys((9.1,-2,6,73,-3,1,4),(9.2,-30,9,91,-4,5,42),
                 (9.279,-44,13,73,-3,6,68),(9.44,-28,16,43,-2,10,42),
                 (9.60,-32,19,54,10,6,44),(9.68,-31,21,77,17,16,82),
                 (9.76,14,24,114,15,22,111),(9.89,68,25,113,16,27,126),
                 (10.06,81,22,102,15,22,129),(10.23,79,21,98,13,23,127))
    lead=ff.keys((9.11,-51,4,8,1,1,0),(9.28,-21,5,6,4,6,16),
                 (9.47,-11,11,17,6,7,18),(9.567,-16,10,42,12,9,39),
                 (9.685,-7,9,86,8,13,92),(9.74,18,7,107,6,13,118),
                 (9.85,44,9,102,10,17,127),(10.01,79,8,99,7,17,121),
                 (10.21,78.2,8,96,7,16,125))
    # Different reaction times on the two arms. The left forearm folds
    # to the side first. The reaching hand comes down beyond the face.
    left=ff.keys((9.,15,20,-32,1,-32,2),(9.14,-24,45,-92,10,-37,6),
                 (9.31,-124,43,-163,9,-8,11),(9.44,-151,31,-169,9,7,6),
                 (9.599,-114,35,-132,16,-22,8),(9.70,-45,46,-78,19,-67,9),
                 (9.8,12,57,-50,-3,-86,2),(9.932,54,42,-73,-5,-91,6),
                 (10.03,64,40,-87,3,-94,4),(10.19,65,41,-91,5,-90,3))
    right=ff.keys((9.06,17,22,-37,5,-14,3),(9.2,0,52,-97,14,-41,1),
                  (9.43,-97,46,-149,1,-22,3),(9.56,-139,32,-158,7,-18,6),
                  (9.696,-100,44,-108,3,-50,4),(9.787,-49,39,-62,-7,-73,4),
                  (9.94,-58,39,-82,-21,-91,5),(10.047,-70,40,-83,-16,-94,0),
                  (10.259,-70,39,-82,-15,-92,1))
    ff.pose(w,-3.*ease(9.16,9.8),ease(9.13,9.24),spine,(rear,lead),(left,right),
            arms_in=(ease(8.988,9.183),ease(9.052,9.24)),
            legs_in=(ease(9.118,9.217),ease(9.119,9.35)))
    ff.shade(w,[(9.12,9.21),(8.423,8.5),(8.83,9.07)])
    ff.floor_fit(w,9.48,snap=(9.66,9.74))
    s.cast(w)
    s.cues=[('step',a,a+.19)for a in [.71,1.27,1.86,6.53,7.11,7.82,8.43]]+[
        ('metal',3.19,3.84),('metal',4.04,4.87),('metal',5.57,5.86),
        ('cloth',8.98,10.54),('knee',show(9.69),show(9.93)),
        ('land',show(9.958),show(10.31)),('settle',show(10.09),show(10.45))]
    s.end()

def buckle(actor):
    """Right toe and knee catch the backward step. Keep the left sole
    planted after its short step, with the shin following the load."""
    h=actor.h
    front=ease(9.18,9.51)
    pivot=ease(7.46,8.91)
    back=ease(9.38,10.014)
    toe=ease(9.45,10.032)
    hit=ease(10.005,10.178)
    frame=round(10.71*FPS)
    upper=h*(Zhip-Zknee);lower=h*(Zknee-Zank)
    for s in (-1,1):
        k=side(s)
        base=actor.ch['thigh'+k][0]
        waist=actor.ch['belt'][1]
        original=actor.ch['boot'+k][0][round(9.*FPS)]
        start=-155.+s*5.6
        if s<0:
            shift=front
            ankle=mix(frames(original),V(67.,264.,Zank*h),shift)+V(0,0,5.9*sin(shift*math.pi))
            sole=ang(start+45.*shift,5.31*sin(shift*math.pi))
            direction=-155.+37.*pivot+6.*shift
        else:
            # First pivot slightly over the heel, then lift the rear boot.
            swivel=ang(start+45.*pivot)
            ankle=frames(original)+apply(swivel-rz(start),[6.,0.,0.])
            # The joint centre is above the folded trouser fabric. The
            # toe supports the heel when this boot is inclined 78 degrees.
            # Both offsets are measured on the deformed Assembly rig.
            forward=rz(-84.)[frame,:,0]
            pivot_z=2.865
            delta=base[frame,2]-pivot_z
            knee=base[frame]+forward*math.sqrt(upper**2-delta**2)
            knee[2]=pivot_z
            heel_z=19.28
            heel=knee-forward*math.sqrt(lower**2-(heel_z-pivot_z)**2)
            heel[2]=heel_z
            ankle=mix(ankle,frames(heel),back)+V(0,0,10.6*sin(back*math.pi))
            sole=ang(start+45.*pivot+20.4*back,78.*toe)
            direction=-155.+37.*pivot+34.*back
        axis=rz(direction)
        pole=axis[:,:,0]+col(.09*s*(1.-pivot))*axis[:,:,1]
        kn,foot,err=solve(base,ankle,pole,upper,lower)
        assert err.max()<.25,(k,err.max())
        if s>0:kn=mix(kn,frames(knee),hit)
        actor.ch['thigh'+k]=(base,plane(base-kn,waist[:,:,1]))
        actor.ch['shin'+k]=(kn,plane(kn-foot,sole[:,:,1]))
        actor.ch['boot'+k]=(foot,sole)
        actor.ch['shade'+k]=(V(foot[:,0],foot[:,1],.3),axis)

def shock():
    import field_regrind as pp
    s=Scene(12,(-11046,-10289,0),(88,173,124),[
        [0.,'PP보드 분쇄기에서 나온 조각을 작업자가 선별하고 있습니다.'],
        [3.06,'받침대 옆 젖은 바닥에 피복이 벗겨진 전원선이 놓여 있습니다.'],
        [5.75,'누전으로 분쇄기 금속 외함에 전기가 흐릅니다.'],
        [9.06,'작업자가 균형을 잡으려고 외함에 오른손을 짚는 순간 감전됩니다.']
    ],9.08,'arc')
    s.shaking=.12
    s.cut(0.,(373.,784.,336.),(-84.,112.,211.),65.,(229.,642.,257.),(-31.,169.,144.),61.)
    s.cut(1.51,(-68.,439.,208.),(16.,247.,123.),43.,(-53.,405.,203.),(20.,247.,128.),44.)
    s.cut(3.06,(285.,369.,126.),(208.,251.,18.),54.,(194.,329.,55.),(195.,255.,5.37),49.)
    s.cut(5.75,(181.,372.,212.),(38.,238.,131.),55.,(159.,361.,188.),(47.,232.,126.),52.)
    s.cut(8.44,(168.,253.,171.),(93.,181.,137.),47.,(153.,238.,153.),(89.,177.,135.),51.)
    s.cut(9.59,(216.,509.,251.),(86.,235.,79.),65.,(212.,408.,253.),(99.,290.,35.),64.)
    s.cut(10.65,(361.,358.,119.),(100.,292.,35.),59.,(342.,346.,84.),(104.,289.,32.),57.)
    # The top offcut projects at the right lip. The web of each thumb
    # enters from outside the stack, with the fingers resting on top.
    pick=bell(.21,1.096,6.663,7.51)
    lift=bell(1.32,2.64,5.32,6.39)
    read=bell(2.23,3.38,4.76,5.91)
    tilt=1.52*sin(4.6*T)*read
    r=ease(7.27,9.016)
    jolt=bell(9.056,9.199,9.38,9.79)
    drop=ease(9.386,10.184)
    step=ease(9.237,10.113)
    lurch=bell(9.92,10.337,10.391,10.96)
    lock=ease(9.14,9.67)
    stand=V(85.-7.*r+11.*step,255.-11.*r+3.1*jolt+66.*step,0.)
    piece=V(17.44+2.71*lift,253.41-6.4*lift,108.53+20.81*lift+1.4*read)
    axes=ang(-9.1+3.5*lift+3.2*read+tilt,9.37*lift+10.8*read+tilt,-1.*lift+9.1*read)
    # A pair of overlapping offcuts gives the gloves a real edge to pinch.
    with s.prop('PP보드 미분쇄 조각',piece,axes):
        pp.panel(pp.HAZE,-.159,-.174,-.369,32.641,25.22,.728,True,32)
        pp.panel(pp.AZURE,0.,0.,.359,33.,25.24,.722,True,33)
    contact=V(87.6,173.53,134.57)
    look=mix(piece,V(18.,224.,108.),ease(6.81,7.72))
    look=mix(look,contact,ease(8.02,8.91))
    look=mix(look,V(106.,228.,3.),ease(9.263,10.39))
    lean=8.+13.1*pick-12.7*lift+15.*r-12.*jolt+37.*ease(9.52,10.26)+5.3*lurch
    worker=Human('Assembly',stand,-155.+37.*r+30.*drop,lean=lean,
        low=3.+2.81*pick+4.2*r+41.*drop,gaze=look,twist=-14.1*pick+22.4*r-11.*jolt-17.7*drop,
        roll=-2.1*pick-20.5*drop-4.2*lurch,width=11.3,toe=-2.,sway=1.11*sin(T*1.75),curved=(9.31,10.09,2))
    buckle(worker)
    for side1 in (-1,1):
        j=side1
        grasp=bell(.51,1.154,6.59,7.191)
        fixed=axes@rz(-j*(17.7-4.*lift))@plane(V(1.,0.,0.),V(0.,0.,j))
        # Wrist offset measured against SK_ShiftAssemblyU03 with the
        # dipped glove. Move in level, so the thumb clears the lower sheets.
        slide=1.-bell(.826,1.101,6.599,6.991)
        wrist=piece+apply(axes,V(22.76+8.14*slide,-.45-j*(9.46-.86*lift),3.078+1.46*slide))
        direct=-fixed[:,:,2]
        palm=fixed[:,:,1]*j
        elbow=V(1.19,-j*.797,-.734-1.182*lift)
        if j<0:
            # Pass outside the raised thigh before the palm comes to rest.
            sweep=bell(9.115,9.363,9.553,9.92)
            knee=worker.ch['shinL'][0]+V(-.4-21.5*sweep,-4.-10.*sweep,7.6-2.13*ease(9.84,10.19))
            worker.hand(-1,mix(wrist,knee,r),pick+ease(9.121,9.927),'sheet',
                  normal=mix(palm,V(-.14,-.1,1.),r),aim=mix(direct,V(-.1,-1.,-.21),r),
                  elbow=mix(elbow,V(-.31,1.,-.221),r),arc=7.,
                  grasp=V(0.,2.52*r,-10.32*r),hold_frame=(fixed,grasp))
        else:
            turn=ease(6.966,7.801)
            ray=mix(direct,V(-.097,-.04,.881),turn)
            normal=mix(palm,V(0.,1.,.01),turn)
            # The hand recoils from the cabinet before reaching down.
            brace=ease(9.538,10.289)
            recoil=worker.shoulder[1]+V(-7.,-28.,-25.)
            anchor=mix(mix(wrist,contact,turn),recoil,ease(9.193,9.533))
            anchor=mix(anchor,V(140.,276.,3.45),brace)
            ray=mix(mix(ray,V(-.59,-1.,-.04),lock),V(.218,-.84,-.41),brace)
            normal=mix(normal,V(.35,.24,1.),ease(9.291,10.087))
            a=worker.hand(1,anchor,pick+r,'sheet',normal=normal,aim=ray,
                   elbow=mix(mix(elbow,V(.24,.68,-.53),turn),V(.82,.95,-.32),lock),arc=col(9.-turn*5.),
                   grasp=V(0.,-2.41*turn,-10.12*turn),hold_frame=(fixed,grasp))
    assert norm(a-contact)[(T>=9.02)&(T<=9.18)].max()<.82,worker.error
    s.manifest['stretch']=(8.988,.879,.503)
    s.cast(worker)
    s.electric((87.9,172.8,133.8),9.065,19.)
    # Audio is on the playback clock. Allow for the brief slow motion at contact.
    s.cues=[('motor',0.,12.4),('metal',1.28,1.55),('metal',6.46,6.82),
            ('cloth',9.582,10.061),('step',9.907,10.08),('step',10.435,10.626),
            ('cloth',10.511,10.98),('step',10.672,10.776)]
    s.end()

def drums():
    s=Scene(11,(-11069,-7217,0),(-31,84,154),[
        [0,'회수한 공드럼통의 옆면에 구멍을 내려 합니다.'],
        [3.02,'겉보기에는 비어 있지만 안에는 희석제 증기가 남아 있습니다.'],
        [6.08,'세척과 잔류물 확인을 마치기 전에 불꽃이 닿습니다.'],
        [9.18,'드럼통 안의 증기에 불이 붙으면서 폭발이 일어납니다.']
    ],9.18,'heat')
    s.cut(0,(407,691,303),(-67,53,171),59,(273,541,251),(-82,41,155),58)
    s.cut(3.02,(31,92,301),(-49,25,224),42,(14,74,277),(-51,26,226),37)
    s.cut(6.08,(123,215,188),(-29,103,154),51,(72,157,172),(-31,94,154),46)
    s.cut(9.08,(-286,494,239),(-45,78,155),49,(-401,614,258),(-63,116,177),51)
    work=bell(4.76,6.71,9.244,9.852)
    recoil=ease(9.235,9.811)
    step=travel_curve(9.349,10.38)
    w=Human('Dispatch',V(-36.+18.*step,173.+77.*step,0.),-93-28.*step,7.+8*work-17*recoil+19.*step,
            2.+8.*recoil+3.*step,twist=12.*work-39.*recoil,tilt=8.-8*work-21.*recoil+15.*step,
            roll=-11.*recoil,turn=-3.-44.*recoil,curved=(9.349,10.38,3))
    f=ease(6.92,9.267)
    theta=np.pi*(.09+1.328*f)
    point=-34.+8.1*np.cos(theta)
    depth=23.+np.sqrt(54.**2-(point+54.)**2)
    contact=V(point,depth+.91,162.+8.1*np.sin(theta))
    shift=V(3.1*sin(T*2.3),2.1*cos(T*3.19),1.4*sin(T*4.1))
    wrist=V(-9.+33.*step,138.+77.*step,118.-19.*recoil)+shift
    aim=mix(wrist+V(-8.,-35.,6.-18.*recoil),contact,work)
    grip=w.hand(1,mix(wrist,contact+V(13.,37.8,-14.2),work),1.,'driver',normal=(1.,.36,.07))
    w.hand(-1,mix(V(-59.,143.,124.)+shift,contact+V(-4.,31.4,-17.7),work),.65+work*.35-.52*ease(9.338,9.963),
           'steady',normal=(-.92,.21,-.13))
    s.cast(w)
    hd,mat=w.ch['head']
    with s.prop('차광면',hd,mat):
        B('darkSteel',16.7,0,7,4.8,24,29,2.17)
        B('dark',19,0,10,2,19,11,1.)
        B('marineGlass',20.,0,10,.91,16,8)
        B('rail',20.33,0,13.,.81,16,.6)
        B('darkSteel',14.,0,-7.,7.,23,5.,1.)
        for k in [-1,1]:
            with local((10,k*11.8,8),k*-24):B('darkSteel',0,0,0,14,2.73,24,1.)
            Y('rail',4,k*13.5,11,4.,2.22,10)
    back=grip+V(4.7,9.3,-3.43)
    neck=grip+V(-5.,-12.26,4.48)
    nozzle=aim+unit(neck-aim)*4.11
    s.link('손잡이',back,neck,2.27,'dark')
    s.link('용접기 관',neck,nozzle,1.42,'steel')
    s.link('용접기 팁',nozzle,aim,1.66,'auburn')
    pts=[back,back+V(7.1,13.,-7.1),V(19.,158.+19.*step,87.),V(63.,151.,73.),V(81.,138.,77.),V(88.,123.,99.)]
    for j,(a,b) in enumerate(zip(pts,pts[1:])):s.link('용접기 선'+str(j),a,b,1.51,'rubber')
    s.welding(aim,7.04,9.19,46.,.73)
    s.manifest['stretch']=(9.164,.89,.626)
    source=aim[round(9.18*30.)]
    s.bloom(source,9.18,235.,(-13.,84.,122.))
    s.firebed(source,9.217,6,144.,24.,spread=.14)
    s.cloud((-56,65,193),9.379,1,8,(12,123,54),153.,.251)
    s.light((-54,32,239),(1.,.55,.179),11101*bump(9.31,.091),845.,9.05,9.78)
    s.cues=[('weld',7.1,9.23),('metal',9.21,9.918)]
    s.shaking=1.23
    s.end()
