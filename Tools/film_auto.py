"""Assembly, press and abatement cases on the automotive line."""
from film_core import *
import film_fall as ff
def deburr_sparks(s,seam,when,end):
    # Visual simulation in cm. Each short droplet travels under gravity from
    # its own point on the seam and fades or lands. Nothing seeks a target.
    r=s.rng
    gate=bell(when,when+.09,end-.09,end)
    glow=(.79+.19*sin(T*44)+.13*sin(T*57.1))*gate
    s.light(seam+V(.5,4.,6.),(.36,.63,1.),glow*409,195,when,end)
    s.puff('아크광',2,seam+V(0,1.8,1.),glow*43,glow*41,when,end,3)
    s.cloud(seam+V(0,0,4.),when,1,6,(-5.,-3.,32),13.,.4,13,1.21)
    events=[]
    for k in range(98):
        t0=when+(end-when-.074)*r.random()
        speed=r.uniform(42.,212.)
        az=r.uniform(-.28,3.84);up=r.uniform(29.,126.)
        if k%11==0:
            az=math.pi+r.uniform(-.54,.36);speed=r.uniform(222,294);up=r.uniform(107,173)
        events.append((t0,speed*math.cos(az),speed*math.sin(az),up,r.uniform(.12,.44),r.uniform(.19,.407)))
    # A few longer-lived flecks from one pulse cross the gap at the side.
    # They have independent velocities, depth and cooling times.
    events.extend([(8.63,-294.,-66.,144.,.43,.21),(8.67,-358.,37.,163.,.417,.22),
                   (8.705,-318.,-5.,194.,.44,.245),(8.69,-268.,-32.,152.,.37,.19)])
    touches=[]
    for k,(a,vx,vy,vz,span,radius) in enumerate(events):
        at=seam[min(N-1,round(a*FPS))]
        # Clip against the actual bench, the wiping tray or floor.
        for age in np.arange(.047,span,.003):
            x,y,z=at+np.array((vx*age,vy*age,vz*age-490.5*age*age))
            if (-71<x<95 and -160<y<-62 and z<95.2) or z<1:
                span=float(age);break
            # Only the cloth, on the right half of the upper tray, can
            # initiate the burn. Cool grains die on the uncovered metal.
            if -209.<x<-183. and -83.7<y<-61. and z<=93.3:
                touches.append((a+age,x,y,z))
                span=float(age);break
            if -257<x<-175 and -110<y<-52 and z<=87.99:
                span=float(age);break
        life=np.clip(T-a,0.,span)
        p=at+V(vx*life,vy*life,vz*life-490.5*life*life)
        # Two milliseconds of exposure: short, tapering grains, not long beams.
        d=V(vx,vy,vz-981.*life)
        q=p-d*r.uniform(.0028,.0093)
        mid,rot,sc=strip_to(p,q,radius)
        sc[:,1:]*=col(.4+.6*(1-life/span)**.68)
        with s.prop('스패터%03d'%k,mid,rot,sc,a,a+span,False):
            X('orangeGlow' if k%5 else 'yellowGlow',0,0,0,1.,1.,5)
    assert len(touches)>0 and min(touches)[0]>8.9,touches
    return sorted(touches)[0]

