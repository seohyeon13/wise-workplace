"""The four possible calls at Haejin. Ship and quay use the same deck datum."""
from film_core import *
import film_fall as ff
def fixture():
    s=Scene(6,(-4551,8124,0),(-11,37,161),[
        [0.,'의장 자재창고에서 천장 조명을 설치하려 합니다.'],
        [3.01,'A형 사다리가 조명을 고정할 자리에서 옆으로 벗어나 있습니다.'],
        [6.03,'작업자가 양손을 올려 조명을 잡고 몸을 옆으로 내밉니다.'],
        [9.11,'몸의 중심이 사다리 밖으로 쏠리며 균형을 잃고 떨어집니다.']
    ],9.27,'fall')
    s.cut(0,(382,738,159),(-66,41,144),56,(216,571,151),(-38,51,158),58)
    s.cut(3.01,(262,220,151),(-36,27,132),57,(245,213,147),(-30,40,141),60)
    s.cut(6.03,(144,-147,165),(-5,13,195),53,(117,-134,174),(14,16,198),57)
    show=ff.fall_clock(s,9.21,1.84,.398)
    ff.follow(s,(8.46,(225,273,116),(-8,41,130),67),
                (9.72,(236,281,109),(22,53,116),72),
                (10.12,(233,284,105),(52,58,73),73),
                (10.61,(229,277,97),(84,67,39),68),
                (11.07,(236,278,87),(107,63,14),61),
                (13.,(245,275,92),(111,62,12),58))
    reach=bell(4.38,6.33,9.15,9.76)
    bend=ease(6.14,9.193)
    base=V(-43.92,52.87,50.)
    w=Human('Assembly',base,-71.,3.+3.*reach,2.+1.8*bend,
        turn=24.*reach,tilt=-25.-19*reach,roll=-13.*reach-7.*bend,twist=14.*reach,
        sway=1.+10.*reach+9.*bend,width=8.,toe=0.)
    # The hands separate as the body loses balance. They stay raised
    # through the first part of the fall and only then fold toward the body.
    catch=ease(9.125,9.6)
    w.hand(-1,mix(V(11.,12.,215.16),V(-68.,4.,209.),catch),reach,'steady',
           normal=(0,0,-1.),aim=(.21,-.92,.13),elbow=(-.7,-.41,-.52))
    w.hand(1,mix(V(19.+4*bend,19.,210.1),V(28.,47.,203.),catch),reach,'driver')
    # Correct the pivot to the outer edge of the feet of the A-frame.
    # The ladder springs back after the boots leave the second tread.
    pivot=(-4.907,19.395,.5)
    tip=through((8.88,0.),(9.16,6.),(9.338,13.),(9.602,16.),(9.947,0.))
    tilt=rz(19.)@ry(tip)@rz(-19.)
    w.transform(pivot,tilt,V(0.,0.,0.))
    # First the hips travel past the end of the step. As the weight
    # comes off each foot, the trunk turns back towards the floor.
    spin=through((9.19,-71.),(9.4,-49.),(9.667,-18.),(9.96,-10.),(10.22,-11.))
    spine=ff.keys((9.22,-6,66,135,0,3,-29,11,-39,20),
                  (9.31,3,70,136,3,8,-32,10,-28,26),
                  (9.46,28,78,120,14,27,-34,3,0,21),
                  (9.605,52,79,83,27,41,-26,-11,13,14),
                  (9.69,66,79,49,34,56,-20,-17,11,4),
                  (9.74,75,77,38,42,62,-15,-18,-5,9),
                  (9.884,95,74,17,73,85,-9,-14,-2,49),
                  (9.938,98,73,15.,81,92,-5,-9,8,65),
                  (10.038,101,73,16.,77,88,-6,-10,2,63),
                  (10.206,102,72,15.6,79,91,-6,-11,8,65))
    # The right boot brushes the floor a fraction before the left knee.
    left=ff.keys((9.221,-5,22,5,18,5,3),(9.388,4,19,58,7,5,29),
                 (9.57,-12,9,80,-5,11,76),(9.68,0,13,91,1,13,105),
                 (9.75,42,7,101,7,17,118),(9.905,78,10,104,8,15,119),
                 (10.1,79,9,97.8,9,17,122))
    right=ff.keys((9.26,-19,-23,19,-24,5,6),(9.377,5,-10,45,-12,6,12),
                  (9.57,-20,21,53,4,14,55),(9.652,-26,31,73,6,20,69),
                  (9.75,21,35,109,13,23,113),(9.923,79,31,110,21,26,132),
                  (10.17,79,30,102,19,20,125))
    free=ff.keys((9.16,-108,5,-149,-51,-50,6),(9.342,-99,39,-140,-24,-53,4),
                 (9.55,-59,42,-78,11,-63,7),(9.68,-36,41,-62,-12,-83,1),
                 (9.83,-42,53,-76,-31,-90,2),(9.943,-65,51,-85,-17,-90,3),
                 (10.16,-68,52,-83,-13,-92,4))
    brace=ff.keys((9.13,-122,5,-129,-3,-59,2),(9.32,-82,37,-132,-6,-68,2),
                  (9.551,-29,45,-77,-1,-70,7),(9.68,6,39,-51,-21,-87,5),
                  (9.826,35,48,-65,-18,-90,3),(9.94,59,47,-84,1,-91,5),
                  (10.169,62,46,-90,4,-91,4))
    ff.pose(w,spin,ease(9.207,9.377),spine,(left,right),(free,brace),
            legs_in=(ease(9.264,9.464),ease(9.243,9.471)),
            arms_in=(ease(9.12,9.371),ease(9.084,9.33)))
    ff.shade(w,[(-.1,0.)]*3)
    ff.floor_fit(w,9.51,snap=(9.645,9.73))
    s.cast(w)
    s.affect('P1 · stepladder',pivot,tilt,pivot=pivot)
    s.cues=[('step',1.27,1.68),('metal',4.59,5.12),('cloth',9.21,10.49),
            ('metal',9.134,9.52),('knee',show(9.687),show(9.876)),
            ('land',show(9.88),show(10.2)),('metal',show(9.955),show(10.25))]
    s.end()

