"""Cylinder machining, pipe inspection, export joinery and shipping."""
from film_core import *
import film_fall as ff
def lathe():
    s=Scene(14,(-14910,-269,0),(-88,26,148),[
        [0.,'범용 선반에 유압 실린더 부품을 물려 가공하고 있습니다.'],
        [3.11,'작업자가 마무리 연마에 쓸 긴 사포를 집어 듭니다.'],
        [6.11,'회전하는 가공물에 사포를 감싸고 손으로 양끝을 잡고 있습니다.'],
        [9.17,'사포가 회전부에 감기면서 작업자의 팔이 척 쪽으로 말려 들어갑니다.']
    ],9.17,'machine')
    s.cut(0,(-437,559,246),(-55,12,149),58,(-355,415,249),(-112,15,141),52)
    s.cut(3.11,(-17,109,217),(-76,46,123),51,(-36,96,219),(-84,40,139),54)
    s.cut(6.11,(21,59,214),(-87,24,150),47,(6,67,187),(-80,19,149),43)
    s.cut(8.43,(-181,177,236),(-95,32,151),41,(-156,144,219),(-98,23,143),46)
    s.cut(9.68,(-338,389,251),(-98,22,151),56,(-478,543,313),(-59,19,149),55)
    s.suppress('S14 · abrasive roll')
    with s.prop('사포 원단',(-123.,40.,119.42)):
        ring('wood',(0,0,0),5.,8.6,18.,1,28)
        for y in [-9.,9.]:
            for r in (5.9,6.63,7.5):ring('wood2',(0,y,0),r,r+.22,.349,1,24)
    up=ease(3.78,5.64)
    rub=bell(5.79,6.24,8.71,9.12)
    grasp=ease(2.34,3.77)
    jerk=ease(9.05,9.37)
    x=-77.8+9.7*sin(T*4.3)*rub-18.2*jerk
    w=Human('Quality',(-78.,100.,26.8),-93.,5.+17.*grasp+3.*up+8.*jerk,2.+4.*grasp+3.*up+7.*jerk,
        twist=-5.*grasp-5.*jerk,tilt=18.-8.*up,toe=3.)
    left=V(x-21.+11.*up,44.-11*up-10*jerk,113.6+22.4*up+8*jerk)
    right=V(x+24.-15*up,44.-12.*up-9*jerk,113.6+47.1*up-7.*jerk)
    a=w.hand(-1,left,grasp,'driver',arc=9.)
    b=w.hand(1,right,grasp,'driver',arc=8.)
    s.cast(w)
    a=mix(left,a,grasp);b=mix(right,b,grasp)
    # A ribbon defined along a smooth half-cylinder. Use the spindle axis
    # as the binormal as the strip runs behind the cylinder. A stable
    # frame keeps the broad side of the paper from twisting 90 degrees.
    wrap=ease(4.08,5.83)
    def edge(i):
        if i==0:return a
        if i==16:return b
        t=(i-1)/14.
        phi=math.radians(-90.-180.*t)
        contact=V(x+t*4-2.,11.24*math.cos(phi),148.8+11.24*math.sin(phi))
        return mix(mix(a,b,i/16.),contact,wrap)
    for j in range(16):
        u=edge(j);v=edge(j+1);d=unit(v-u)
        normal=mix(V(0,1.,0.),V(1.,0.,0.),ease(3.81,5.28))
        n=unit(np.cross(d,normal))
        frame=np.stack([d,unit(np.cross(n,d)),n],axis=-1)
        sz=V(norm(v-u)+.21,6.72,.33)
        with s.prop('연마지%d'%j,(u+v)*.5,frame,sz,0.,9.386):
            B('auburn',0,0,0,1.,1.,1.)
    s.cues=[('motor',0.,9.97),('cloth',4.6,5.66),('air',6.13,9.08),('metal',9.11,9.69)]
    s.end()

