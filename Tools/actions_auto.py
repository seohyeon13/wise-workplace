"""The press bay, door repair, coil room and paint-treatment skid."""
from field_tasks import *
def screen(eye,center,fov=56):
    return dict(fromPt=eye,to=center,fov=fov)
def storage_case(q,x,y):
    k=q.n
    with q.base('flammables store'):
        # The full-depth shelves and real hinged doors are only a destination.
        # There are no assessment tools in this cabinet.
        with local((x,y,0)):
            m='saffron'
            B(m,0,-42,78.,159,5,150,1.)
            B('dark',0,-39,80.,154,3,139)
            for a in (-1,1):
                B(m,79*a,0,78.,5,88,150,1.)
                B('shadow',74*a,2,78.,4,81,141)
                for z in (24.,118.):Y('nickel',a*73.,43,z,2.72,2.76,12)
            for z in [11,53,129,149]:
                B(m if z in (11,149) else 'slat',0,0,z,157,87,5,1.2)
                B('iron',0,43,z+3.,149,3,4)
            B('shadow',0,0,4,150,80,8)
            for x0 in [-57.,-27.,43.]:
                Z('slat',x0,-7.,29.,28.,11.,14)
                Z('nickel',x0,-7.,43.,2.,11.,14)
                B('paper',x0,4,33,16,1,9)
            poster('인화성 액체  /  격리 보관',0,48.,144,153,22,90,'red',t=3.)
            B('signal',0,-34,123,17.,3.,14.)
            hit(0,0,75.,163,88,150,trace=2)
        from action_store import cabinet
        cabinet(q,x,y)
    if k==7:
        from action_store import waste_body
        waste_body(q,x+153.,y+28.)

def clean_kit(q,can_one,can_two,where1,where2,x,y,bag=None):
    storage_case(q,x,y)
    first=q.pick(1,'can',*can_one,where1,dist=70)
    second=q.pick(1,'can',*can_two,where2,dist=55.,side=5.)
    if bag:
        rag=q.pick(1,'rag',*bag,'세척 카트 오른쪽',dist=66.)
        q.put(rag,[x+153,y+28,85.5],'오염포 전용통','오염된 천을 전용 회수통에 넣기','waste',result='오염포 분리 수거',dist=76.,side=13.,keep=True)
    for i,u in enumerate((first,second)):
        q.put(u,[x-29.+i*58.,y+21,92.7],'인화성 액체 보관대','희석제 통 넣기','store',keep=True,
              dist=77.,side=(-4. if i==0 else 4.),view=screen([x+91+i*12,y+155,105],[x-31+59*i,y+43,92],55),
              result='화기 작업구역 밖으로 분리')
def repair(q):
    # The first can is on the upper tray. The second has been set down beside
    # the cart. The mobile screen is parked beside the welding jig.
    clean_kit(q,(-1418,-10448,87.83),(-1511,-10403,1.),'세척 카트 왼쪽','카트 옆 바닥',
              -1985,-10493,(-1378,-10447,87.8))
    q.pad('welding return',-829,-10464,h=87,w=154,d=68,base='iron',top='slat',role='caddy')
    with q.base('fixture rack'):
        for k in range(3):
            B('iron',-873,-10472,89.+k*3.1,22.,33.,3.)
            for a in (-1,1):Z('dark',-873+a*6.,-10472,90.64+k*3.1,.38,3.4,8)
        B('rail',-1285,-10619,113,6.,6.,225.)
        B('slat',-1285,-10471,223.,6.,308.,5.)
        # Open track on the line between the hot-work fixture and the service cart.
        for xx in (-1288.,-1282.):
            B('rail',xx,-10471.,218.,1.33,298.,6.)
            B('zinc',xx,-10471.,216.19,3.,298.,.81)
        B('foundry',-1285.,-10616.,207.,10.,8.,14.,.75)
        B('lemon',-1285.,-10614.,207.,10.75,6.38,5.,.62)
        B('rail',-1285.,-10616.,86.,12.,7.41,17.,.61)
        B('dark',-1285.,-10612.,86.,8.61,2.,14.,.31)
        for dx in (-1.,1.):
            B('stripe',-1285.+dx*29.,-10332.,.353,4.8,43.,.35)
    for x in (-836.,-778.):
        with q.base('curtain parking '+str(x)):B('stripe',x,-10383.,.36,4.9,54.,.46)
    b=q.pick(2,'cloth',-807.,-10366.,0.,'용접 지그 옆 차단막 대기선',dist=62.,
             view=screen([-634.,-10234.,164.],[-806.,-10375.,113.],62.))
    dock_screen(q,b)