def repair():
    s=Scene(7,(-1180,-10374,0),(-202,-114,127),[
        [0.,'작업자가 폴딩도어의 보양 스티커를 뗍니다.'],
        [2.78,'옆 카트에 희석제 통과 젖은 천을 놓고 접착제를 닦습니다.'],
        [5.21,'바로 옆에서 가림막 없이 용접을 시작합니다.'],
        [7.34,'용접 불티가 옆 카트까지 튑니다.'],
        [9.56,'희석제에 젖은 천 주변에 불이 붙어 번집니다.']
    ],9.22,'heat')
    s.shaking=.063
    s.manifest['resetAt']=6.54
    # The full-width master shot establishes both stations. The next angles
    # stay on the south side of the two tables, preserving left and right.
    s.cut(0,(97,379,212),(-220,-163,149),61,(28,319,186),(-236,-179,144),63)
    s.cut(1.57,(-224,-178,169),(-345,-270,151),46,(-235,-197,164),(-349,-271,149),43)
    s.cut(3.05,(-212,-163,166),(-344,-260,144),58,(-193,-148,151),(-341,-261,142),57)
    s.cut(4.46,(-128,78,167),(-216,-79,100),41,(-139,56,156),(-219,-80,102),40)
    s.cut(5.95,(-194,-116,178),(-45,-54,121),57,(-172,-131,166),(-48,-69,114),58)
    s.cut(7.34,(-159,79,233),(-142,-78,113),68,(-158,38,208),(-145,-83,106),71)
    s.cut(9.87,(-511,234,178),(-228,-110,119),61,(-553,366,207),(-194,-127,127),65)
    # The door leaf at x=-359.2 is yawed six degrees. Both the thumb and
    # peeled edge are evaluated on that plane, then curl away together.
    a=bell(.06,.88,8.97,9.97)
    wipe=bell(2.79,3.44,8.99,9.48)
    peel=ease(1.28,2.81)
    shock=ease(9.46,10.15)
    wipex=10.8*wipe*sin(6.15*T)
    dz=6.9*wipe*sin(9.9*T)
    def pane(dx,z,space=0.):
        return V(-359.2+dx,-282.38+.1051*dx+space,z)
    contact=pane(20-18*peel+wipex,154.-11.*peel+dz,5.19+5.6*sin(math.pi*peel))
    worker=Human('Assembly',(-355,-218,0),-88.,12.7+4.7*a-17.1*shock,1.5+5.7*shock,twist=4.-8.6*wipe,
                 gaze=mix(contact,V(-287.,-247.,117.),ease(9.12,9.84)),sway=1.61*wipe*sin(T*2.37),toe=2.)
    pin=worker.hand(1,contact,a,'steady',normal=(-.1,1.,.15),aim=(.19,-.46,.74))
    with s.prop('보수용 천',pin+V(.22,-2.77,-.59),ang(6,.4*dz,.98*dz),1.,0.,13.2):
        B('ivory',0,0,0,11.7,3.2,13.6,1.52)
        for u in [-4.,-1.3,1.7,4.]:B('pvcWhite',u,.74,-3,3,1.89,15+u*.72,.812)
    left=pane(-22.9,153.,3.43)
    worker.hand(-1,left,bell(.35,1.11,8.76,9.42),'steady',normal=(-.1,1.,0.),aim=(.12,-.44,.93))
    s.cast(worker)
    with s.prop('보양 스티커',pane(-3.-10.*peel,150),rz(6),V(1.-.73*peel,1.,1.)):
        B('paper',0,0,0,38,.45,15)
        for z,w in [(2.,19),(-1.,25),(-4.,27)]:B('rail',1,.33,z,w,.2,.49)
        B('skyblue',0,.39,5.4,35,.17,2.22)
    with s.prop('벗겨진 모서리',pane(16.-20.6*peel,151.-4.*peel,1.+3.7*peel),ang(6+109*peel,-12*peel),V(.05+peel,1.,1.)):
        B('ivory',0,0,0,9,.42,14,.19)
        B('skyblue',0,-.23,4.8,8,.17,1.7)
    # On the other cart, the metal tab rises from the fixture by 14 cm.
    weld=bell(5.51,6.05,9.12,9.62)
    from field_instruments import needle
    s.suppress('C07 · idle meters')
    current=bell(6.12,6.27,9.06,9.38)
    for x,level,key in [(128.,71.,'전류계'),(142.,93.,'전압계')]:
        with s.prop(key,V(x,-67.8,65.5),ry(-108.+current*(level+1.93*sin(16.71*T))),casts=False):
            with local((0.,0.,0.),90.):needle(5.73)
    tip=V(-46.-10.26*ramp(6.,9.12),-87.12,99.66)
    torch=tip+V(9*(1-weld),11*(1-weld),13*(1-weld))
    welder=Human('Press',(-55,-18,0),-90.,18.3+7.*weld-10.*shock,3.7+3.*weld,
                 gaze=mix(torch,V(-205,-83,115),ease(9.45,10.29)),toe=3.,width=16.)
    grip=welder.hand(1,torch+V(13,23,13),.86+.14*weld,'driver',aim=(-.24,-.86,-.35))
    lgrip=welder.hand(-1,torch+V(3.7,15,9.6),.81+.19*weld,'steady',normal=(0.,0.,1.))
    s.cast(welder)
    head,r=welder.ch['head']
    with s.prop('용접면',head,r):
        B('darkSteel',16.7,0,7,4.8,24,29,2.17)
        B('dark',19,0,10,2,19,11,1.)
        B('marineGlass',20.,0,10,.91,16,8)
        B('rail',20.33,0,13.,.81,16,.6)
        B('darkSteel',14.,0,-7.,7.,23,5.,1.)
        for k in [-1,1]:
            with local((10,k*11.8,8),k*-24):B('darkSteel',0,0,0,14,2.73,24,1)
            Y('rail',4,k*13.5,11,4.,2.22,10)
    back=grip+V(7.5,9.,5.)
    neck=grip-V(4.,6.2,4.)
    s.link('절연 손잡이',back,neck,2.21,'dark')
    s.link('용접 토치',neck,torch+V(1.,2.,4.),1.29,'steel')
    s.link('팁',torch+V(1.,2.,4.),torch,1.16,'auburn')
    points=[back,back+V(15,17,-4),V(-2,3,96),V(12,12,64),V(18,9,32)]
    for j,(a,b) in enumerate(zip(points,points[1:])):s.link('토치 호스'+str(j),a,b,1.45,'rubber')
    ignition=deburr_sparks(s,tip,6.14,9.10)
    at=(ignition[1],ignition[2],ignition[3])
    s.firebed((-196.,-70.8,91.44),ignition[0]+.003,9,76.,12.78,soot=.86,
              ignite_from=at,velocity=58.)
    s.cues=[('cloth',1.41,5.82),('weld',6.14,9.10)]
    s.end()