def leads():
    s=Scene(21,(-4149,725,0),(92,-71,129),[
        [0.,'선각 공장에서 다른 구역으로 CO₂ 용접기를 옮기려 합니다.'],
        [3.08,'용접기 본체 스위치는 꺼져 있습니다.'],
        [6.07,'그러나 용접기에 전원을 공급하는 1차측에는 전압이 남아 있습니다.'],
        [9.11,'전원선을 분리하려던 작업자가 충전부에 닿아 감전됩니다.']
    ],9.12,'arc')
    s.cut(0,(-371,538,241),(-31,-63,131),67,(-258,389,201),(-16,-51,116),62)
    s.cut(3.08,(-37,63,93),(-85,-43,86),43,(36,91,106),(-51,-46,82),48)
    s.cut(6.07,(297,123,148),(151,-99,147),52,(284,91,123),(146,-79,106),46)
    s.cut(8.52,(298,0,107),(150,-68,89),47,(308,54,121),(141,-47,101),49)
    ff.follow(s,(9.307,(433,125,181),(126,-20,68),59),
                (9.653,(439,117,158),(121,11,59),56),
                (10.078,(425,123,143),(119,30,22),50),
                (10.456,(406,137,139),(114,44,15),46),
                (13.,(374,141,115),(103,43,14),47))
    dip=ease(5.67,8.11)
    touch=bell(7.23,9.06,9.17,9.44)
    react=bell(9.111,9.31,9.49,9.94)
    weak=ease(9.34,10.21)
    w=Human('Press',(129.,-26.,0),-91.,6.+23.*dip-27.*react+13.*weak,3.+21.*dip+25.*weak,tilt=19.-21*react,
          twist=-9.*touch+21.*react,roll=-22.*weak,turn=-39.+39.*dip,toe=3.)
    w.hand(-1,(117.,-70.,117),.22+.62*dip-.5*weak,'steady')
    w.hand(1,(150.53,-66.003,78.),touch,'driver')
    sounds=ff.backward(w,9.184,-91.,time=1.044,turn=18.,veer=-6.,reach=1,catch=False)
    s.cast(w)
    # The open connection box replaces the front status card in this take.
    s.suppress('S21 · 검전 기록 확인 (4)0')
    with s.prop('접속부',(150.,-85.,83.)):
        B('slat',0.,-4.,-2,47,17,42.,1.4)
        B('wire',0.,4.,-4.,39,6,32,1.1)
        for j in [-11.,2.,14.]:
            Y('brass',j,8.,-5.,8.,3.84,11)
            Y('zinc',j,12.,-5.,4.,2.81,6)
            Z('iron',j,7.,-17.,16.,2.63,8)
    s.electric((154.,-71.,78.),9.12,64.)
    s.cues=[('metal',6.41,6.97),('metal',9.24,9.68)]+sounds
    s.end()

