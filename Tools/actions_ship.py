"""Yard tasks stay in the visitors' access lane or on the observation deck."""
from field_tasks import *
from actions_auto import screen
from film_pose import V,Human,T,serialize,ang,ry,ease,apply as spin_vector,mix,bell,frames,sin,ramp

def lighting(q):
    portable=q.pick(1,'stage',-5129,8357,.3,'등기구 작업대 옆 발판 대기선',dist=57.)
    # A separate rigger puts the ladder away while the visitor positions
    # the podium. Both resolutions use the same finite inventory item.
    pull=ramp(.39,3.23)
    u=np.minimum(pull,1.-pull)
    d=np.where(u<.126,.5*u*u/.126,u-.063)/.874
    d=np.where(pull<.5,d,1.-d)
    dz=bell(.12,.44,3.2,3.49)*7.
    a=V(-4589.-120.*d,8132.-296.*d,dz)
    officer=Human(specialist(q.n),(-4619.,8050.,0.),math.degrees(math.atan2(296.,120.)),9.+3.*bell(.08,.36,3.25,3.52),
                  gaze=a+V(0,0,106),walking=(.39,3.23,-math.hypot(120.,296.),8))
    for s in (-1,1):
        p=a+spin_vector(ang(19.),[-31.*s,-20.5,96.+4.*s])
        officer.hand(s,p,bell(-.27,.21,3.52,3.91),'driver')
    officer.finish()
    for alt in [0,1]:
        x=-4477.+61.*alt
        k=q.put(portable,[x,8180.5,92.3],'사다리 대체' if alt else '발판 설치·전도 방지',
                '사다리를 작업발판으로 대체' if alt else '작업발판 설치와 전도 방지 확인','frame',
                dist=62.,alt=bool(alt),side=0.,transfer=.376,switch=.852,
                view=screen([-4187.,8393.,166.],[-4533.,8109.,101.],62.),
                expert='설치 담당자와 함께 이동',result='사다리 반출 · 받침과 바닥 상태 확인')
        q.advisor(k,officer)
        q.drive(k,'P1 · stepladder',serialize(a,ang(),1.))
        q.device(1,'P1 · stored ladder','reveal',t0=1.02,token=k)
        q.device(1,'P1 · working floor %d'%alt,'reveal',t0=.376,token=k)
        for s in (-1,1):
            key='P1 · side %d/%d'%(alt,s)
            v=ease(1.84 if s==1 else 2.22,3.48 if s==1 else 3.75)
            loc=next(m['at'] for m in world.d['meshes'] if m['key']==key)
            path=frames(loc)+V(-s*(61.-22.*alt)*(1.-v),0.,2.6*(1.-ease(3.74,4.21)))
            q.drive(k,key,serialize(path,ang(),1.),1.81 if s==1 else 2.17)
        q.stage(k,5.13,
                (1.66,'보조 작업자가 사다리를 치우는 동안 발판을 맞춥니다.',
                 screen([-4184.,8132.,129.],[x-55.,8074.,66.],62.)),
                (3.36,'양쪽 받침을 펼치고 흔들리지 않는지 확인합니다.',
                 screen([x-187.,7946.,75.],[x-21.,8134.,34.],51.)))

def welder(q):
    # The switch on the welder itself really is off in the opening scene.
    # The primary supply is a separate state at the wall disconnect.
    a=q.pick(2,'lock',-4857,813.,87.,'검전 장비 작업대 왼쪽',dist=65.)
    b=q.pick(2,'tag',-4809,810.,87.,'검전 장비 작업대 중앙',dist=67.)
    c=q.pick(4,'test',-4757,810.,87.,'검전 장비 작업대 장비함 앞',dist=67.)
    with q.base('status bezel'):
        B('iron',-4029,628,88,20.,6.,24.,.87)
        B('ash',-4028,632,88,18.,3.,22.,.72)
        B('iron',-4030,634,90,12.,1.,12.)
        B('rail',-3999,635,160.,62.,3.,9.)
    for on in [0,1]:
        with q.base('primary lamp '+str(on),state=family(21,1-on,on)):
            Y('tail' if on else 'greenGlow',-4030.,635.,90.,2.,4.5,14)
            poster('1차 전원 공급' if on else '1차 전원 차단',-3999.,638.,160.,58.,8.,90,'red' if on else 'kelp',t=.67)
    q.act(1,[-3999,655,129],'용접기 1차측 차단기','전기 담당자와 전체 공급원 및 1차측 차단 확인','lever',
          dist=61.,expert='유자격자 입회',switch=.335,cut=.625,focus=screen([-3924,784,138],[-4002,645,129],45.),
          result='용접기 본체와 별개인 외부 1차측 차단')
    secure=q.put(a,[-3998.,657.,121.],'용접기 개폐기 잠금 고리','전기 담당자와 잠금장치 고정','lock',dist=59.,
                 operates=4096,expert='전기 담당자 입회',result='잠금장치 고정 확인')
    q.put(b,[-4013.,655.,111.],'용접기 차단점 표지 걸이','조작 금지 표지 부착 및 잔류전하 처리 대조','tag',
          require=(secure,),dist=60.,expert='전기 담당자 확인',result='잔류전하 처리와 잠금·표지 확인')
    q.put(c,[-3937.,637.,118.],'외부 검전 확인부','전기 담당자의 무전압 확인 결과 대조','verify',
          dist=62.,expert='유자격자 검전 입회',switch=.595,
          focus=screen([-3835.,755.,167.],[-3964.,640.,113.],52.),cut=.622,result='작업 대상 무전압 확인 기록')