def press():
    s=Scene(1,(-640,-400,0),(61,0,121),[
        [0.,'프레스가 멈췄습니다. 금형 사이에 잘린 철판이 걸려 있습니다.'],
        [2.82,'정비 작업자가 몸을 숙여 금형 틈을 들여다봅니다.'],
        [5.12,'주전원이 켜진 채로 작업자가 금형 안에 오른손을 넣어 철판을 당깁니다.'],
        [9.28,'철판이 밀려나고 금형이 내려와 오른손이 끼입니다.']
    ],9.42,'machine',['Shift_Service','Shift_Signed','Shift_Runner'])
    s.shaking=.086
    s.cut(0.,(444,204,209),(87,1,142),60,(298,127,177),(67,3,131),58)
    s.cut(2.82,(176,143,169),(99,16,128),59,(144,117,144),(97,7,121),55)
    s.cut(5.12,(177,172,155),(61,117,139),45,(151,135,147),(61,113,134),41)
    s.cut(6.38,(164,-121,157),(79,-5,119),54,(124,-74,139),(66,-6,118),51)
    # The hand stays inside the jaws through the whole pressure stroke.
    # One continuous axis shows the glove, the falling ram and the scrap.
    s.cut(7.86,(107,-92,134),(65,-9,121),46,(93,-76,123),(66,-10,118),43)
    s.cut(11.61,(174,-152,156),(80,-1,126),53,(211,-174,164),(82,2,128),50)
    s.suppress('A1 · scrap')
    bend=ease(2.04,4.86)
    reach=ease(5.83,7.56)
    pull=sin((T-7.56)*6.14)*bell(7.52,7.89,8.93,9.14)
    slip=ease(9.055,9.32)
    ram=ease(9.14,9.493)
    catch=ease(9.393,9.503)
    flinch=ease(9.44,9.73)
    # The original red die stops at x=45 cm. The projecting shoe begins
    # there and its working face travels directly down over the lower anvil.
    with s.prop('금형 압판',V(52.,0.,139.1-14.82*ram)):
        B('darkSteel',0.,0.,6.8,23.,70,20.,.9)
        B('iron',11.8,0.,10.,3.,65.,13.,1.)
        B('shadow',13.5,0.,11.,1,43,10,.4)
        for j in range(6):
            with local((14.,j*7.-17,11.),-21.,0):B('stripe',0.,0,0,1,3.51,9.34)
        B('darkSteel',3.3,0.,-1.,30.6,76.,6.1,.94)
        B('rail',6.55,0.,-4.,24.2,62.,3.2,.38)
        B('nickel',18.73,0.,-4.59,.28,61.2,1.09,.096)
        for y in [-30,-15,0,15,30]:X('nickel',19.16,y,-.51,2.55,2.08,6)
        for y in [-31.8,31.8]:
            Z('steel',-1,y,-9,8,3.6,18)
            Z('darkSteel',-1,y,-8,1.8,4.3,16)
    with s.prop('금형 하부 지지대',(53,0,109)):
        B('iron',1.,0.,-8.,32.,70.,21.,1.)
        B('rail',4.5,0.,2.,34.,69.,4.,.38)
        B('nickel',21.5,0.,2.5,.24,68.,1.,.09)
        for y in [-31.,-9.,9.,31.]:X('darkSteel',17.16,y,-4.,2.6,2.1,6)
        for y in [-31.8,31.8]:Z('iron',-2.,y,4.21,.59,4.4,16)
    # This offcut only slips a few centimetres. Neither wrist moves with it.
    scrap=V(59.2+1.38*pull+6.2*slip,-11.6-2.6*slip,113.68)
    with s.prop('스크랩',scrap,rz(-1.4-7.6*slip)):
        B('zinc',3.,0.,0.,31.,18.,1.21,.24)
        for y in (-8.43,8.43):B('alu',5.,y,.64,24.,1.02,1.68,.37)
        for y in (-5.69,5.69):Z('shadow',15.,y,.622,.053,1.618,15)
        B('copper',16.4,-.45,.68,3.15,3.55,.131)
    palm=V(64.8+1.38*pull+1.27*slip,-11.5+.51*pull,114.55+.31*(1.-catch))
    w=Human('Service',(144.,1.,0),178.,6.+22.*bend+2.4*pull-8.1*flinch,
            2.+9.11*bend+4.8*flinch,twist=-6.*bend+7.1*flinch,
            roll=1.6*reach+6.*flinch,gaze=palm,toe=-1.2)
    along=V(-1.,.021,-.071)
    face=V(0.,0.,1.)
    pin=w.hand(1,palm,reach,'offcut',aim=along,normal=face,
               elbow=(.2,-1.13,-.21),grasp=(0.,-1.96,-10.66),hold_frame=(plane(-along,face),reach),arc=5.6)
    w.hand(-1,V(80.+11.*flinch,33.,104.+12.*flinch),ease(2.72,4.63),'steady',
           normal=(0.,0.,1.),aim=(-.81,.1,-.22),elbow=(.28,1.,-.76))
    # A near miss must fail generation even if the captions still say "caught".
    assert norm(pin-palm)[T>=7.6].max()<.74,w.error
    at=(T>=9.47)&(T<=9.91)
    assert np.max(pin[at,0])<68. and np.min(pin[at,0])>49.
    assert np.all((pin[at,1]>-26.)&(pin[at,1]<17.))
    s.cast(w)
    s.cues=[('metal',.49,.97),('metal',7.69,8.06),('metal',8.66,8.93),
            ('metal',9.17,9.38),('metal',10.38,11.36),('motor',9.13,10.48)]
    s.end()