def crane():
    from field_dock import hook,i_beam
    s=Scene(17,(6530,111,0),(11,135,356),[
        [0.,'대조립장에서 천장크레인이 조립용 작업대를 들어 올립니다.'],
        [3.12,'하중을 받는 달기로프 한쪽에 섬유가 풀려 있습니다.'],
        [6.08,'작업대가 흔들리자 아래쪽 통로의 작업자가 가까이 다가갑니다.'],
        [9.09,'로프가 끊어져 작업대 한쪽이 기울며 아래로 떨어집니다.']
    ],9.26,'fall')
    s.cut(0,(-829,1316,499),(-71,-13,403),58,(-672,1079,491),(-23,6,418),54)
    s.cut(3.12,(277,290,403),(143,76,367),41,(241,233,417),(156,81,389),41)
    s.cut(6.08,(-231,685,242),(155,139,143),51,(-73,543,198),(192,141,140),48)
    show=ff.fall_clock(s,9.1,1.64,.436)
    ff.follow(s,(8.56,(355,874,304),(142,89,175),67),
                (9.75,(406,799,265),(156,122,140),62),
                (10.305,(478,611,224),(141,152,93),57),
                (10.96,(436,453,191),(140,179,50),61),
                (11.46,(443,402,170),(151,209,34),59),
                (13.,(458,373,144),(145,225,39),56))
    for j in range(4):s.suppress('S2 · hoist stage %d'%j)
    height=52.+109.*ease(.33,3.09)
    sway=bell(1.17,3.27,8.73,10.31)
    t=np.maximum(T-9.086,0.)
    drop=np.minimum(110.,490.*t*t)
    tilt=ease(9.07,9.61)
    x=29.*sin(T*1.91)*sway
    y=21.*cos(1.73*T)*sway
    center=V(x+17.*tilt,y+28*tilt,height-drop*.64+6*bump(9.721,.054))
    rot=ang(2.5*sin(1.13*T)*sway,2.8*sin(T*1.93)*sway+13.1*tilt,1.9*cos(T*1.74)*sway-7.2*tilt)
    # The loose corner stops on the same wooden packer that supports the
    # platform during live work. Its foot cannot keep travelling below it.
    edge=np.clip((115.-center[:,1]-235.5*rot[:,1,0])/rot[:,1,1],61.,103.)
    lower=np.minimum(apply(rot,V(235.5,edge,0.))[:,2],
                     apply(rot,[235.5,61.,0.])[:,2])
    center[:,2]=np.maximum(center[:,2],52.12-lower)+3.1*bell(9.508,9.579,9.59,9.713)
    with s.prop('고정 후크',V(0.,0.,height)):
        for xx in [-23,23]:Z('wire',xx,0,839,646,3.1,7)
        hook(0,0,485,84,'saffron',.676)
        B('darkSteel',0,0,392,128,36,28)
        for j in [-1,1]:B('saffron',j*54,0,369,16,35,61)
    with s.prop('인양 작업대',center,rot):
        for xx in [-211,211]:
            for yy in [-82,82]:
                B('darkSteel',xx,yy,48,22,22,96)
                B('rail',xx,yy,5,49,42,10)
            i_beam((xx,86,56),(xx,-86,56),21,20)
        for j in [-1,1]:
            i_beam((-228,j*95,78),(228,j*95,78),27,35,'foundry')
            B('saffron',0,j*115,109,467,6,12)
            for k in range(12):B('wire',k*38-214,j*115,109,16,7,13)
            for k in [-1,1]:
                B('saffron',j*224,k*106,114,16,17,33)
                X('dark',j*224,k*106,120,22,6,9)
        B('iron',0,0,99,472,233,14)
        grille(0,0,107,455,208,12)
        poster('조립 작업대    /    17',0,118,78,159,25,90,'cobalt')
    for j in [-1,1]:
        for k in [-1,1]:
            a=V(54*j,11*k,height+362)
            b=center+apply(rot,[224*j,106*k,119])
            if j==1 and k==1:
                z=mix(a,b,.594)
                cut=V(82.*tilt,38.*sway*tilt,102*tilt)
                near=z-cut
                far=z+V(75.*tilt,4.*tilt,-202.*tilt)
                s.link('위쪽 줄',a,near,4.56,'wheat')
                s.link('아래쪽 줄',far,b,4.56,'wheat')
                s.link('손상부',near-V(4,2,-8),near+V(3,3,-6),4.89,'auburn')
                for i in range(9):
                    p=near+V(9*sin(i*3.3),9*cos(1.3*i),-8.-2*i)
                    s.link('풀린 섬유%d'%i,near,p,.856,'wheat')
            else:s.link('줄걸이%d-%d'%(j,k),a,b,4.46,'wheat')
    reach=ease(7.19,8.78)
    w=Human('Line',(184.,408.,0),-91.,7+19*reach,1.+13.*reach,turn=-19+11*reach,tilt=-24.*reach,
            walking=(4.64,8.72,247.,5))
    w.hand(1,V(198.,111.+17.5*ease(9.091,9.381),193.),.87*reach,'steady',normal=(0,1.,0))
    w.hand(-1,(136,111,184),.77*reach,'steady',normal=(0,1.,0))
    # Brace for the falling edge, withdraw each arm, then fall backwards.
    # Start only after the left sling end parts on screen.
    slide=V(-13.*ease(9.353,10.02),19.04*ease(9.279,9.857),0.)
    sounds=ff.backward(w,9.264,-91.,time=.991,veer=-18.,turn=23.,
                       reach=-1,catch=True,slide=slide,extra=.84)
    s.cast(w)
    s.cues=[('motor',.08,3.13),('beep',.21,.57),('beep',1.,1.36),('cloth',8.65,9.21),('metal',show(9.523),show(9.943))]
    s.cues.extend((k,show(a),show(b)) for k,a,b in sounds)
    s.shaking=1.349
    s.end()