def lift(q):
    q.pad('rigging cart',5586,761,h=85.,w=147.,d=66.,top='slat',base='ocean',role='caddy')
    with q.base('hook stock'):
        for i in range(3):
            x=5579+i*21
            B('alu',x,759,90.,15.,31.,8.,2.)
            for k in (-1,1):Y('iron',x+4.*k,757,96.,27.,2.87,12)
        for x in (7031,7107):
            Z('saffron',x,551.,78.,156.,6.,10)
            B('iron',x,551.,7.,30.,29.,14.)
        B('slat',7068.,556.,138.,79.,6.,35.,1.)
        poster('신호 위치',7068,561.,138.,73.,22.,90,'ice',t=.9)
        label_loop(7038.,565.,112.)
        # Individual line tags and a hand-over hook outside the lift footprint.
        holder(6066,553,head='줄걸이 인계',col='ocean',top=149)
        Y('nickel',6066,570.,126.,27.,3.,12)
        Z('alu',6066.,583.,129.,12.,2.8,9)
    sling=q.pick(1,'sling',5548,777.,85.,'대조립장 줄걸이 카트',dist=63.)
    fence=q.pick(2,'fence',5829.,836.,.3,'인양 통로 왼쪽 대기선',dist=55.)
    # Signal from outside the crossing. Both drum and wire continue to
    # travel after the operator has recognised the signal.
    k=q.act(64,[7057.,574.,134.],'크레인 신호 위치','크레인 운전원에게 받침 위 안착 요청','signal',
          dist=58.,side=14.,expert='천장크레인 운전원',switch=1.1,
          view=screen([7422.,768.,163.],[7114.,611.,118.],53.),
          result='인양물 받침 위 안착 및 지지 확인')
    q.stage(k,6.71,
            (1.59,'운전원이 신호를 받고 인양물을 받침 위로 내립니다.',
             screen([7274.,1381.,542.],[6520.,118.,455.],64.)),
            (3.41,'인양 구역 밖에서 네 모서리가 받침에 닿는지 확인합니다.',
             screen([6929.,422.,144.],[6699.,179.,114.],55.)),
            (5.59,'작업대가 받침 위에 놓이고 인양 동작이 멈췄습니다.',
             screen([6730.,924.,293.],[6533.,117.,177.],57.)))
    w=Human(specialist(q.n),(7169.,633.,0.),-107.,4.+3.*sin(T*1.73),
            twist=-5.+14.*ease(.54,1.28),
            gaze=mix(V(7055,636,145),V(6596.,225.,237.),ease(.87,1.47)))
    w.hand(1,V(7130.,577.-3.*bell(.85,1.51,5.17,5.42),98.),.98,'buttons')
    w.hand(-1,V(7165.,577.,121.),.96,'steady')
    w.finish()
    q.advisor(k,w)
    with q.base('rope tail',state=family(17,128,64)):
        for x in (6507.,6553.):Z('wire',x,111.,1175.,114.,3.1,9)
    q.device(64,'S2 · hoist stage 1','lower',delta=[0,0,-109.],t0=.234,t1=.792)
    with q.base('winder',at=(6530,111,1195)):
        Y('iron',6530.,111.,1195.,113.,38.,22)
        for y in (52.,170.):
            Y('saffron',6530.,y,1195.,8.,42.,23)
            Y('iron',6530.,y,1195.,12.,24.,18)
            for s in (-1,1):
                B('slat',6530.+28.*s,y,1195.,21.,13.,8.)
        for j in range(14):ring('darkSteel',(6530.,62.+j*7.,1195.),36.,39.5,4.8,1,22)
    q.drive(k,q.code+' : winder',serialize(V(6530.,111.,1195.),ry(-159.*ease(1.57,5.31)),1.))
    token=q.put(sling,[6066.,577.,129.],'줄걸이 인계용 걸이','정격 용구 인계와 마모품 교체 요청','sling',dist=60.,transfer=.49,
          switch=.746,expert='줄걸이 담당자 확인',result='교체된 용구의 구분표 확인')
    q.stage(token,4.24,
            (1.89,'안착을 확인한 후 담당자에게 정격 줄걸이를 인계합니다.',
             screen([6852.,574.,337.],[6681.,205.,260.],51.)),
            (3.18,'담당자가 마모된 용구를 교체했습니다.   /   정격 표시 확인',
             screen([6795.,437.,318.],[6643.,165.,329.],43.)))
    from action_barrier import expand
    expand(q,fence)