def roll():
    from field_auto import coil
    s=Scene(18,(-4022,-10220,0),(102,26,164),[
        [0,'절단기에 새 강판을 공급하려고 코일카를 이동합니다.'],
        [3.12,'이동 중 코일 오른쪽 받침이 기울기 시작합니다.'],
        [6.09,'옆에 있던 작업자가 기울어진 코일을 손으로 받치려 합니다.'],
        [9.14,'받침에서 벗어난 코일이 작업자 쪽으로 넘어집니다.']
    ],9.14,'machine')
    s.cut(0,(-591,749,282),(6,23,166),56,(-408,568,206),(13,17,149),55)
    s.cut(3.12,(164,274,163),(87,93,112),51,(154,173,138),(88,49,97),48)
    s.cut(6.09,(363,395,234),(153,61,162),44,(341,295,172),(118,49,149),42)
    show=ff.fall_clock(s,9.071,1.86,.61)
    ff.follow(s,(8.39,(315,425,167),(115,34,92),66.),
                (9.62,(330,415,168),(147,43,84),65.),
                (10.131,(335,399,162),(199,44,74),66.),
                (10.683,(342,397,159),(227,49,49),65.),
                (11.435,(346,379,189),(242,46,47),64.),
                (13.,(351,357,213),(251,41,39),63.))
    # During the reenactment the securing kit has not been fitted.
    # Restore its actual sockets when control returns to the work site.
    s.suppress('C18 · sag','S18 : lateral socket 1','S18 : lateral socket -1')
    car=111*(1.-ease(.1,6.21))
    s.affect('C18 · carrier',V(0,car,0))
    move=ease(3.16,5.894)
    # Follow the actual rubber saddle and the top corner of the coil car.
    # A centre line that drops vertically here cuts right through the deck.
    offset=through((0.,0.),(3.12,0.),(5.9,16.),(8.57,31.),(9.126,41.),
                   (9.336,58.),(9.56,89.),(9.828,134.),(10.069,181.),
                   (10.294,223.),(10.352,224.),(10.474,222.35),(10.6,222.81))
    radius=92.
    def support(x,z):
        d=offset-x
        return np.where(abs(d)<=radius,z+np.sqrt(np.maximum(0.,radius**2-d*d)),0.)
    track=support(np.minimum(offset,135.5),92.)
    for j in [-1,1]:
        drop=move if j==1 else T*0.
        r=ry(31*j-16.*drop)
        for u in np.linspace(-28.1,28.1,49):
            a=apply(r,[u,0.,17.12])
            track=np.maximum(track,support(j*81+a[:,0],108.-21.*drop+a[:,2]))
    dt=np.maximum(0.,T-9.949)
    z=np.maximum(track,184.-32.*dt-490.*dt**2)
    z=np.maximum(z,92.)+.08
    for c in [-1,1]:
        drop=move if c==1 else 0.
        with s.prop('받침'+str(c),V(c*81,car,108.-21.*drop),ry(31*c-16.*drop)):
            from field_strip import saddle
            saddle()
    push=ease(6.17,7.39)
    away=ease(9.08,9.459)
    w=Human('Runner',(181,42,0),181.,8+16.*push-28.*away,1.+12.*push,
            twist=7.*push,turn=-10.+27.*away,tilt=7.-16*push)
    for j in [-1,1]:
        h=154.+12*j
        xx=offset+np.sqrt(np.clip(radius**2-(h-z)**2,0,None))
        # Release the palms at different times before the backward recoil.
        contact=mix(V(xx+(7.24+.3*ease(7.5,9.17) if j<0 else 4.054+.47*ease(7.81,9.17))+
                          20.*bell(6.161,6.5,6.778,7.187),40-23.*j,h),V(161.,40-29.*j,137.+6*j),
                    ease(9.129-.03*j,9.416))
        w.hand(j,contact,push,'steady',normal=(1.,0.,0.),
               aim=(-.321,0.,1.),elbow=(.5,-j,-.52))
    slide=V(25.*ease(9.244,9.915),7.*ease(9.19,9.877),0.)
    sounds=ff.backward(w,9.156,181.,time=.871,reach=1,catch=True,turn=12.,
                       veer=-10.,slide=slide)
    s.cast(w)
    # Resolve the last inches against the moving clothing mesh so that
    # the rim comes to rest at the shins without passing through them.
    contact=np.flatnonzero(T>=10.181)
    x,_=ff.heights(w,contact,0)
    y,_=ff.heights(w,contact,1)
    h,_=ff.heights(w,contact)
    d=radius**2-(x-offset[contact,None])**2
    support_z=np.where((abs(y-car[contact,None])<88.)&(d>0.),
                       h+np.sqrt(np.maximum(0.,d)),0.).max(axis=1)
    z[contact]=np.maximum(z[contact],support_z+.093)
    center=V(offset,car,z)
    with s.prop('원소재 코일',center,ry(offset*180./(np.pi*radius))):
        coil(0,0,0,92,176,1)
    s.cues=[('motor',.08,6.22),('metal',3.22,3.87),('metal',5.06,5.73),
            ('metal',show(9.87),show(10.262)),('metal',show(10.294),show(10.73))]
    s.cues.extend((k,show(a),show(b)) for k,a,b in sounds)
    s.shaking=1.42
    s.end()