def dock_screen(q,b):
    from film_pose import T,V,Human,serialize,ang,ease,ramp,bell,mix,frames
    start,stop=2.14,5.28
    mount_time=1.82
    length=6.44
    origin=np.array([-1285.,-10317.,0.])
    bind=round(length*30.)/30.
    token=q.put(b,(-1285.,-10317.,120.),'용접대 차단막 레일','양손으로 차단막을 맞추고 레일에 고정',
                'curtain',dist=60.,side=0.,transfer=mount_time/bind,
                expert='설치 담당자와 함께 전개',hint='양손으로 손잡이를 잡고 상단 레일과 하부 받침을 맞춥니다.',
                result='세척 구역과 용접 작업대 사이 차단',
                view=screen([-1122.,-10296.,158.],[-1285.,-10324.,122.],51.))
    # The material has a constant developed width. Paired pleats open
    # progressively from the free end, so all rollers stay over the track.
    # Match the easing of the technician's actual travelling foot contacts.
    progress=ramp(start,stop)
    near=np.minimum(progress,1.-progress)
    v=np.where(near<.126,.5*near*near/.126,near-.063)/.874
    fraction=np.where(progress<.5,v,1.-v)
    final=family(7,2)
    with q.base('screen trolley',origin,final):
        with local(origin,0.):screen_post()
        hit(-1285.,-10465.,111.,7.7,298.,218.)
        hit(-1285.,-10330.,45.,56.,26.,92.)
    q.drive(token,q.code+' : screen trolley',serialize(frames(origin),ang(),1.),mount_time)
    cursor=V(*origin)+V(0.,-LEAD_IN,0.)
    for pair in range(CURTAIN_PAIRS):
        bias=.84*(2.*pair/(CURTAIN_PAIRS-1)-1.)
        opening=fraction+bias*fraction*(1.-fraction)
        distance=PARKED+(TENSIONED-PARKED)*opening
        bow=np.sqrt(LEAF**2-distance**2)
        for j in (pair*2,pair*2+1):
            delta,angle=leaf_hinge(j,TENSIONED)
            label='screen pleat %02d'%j
            anchor=origin+delta
            with q.base(label,anchor,final):
                with local(anchor,angle):screen_leaf(j)
            sign=(-1)**j
            yaw=sign*np.degrees(np.arctan2(bow,distance))-angle
            q.drive(token,q.code+' : '+label,serialize(cursor,ang(yaw),1.),mount_time)
            cursor=cursor+V(sign*bow,-distance,0.)
    total=2*CURTAIN_PAIRS
    offset,end_angle=leaf_hinge(total,TENSIONED)
    assert np.max(np.abs(cursor[-1]-(origin+offset)))<.01
    with q.base('screen runner',origin+offset,final):
        with local(origin+offset,end_angle):screen_handle()
    q.drive(token,q.code+' : screen runner',serialize(cursor,ang(),1.),mount_time)
    travel=total*(TENSIONED-PARKED)
    point=cursor+V(-10.,0.,117.)
    person=Human('Assembly',(-1335.65,-10350.,0.),-90.,width=9.15,lean=4.+4.*bell(1.,2.,5.,5.59),
                 twist=7.4*bell(1.,2.,5.3,6.44),walking=(start,stop,travel,6),
                 gaze=mix(point,cursor+V(0.,0.,199.),bell(4.64,5.82,6.56,7.)))
    person.hand(1,point,bell(1.42,1.94,5.49,6.15),'driver',aim=(.49,-.9,-.15),elbow=(-.81,.15,-.91))
    hip=person.ch['belt'][0]
    person.hand(-1,hip+V(-14.6,-21.5,9.),bell(1.23,1.88,5.92,6.37),
                'steady',aim=(.27,-.35,-1.),elbow=(-.4,.5,-1.))
    person.finish()
    check=(T>=1.95)&(T<5.49)
    assert np.linalg.norm((point-person.pins[1])[check],axis=1).max()<1.
    q.advisor(token,person)
    q.stage(token,length,
            (1.78,'설치 담당자가 반대쪽 손잡이를 잡습니다.',
             screen([-1545.,-10603.,164.],[-1303.,-10366.,119.],57.)),
            (2.99,'고리가 상단 레일을 따라 움직이며 차단막이 펼쳐집니다.',
             screen([-1174.,-10366.,248.],[-1284.,-10421.,186.],60.)),
            (4.06,'양쪽 끝을 고정하고 세척 구역이 분리됐는지 확인합니다.',
             screen([-1677.,-10506.,163.],[-1286.,-10453.,111.],57.)),
            (5.57,'차단막이 양쪽 기둥에 고정됐습니다.',
             screen([-938.,-10262.,221.],[-1285.,-10453.,122.],56.)))
