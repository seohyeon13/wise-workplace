"""B2. Controls, hand tools and the actual transfer points of the four shops."""
from field_tasks import *
from actions_auto import screen,clean_kit

def lathe(q):
    q.pad('fixture car',-15358,-246,w=141,d=62,h=86,base='teal',top='steel',role='caddy')
    with q.base('gauges'):
        for x in [-15400,-15355,-15316]:
            X('nickel',x,-261,94,32,7.6,17)
            X('iron',x-4,-261,94,9,8.13,17)
        # The dedicated fixture is parked at the grinding machine's feed shelf.
        B('iron',-14152,-167,89,111,54,6,.82)
        for s in (-1,1):
            B('slat',-14152+s*44,-190,78,8,11,34)
            B('wire',-14152+s*28,-166,93.5,5,34,3)
    a=q.pick(2,'lock',-15322,-225,86.,'공구대 앞쪽')
    jig=q.pick(4,'tool',-15381,-224,86.,'실린더 가공 지그대',dist=60)
    sight=screen([-15282,145,230],[-14983,-259,184],51)
    q.act(1,(-15119,-149,84.),'선반 주동력 개폐기','정비 담당자와 선반 정지 및 동력 차단','lever',dist=61,side=5.,
          switch=.343,focus=sight,cut=.501,expert='설비 담당 입회',result='주축과 가공물의 회전 정지')
    q.put(a,(-15118,-146,74.),'선반 잠금 고리','차단 위치에 잠금장치 고정','lock',dist=57.,
          result='담당자 열쇠 보관과 재기동 방지 확인')
    q.put(jig,(-14152,-155,106.),'원통 연마기 지그대','연마 지그를 맞추고 작업 이관','fit',dist=65.,keep=True,
          focus=screen([-14400,328,210],[-14270,-223,114],59),result='선반 손 연마 중지 · 전용 설비에 이관')
    q.device(4,'S14 · transfer ticket','rise',delta=[186,0,0],t0=.36,t1=.94)
    q.device(4,'S14 · abrasive roll','remove',t0=.44)

def pipe(q):
    with q.base('supply side'):
        # Separate branch valve on the low-pressure side, accessible from
        # the aisle without reaching up between the cylinder caps.
        B('teal',-14811,-1756,67,12,8,134)
        B('iron',-14811,-1756,6,42,26,12,1.)
        Z('brass',-14811,-1754,107,63,5.1,12)
        Y('nickel',-14811,-1737,132,39,7.7,15)
        Y('teal',-14811,-1722,132,17,12.,10)
        X('slat',-14862,-1757,94,107,5.1,11)
        B('rail',-14811,-1753,159,74.,4,16,1.)
        poster('Ar     공급 차단',-14811,-1750,159.,71.,14,90,'navy',t=.87)
        ring('nickel',(-14805,-1708,122),2.79,4.16,2.7,1,12)
        hit(-14811,-1756,82.,44,34,164.,trace=2)
    with q.base('isolation handle',at=[-14811,-1711,132],state=family(13,0,4096)):
        wheel_valve(-14811,-1711,132,13)
    with q.base('valve closed',state=family(13,4096)):
        with local((-14811,-1711,132),132,1):wheel_valve(0,0,0,13.)
    with q.base('valve secured',state=family(13,1)):
        Y('zinc',-14805.,-1708.,117.8,8.2,.88,11)
        latched_lock(-14805.,-1705.,114.)
    a=q.pick(1,'lock',-13997,-1693,88.,'배관 검사대 왼쪽')
    b=q.pick(4,'air',-13828,-1695,88.,'검사 기록대 오른쪽')
    q.pad('fan staging',-14666,-1372,w=110,d=58,h=27,base='slat',role='pallet')
    fan=q.pick(2,'fan',-14666,-1362,27.,'덕트 옆 운반 받침대',dist=64.)
    turn=q.act(1,[-14811,-1710,132],'아르곤 공급 밸브','공급 담당자와 유입원 차단','turn',dist=56,
           expert='배관팀 입회',operates=4096,switch=.61,result='아르곤 유입 차단')
    q.device(1,'S13 : isolation handle','rotate',axis=1,degrees=132,token=turn,t0=.34,t1=.61)
    q.put(a,[-14805,-1705,114.],'밸브 고리','잠금장치와 임의 개방 금지 표지 고정','lock',require=(turn,),
          result='유입원 잠금 및 표지 부착',expert='배관팀 공동 확인')
    q.put(fan,[-14350,-1712,51.],'배관 입구 송풍 덕트','송풍기 연결과 강제 환기 유지','frame',dist=66.,side=11.,
          switch=.483,transfer=.483,cut=.551,focus=screen([-14242,-1638,38],[-14352,-1700,28],40),
          result='환기 유지 · 내부 진입 금지')
    q.put(b,[-13865,-1700,119.],'배관 외부 시료 측정기','외부 측정 결과와 감시·구조 계획 확인','measure',dist=60.,
          expert='측정 담당자와 확인',result='허가 조건 대조 완료 · 배관 외부 대기',
          focus=screen([-13729,-1519,189],[-13933,-1736,139],47))

def joinery(q):
    # The two workshop containers are real pickup actors. The receiving
    # cupboard is for segregated liquid storage, never a source of tools.
    # Put the tray alongside the post, out of its shoulder-camera sightline.
    tray=(-10960,-1980)
    clean_kit(q,(-10477,-2040,83.),(*tray,6.),'연마재 조제대','난방기 옆 받침판',
              -10365,-2424)
    q.items[1]['carrier']=True
    q.pad('varnish finish',-10464,-2059,h=83,w=131,d=72,base='rail',top='stock2')
    with q.base('mixing'):
        for k in range(5):B('stock',-10426,-2078,84.+k*2.35,32.,22.,2.35)
        B('iron',*tray,3,46,50,6)
    # Keep tokens 0..5 stable for saved rounds. The cone marks the far end,
    # clear of the moving wheels. Only a separate fence placement closes bit 2.
    cone=q.pick(2,'marker',-10417,-2041,83,'연마 작업대 끝',dist=64.)
    mark=q.put(cone,[-10584,-1953,32.],'난로 오른쪽 표시점','안전콘 놓기','place',dist=62.,side=4.,keep=True,
               result='구역 표시 완료 · 울타리 설치 필요')
    fence=q.pick(2,'fence',-10253,-2024,0.,'연마 작업대 오른쪽 바닥',dist=56.)
    q.items[fence].update(name='접이식 울타리',label='울타리',verb='접이식 울타리 운반 준비')
    from action_barrier import expand
    place=expand(q,fence,require=(mark,))
    q.items[place]['name']=q.items[fence]['name']

def dispatch(q):
    with q.base('outbound staging'):
        for t in (0,1):Z('saffron',-11860+t*151,943,38.,76.,5,11)
        X('slat',-11787,943,71.,152.,3.35,12)
        B('slat',-11781,959,68.,148.,45.,5.,1.)
        B('paper',-11812,945,72.,27.,19.,2.)
        hit(-11785,953,38.,162.,49.,76.,trace=3)
    tape=q.pick(1,'tape',-11767,964,70.5,'출하장 구획 작업대')
    fence=q.pick(2,'fence',-11571,967,0.,'통로 보수용 접이식 펜스',dist=56)
    from action_lane import install
    install(q,tape)
    from action_barrier import expand
    expand(q,fence)

MACHINE={3:dispatch,13:pipe,14:lathe,20:joinery}