def condensate():
    s=Scene(23,(3579,-10568,0),(18,289,194),[
        [0,'도장 배기가스를 처리하는 활성탄탑의 청소를 준비합니다.'],
        [3.07,'탑 아래 배관 안에 고온의 응축수가 남아 있습니다.'],
        [6.02,'배출 기록이 비어 있는 상태에서 작업자가 연결부를 풉니다.'],
        [9.16,'틈이 벌어지자 뜨거운 응축수가 쏟아져 작업자가 화상을 입습니다.']
    ],9.16,'fluids')
    s.cut(0,(926,1691,652),(-38,23,457),68,(464,1112,411),(-18,89,392),65)
    s.cut(3.07,(-144,449,192),(-126,310,159),47,(-112,393,178),(-117,311,166),52)
    s.cut(6.02,(103,386,254),(29,285,146),59,(111,317,181),(21,273,144),58)
    s.cut(8.37,(-84,467,287),(38,297,133),55,(-56,541,221),(51,301,128),53)
    s.cut(9.92,(196,648,256),(51,305,132),47,(298,712,286),(67,309,148),51)
    b=bell(4.87,6.57,9.14,9.89)
    a0=18.-49.*ease(6.69,7.54)+40.*ease(7.67,8.15)-43.*ease(8.361,9.16)
    joint=V(17.,283.,133.)
    # The grip axis passes through the fist and is parallel to local +X.
    # On the return stroke the handle ratchets freely and the nut stays put.
    active=bell(5.16,6.28,9.16,9.94)
    rad=ry(a0)
    tip=joint+apply(rad,[24.7,5.79,0.])
    away=ease(9.17,9.74)
    w=Human('Quality',(65.,319.,0.),-159,4.+8*b-19*away,1.+3.*b+12*away,
            turn=9.*b-29.*away,tilt=16.-15*away,twist=9.*b+22.*away,
            gaze=mix(joint,V(56.,297.,125.),away))
    withdraw=ease(9.165,9.91)
    grip=rad@rx(-145.)@ry(.49*np.clip(a0+19.,-9.,30.))@rz(180.)
    pin=w.hand(1,mix(tip,V(53.,298.,138.),withdraw),active,'socket',
               elbow=(-.42,1.27,-.86),normal=apply(rad,[0.,0.,1.]),aim=(0.,-1.,0.),
               grasp=(0.,-3.49,-8.74),hold_frame=(grip,active),arc=4.3)
    contact=(T>=6.33)&(T<=9.15)
    assert norm(pin-tip)[contact].max()<.49,('socket clearance',norm(pin-tip)[contact].max())
    # The free hand takes support from the fixed edge of the blue casing.
    rest=bell(4.93,6.14,9.16,9.97)
    support=V(16.3,325.9,143.32)
    w.hand(-1,support,rest,'steady',aim=(-.59,-.66,.12),normal=(0.,0.,1.),elbow=(.11,1.22,-.539))
    s.cast(w)
    released=ease(9.194,9.79)
    swing=a0+(90.-a0)*released+7.9*bell(9.57,9.76,9.79,9.97)-3.5*bell(9.87,10.08,10.12,10.39)
    with s.prop('렌치',joint,ry(swing),1.,5.87,13.25):
        Y('chrome2',0.,.32,0.,7.94,4.981,26)
        Y('steel',0.,3.43,0.,.845,5.05,24)
        Y('iron',0.,4.09,0.,.94,4.58,21)
        Y('zinc',0.,5.42,0.,2.75,4.836,25)
        Y('nickel',0.,6.98,0.,.49,4.39,21)
        Y('darkSteel',0.,7.44,0.,.55,3.5,18)
        Y('steel',0.,7.85,0.,.93,1.69,16)
        Y('chrome2',0.,8.47,0.,.67,1.12,14)
        B('iron',3.17,7.92,.16,3.89,.59,1.24,.23)
        B('zinc',5.,5.73,0.,6.4,2.21,5.2,.68)
        B('nickel',11.42,5.79,0.,11.72,1.94,3.26,.47)
        B('steel',11.73,6.79,0.,9.08,.18,1.52,.071)
        X('chrome2',17.32,5.79,0.,3.61,1.55,14)
        X('iron',19.,5.79,0.,.91,1.54,15)
        X('rubber',24.73,5.79,0.,11.7,1.38,16)
        for u in (19.51,21.33,28.87,30.27):
            X('teal',u,5.79,0.,.55,1.45,16)
        X('darkSteel',30.62,5.79,0.,.551,1.51,14,r2=1.26)
    nut=18.-49.*ease(6.69,7.54)-43.*ease(8.361,9.16)
    with s.prop('플랜지 볼트',joint,ry(nut)):
        Y('tool',0,-4.,0.,8.8,2.54,12)
        Y('nickel',0.,-.42,0.,3.44,3.435,6)
    s.curtain((19.,279.,137.),9.16,(70.,71.,-91.),.8,41)
    s.curtain((22.,280.,132.),9.89,(53.,77.,-116.),.73,36)
    s.curtain((22.,280.,133.),10.51,(59.,79.,-122.),.71,39)
    s.cloud((23.,286.,137.),9.16,3,36,(65.,88.,28.),157.,.082,-24,1.39)
    s.cues=[('metal',6.91,7.63),('metal',8.31,8.76),('air',9.17,11.83)]
    s.end()