def scope():
    s=Scene(13,(-14394,-2277,0),(29,256,206),[
        [0.,'작업자가 대구경 배관 안쪽의 용접부를 검사하려 합니다.'],
        [3.01,'용접 때 쓴 아르곤 공급 호스가 배관 안으로 이어져 있습니다.'],
        [6.09,'눈에 보이지 않는 아르곤이 배관 안에 남아 산소가 부족한 상태입니다.'],
        [9.17,'검사 장비를 들고 안으로 들어간 작업자가 힘을 잃고 쓰러집니다.']
    ],9.29,'gas')
    s.cut(0,(-591,1276,370),(-9,295,247),57,(-289,1062,305),(-93,293,234),54)
    s.cut(3.01,(-596,789,181),(-478,503,163),53,(-182,791,243),(-207,493,215),61)
    s.cut(6.09,(76,-71,272),(1,383,206),56,(107,25,253),(3,289,211),60)
    # Follow the slumping shoulders along the bore. Neither camera
    # crosses the 208 cm inside radius of this spool.
    ff.follow(s,(8.34,(-147,-142,237),(8,215,186),59.),
                (9.54,(-151,-164,223),(3,195,190),61.),
                (9.973,(-161,-146,209),(3,177,162),56.),
                (10.406,(-162,-133,227),(1,157,124),56.),
                (10.857,(-155,-128,234),(1,140,108),54.),
                (13.,(-167,-102,241),(2,136,108),52.))
    fall=ease(9.12,10.556)
    bend=bell(.33,1.69,4.27,5.39)
    # The 84-sided interior rises towards each elbow. Match the boots
    # to those slopes as the inspector comes down the pipe.
    def invert(x):
        r=208.12;arc=math.pi*2./84.
        theta=(np.floor(np.arcsin(np.clip(x/r,-1.,1.))/arc)+.5)*arc
        return 314.-(r*math.cos(arc*.5)-x*np.sin(theta))/np.cos(theta)
    w=Human('Line',(2.,442.,105.91),-88.,6.+13*bend+17.*fall,2.+16*bend+10.*fall,
          tilt=6.+17.*fall,turn=12.-24*ease(3.,7.53),walking=(5.38,9.046,234.,6),
          sole_shift={-1:(0,0,.32),1:(0,0,1.46)})
    for j in (-1,1):
        label='boot'+side(j)
        p,r=w.ch[label]
        w.ch[label]=p,ry(-np.degrees(np.arcsin(p[:,0]/208.12)))@r
    x=w.ch['vest'][0]
    hold=1.-ease(9.448,9.884)
    w.hand(-1,x+V(-21.,-34.,8.),hold,'driver')
    w.hand(1,x+V(25.,-44.,15.),hold,'driver')
    spine=ff.keys((9.064,10,208,196,1,8,2,0,12,-13),
                  (9.308,8,203,192,3,14,4,-4,25,-15),
                  (9.528,5,197,176,5,24,7,-6,28,-9),
                  (9.773,1,190,155,15,34,9,-5,19,-3),
                  (9.856,-1,184,153,17,36,7,-4,13,4),
                  (10.01,-3,174,152,21,42,1,2,9,18),
                  (10.214,-3,156,142,43,62,-6,2,-3,39),
                  (10.36,-5,137,125,74,88,-3,2,2,58),
                  (10.425,-6,133,121,79,92,-1,2,7,64),
                  (10.496,-6,132,123,78,88,1,2,-2,60),
                  (10.632,-2,132,121,79,92.3,0,2,16,66))
    yaw=-88.-6.*ease(9.221,10.22)
    left=ff.keys((9.05,-17,4,14,2,3,0),(9.51,-37,13,55,4,6,27),
                 (9.759,4,17,109,4,11,114),(9.961,14,12,107,10,12,117),
                 (10.18,44,11,109,8,16,116),(10.426,78,9,101,6,18,124),
                 (10.67,78.5,9,98,7,18,124))
    right=ff.keys((9.07,-15,4,18,2,4,0),(9.467,-43,17,46,3,8,23),
                  (9.698,-25,24,101,3,13,97),(9.813,5,21,108,-1,16,111),
                  (10.049,15,21,108,6,14,110),(10.27,57,21,110,11,21,121),
                  (10.412,79,18,106,14,22,129),(10.629,79,17,98,13,21,124))
    loose=ff.keys((9.266,6,11,-82,7,-1,1),(9.642,2,22,-44,11,-19,7),
                  (9.827,17,23,-35,9,-29,6),(10.102,23,28,-47,-6,-70,5),
                  (10.307,52,28,-74,-16,-83,4),(10.418,69,22,-92,-8,-88,3),
                  (10.604,72,20,-91,-8,-87,4))
    trailing=ff.keys((9.279,-10,9,-108,9,-2,3),(9.61,7,27,-59,19,-14,7),
                     (9.848,15,30,-27,11,-34,6),(10.172,-7,33,-51,-7,-63,3),
                     (10.362,-63,35,-91,-21,-87,3),(10.477,-68,29,-87,-20,-91,4),
                     (10.668,-70,28,-87,-17,-90,3))
    ff.pose(w,yaw,ease(9.068,9.386),spine,(left,right),(loose,trailing),
            legs_in=(ease(9.35,9.742),ease(9.408,9.841)),
            arms_in=(ease(9.408,9.853),ease(9.361,9.791)),open_hand=.61)
    for j in (-1,1):
        heel=(105. if j<0 else 94.)*ease(9.34,9.807)
        roll=ease(9.42,9.807)
        toe=V(10.+j*12.,208.+25.*roll,invert(10.+j*12.)+.18)
        ff.plant(w,j,bell(9.066,9.25,9.706,9.949),toe,ang(-88.+j*6.,heel),
                 V(j*(.31+.28*roll),-1.,0.))
    ff.shade(w,[(-.1,0.)]*3)
    ff.floor_fit(w,9.08,invert,snap=(9.708,9.812))
    s.cast(w)
    l,h=w.pins[-1],w.pins[1]
    # Release the display first. Each piece slides down the curved
    # bottom after impact, with the cable settling between the two.
    def loose(point,t0,direction,height):
        time=np.maximum(T-t0,0.)
        p=point[round(t0*FPS)]
        slip=1.-np.maximum(0.,1.-time/.782)**1.72
        x=p[0]+direction*(49. if direction<0 else 41.)*slip-direction*9.*ease(t0+.432,t0+1.172)
        y=p[1]-65.*slip
        z=np.maximum(invert(x)+height,p[2]-59.*time-490.*time**2)
        z+=1.47*bell(t0+.348,t0+.41,t0+.41,t0+.472)
        return mix(point,V(x,y,z),ease(t0-.012,t0+.043))
    monitor=loose(l,9.452,-1,4.37)
    screen=steer(ang(-9.,-3.,21.),ry(-np.degrees(np.arcsin(monitor[:,0]/208.12)))@rx(90.),
                 ease(9.45,9.772))
    with s.prop('내시경 모니터',monitor,screen):
        B('shadow',0,0,4,24,7,21,2.)
        B('dark',0,4,4,22,1.4,17,1.4)
        B('ice',-7,4.57,10,4,1,3)
        Y('emerald',7,4.52,7,1.,1.4,9)
    end=loose(h,9.597,1,3.21)
    old=monitor
    slack=ease(9.476,10.022)
    for j in range(16):
        u=(j+1)/16.
        arc=math.sin(math.pi*u)
        new=mix(monitor,end,u)+V(0,-(14.+75.*slack)*arc,-46.*arc)
        new[:,2]=np.maximum(new[:,2],invert(new[:,0])+1.32)
        s.link('검사선%d'%j,old,new,1.1,'dark')
        old=new
    s.link('검사 손잡이',end+V(0,4,-.62),end+V(0,-14,2),2.21,'tool')
    s.link('검사 헤드',end+V(0,-14,2),end+V(0,-54,6),1.7,'nickel')
    s.light(end+V(0,-55,8),(.78,.88,1.),195.*bell(.74,.96,9.64,9.83),146.)
    s.cues=[('air',3.21,7.325),('beep',.9,1.04),('metal',9.751,10.08),
            ('knee',9.783,10.022),('metal',9.915,10.21),('cloth',9.32,10.21),
            ('land',10.369,10.637),('settle',10.53,10.87)]+[
            ('step',5.98+.61*j,6.14+.61*j) for j in range(6)]
    s.end()

