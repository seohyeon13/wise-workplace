"""The trainee stays on the public side of the process barriers. A second
operator, documents and actual equipment are synchronized to the hand task."""
from field_tasks import *
from actions_auto import screen
from film_pose import V,Human,T,serialize,ang,ry,ease,apply as spin_vector,mix,bell,frames,sin

def filling(q):
    q.pad('parts tray',15491,899,w=153,d=65,h=81,role='caddy',base='ice',top='slat')
    q.pad('service gauges',14146,923,w=104,d=58,h=92,base='teal',role='trestle')
    with q.base('transfer beds'):
        for i,x in enumerate((14653,15022)):
            B('slat',x,744,86,70,83,6.,.81)
            for dx in (-29,29):
                B('iron',x+dx,721,46,7,11,92)
                B('slat',x+dx,747,111,5,26,45)
            for k in range(5):X('nickel',x,719+k*13,92.,66.,3.22,11)
            Y('teal',x,579,89,291,5.6,10)
            if i:Y('brass',x,761,111,21.,9.4,14)
        B('slat',14476,770,91,7,11,114)
    tag=q.pick(1,'tag',14127,929,92.,'충전기 점검용 표지대',dist=64)
    lock1=q.pick(64,'lock',14172,929,92.,'표지대의 격리 장치',dist=64)
    seal=q.pick(4,'seal',15445,918,81.,'충전부 정비 카트')
    cover=q.pick(2,'shield',15517,901,81.,'충전부 정비 카트',dist=68.)
    end=q.act(1,[14424,795,129.],'충전기 외부 스위치','약액 충전 설비 정지','lever',switch=.343,
              operates=4096,dist=58.,expert='충전 담당자 입회',
              cut=.491,focus=screen([14941,803,175],[15157,474,88],46.),
              result='충전 펌프 정지')
    q.put(tag,[14476,785,101.],'충전기 사용 금지 고리','사용 금지 표지 부착','tag',
          dist=60.,keep=True,require=(end,),result='가동 금지와 출입 통제 유지')
    control=q.act(64,[15137,796,125.],'공급 계통 외부 차단기','약액 유입 차단과 잔압 처리 대조','turn',dist=56.,
                  expert='약액 전문팀 작업',switch=.615,operates=8192,result='전문팀의 격리 및 잔압 처리 기록 대조')
    q.device(64,'S08 · inlet valve','rotate',token=control,axis=1,degrees=127,t0=.303,t1=.591)
    q.put(lock1,[15143,798,113.],'약액 계통 잠금점','전문팀과 공급원 잠금 확인','lock',require=(control,),
          expert='약액 전문팀 공동 확인',dist=58.,result='재유입 방지와 잔압 처리 확인')
    shield=q.put(cover,[14653,773,119.],'차폐문 조립 레일','레일 장착과 차폐문 연동 확인','frame',dist=63.,
                 expert='충전 설비 담당자 공동 작업',transfer=.479,result='차폐문 닫힘 및 연동 점검 완료')
    q.stage(shield,4.29,(1.49,'차폐문이 양쪽 레일을 따라 닫힙니다.',screen([14585,848,281],[14862,417,214],49)),
            (3.31,'전문팀이 연동장치를 점검합니다.',{}))
    for j in [-1,1]:
        q.device(2,'S08 · shutter '+str(j),'rise',delta=[j*189,0,0],t0=.322,t1=.749)
    q.device(2,'S08 · barrier','reveal',t0=.782)
    seal_token=q.put(seal,[15022,779,110.],'충전 연결부 교체용 지그','새 연결부 고정과 밀폐 확인','bolt',dist=56.,
                   transfer=.464,expert='약액 전문팀 시공',
                   result='전문팀 교체와 밀폐 시험 결과 확인')
    q.stage(seal_token,4.2,(1.72,'충전부 점검창   /   전문팀이 연결부를 교체합니다.',screen([15032,430,298],[14924,347,256],49)),
            (3.49,'고정구 체결 · 밀폐 시험 확인',screen([14814,427,279],[14925,360,257],46)))
    q.device(4,'S08 · cracked fitting','remove',t0=.52)
    q.device(4,'S08 · service union','rise',delta=[0,0,36],t0=.51,t1=.694)
    for side in (-1,1):q.device(4,'S08 · clamp %d'%side,'rise',delta=[side*43.,0,0],t0=.661,t1=.827)
    with q.base('leak test',state=family(8,4)):
        poster('확인',15017,768,149,39,13.,90,'kelp',t=.63)

