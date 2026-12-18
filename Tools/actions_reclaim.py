"""Line stops, mobile fixtures and restoration around the recovery works."""
from field_tasks import *
from actions_auto import screen

def belt(q):
    q.pad('return station',-14080,-6814,h=81,w=166,d=68,top='slat',base='ocean',role='caddy')
    with q.base('drive service'):
        stop_mushroom(-14323,-6885,91.,cabinet=False)
        for x in (-14132.,-14110.,-14088.):
            Z('iron',x,-6828,90,17.,9,15)
            Z('dark',x,-6828,99,1.,5.,13)
        label_loop(-14402,-6877,111.)
    a=q.pick(2,'lock',-14129,-6792,81,'벨트 정비 카트')
    b=q.pick(4,'guard',-14048,-6808,81,'카트의 풀리 교체망',dist=68.,side=0.)
    q.act(1,[-14323,-6881,91],'컨베이어 정지 버튼','선별 라인 운전 정지','press',dist=56.,
          focus=screen([-13563,-6610,317],[-13839,-7115,143],56),cut=.415,
          result='헤드 풀리와 이송물 정지')
    off=q.act(2,[-14404,-6873,114],'CV-02 동력 차단기','설비 담당자와 전원 격리','lever',
              expert='정비 담당 입회',dist=55.,operates=4096,switch=.337,result='개폐기 차단 위치 확인')
    q.put(a,[-14403,-6871,106.],'차단장치 잠금 고리','잠금장치 고정과 잔류 운동 확인','lock',require=(off,),
          result='재기동 방지 및 관성 운동 정지 확인',expert='정비 담당자와 확인')
    q.put(b,[-13718,-6935,134.],'풀리 방호망 체결부','풀리 덮개와 점검망 고정','guard',dist=56.,side=0.,keep=True,
          focus=screen([-13496,-6451,227],[-13729,-7014,116],54),expert='정비 담당자와 고정',
          result='물림점 방호와 작업자 접근 제한')

def screen_deck(q):
    q.pad('loose sections',-14854,-10160,z=210,w=172,d=47,h=76,base='slat',role='trestle')
    deck=q.pick(1,'deck',-14877,-10154,286,'계단 상부 보수 발판대',floor=210.,dist=61)
    clip=q.pick(2,'line',-14794,-10152,286,'계단 옆 안전대 거치대',floor=210.)
    with q.base('tensioner'):
        B('rail',-14670,-10133,305,7.,6.,187.)
        B('iron',-14670,-10134,218,34.,27.,13.)
        B('slat',-14670,-10130,348,19,11,32)
        ring('saffron',(-14670,-10118,342),4.65,7.88,4.,1,17)
        Y('iron',-14670,-10124,353,14.,4.,10)
    q.put(deck,[-14498,-10040,293.],'점검 발판 안쪽 보수 레일','난간 안에서 발판 모듈 맞춤과 고정','deck',
          floor=210.,yaw=0.,dist=56.,expert='보수팀 공동 작업',keep=True,
          view=screen([-14487,-9920,399],[-14514,-10066,311],58),
          focus=screen([-14627,-9515,496],[-14233,-10095,290],57),cut=.496,
          result='통로 발판과 가장자리 난간 복구')
    q.put(clip,[-14670,-10113.2,327.47],'안전대 부착설비','고리에 안전대 연결하고 잠금 확인','harness',
          floor=210.,dist=59.,keep=True,focus=screen([-14817,-9579,498],[-14573,-10141,396],52),
          result='안전대와 부착설비 연결 확인')

def service_tools(q,x,y,floor=0,base='teal',where='전기 정비 카트'):
    # An open cart accompanies the specialist. A separate voltmeter and
    # replacement cable can be collected from their own supports.
    q.pad('service car',x,y,z=floor,h=93.,w=185.,d=67.,top='slat',base=base,role='caddy')
    with q.base('meter tray'):
        B('iron',x-45.,y-6.,floor+94,83.,48.,2.,1.2)
        for i in range(5):
            X('zinc',x+9.+i*7,y-11.,floor+97,6.,4.,12)
            X('dark',x+9.+i*7,y-11.,floor+100,4.,2.,9)
    a=q.pick(1,'lock',x-66.,y+14.,floor+95,where+' 왼쪽',floor=floor,dist=65.)
    b=q.pick(1,'test',x-28.,y+17.,floor+95,where+' 계측기 받침',floor=floor,dist=62.)
    c=q.pick(2,'cable',x+52.,y+19.,floor+93.,where+' 전선 걸이',floor=floor,dist=59.)
    d=q.pick(4,'breaker',x+9.,y+17.,floor+93,where+' 부품 트레이',floor=floor,dist=62.)
    return a,b,c,d