def stove():
    import field_stove as heater
    from field_items import thinner
    from film_liquid import falling_stream
    s=Scene(20,(-11086,-2280,0),(309,238,103),[
        [0.,'목재 연마실 난로에 불씨가 남아 있습니다.'],
        [2.98,'작업자가 받침판에서 들어 올린 희석제 통을 난로 쪽으로 옮깁니다.'],
        [6.09,'통을 기울이자 희석제가 열린 난로 안으로 흐릅니다.'],
        [9.08,'불길이 난로 밖으로 번져 작업자가 뒤로 물러납니다.']
    ],9.12,'heat')
    s.shaking=.159
    s.cut(0.,(43.,769.,311.),(158.,167.,166.),63.,(194.,593.,213.),(208.,195.,118.),57.)
    s.cut(1.03,(253.,342.,102.),(115.,241.,45.),58.,(277.,353.,124.),(114.,247.,65.),59.)
    s.cut(2.98,(-9.,588.,169.),(194.,278.,109.),54.,(111.,561.,152.),(267.,276.,106.),54.)
    s.cut(5.82,(104.,374.,163.),(315.,264.,114.),53.,(161.,323.,143.),(320.,258.,113.),54.)
    # Keep the casing, the entire curved liquid column and lower hand in frame.
    s.cut(7.17,(175.,354.,130.),(321.,242.,93.),50.,(192.,328.,111.),(319.,237.,90.),51.)
    s.cut(9.29,(111.,384.,149.),(314.,266.,112.),54.,(21.,432.,174.),(309.,298.,117.),57.)
    s.cut(10.8,(73.,581.,198.),(296.,300.,114.),56.,(19.,621.,227.),(286.,279.,122.),57.)
    s.suppress('S20 · thinner','S20 · old heater')
    firebox=np.array([322.,179.,0.])
    with s.prop('난방 난로',firebox):heater.casting()
    # The hinge is on the far side. The leaf sweeps away from the aisle
    # and stays wholly behind x=349; the instrumented worker stays left.
    hinge=firebox+heater.HINGE
    opening=rz(-124.)
    with s.prop('주철 화문',hinge,opening):heater.door()

    accept=ease(.56,1.69)
    lift=ease(1.87,2.98)
    bend=bell(.32,1.64,1.91,3.)
    walk=travel_curve(2.94,5.41,.16)
    round1=ease(2.71,3.73)
    round2=ease(4.45,5.73)
    recoil=ease(9.14,9.83)
    retreat=travel_curve(9.34,10.93,.21)
    shoulder=bell(5.17,6.37,9.25,9.77)
    tilt=ease(6.53,8.54)
    angle=-90.+97.*round1-95.*round2-22.*retreat
    root=V(100.+202.*walk-26.*retreat,281.+34.*walk+7.*sin(np.pi*walk)+79.*retreat,0.)
    # Plant one boot before each change of direction, including the two
    # short steps away. The carrier never walks backwards in the duty loop.
    gait=sin((T-2.86)*np.pi/.465)*bell(2.77,3.04,5.42,5.74)
    gait-=sin((T-9.34)*np.pi/.53)*bell(9.22,9.49,10.79,11.)
    foot={}
    for side in (-1,1):
        offset=V(side*3.,side*11.4,0.)
        p=root+apply(rz(angle),offset)
        pos=frames(p[0])
        for i,(a,b) in enumerate([(2.78,3.22),(3.22,3.71),(3.71,4.17),
                  (4.17,4.62),(4.62,5.19),(5.19,5.77),(9.24,9.8),(9.8,10.35),(10.35,10.95)]):
            if i%2!=int(side>0):continue
            f=ease(a,b)
            mark=b+.24 if i not in [4,5,7,8] else 5.78 if i in (4,5) else 11.
            pos=mix(pos,p[round(mark*30.)],f)+V(0.,0.,6.2*sin(np.pi*f))
        foot[side]=pos-p
    look=mix(V(120.,231.,38.),V(322.,220.,79.),ease(2.49,3.7))
    look=mix(look,V(267.,335.,32.),ease(9.47,10.77))
    w=Human('Packing',root,angle,lean=5.4+46.*bend+17.1*shoulder-12.*recoil,
            low=1.9+45.*bend+8.8*shoulder+7.*recoil,
            gaze=look,twist=4.8*shoulder-9.*bend-13.6*recoil,roll=2.7*bend+6.1*recoil,
            sway=1.56*gait,gait=gait,width=11.4,toe=3.,sole_shift=foot)
    # Origin = the support under the real pickup. During the walk the handle
    # hangs at hand height. The hand, label and nozzle share the can transform.
    carried=root+apply(rz(angle),V(18.+6.*gait,32.5,48.9+2.4*gait))
    onfloor=V(120.,232.,6.)
    upright=mix(onfloor,carried,lift)
    upright+=V(0.,0.,4.*sin(np.pi*lift))
    rot=steer(rz(0.),rz(angle+90.),lift)
    grip0=upright+apply(rot,[0.,-4.,37.])
    pour=bell(5.21,6.54,9.21,9.76)
    grip1=V(323.+3.*tilt,267.-16.5*tilt,103.6+4.1*tilt)
    grip=mix(grip0,grip1,pour)
    axis=steer(rot,rx(7.+101.*tilt)@rz(177.),pour)
    bottom=grip-apply(axis,[0.,-4.,37.])
    # The first thin part of the pour follows the moving rim. Once released,
    # each short portion continues on its own downward path under gravity.
    spout=bottom+apply(axis,[6.,6.,36.24])
    d=apply(axis,[0.,0.,1.])
    splash=falling_stream(s,'흐르는 액체',spout,d,8.006,9.27,58.3,1.08)
    # Drop clear of the hand after the startled recoil, retaining orientation
    # until the container lands on the edge of the mounting plate.
    right=mix(grip,w.ch['vest'][0]+V(33.,-19.,31.),recoil)
    carriedR=w.hand(1,right,accept,'driver',normal=(1.,.05,.1),arc=6.7)
    support=bottom+apply(axis,[10.9,1.,9.3])
    left=mix(support,w.ch['vest'][0]+V(-32.,-23.,32.),recoil)
    held=bell(5.42,6.44,9.27,9.92)
    carriedL=w.hand(-1,left,held,'steady',normal=(-1.,0.,-.25),aim=(.16,-.87,.45),arc=5.1)
    falling=ramp(9.22,9.68)
    at=round(9.22*30)
    centre=bottom+apply(axis,[0.,0.,16.2])
    trajectory=centre[at]+V(-50.*falling,43.*falling,
            8.*falling-(centre[at,2]-5.1)*falling**2)
    centre=mix(centre,trajectory,ease(9.22,9.31))
    axis=steer(axis,ang(145.,2.,93.),ease(9.22,9.68))
    bottom=centre-apply(axis,[0.,0.,16.2])
    with s.prop('용제 캔',bottom,axis):
        thinner(opening=True)
    s.cast(w)
    # Incandescence belongs to the recessed grate. The flash begins at
    # the stream's landing point and propagates out of the open firebox.
    s.firebed((323.,214.,57.),.04,4,26.,8.,9.39,soot=0.,gain=.69)
    s.firebed((319.,226.,59.),8.83,5,57.,9.,soot=0.,spread=.108)
    s.bloom((318.,228.,62.),9.079,178.,(-12.,81.,71.),soot=False,ratio=1.18)
    s.firebed((315.,249.,65.),9.127,7,141.,23.,soot=1.24,spread=.211)
    s.light((319.,238.,91.),(1.,.48,.105),4251.*bump(9.18,.088),356.,8.99,9.73)
    s.cues=[('metal',1.76,2.12),('air',9.04,10.61),('metal',9.67,10.24)]+[
        ('step',t,t+.17)for t in (3.21,3.71,4.17,4.62,5.19,5.71,9.8,10.34,10.94)]
    s.end()