def mixer(q):
    # The collection unit is on its own wheels. The selection step leaves
    # it parked and unpowered until the work permit has been reviewed.
    q.pad('work order shelf',10639,943,h=91,w=142,d=74,base='iron',role='caddy')
    a=q.pick(1,'lock',10593,968,91.,'사일로 정비 서류대')
    collector=q.pick(2,'dust',10248,977,.4,'집진기 이동 대기선',dist=53.)
    with q.base('collector bay'):
        rim(10248,977,117,98,'stripe',.57,5.)
        B('zinc',10531,743,32,7,7,64)
        Y('iron',10531,744,54,21.,12.,13)
        X('slat',10531,752,21.,116.,3.,14)
        for s in (-1,1):
            B('rail',10531+s*51,753,12.,7.,13.,24.)
    with q.base('discharge guard'):
        Y('wire',10374,412,90.,18,26,17)
        ring('saffron',(10374,425,90),25.4,28.5,6,1,23)
        for r in [11.,19.,26.]:ring('rail',(10374,430,90),r-.6,r+.61,2,1,24)
    with surface('S19 · auger drive',3880,True,motion=motor(19,spin(1,199,(10374,425,90)),4096,seconds=2.02)):
        for j in range(6):
            with local((10374,425,90),60*j,1):
                B('nickel',1,0,14.,6.,2.,20.,.51)
        Y('stripe',10374,427,90.,6.,6.,9)
    off=q.act(1,[10797,606,110.],'사일로 동력 스위치','사일로 설비 정지와 동력 격리','lever',
              dist=58.,expert='공정 담당자 입회',operates=4096,switch=.33,cut=.493,
              focus=screen([10417,611,161],[10374,419,99],42),result='원료 공급 계통과 구동부 정지')
    q.put(a,[10798,609,102.],'사일로 잠금 고리','재가동 방지와 점화원 통제 확인','lock',
          require=(off,),result='에너지 격리와 점화원 통제 확인')
    q.put(collector,[10531,797,91.],'집진기 대기 위치','방폭 집진기 확인 후 바퀴 고정','frame',
          dist=52.,keep=True,focus=screen([10736,1033,188],[10519,694,94],54),
          result='장비 적합성 확인 · 허가 전 가동 금지')
    q.device(2,'S19 · dust collector','reveal',t0=.637)
    q.form(4,10652,955,93.,'사일로 청소 작업허가서','코팅제 원료 S-02',
           ('분진 위험성평가','에너지 격리','점화원 통제','집진 장비 확인','현장 작업 허가'),
           '위험성평가 및 작업 허가 조건 대조',dist=61.,view=screen([10716,999,168],[10649,953,96],47.),
           result='청소 착수 전 허가 조건 확인')