def primary(q,a,b,x,y,z,code,focus=None,view=None):
    # Interaction is with the closed outside of the mechanism. Only the
    # authorised electrical worker handles the inside of the cabinet.
    cut=q.act(1,[x,y+22.,z-3],code+' 주전원','전기 담당자와 가동 중지 및 격리','lever',
              expert='전기 담당자 조작 입회',view=view,switch=.34,operates=4096,dist=59.,
              focus=focus,cut=.522 if focus else None,result='공급원 차단 위치 확인')
    secured=q.put(a,[x+1,y+24.,z-11.],code+' 외부 잠금 고리','담당자와 잠금장치·표지 고정','lock',
                  expert='전기 담당자 공동 확인',require=(cut,),dist=58.,operates=8192,
                  result='잠금 및 표지 상태 유지')
    with q.base('test point'):
        B('slat',x+39,y+4,z,32.,24.,50.,1.4)
        for j in (-1,1):Y('iron',x+39+j*6.,y+17.,z,4.,3.,14)
        B('wire',x+39,y+17,z+13.,25.,3.,9.)
        X('wire',x+19,y,z-14,25.,5.,9)
    info_window(q.n,1,x+39,y+19,z+12.,'확인 전','검전 확인',90,23.,7.4)
    q.put(b,[x+39,y+21.,z],code+' 외부 확인부','담당자의 무전압 검전 결과 대조','verify',
          expert='유자격자 검전 입회',require=(secured,),dist=58.,view=screen([x+125.,y+139.,z+48.],[x+32,y+28,z],52.),result='격리 및 검전 기록 확인')
def wet(q):
    a,b,c,d=service_tools(q,-10961,-9657,base='ocean')
    primary(q,a,b,-10541,-9898,124,'PP-12',screen([-10734,-9704,208],[-11057,-10139,177],53))
    with q.base('outer junctions'):
        B('rail',-10911,-10087,55,11,10,109)
        B('iron',-10911,-10079,6,42,51,12)
        B('slat',-10911,-10079,112,43,18,34,1.5)
        Y('iron',-10911,-10067,112,11.,11.,14)
        hit(-10911.,-10079.,65.,44.,36.,130.,trace=2)
        B('rail',-10716,-10243,66,9,11,132)
        hit(-10716.,-10230.,65.5,61.,42.,131.,trace=2)
        B('slat',-10716,-10225,95,60,13,75)
        B('iron',-10716,-10218,95,52,4,63)
        from action_handover import enclosure
        enclosure()
    line=q.put(c,[-10911,-10057,112],'분쇄기 인입선 연결부','교체 전선 인계 및 절연 복구 확인','cable',
          expert='전기 담당자 시공',stand=(-10888,-9970),yaw=-143.,
          result='손상 전선 교체 · 전선관 보호와 절연 확인')
    from action_handover import fit_line,take_parts,fit_module
    take_parts(q,c)
    take_parts(q,d)
    fit_line(q,line)
    panel=q.put(d,[-10716,-10209,97],'분전반 외함과 누전차단기','보호기기 인계 후 접지·차단기 확인','fit',
          expert='전기 담당자 시공',stand=(-10736,-10121),yaw=-52.,orient=0.,keep=True,
          result='외함 접지와 감전 방지용 누전차단기 확인')
    fit_module(q,panel)

def drum_bay(q):
    q.pad('work permit table',-11479,-7034,w=132,d=65,h=93,base='iron',top='slat',role='caddy')
    with q.base('welding output'):
        stop_mushroom(-11274,-7097,151.,cabinet=False)
        B('iron',-11275,-7097,114,12.,6.,11)
        Y('rail',-10973,-7110,118,44,10,14)
        for y in (-7089,-7099):Y('brass',-10973,y,118.,4.,11.4,13)
        cord('turquoise',[(-10974,-7124,118),(-10785,-7124,77),(-10773,-7075,54),(-10541,-7030,74)],5.3,11)
    tag=q.pick(1,'tag',-11482,-7015,93,'용접기 옆 기록대')
    test=q.pick(4,'gas',-11438,-7015,93,'가스 측정기 충전대')
    hose=q.pick(2,'hose',-10925,-7098,95,'작업대 오른쪽 세척구',dist=65)
    stop=q.act(1,[-11274,-7092,151.],'용접기 운전 스위치','용접기 정지 및 화기 작업 중단','press',
               dist=57.,operates=4096,switch=.341,result='점화원 차단 상태 확인')
    q.put(tag,[-11275,-7090,110.],'용접기 화기 통제 고리','화기 사용 금지 표지 부착','tag',dist=61.,require=(stop,),keep=True,
          result='화기·점화원 통제 유지')
    log=q.form(2,-11514,-7028,93.,'회수 용기 이력표','금속 용기 재생',
               ('반입 경로','이전 내용물','유해성 확인','처리 방법 검토','전문팀 인계'),
               '용기 이력과 세정 작업 의뢰서 대조',dist=63.,view=screen([-11430,-6963,169],[-11518,-7033,94],46.),
               result='이전 내용물 확인과 전문 처리팀 인계')
    q.put(hose,[-10973,-7084,118.],'회수 용기 세정 설비 연결구','세정 장비 연결과 잔류물 처리 확인','frame',
          expert='세정 담당 공동 작업',require=(log,),dist=60.,focus=screen([-10784,-6539,212],[-10786,-7102,144],61),
          result='세정·잔류물·유증기 제거 기록 대조')
    q.device(2,'S11 · record','reveal',t0=.58)
    q.put(test,[-11027,-7101,131.],'용기 외부 측정 지점','가연성 가스 측정 결과와 감시 계획 대조','verify',
          expert='측정 담당 입회',dist=60.,result='세정 후 측정과 화재 감시 계획 확인')
RECLAIM={2:belt,4:screen_deck,11:drum_bay,12:wet}