def dispatch():
    s=Scene(3,(-11128,114,0),(207,101,146),[
        [0.,'출하 피킹장에서 지게차가 제품을 상차장으로 운반합니다.'],
        [3.07,'상자를 든 작업자 앞에서 보행 통로 표시가 끊깁니다.'],
        [6.03,'작업자가 지게차 통로 안으로 들어섭니다. 상자에 시야가 가립니다.'],
        [8.84,'지게차의 적재물에 팔이 부딪혀 상자를 놓치고 넘어집니다.']
    ],8.86,'vehicle')
    s.cut(0,(-62,558,297),(-775,15,147),54,(89,496,213),(-525,13,123),47)
    s.cut(3.07,(702,259,317),(293,543,132),59,(591,107,221),(322,389,137),49)
    s.cut(6.03,(-721,449,192),(-132,134,127),52,(-214,434,193),(216,95,127),52)
    s.cut(7.64,(-182,71,212),(342,84,123),43,(-29,48,185),(345,28,115),47)
    show=ff.fall_clock(s,8.831,1.89,.507)
    # Cut behind the approaching aisle to keep the point of contact
    # between the cartons and left sleeve in view, then widen for the fall.
    s.cut(8.493,(208,314,206),(304,8,110),43,(253,281,178),(347,0,102),47)
    ff.follow(s,(9.354,(587,466,216),(359,-8,75),57),
                (9.914,(581,455,198),(402,-12,63),54),
                (10.33,(601,434,153),(436,-24,39),55),
                (10.912,(660,388,178),(455,-27,23),56),
                (13.,(738,289,194),(452,-29,18),56))
    # Derive both rigs from the same axle clock as FL-01. Do not move its A1 bay.
    tick=through((0,19.36),(3.,21.32),(6.,23.11),(8.2,24.52),(9.17,25.062),(9.4,25.179),(13.,25.179))
    original=ROOT/'Saved/FlowData'
    truck=s.cast(RigTrack('Dock_Forklift',original/'SK_DockTruckF02.npz',tick,(-204,297,0),except_for=('gate','roll','cargo2','shadeCargo2')))
    driver=s.cast(RigTrack('Dock_FL01',original/'SK_DockDriverF02.npz',tick,(-204,297,0)))
    s.light(truck.tracks['beacon'][0],(1.,.28,.06),(231.+179.*sin(T*10.4)),135)
    mover=Human('Dispatch',(369.,767.,0),-90.,3.,1.,
             turn=-43*ease(8.51,9.04),tilt=8.-11.*ease(8.42,8.98),walking=(.88,9.39,766.,14),width=11.)
    ctr=mover.ch['vest'][0]+V(0,-44.5,17.+sin(T*3.47))
    for j in [-1,1]:
        mover.hand(j,ctr+V(j*34.7,1.,-12.4),1.,'steady',normal=(j,0.,.05),
                   aim=(0.,-1.,-.11),elbow=(1.14*j,.48,-1.1))
    # The outside sleeve brushes the load first. Draw the near arm in,
    # step past the left boot and try to brace on the right palm.
    spin=through((8.873,-90.),(9.12,-81.),(9.345,-49.),(9.575,-21.),(9.873,-7.))
    body=ff.keys((8.834,371.25,17,94,2,4,1,0,7,-35),
                  (8.953,377.6,10,93,0,4,-4,1,6,-38),
                  (9.137,391,4,91,2,5,-13,3,4,-32),
                  (9.321,410,1,74,14,17,-25,12,15,-7),
                  (9.472,430,3,45,25,33,-24,18,21,8),
                  (9.554,441,1,39,29,43,-11,12,19,11),
                  (9.663,457,-2,32,47,61,-5,6,2,30),
                  (9.783,470,-4,20,68,85,-7,4,-7,54),
                  (9.854,474,-5,14,79,91,-7,3,6,63),
                  (9.953,476,-6,16,76,87,-6,3,2,67),
                  (10.14,478,-6,14,80,91,-6,4,7,69))
    left=ff.keys((8.834,-9,0,6,2,5,1),(9.141,0,21,24,16,5,26),
                  (9.368,9,23,57,21,5,50),(9.509,29,18,109,13,7,99),
                  (9.633,42,8,116,4,17,138),(9.894,83,2,97,9,19,121),
                  (10.18,81,3,101,5,14,127))
    right=ff.keys((8.87,-6,1,18,0,7,6),(9.162,-21,17,24,-8,7,6),
                   (9.385,-18,15,57,-19,5,42),(9.529,17,24,106,17,7,116),
                   (9.635,43,16,117,16,20,132),(9.81,79,27,111,12,20,143),
                   (10.077,78,29,103,14,18,126))
    free=ff.keys((8.84,-11,26,-63,-6,12,0),(9.082,-20,20,-144,13,-23,-5),
                 (9.222,-51,24,-127,4,-26,3),(9.49,-37,43,-85,5,-54,3),
                 (9.67,-18,47,-68,-7,-79,3),(9.81,-61,53,-85,-13,-85,4),
                 (10.04,-63,53,-80,-6,-91,3))
    brace=ff.keys((8.84,-11,27,-65,-4,9,1),(9.021,-19,45,-64,1,-21,5),
                  (9.213,-21,45,-43,8,-42,6),(9.428,-34,34,-51,3,-54,3),
                  (9.596,5,33,-40,-17,-73,2),(9.703,38,35,-52,-11,-85,5),
                  (9.835,61,45,-89,-8,-91,4),(10.077,61,47,-83,-5,-87,4))
    ff.pose(mover,spin,ease(8.756,8.942),body,(left,right),(free,brace),
            legs_in=(ease(9.149,9.431),ease(9.277,9.49)),
            arms_in=(ease(8.788,9.04),ease(8.826,9.123)))
    # The heel turns on the tread as the body passes the planted foot.
    ff.plant(mover,-1,bell(8.882,8.99,9.489,9.828),
             V(358+26.*ease(9.112,9.392),6.-22.*ease(9.089,9.41),0.),
             ang(-94.+74.*ease(9.044,9.419),110.*ease(9.065,9.522)),
             apply(rz(spin),V(1.,-.28,-.13)))
    ff.plant(mover,1,bell(8.988,9.17,9.465,9.667),
             V(401.,18.+21.*ease(9.245,9.556),0.),ang(-51.+63.*ease(9.214,9.448),104.*ease(9.211,9.54)),apply(rz(spin),V(1.,.25,-.2)))
    ff.shade(mover,[(9.084,9.179),(9.091,9.231),(8.83,8.934)])
    ff.floor_fit(mover,8.89,snap=(9.447,9.536))
    s.cast(mover)
    # The carton separates from both gloves. Its rotating lower edge
    # hits the concrete first, tips onto its side and stops sliding.
    lost=8.838
    dt=np.maximum(0.,T-lost)
    start=ctr[round(lost*FPS)]
    spin=through((8.88,0.),(9.226,-17.),(9.42,-32.),(9.705,-37.))
    roll=through((8.87,0.),(9.263,39.),(9.384,67.),(9.531,92.),
                 (9.611,86.),(9.77,90.))
    rot=ang(spin,-11.*bell(8.874,9.344,9.451,9.648),roll)
    bottom=np.abs(rot[:,2])@np.array([31.5,24.8,30.])+.43
    drift=through((lost,0.),(9.278,40.),(9.473,55.),(9.767,62.))
    shift=V(start[0]+drift+.915*bump(8.909,.06),start[1]-1.58*drift,
          np.maximum(bottom,start[2]-8.*dt-490.5*dt*dt)+2.45*bump(9.335,.047))
    with s.prop('지시 상자',mix(ctr,shift,ease(lost-.035,lost+.034)),rot):
        B('stock2',0,0,0,63,47,59,1.)
        B('wood',0,0,28,9.,48,4)
        B('wood',0,-24,0,8.7,2,59)
        poster('출하   A 12',33,0,0,31,15,0,'ice',t=.5)
        B('paper',0,-24,6,41,1,21)
        for i in range(13):B('wire',i*2.1-9.,-24.61,7,1.21,.23,11)
    s.cues=[('motor',.18,9.47),('metal',8.844,9.13),('cloth',8.903,9.826),
            ('knee',show(9.268),show(9.415)),('land',show(9.472),show(9.641)),
            ('land',show(9.821),show(10.15)),('settle',show(9.56),show(9.79))]
    s.cues.extend(('step',1.43+j*.59,1.59+j*.59) for j in range(13))
    s.end()