def dry_room(q):
    q.pad('electrical stand',13964,-1666,h=92,w=126,d=62,role='caddy',base='slat',top='iron')
    q.pad('area sign cradle',14506,-1781,h=71,w=74,d=53,role='trestle',base='slat')
    q.pad('drainage stand',15411,-1731,h=83,w=123,d=54,base='teal')
    a=q.pick(64,'lock',13940,-1647,92.,'전기팀 이동 정비대 왼쪽')
    tester=q.pick(64,'test',13998,-1647,92.,'전기팀 검전기 받침')
    tag=q.pick(1,'danger',14505,-1774,71.,'통로 표지 거치대')
    pad=q.pick(2,'mop',15383,-1716,83.,'배수 작업대')
    with q.base('external hardware'):
        label_loop(14861,-1843,113.)
        B('slat',14861,-1851,113,7,8,41.)
        Z('teal',15149,-1876,310.,578.,7.,13)
        Z('teal',15149,-1878,53.,98.,13.,16)
        Y('iron',15149,-1844,108.,67.,10.,11)
        X('slat',14953,-1876,595.,398.,7.6,13)
        for t in (71.,143.,409.):Z('nickel',15149,-1876,t,8.,11.,13)
        Y('slat',15212,-1812,23,93,16.,16)
        B('rail',15210,-1775,13,68.,61.,26.,1.24)
        for i in range(5):B('dark',15193+i*8.,-1774,27.,4.8,46,.72)
    with q.base('feed opened',at=[15149,-1810,108],state=family(9,0,16384)):
        wheel_valve(15149,-1810,108,14.)
    with q.base('feed isolated',state=family(9,16384)):
        with local((15149,-1810,108),133,1):wheel_valve(0,0,0,14.)
    with q.base('drip',state=family(9,0,2)):
        from field_pool import pool
        # One meniscus across the grate. Stacking five glossy rectangles
        # against it would cause shimmering on a moving camera.
        pool(15210.,-1769.,27.51,28.4,21.,phase=.78,rot=7.,thickness=.22)
        for j,(x,y,r) in enumerate(((15187,-1751,2.1),(15226,-1797,3.),(15233,-1789,1.6))):
            pool(x,y,27.5,r,r*.84,phase=.3*j,thickness=.13)
    off=q.act(64,[14211,-1810,136.],'TR-4 외부 차단기','전기 담당자와 정전 확인','lever',dist=60.,
              expert='유자격자 조작 입회',switch=.329,operates=4096,result='차단 확인 · 검전 전 접근 금지')
    locked=q.put(a,[14212,-1808,128.],'TR-4 잠금점','담당자와 잠금 및 금지 표지 확인','lock',dist=60.,
                 require=(off,),expert='담당자와 외부에서 확인',operates=8192,result='재투입 금지')
    q.put(tester,[14267,-1819,136.],'외부 검전 확인부','담당자의 무전압 검전 결과 확인','verify',
          require=(locked,),expert='전기 담당자 검전 입회',dist=62.,result='정전·잠금·표지와 무전압 확인')
    act=q.put(tag,[14861,-1836,107.],'분전반 출입 통제선','출입 제한 표지와 방호문 복구','tag',dist=62.,
              keep=True,expert='전기 담당자 방호문 조치',switch=1.13,result='방호문 닫힘과 외부 출입 제한 확인')
    # A qualified worker holds the insulated outer pull. Their feet follow
    # the arc on the same time base as the hinged panel.
    t0=2.01
    t1=5.19
    duration=6.2
    q.stage(act,duration,(1.76,'담당자가 열려 있던 방호문을 닫습니다.',
                      screen([14357,-1896,180],[14697,-2078,129],47)),
            (3.86,'외함의 닫힘과 출입 제한 상태를 확인합니다.',
                     screen([15046,-1912,187],[14810,-2131,126],56)))
    q.device(1,'S09 · door position0','swing',axis=2,degrees=-74,base=[14677,-2228,0],t0=t0/duration,t1=t1/duration)
    a=74.*(1.-ease(t0,t1))
    pivot=V(14677.,-2228.,0.)
    def on_leaf(x,y,h):return pivot+spin_vector(ang(a),[x,y,h])
    w=Human(specialist(q.n),on_leaf(134,88,0),a-81.,7.+5.*bell(1.66,2.23,5.21,5.82),
            twist=4.,gaze=on_leaf(156.,24.,142.),curved=(t0,t1,8))
    for s in [-1,1]:
        grip=on_leaf(145.+24.*s,25.,136.+4.*s)
        w.hand(s,grip,bell(1.19,1.95,5.31,6.08),'driver')
    w.finish()
    q.advisor(act,w)
    valve=q.act(2,[15149,-1810,108.],'외부 급수 밸브','누수 원인 조치와 재누수 확인','turn',dist=58.,
              expert='설비 담당자와 확인',operates=16384,switch=.692,result='누수원 조치 확인')
    q.device(2,'S09 : feed opened','rotate',axis=1,degrees=133,t0=.321,t1=.683,token=valve)
    q.put(pad,[15209,-1759,33.],'회수구 물기','흡수 패드로 물기 제거 후 건조 확인','clean',
          expert='전기 담당자 안전 확인 후 작업',require=(valve,),dist=58.,side=9.,
          focus=screen([15425,-1677,294],[15036,-1959,44],61),cut=.684,
          result='잔여 물기 제거와 재누수 점검 완료')
    q.device(2,'S09 · wet','shrink',axis=0,base=[15104,-2020,0],t0=.47,t1=.94)
    q.device(2,'S09 : drip','shrink',axis=0,base=[15177,-1781,0],t0=.35,t1=.78)

def walkway(q):
    q.pad('pipe rack stores',11562,-1681,h=81,w=173,d=49,base='rail',top='slat')
    cover=q.pick(1,'cover',11590,-1681,379.,'배관 점검로 발판 받침',dist=59)
    sign=q.pick(2,'fall',11510,-1676,379.,'점검로 표지대',dist=64)
    with q.base('fixing shoes'):
        for x in [10917.,11257.]:
            B('rail',x,-1757,377,8.,7.,156.)
            B('iron',x,-1757,303,42.,31.,10.)
        B('steel',10917,-1744,399.,128.,46.,7.)
        for t in (-30.,30.):B('darkSteel',10917+t,-1740,403.,5,42,4)
        B('rail',11257,-1749,392,37,12.,29.,.7)
        label_loop(11257,-1740,412)
    q.put(cover,[10949,-1729,421.],'개구부 덮개 이송틀','보호 난간에서 덮개 맞춤과 고정','deck',
          dist=56.,expert='보수 담당 공동 작업',keep=True,
          focus=screen([10401,-1317,754],[11034,-2035,326],55.),
          result='덮개 이탈 방지와 지지 상태 확인')
    q.put(sign,[11257,-1735,402.],'개구부 주의 표지 걸이','주의 표지 걸고 테두리 반사띠 확인','tag',
          keep=True,dist=59.,focus=screen([11672,-1468,839],[11148,-2075,314],56.),
          result='어두운 곳에서도 경계와 표지 식별')

CHEM={5:walkway,8:filling,9:dry_room,19:mixer}