def bottles():
    from field_ship import BOAT,DECK
    s=Scene(24,(2916,BOAT+224,DECK),(-131,82,224),[
        [0.,'의장 안벽에 접안한 석탄 운반선에서 소화설비를 정비합니다.'],
        [3.02,'작업자가 CO₂ 용기실 안에서 호스를 교체하려 합니다.'],
        [6.15,'연결부를 만지던 중 이산화탄소가 새어 나오기 시작합니다.'],
        [9.21,'밀폐된 용기실 안에 이산화탄소가 쌓여 작업자가 의식을 잃습니다.']
    ],9.27,'gas')
    s.cut(0,(-551,1884,557),(-67,244,258),68,(-289,1503,361),(-39,514,279),62)
    s.cut(3.02,(355,103,224),(-104,-146,182),63,(236,-62,201),(-81,-213,177),66)
    s.cut(6.15,(76,-207,228),(-62,-301,193),54,(62,-147,193),(-46,-266,181),59)
    from film_fall import keys,pose,follow,plant,shade,floor_fit
    follow(s,(7.84,(-361,-24,152),(-56,-246,100),61),
             (8.23,(-364,-29,146),(-58,-218,108),62),
             (8.74,(-363,-34,139),(-58,-196,75),65),
             (9.53,(-351,3,128),(-49,-136,67),61),
             (10.12,(-330,49,107),(-44,-102,47),56),
             (10.62,(-321,64,78),(-50,-83,33),55),
             (11.06,(-323,77,100),(-53,-72,28),55))
    s.cut(11.06,(136,-14,233),(-55,-78,14),56,(161,-62,283),(-65,-75,21),53)
    s.shaking=.079
    with s.prop('정비 보조발판',(-69,-242,0.)):
        B('iron',0,0,21.,133.,77.,10.,1.2)
        for x in [-58,58]:
            for y in [-30,30]:B('slat',x,y,8.,6.,6.,16.)
        for i in range(10):B('zinc',-59+i*13,0,26.,7,73,1.42)
        B('stripe',0,39,24,129,5,5)
    # Retreat clear of the 26.7 cm maintenance step. Each sole clears the
    # yellow nosing before dropping and stays fixed during weight transfer.
    grip=bell(3.09,5.94,7.16,8.03)
    first=ease(7.902,8.736)
    second=ease(8.699,9.222)
    down=ease(8.433,8.779)
    y=through((7.67,-259.),(8.23,-231.),(8.69,-193.),(9.15,-155.),(9.48,-146.))
    root=V(-62.+8.*second,y,26.84*(1.-down))
    soles={-1:V(-76.-2.*first,-254.+88.*first,26.84*(1.-ease(.81,1.,first))+9.*sin(math.pi*first)),
            1:V(-50.+14.*second,-256.+122.*second,26.84*(1.-ease(.64,1.,second))+12.*sin(math.pi*second))}
    offset={j:soles[j]-root-[11.*j,0.,0.] for j in (-1,1)}
    sway=bell(7.29,8.23,8.32,8.83)-bell(8.57,8.846,9.06,9.442)
    spent=ease(7.489,9.462)
    reach=ease(8.737,9.377)
    w=Human('Quality',root,-90.,4.+6.*grip+6.*spent,1.7+4.*spent+4.7*reach,
          tilt=-17.-5.*grip+49.*spent,turn=-6.+13.*sway-17.*reach,twist=-7.*grip-13*spent,
          roll=6.*sway-4.*spent,sway=6.*sway,gait=sin(T*5.)*spent*.52,
          width=11.,toe=0.,sole_shift=offset)
    hold=bell(5.117,5.933,7.057,7.45)
    right=V(-32.,-284.-26.8*hold+1.*sin(8*T),199.+12.1*hold+1.4*sin(6.*T))
    guard=w.ch['vest'][0]+V(10.,-26.,30.)
    clutch=bell(7.48,8.39,8.71,9.704)
    w.hand(1,mix(right,guard,ease(7.27,8.212)),np.maximum(grip,clutch),'steady',normal=(.05,.94,.35))
    aside=w.ch['vest'][0]+V(-57.,-5.,3.)
    w.hand(-1,mix(V(-89.,-298.,201.),aside,ease(7.36,8.36)),
           np.maximum(grip,.8*bell(7.39,8.303,8.661,9.467)),'steady',normal=(0,1,0))

    # The knees give way, seat hits, shoulders and helmet follow. No
    # bracing gesture on loss of consciousness. The hands lag the trunk.
    spine=keys((9.21,-55,-152,81,2,10,-6,-11,23,-10),
               (9.478,-53,-143,76,-2,14,-7,-11,26,-4),
               (9.686,-50,-134,66,-10,18,3,-4,28,7),
               (9.894,-48,-112,38,-29,16,8,6,23,12),
               (10.014,-49,-95,11.29,-42,2,9,12,19,9),
               (10.084,-49,-90,13.4,-46,-8,8,14,19,13),
               (10.237,-50,-86,13.1,-63,-31,6,9,18,21),
               (10.414,-52,-81,13.21,-74,-73,5,1,11,31),
               (10.504,-54,-79,13.14,-82,-93,2,-4,-1,39),
               (10.587,-55,-77,13.1,-82,-89,2,-6,2,45),
               (10.702,-56,-76,13.04,-82,-92.68,1,-7,-1.3,48),
               (11.11,-56,-76,13.04,-82,-92.73,2,-7,-1.,53))
    left=keys((9.21,-22,3,21,2,5,0),(9.97,-131,12,-28,10,6,-18),
              (10.84,-105,9,-69,5,14,-65))
    right=keys((9.2,-30,4,18,2,5,0),(10.,-126,10,0,7,8,1),
               (10.81,-121,18,-49,19,30,-37))
    near=keys((9.13,-3,21,-36,10,-13,4),(9.602,7,11,-19,8,-7,-4),
              (9.86,11,25,-44,2,-11,5),(10.031,9,47,-46,3,-19,3),
              (10.245,-5,45,-67,19,-8,8),(10.398,-36,49,-85,24,18,9),
              (10.551,-70,48,-99,14,48,-1),(10.664,-66,46,-103,12,50,-2),
              (10.961,-74.1,44,-85.1,13,56,1))
    far=keys((9.19,-7,29,-131,-34,3,12),(9.573,-12,16,-85,-33,5,9),
             (9.836,-14,21,-46,-8,5,6),(10.051,-11,29,-88,-7,14,5),
             (10.247,-27,39,-101,-4,29,8),(10.492,-63,54,-121,-13,43,0),
             (10.7,-72,49,-92,-2,68,5),(10.938,-72.,44,-87.2,0,73,2))
    a=ease(9.269,9.566)
    pose(w,-90.,a,spine,(left,right),(near,far),
         arms_in=(ease(9.073,9.54),ease(9.201,9.65)),open_hand=1.-.88*ease(9.32,10.42))
    weight=ease(9.135,9.39)
    seated=ease(9.528,10.261)
    loose=ease(10.082,10.856)
    for j in (-1,1):
        heel=(-61.*ease(9.812,10.466) if j<0 else -47.*ease(10.059,10.772))
        width=(.17+.18*seated) if j<0 else .15+.55*seated+.64*loose
        yaw=-90.+j*(5.6+(13. if j<0 else 32.)*loose)
        roll=(10. if j<0 else 33.)*j*loose
        foot=V(-78.-6.*loose if j<0 else -36.+13.*loose,
               -166.+8.*seated if j<0 else -134.-8.*loose,0.)
        plant(w,j,weight,foot,ang(yaw,heel,roll),V(j*width,-1.+.85*seated,seated))
    shade(w,[(7.71,7.87),(8.32,8.59),(7.79,7.98)])
    floor_fit(w,9.828,snap=(10.,10.052))
    s.cast(w)
    # CO2 itself is invisible. Only the short-lived condensation at the joint is shown.
    s.cloud((-31,-307,214),6.54,3,19,(28.,85.,-39.),83.,.084,-37.,.83)
    s.cues=[('metal',5.2,5.78),('air',6.51,10.68),('step',8.701,8.92),('step',9.201,9.36),
            ('cloth',9.426,10.83),('knee',9.993,10.383),('land',10.47,10.846),('settle',10.717,11.072)]
    s.end()