def press(q):
    # Retain the original cabinet. The dial follows the turning wrist.
    from action_fittings import original_dial
    original_dial()
    q.pad('die service cart',-287,-168,h=91,w=117,d=59,base='teal',top='slat',role='caddy')
    with q.base('die tools'):
        B('dark',-322,-177,91.84,25,23,1.61,.36)
        for k in range(5):
            Z('zinc',-331+4.44*k,-172,96.,7.4,1.92,10)
            Z('wire',-331+4.44*k,-172,99.78,.28,1.4,6)
        X('wire',-271,-183,92.6,27,1.52,11)
        X('chrome',-250,-183,92.6,18,1.02,10)
        for x in (-288.,-254.):
            B('rail',x,-157,102.,3.,3.,22.)
            B('iron',x,-155,102.,13,3.,3.)
    lk=q.pick(2,'lock',-286,-150,91.-.415*5.4,'금형 정비 카트',dist=57.)
    tag=q.pick(4,'tag',-255,-150,91.-.405*11.,'금형 정비 카트',dist=57.)
    stand=[-486,-284,0]
    view=screen([-481,-366,156],[-556,-289,125],61)
    power=q.act(1,(-575.65,-290.,127.72),'CP-02 주전원','정비 담당자와 주전원 차단','isolate',
          yaw=180,stand=stand,view=view,switch=.319,expert='정비 담당 입회',result='주전원 차단 위치 확인')
    q.put(lk,(-576.8,-284.15,123.5),'차단장치 걸쇠','고리에 자물쇠 걸고 잠그기','lock',yaw=180,stand=stand,view=view,fit=.585,
          result='재투입 방지 · 열쇠 관리')
    q.put(tag,(-574.12,-290.5,116.5),'차단점 표지 고리','조작 금지 표지 부착하기','tag',yaw=180,stand=[-486,-284,0],view=view,keep=True,
          result='정비 작업과 담당자 표시')
def coil(q):
    from action_coil import locate
    locate(q)
def carbon(q):
    q.pad('permit stand',4080,-10231,h=93,w=151,d=64,base='ocean',top='slat',role='caddy')
    a=q.pick(1,'lock',4032,-10212,93.,'흡착탑 정비 카트')
    b=q.pick(2,'gauge',4082,-10211,93.,'계기 검사용 포켓')
    c=q.pick(4,'therm',4129,-10211,93.,'온도계 받침대')
    from action_return import tapping,check,surface_read
    tapping(q)
    from action_inlet import link
    inlet=q.put(a,[3580,-10227,121.],'유입 밸브 잠금점','유입 밸브에 재개방 방지 잠금','lock',dist=68.,yaw=-111.,orient=0.,
          result='유입원 차단 및 재유입 방지',expert='배관 담당자와 차단 확인')
    link(q,inlet)
    gage=q.put(b,[3393,-10186,106.],'회수 배관 계기','잔압계 대조와 회수·냉각 확인','measure',dist=59.,expert='운전 담당자와 확인',
          result='계통 처리 기록과 계기 대조',focus=screen([3372,-10006,193],[3460,-10228,160],60.))
    check(q,gage)
    infrared=q.put(c,[3579,-10216,126.],'흡착탑 외부 측정점','표면 온도 및 잔압 대조','measure',dist=58.,result='계측 후 분해 전 허가서 대조')
    surface_read(q,infrared)
    q.form(4,3758,-10203,70.,'흡착탑 분해 전 작업허가서','활성탄 흡착탑 AC-02',
           ('유입원 격리','회수 계통 확인','냉각 기록','잔압 확인','작업 허가'),
           '온도와 압력 기록 대조 후 서명',dist=50.,require=(len(q.items)-1,),
           view=screen([3829,-10125,164],[3759,-10203,75],46.),result='분해 전 허가 조건 확인')
AUTO={1:press,7:repair,18:coil,23:carbon}