def bottles(q):
    q.pad('deck check',1937,-9847,642,h=91.,w=187.,d=67.,base='rail',top='slat',role='caddy')
    with q.base('deck tools'):
        B('iron',1901,-9841,734,93.,38.,2.,1.)
        B('slat',1902,-9837,738,84.,25.,7.,.7)
        for x in [1864.,1913.,1996.]:
            X('iron',x,-9867.,736.,23.,2.8,12)
        B('ice',1983.,-9841.,734.,43.,35.,2.,.83)
        B('rail',2350.,-9998.,744.,26.,10.,8.,.71)
        Y('zinc',2349.,-9992.,749.,13.,4.,12)
        label_loop(2367.,-9996.,747.)
        B('rail',2483.,-9999.,707.,9.,11.,129.)
        B('iron',2483.,-9997.,646.,46.,28.,8.,.9)
        hit(2483.,-9988.,720.,40.,42.,156.,trace=3)
        B('slat',2483.,-9981.,774.,33.,18.,54.,1.)
        B('iron',2483.,-9971.,774.,27.,3.,44.,.7)
        for j in (-1,1):Y('nickel',2483.+7.*j,-9968.,774.,7.,3.2,12)
        poster('측정 기록',2483.,-9968.,788.,24.,7.,90,'ice',t=.62)
        # A bright, clearly exterior duct flange behind the operating fan.
        Y('steel',3301,-10074,796,45.,31.,21)
        Y('iron',3301,-10049,796,7.,29.,21)
        Y('slat',3301,-10043,796,13.,22.,19)
    a=q.pick(1,'pin',1880,-9837.,741.5,'선미 갑판 점검 카트 왼쪽',dist=69.)
    b=q.pick(1,'tag',1926,-9837.,741.5,'선미 갑판 점검 카트 중앙',dist=68.)
    c=q.pick(2,'fan',3787,-9861.,642.,'용기실 오른쪽 송풍기 대기선',dist=57.)
    d=q.pick(4,'co2',1982.,-9829.,735.,'선미 갑판 점검 카트 측정기',dist=61.)
    pin=q.put(a,[2349.,-9994.,757.],'외부 기동장치 격리 지점','담당자와 기동장치 격리·안전핀 확인','pin',view=screen([2475.,-9913.,811.],[2340.,-9970.,761.],53.),
              expert='선박 설비 담당자 입회',dist=60.,switch=.494,transfer=.494,operates=4096,
              result='기동장치 및 용기별 안전핀 상태 대조')
    q.stage(pin,4.74,
            (2.06,'설비 담당자의 용기별 안전핀 확인 기록을 외부에서 대조합니다.',
             screen([2788.,-10003.,886.],[2560.,-10315.,843.],56.)),
            (3.59,'출입 통제는 계속 유지합니다.',
             screen([2150.,-9590.,840.],[2514.,-9992.,777.],57.)))
    q.put(b,[2356.,-9987.,726.],'기동장치 조작금지 표지 걸이','작동 격리와 기동 금지 표시 확인','tag',
          require=(pin,),dist=59.,expert='선박 설비 담당자 입회',result='기동 금지 및 외부 통제 유지')
    q.put(c,[3395.,-9890.,693.],'용기실 외부 환기 덕트','송풍기와 외부 덕트 연결·환기 요청','frame',
          dist=68.,side=0.,switch=.487,transfer=.487,cut=.543,
          focus=screen([3511.,-9841.,692.],[3395.,-9889.,672.],43.),
          expert='설비 담당자 가동 확인',result='외부 송풍기 운전과 환기 유지 확인')
    k=q.put(d,[2483.,-9966.,774.],'감시 위치의 평가 기록부','산소와 CO₂ 최종 평가·감시인 배치 대조','verify',
            dist=60.,switch=.604,expert='외부 감시인과 확인',result='평가 기록 확인 · 별도 허가 전 출입 금지')
    q.stage(k,4.23,
           (2.17,'최종 측정 기록과 외부 감시인을 확인합니다. 입실 허가와는 별개입니다.',
            screen([2670.,-9732.,826.],[2467.,-9935.,773.],55.)))
    w=Human(specialist(q.n),(2398.,-9918.,642.),-37.,7.,twist=7.,gaze=V(2475.,-9965.,774.))
    w.hand(1,V(2451.,-9946.,769.)+V(3.*sin(T*3.),0.,2.*sin(2.*T)),
           bell(.15,.87,2.57,3.62),'buttons')
    w.finish();q.advisor(k,w)

SHIP={6:lighting,21:welder,17:lift,24:bottles}
