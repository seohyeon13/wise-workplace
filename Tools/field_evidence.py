"""Connect each scored objective to authoritative source(s). No network calls at play time.
Generation input is the frozen original Cases.json. This module emits a separate reviewed build.
bits 0..3 correspond to source actions, bit 6 to the specialist intervention.
"""
from pathlib import Path
import json,html,itertools,copy,hashlib,sys,io,csv,re
from decimal import Decimal
ROOT=Path(__file__).resolve().parents[1]
DEST=ROOT/'Content/FieldData'
def trip_lengths():
    """Directed distances measured by UE RouteAudit. Row zero is the gate."""
    mm=[0]*(25*25)
    with (ROOT/'Review/Travel/Routes.csv').open(encoding='utf-8-sig',newline='') as f:
        for row in csv.DictReader(f):
            a=0 if row['출발']=='정문' else int(row['출발'].removeprefix('S'))
            b=int(row['도착'].removeprefix('S'))
            length=Decimal(row['새 거리(m)'])*1000
            if not (0<=a<=24 and 1<=b<=24 and a!=b and 0<length==int(length) and not mm[25*a+b]):
                raise ValueError(f'Invalid or duplicate route {a} -> {b}')
            mm[25*a+b]=int(length)
    if sum(bool(d) for d in mm)!=24*24:
        raise ValueError('Expected all 576 campus journeys')
    return mm

DB=json.loads((DEST/'Cases.json').read_text('utf8'))
REV=ROOT/'Reference/shared'
DATE='2026-12-15'
RULES='산업안전보건기준에 관한 규칙'
ACT='산업안전보건법'
HEADINGS={
 "3": "전도의 방지",
 "4": "작업장의 청결",
 "13": "안전난간의 구조 및 설치요건",
 "20": "출입의 금지 등",
 "22": "통로의 설치",
 "32": "보호구의 지급 등",
 "38": "사전조사 및 작업계획서의 작성 등",
 "39": "작업지휘자의 지정",
 "42": "추락의 방지",
 "43": "개구부 등의 방호 조치",
 "44": "안전대의 부착설비 등",
 "45": "지붕 위에서의 위험 방지",
 "46": "승강설비의 설치",
 "55": "작업발판의 최대적재하중",
 "87": "원동기·회전축 등의 위험 방지",
 "88": "기계의 동력차단장치",
 "91": "고장난 기계의 정비 등",
 "92": "정비 등의 작업 시의 운전정지 등",
 "93": "방호장치의 해체 금지",
 "103": "프레스 등의 위험 방지",
 "104": "금형조정작업의 위험 방지",
 "111": "운전의 정지",
 "146": "크레인 작업 시의 조치",
 "163": "와이어로프 등 달기구의 안전계수",
 "169": "꼬임이 끊어진 섬유로프 등의 사용금지",
 "172": "접촉의 방지",
 "186": "고소작업대 설치 등의 조치",
 "192": "비상정지장치",
 "230": "폭발위험이 있는 장소의 설정 및 관리",
 "232": "폭발 또는 화재 등의 예방",
 "236": "화재 위험이 있는 작업의 장소 등",
 "239": "위험물 등이 있는 장소에서 화기 등의 사용 금지",
 "240": "유류 등이 있는 배관이나 용기의 용접 등",
 "241": "화재위험작업 시의 준수사항",
 "242": "화기사용 금지",
 "243": "소화설비",
 "245": "화기사용 장소의 화재 방지",
 "257": "덮개 등의 접합부",
 "277": "사용 전의 점검 등",
 "278": "개조·수리 등",
 "299": "독성이 있는 물질의 누출 방지",
 "301": "전기 기계·기구 등의 충전부 방호",
 "302": "전기 기계·기구의 접지",
 "303": "전기 기계·기구의 적정설치 등",
 "304": "누전차단기에 의한 감전방지",
 "311": "폭발위험장소에서 사용하는 전기 기계·기구의 선정 등",
 "313": "배선 등의 절연피복 등",
 "315": "통로바닥에서의 전선 등 사용 금지",
 "318": "전기작업자의 제한",
 "319": "정전전로에서의 전기작업",
 "392": "하적단의 붕괴 등에 의한 위험방지",
 "393": "화물의 적재",
 "618": "정의",
 "619": "밀폐공간 작업 프로그램의 수립·시행",
 "620": "환기 등",
 "622": "출입의 금지",
 "623": "감시인의 배치 등",
 "625": "대피용 기구의 비치",
 "630": "불활성기체의 누출",
 "639": "사고 시의 대피 등",
 "640": "긴급 구조훈련",
 "641": "안전한 작업방법 등의 주지",
 "4의2": "분진의 흩날림 방지",
 "619의2": "산소 및 유해가스 농도의 측정 및 기록 등",
 "628의2": "이산화탄소를 사용하는 소화설비 및 소화용기에 대한 조치"
}
LIB={}
LAWROOT='https://www.law.go.kr/법령/'
ARCHIVE='https://www.data.go.kr/data/15163146/fileData.do'
CASES='https://portal.kosha.or.kr/archive/disaster-case/accident-case/acccase-industry/manufac-industry?bbsId=B2025022104002&pstNo='
def source(k,title,short,url,kind,org):
    assert k not in LIB
    LIB[k]=dict(title=title,short=short,url=url,kind=kind,org=org)
for name,caption in HEADINGS.items():
    art='제'+name.replace('의','조의')+('조' if '의' not in name else '')
    source(name,art+' '+caption,art,LAWROOT+RULES.replace(' ','')+'/'+art,'규칙',RULES)
source('R36','제36조 위험성평가의 실시','법 제36조',LAWROOT+ACT+'/제36조','법률',ACT)
source('Stop','제51조 급박한 위험이 있을 때 사업주의 작업중지와 대피 조치','법 제51조','https://www.law.go.kr/lsLinkCommonInfo.do?chrClsCd=010202&lsJoLnkSeq=1033349489','법률',ACT)
source('Leave','제52조 근로자의 작업중지·대피 권리와 보고 의무','법 제52조','https://www.law.go.kr/lsLinkCommonInfo.do?chrClsCd=010202&lsJoLnkSeq=1033349489','법률',ACT)
def kosha(k,name,short,url):
    source(k,name,short,url,'공단 자료','한국산업안전보건공단')
kosha('LOTO','LOTO 잠금장치·표지판 작업절차 바로알기','공단 LOTO','https://oshri.kosha.or.kr/kosha/business/patrol_b.do?articleNo=420916&attachNo=237837&mode=download#page=1')
kosha('Permit','보수·정비 시 안전작업허가 운영 매뉴얼','공단 작업허가','https://kosha.or.kr/kosha/data/screening_e.do?articleNo=234941&attachNo=112940&mode=download#page=1')
kosha('Vessel','화학설비 정비보수작업 안전보건관리 매뉴얼','공단 화학설비','https://kosha.or.kr/kosha/data/business/expertiseBusinessData.do?articleNo=234960&attachNo=112959&mode=download#page=15')
kosha('TMAH','세척제 TMAH 누출 사고사례 · KOSHA-MIA-202112','공단 TMAH','https://www.kosha.or.kr/kosha/business/screening_e.do?articleNo=419457&attachNo=236669&mode=download#page=3')
kosha('C12','누전된 분쇄기에 접촉하여 감전','공단 분쇄기','https://www.kosha.or.kr/kosha/data/machine.do?articleNo=269526&attachNo=144488&mode=download#page=2')
kosha('C16','태양광 설치 작업 중 지붕에서 추락','공단 지붕','https://oshri.kosha.or.kr/kosha/data/regionalCase.do?articleNo=409583&attachNo=230618&mode=download#page=1')
kosha('C22','고압세척기 누전으로 인한 감전','공단 세척기','https://oshri.kosha.or.kr/kosha/data/machine.do?articleNo=269483&attachNo=144445&mode=download#page=1')
kosha('C24','석탄 운반선의 이산화탄소 누출 질식 사례','공단 선박','https://www.kosha.or.kr/kosha/data/machine.do?articleNo=425887&attachNo=240633&mode=download#page=1')
def guideline(k,org,title,url):
    source(k,title,org+' 참고',url,'해외 기술 자료',org)
guideline('Truck','영국 HSE','보행자 보호와 차량 동선 분리','https://www.hse.gov.uk/workplacetransport/factsheets/pedestrians.htm')
guideline('Gas','미국 CSB','화기 작업 전후의 가스 측정과 확인','https://www.csb.gov/recommendations/hot-work/')
guideline('Hot','영국 HSE','설비 격리와 배출 확인 · HSG253','https://www.hse.gov.uk/pubns/priced/hsg253.pdf')
guideline('Dust','미국 OSHA','가연성 분진을 비산시키지 않는 청소 방법','https://www.osha.gov/sites/default/files/publications/OSHA3791.pdf#page=2')
guideline('Lift','영국 HSE','인양 작업 계획과 매달린 하물의 위험 관리','https://www.hse.gov.uk/work-equipment-machinery/planning-organising-lifting-operations.htm')
# The record index excludes the header. Compare the title, scenario description, date,
# activity and equipment by hand when updating this dated release. The row is not the API id.
CSV={1:36,3:76,7:10,8:44,9:100,10:1,11:28,14:49,15:24,17:19,18:43,19:226,20:645}
HASH='c33663ff811cc9571a318ff119632c51115f5af5de76c324d608402a3fd1eff5'
for num,i in CSV.items():
    c=DB['cases'][num-1]
    kosha('C'+str(num),f"산업재해 사례 · {c['caseTitle']} · 2026.09.03 CSV 자료 순번 {i}",'공단 예방대책',ARCHIVE)
def verify_release():
    path=ROOT/'Saved/FieldReview/kosha-20260903.csv'
    if not path.exists():return
    raw=path.read_bytes()
    assert hashlib.sha256(raw).hexdigest()==HASH
    lines=list(csv.reader(io.StringIO(raw.decode('cp949'))))
    norm=lambda s:re.sub('[^가-힣a-z0-9]','',s.lower())
    assert len(lines)==1137 and '예방' in lines[0][3]
    for n,index in CSV.items():
        assert norm(DB['cases'][n-1]['caseTitle'])==norm(lines[index][0]) and lines[index][3].strip()
    print('Checked 13 prevention records in 1,136 KOSHA records, exact CSV revision')
def note(ref,why):
    refs=ref.split()
    assert refs and all(k in LIB for k in refs),refs
    return dict(why=why,refs=refs,cite=' · '.join(LIB[k]['short'] for k in refs))
def a(need,ref,title,why):
    return dict(label=title,needs=need,**note(ref,why))
def v(ref,title,why):
    return a(0,ref,title,why)
# Each verified item contains scene-specific assumptions, the target hazard, and
# executable prerequisites. Display order is independent of the permitted answer order.
BOOK={}
def scene(i,statement,context,signoff,*fixes,helper=None,alt=None):
    assert i not in BOOK
    BOOK[i]=dict(speech=statement,scope=context,close=signoff,actions=fixes,assistant=helper,alternative=alt)
scene(1,'정지는 눌렀어요. 금형에 낀 조각만 빼면 끝날 것 같은데요.',
      '슬라이드가 멈춘 채 스크랩이 걸렸다. 공단의 해당 사고 예방대책은 잠금과 표지를 함께 제시한다. 두 조치 사이의 순서는 자유다.',
      v('C1 92 LOTO','슬라이드 지지·잔류 에너지·전용 수공구 확인','전기를 끊어도 중력과 축적된 힘은 남을 수 있다. 담당자가 기계적 지지와 접근 방지까지 확인한다.'),
      a(0,'92 LOTO C1','정비 담당자에게 프레스 정지·동력 차단 요청','정지 버튼을 누른 뒤에도 작동 에너지가 남을 수 있다. 청소나 정비에 앞서 동력원을 분리한다.'),
      a(1,'92 C1 LOTO','차단장치 잠금과 열쇠 관리 확인','다른 사람이 설비를 켤 수 없도록 차단 상태를 유지한다.'),
      a(1,'92 C1 LOTO','차단 지점에 정비 중 표지 부착','표지는 작업자와 정비 사실을 알린다. 이 사고의 공단 예방대책은 잠금도 함께 요구한다.'))
scene(2,'뒤쪽 풀리에 철근 조각이 끼었어요. 속도만 줄여 놓았습니다.',
      '건설폐기물 선별 벨트에서 풀리 덮개가 빠져 있다. 복구 전에 권한 있는 담당자가 정지와 무동력 상태를 확인한다.',
      v('87 92 93','벨트·풀리 정지 및 방호장치 기능 확인','덮개가 원래 기능을 회복하고 작업자가 위험 범위에서 벗어났는지 확인한다.'),
      a(0,'92','컨베이어 운전 정지','저속 운전 중에도 회전 부품과 벨트 사이로 손이나 옷이 말려 들어갈 수 있다.'),
      a(1,'92 LOTO','전원 격리·재가동 방지와 잔류 운동 확인','운전을 멈춘 뒤 다시 켜지거나 관성으로 움직일 수 있어 복구 전에 격리 상태를 확인한다.'),
      a(3,'87 93','풀리 물림점의 방호덮개 복구 요청','작업자가 회전부에 닿지 않도록 분리된 덮개와 고정 상태를 복구한다.'))
scene(3,'상자를 들면 앞이 잘 안 보여요. 보행로 선도 여기서 끊겨요.',
      '지게차와 보행자 경로가 포개진 피킹 구역이다. 유도자를 두는 방식 대신 통로 표시와 물리적 분리를 택한 현장이다.',
      v('22 172 C3','통로 확보·시야·교차 지점 확인','통로가 이어지고 적재물에 시야가 가려지지 않도록 운반 방법까지 살핀다.'),
      a(0,'22 C3','보행 통로 구획선 복구','희미해진 구획선을 복원해 보행자가 지정 통로를 식별할 수 있도록 한다.'),
      a(0,'172 Truck','안전펜스로 차량·보행 동선 분리','표시만으로 진입을 차단할 수 없다. 이 구간에서는 분리 울타리로 위험 구역 접근을 막는다.'))
scene(4,'발판 끝이 흔들려요. 점검하면서 이 판을 들어낼 생각이었어요.',
      '약 2.1m 높이의 점검 데크 단부다. 판을 들어내는 상황은 교육용 설정이다. 시공팀의 작업 중 추락 방호는 별도 확보한다.',
      v('43 44 32','단부 방호·발판 지지·부착설비 점검','임시 통로만 놓으면 단부의 추락 위험이 남는다. 안전난간과 부착설비까지 확인한다.'),
      a(0,'43 22 42','점검 통로의 견고한 발판·단부 방호 복구 요청','들린 판과 데크 끝의 틈으로 추락하지 않도록 통로를 지지하고 열린 가장자리를 보호한다.'),
      a(0,'32 44','안전대와 견고한 부착설비 연결 확인','이 작업점에는 추락 위험이 남는다. 탈거 예정인 판과 분리된 지지점과 연결 상태를 확인한다.'))
scene(5,'배관 위로 가로질러 가면 빠르지만 발을 디딜 곳이 없어요.',
      '배관 사이의 추락 위험이 있는 개구부다. 이곳은 덮개 방식으로 보호하고 작업자는 따로 마련한 안전 통로로 이동한다.',
      v('43 22','덮개 지지·고정, 식별 표시와 우회로 확인','덮개가 밀리거나 뒤집히지 않고 어두운 곳에서도 개구부임을 식별할 수 있어야 한다.'),
      a(0,'43','하중을 견디는 개구부 덮개 설치·고정 요청','통행 중 덮개가 빠지면 추락할 수 있다. 충분한 지지 강도와 이탈 방지 조치를 확보한다.'),
      a(0,'43','어두운 곳에서도 보이게 개구부 표시','덮개 아래 공간을 알아볼 수 있어야 한다. 표지만으로 열린 구멍을 보호할 수는 없다.'))
scene(6,'조명은 양손으로 고정해야 해요. 지금 위치에서는 옆으로 손을 뻗어야 하고요.',
      '천장 2.4m 창고의 조명 설치 작업이다. 안정적인 발판을 설치할 수 있는 곳으로 설정했다. 이동식 사다리의 예외 조건을 일반화하지 않는다.',
      v('42 318 319','발판 안정성과 전기 담당자의 회로 격리 확인','전도와 감전은 별개다. 안전한 작업면과 함께 전기작업 전 회로의 안전 상태도 담당자가 확인한다.'),
      a(0,'42','안정된 작업발판 설치와 전도 방지 확인','양손을 써야 하는 점에서 옆으로 몸을 내밀지 않고 작업할 수 있는 지지면을 마련한다.'),
      alt=a(0,'42','현재 사다리를 적합한 작업발판으로 대체','작업 높이와 자세에 맞는 발판으로 바꿔 동일한 안전 상태를 확보한다.'))
scene(7,'접착제를 닦으려는데 바로 옆 칸에서 용접이 진행 중이에요.',
      '희석제를 사용하는 폴딩도어 보수 구역과 용접 구역이 맞닿았다. 양쪽 작업을 중지하고 사람을 물린 상태로 조치한다.',
      v('236 239 241 C7','잔류 용제·환기·화기작업 분리와 승인 확인','차단막으로 인화성 증기를 제거할 수 없다. 작업공간 분리와 잔류 위험을 확인하기 전에는 재개할 수 없다.'),
      a(0,'236 239 C7','희석제·오염된 천 격리와 작업공간 분리 요청','용기와 오염물에서 나온 인화성 증기가 주변의 점화원과 만날 수 있다.'),
      a(0,'241 C7','용접 불티 비산 방지 차단막 설치 요청','인접 작업 구역으로 불티가 날리는 경로를 차단한다. 용제 취급과 화기작업 분리는 별도로 유지한다.'))
scene(8,'용기에 약액을 채우던 중 연결부 밖에 액체 방울이 보였어요.',
      '급성 독성물질에 해당하는 TMAH 약액 충전 설비를 가정한다. 누출 의심 시 접근하지 않고 교육받은 대응팀에 조치를 요청한다.',
      v('299 C8 TMAH','담당자 누설 시험·연동장치와 보호구 확인','보수 후 연결부가 새지 않는지, 충전실 문을 열었을 때 충전이 차단되는지와 약액에 적합한 전신 보호구를 확인한다.'),
      a(0,'C8 91 92','충전 설비 정지·사용 금지 요청','누출이 의심되는 상태로 계속 충전하면 노출 범위가 커진다. 설비 담당자가 안전한 위치에서 정지시킨다.'),
      a(65,'C8 299','비산 차폐문과 충전 연동장치 복구 요청','사람과 약액을 분리하고 문이 열린 상태에서 오작동으로 충전되는 상황을 막는다.'),
      a(65,'299 91 277','결함 연결부 교체·밀폐 상태 점검 요청','차폐문이 있어도 누출 원인은 남는다. 보수 후 연결부와 사용 전 점검 결과를 확인한다.'),
      helper=a(1,'92 LOTO Hot','전문팀에 약액 공급 격리·잔압 처리 확인 요청','충전 정지와 배관의 안전한 무압 상태는 다르다. 잔류 약액이 분출될 위험을 먼저 통제한다.'))
scene(9,'문이 열려 있고 바닥에 액체가 흘렀어요. 전기가 끊겼는지는 모르겠어요.',
      '공단 자료는 누유된 절연유, 기존 게임은 바닥 물기를 다룬다. 이 장면에서는 젖은 바닥과 노출된 전기설비를 함께 다룬다. 관계자 외 접근 금지.',
      v('301 318 319 C9','전기 담당자 격리 기록·접근 통제·보호구 확인','바닥 정리나 문 잠금만으로 정전 상태를 입증할 수 없다. 담당자가 감전 방지 조치와 작업 범위를 확인한다.'),
      a(64,'301 318','담당자에게 분전반 방호문 복구·출입 제한 요청','작업 동선에서 노출된 전기부에 접촉하지 않도록 방호하고 출입을 관리한다.'),
      a(64,'3 303 319','누수 원인 조치·바닥 물기 제거 요청','젖은 바닥은 미끄럼과 감전 위험을 키운다. 전기 담당자의 안전 확인 없이 치우러 들어가지 않는다.'),
      helper=a(0,'318 319 C9','유자격자에게 정전·잠금·표지·무전압 확인 요청','개방된 설비 주위에서 작업하기 전에 담당자가 전원을 파악하고 재투입과 잔류 전압 위험을 통제한다.'))
scene(10,'며칠 전부터 위쪽 포대가 통로 쪽으로 더 튀어나온 것 같아요.',
      '저장 중 포대 변형으로 무게중심이 치우친 상태다. 재배치는 위험 반경을 통제한 후 장비를 갖춘 담당자가 수행한다.',
      v('392 393 C10','받침 지지력과 쏠림·붕괴 방지 확인','포대가 변형돼도 하중이 안전하게 지지되는지, 떨어지거나 무너질 가능성이 없는지 재확인한다.'),
      a(0,'393 392 C10','장비 담당자에게 불안정한 상단 하역·재적재 요청','한쪽으로 쏠린 상부 하중을 낮추고 지지면을 확보한다. 안전한 높이는 적재 조건에 따라 다르다.'))
scene(11,'겉은 빈 드럼인데 안에 어떤 세척제를 썼는지 기록을 못 봤어요.',
      '희석제 사용 이력이 있는 용기다. 용단 작업은 중단된 상태로 유지한다. 세정과 측정은 전문팀의 작업 결과를 확인하는 과제다.',
      v('240 241 C11 Gas','용기 이력·측정 기록·화기작업 허가 확인','잔류물과 증기, 작업 중 재유입 가능성을 검토한다. 측정값 하나로 화기작업을 허용하지 않는다.'),
      a(0,'239 240 C11','용접기 정지·화기 및 점화원 통제 요청','용기 안에 남은 인화성 증기에 불이 붙지 않도록 점화원을 먼저 통제한다.'),
      a(1,'240 C11','드럼통 이력 확인·잔류물 및 유증기 제거 요청','빈 용기에도 폭발성 분위기가 형성될 수 있다. 이력에 맞는 잔류물 처리 결과가 필요하다.'),
      a(3,'240 241 Gas','세정 후 가연성 가스 측정 결과·감시 계획 확인','세정했다는 사실만으로 내부 대기가 안전하다고 볼 수 없다. 작업 전과 작업 중 확인 계획을 검토한다.'))
scene(12,'분쇄기 전원선 피복이 벗겨졌어요. 외함 접지도 확인이 안 됩니다.',
      '공단 사고의 핵심은 손상된 전원선과 미접지다. 게임의 분쇄기는 저압 전기기기를 쓰는 습윤 구역에 배치해 제304조 적용 조건도 명시했다.',
      v('302 304 313 C12','외함 접지·절연·누전차단기 기능과 배선 경로 확인','접지와 차단기는 각각 다른 역할을 한다. 외함 접지를 확인하고 마찰이 반복되는 경로도 고친다.'),
      a(0,'111 318 319','분쇄기 정지·전기 담당자 격리와 검전 요청','손상된 전원선이 외함과 닿을 수 있다. 유자격자가 정전 상태를 확인하기 전에는 접근하지 않는다.'),
      a(1,'313 318 C12','손상된 전원선 교체와 절연 복구 요청','도체가 노출되면 금속 외함으로 누전될 수 있어 손상 원인과 절연 상태를 함께 바로잡는다.'),
      a(1,'302 304 C12','금속 외함 접지와 감전방지용 누전차단기 확보','누전될 때 외함 접촉으로 인한 감전 위험을 줄인다. 이 장면은 습윤 저압 작업장이다.'))
scene(13,'배관 안쪽을 내시경으로 검사하려는데 아르곤 호스가 아직 연결돼 있어요.',
      '작업자가 들어가는 대구경 배관을 불활성기체 유입 위험이 있는 밀폐공간으로 설정했다. 내부 진입 없이 외부에서 확인한다.',
      v('619 619의2 620 623 625','측정 기록·외부 감시·구조 장비와 비상계획 확인','측정 담당자와 감시인이 지정되고 구조 준비가 끝나야 한다. 작업 중에도 유입과 공기 상태 변화를 관리한다.'),
      a(0,'630 619','아르곤 유입 차단·잠금 및 임의 개방 금지 표시','공급이 계속되면 배관 안의 산소가 밀려난다. 공급원과 작업 구간을 분리해 재유입도 막는다.'),
      a(0,'620 619','외부에서 강제 환기와 환기 유지 요청','공급이 차단돼도 내부에 불활성기체가 남을 수 있다. 작업 전과 작업 중 공기 상태를 관리한다.'),
      a(3,'619의2 623 625','진입 전 최종 대기 평가·감시인과 구조계획 확인','격리와 환기 조치 후 산소·유해가스 상태를 다시 확인한다. 초기 측정과 감시인 준비는 미리 할 수 있다.'))
scene(14,'선반에 물려 있는 부품 표면을 긴 사포로 마무리하려고 했어요.',
      '회전 가공물에 손으로 사포를 감는 작업을 중지한다. 전용 연마 설비로 이관하는 방법은 해당 공단 사고의 예방대책에서 가져왔다.',
      v('92 C14','회전 정지·재기동 방지·전용 연마 설비 확인','사포나 장갑 끝이 회전물에 닿지 않도록 작업방법을 바꾸고 기계 접근 시 격리를 유지한다.'),
      a(0,'92 LOTO','선반 정지·주동력 차단 요청','회전하는 척과 공작물은 사포를 감아 손을 끌어들일 수 있다.'),
      a(1,'92 LOTO','주전원 잠금과 재기동 방지 확인','정지 후 부품을 이관할 때 조작 실수로 다시 돌지 않도록 한다.'),
      a(0,'C14','손 사포 작업을 전용 연마 설비로 변경 계획','손을 회전 가공물에 가까이 대지 않는 전용 공정을 지정한다. 계획은 미리 정할 수 있어도 부품 이관은 격리 후에 한다.'))
scene(15,'표면의 찌꺼기가 보여서 롤러를 돌리면서 천으로 닦으려 했어요.',
      '식품 공정의 압연 롤러를 정지시켜 청소하는 방식이다. 해당 사고에서 공단이 제시한 정지·잠금·물림점 가드를 적용한다.',
      v('92 93 C15','잔류 회전 정지·가드 기능·청소 방법 확인','천 끝이 회전부로 빨려 들어가지 않도록 청소 방법과 가드 기능을 함께 확인한다.'),
      a(0,'92 C15','롤러 운전 정지·동력 차단 요청','롤러가 계속 돌면 손에 든 천을 순식간에 끌어들일 수 있다.'),
      a(1,'92 C15 LOTO','차단장치 잠금과 잔류 운동 정지 확인','청소 중 다시 작동하거나 관성으로 회전하는 위험을 통제한다.'),
      a(3,'C15 93','롤러 물림점 방호덮개 복구 요청','롤러 사이로 손이 끌려가는 경로의 가드를 복구한다. 담당자가 무동력 상태를 확인한 뒤 작업한다.'))
scene(16,'자재를 옮기려는데 지붕과 채광창 경계가 잘 보이지 않아요.',
      '축사 지붕의 취약한 채광창과 추락 위험이 있는 운반 경로다. 설비 보완은 별도 추락 방호를 갖춘 시공팀이 맡는다.',
      v('45 44 C16','채광창 덮개·가장자리 방호·부착설비 확인','안전대가 있어도 지붕 자체의 추락 방호는 필요하다. 약한 면과 지붕 단부를 모두 확인한다.'),
      a(0,'45 22 C16','운반 발판·채광창 덮개와 가장자리 방호 요청','약한 채광창이 깨져 추락할 수 있어 하중을 지지하는 이동 경로와 견고한 덮개를 확보한다.'),
      a(0,'32 44 C16','안전대 부착설비 점검과 연결 확인','추락 위험이 남는 지점에서 사용할 부착설비와 안전대를 작업 전에 확인한다.'))
scene(17,'인양 중인 작업대가 흔들려요. 줄걸이에는 마모 흔적도 보여요.',
      '즉시 인양을 중지하고 먼저 낙하 범위를 비운다. 임시 통제 중 전문팀이 하중을 안정화한다. 섬유로프라는 재질만으로 부적합하다고 판정하지 않는다.',
      v('146 163 169 C17','줄걸이 정격과 손상·무게중심·하부 통제 확인','줄걸이가 하중에 맞아도 인양물 아래에 사람이 있으면 낙하 위험이 남는다. 이동 경로까지 확인한다.'),
      a(64,'163 169 C17','마모된 줄걸이를 적합한 정격의 용구로 교체 요청','하중이 걸린 동안 줄걸이에 손대면 작업대가 떨어질 수 있다. 하중이 지지된 뒤 손상된 용구를 교체한다.'),
      a(0,'146 C17','인양 경로 하부의 출입 통제 구역 확보','접근 금지를 먼저 유지한다. 펜스는 낙하 범위 밖에서 설치해 다음 인양 때도 통제가 이어지게 한다.'),
      helper=a(0,'146 C17 Lift','운전 담당자에게 인양물 안전한 안착·지지 요청','위험 구역을 먼저 비운 다음 인양팀이 하중을 안정시킨다. 하중을 매단 채 줄걸이를 교체하지 않는다.'))
scene(18,'새 코일을 올렸는데 코일카 받침이 기울고 있어요.',
      '코일카가 정지하고 전도 반경을 비운 상태다. 중량물 취급계획에 따라 전문팀이 먼저 하중을 안전하게 확보한다. 표지만으로 통제하지 않는다.',
      v('38 39 91 C18','중량물 작업계획·지휘자·지지대와 접근 통제 확인','하중 특성에 맞는 취급 방법과 지휘자를 정하고 결함을 해소한 뒤에만 다음 이송을 검토한다.'),
      a(0,'3 91 C18','코일 지지와 전도 방지 장치 복구 요청','코일이 굴러가거나 쓰러지지 않도록 지지한다. 손상된 장치를 그대로 쓰지 않는다.'),
      a(0,'3 38 C18','코일 이동·전도 구역 표시와 출입 통제','작업계획에 따라 전도 반경에 사람이 들어오지 못하도록 구역을 나누고 실제로 통제한다.'))
scene(19,'품종을 바꿔야 해요. 사일로에 남은 분말은 압축공기로 불면 될까요?',
      '가연성 분진의 폭발 위험이 있는 사일로 외부 점검이다. 내부에 들어가지 않는다. 작업허가는 화학설비 정비 허가 절차를 적용하는 현장의 확인 항목이다.',
      v('230 311 C19 Permit','배기·점화원 관리와 적합한 장비·허가 범위 확인','분진이 비산하고 쌓이는 곳의 환기와 조명 등 전기설비를 확인한다. 내부 진입에는 별도 평가가 필요하다.'),
      a(0,'92 239 C19','설비 정지·에너지 격리와 점화원 통제 요청','회전 설비와 점화원이 분진에 영향을 주지 않도록 통제하고 필요한 배기 기능은 확보한다.'),
      a(0,'311 C19 Dust','분진 비산을 줄이는 적합한 방폭 집진 장비 선정','분진을 날리면 폭발성 분위기가 생길 수 있다. 위험 구역과 분진 특성에 맞는 장비를 선정한다.'),
      a(3,'R36 230 Permit','위험성평가와 청소 전 안전작업허가 조건 최종 확인','위험성평가는 작업계획 단계에서 시작한다. 여기서는 격리·환기와 장비 선정이 계획을 충족했는지 마지막으로 대조한다.'))
scene(20,'난로 불이 약해져서 남은 희석제 통을 가져왔어요.',
      '목재 분진과 인화성 액체가 있어 화기를 제한하는 연마실이다. 신너 주입과 난방기 사용을 중지하고 접근을 통제했다.',
      v('239 243 245 C20','연료 관리·열원 통제·소화설비 확인','노출 화기에서 인화성 물질을 분리하고 소화설비와 재발 방지책을 확인한다. 장비 교체만으로 위험이 없어지지 않는다.'),
      a(0,'239 242 C20','희석제 격리·난방 연료로 사용 금지','인화성 용제가 남은 불꽃이나 고온부에 닿지 않도록 지정된 보관 구역으로 분리한다.'),
      a(0,'239 242 245 C20','난로 사용 금지·안전콘과 울타리 설치','이 구역에서는 난로 사용을 중지하고 대체 난방을 검토한다. 이 실습에서는 안전콘으로 위치를 표시한 뒤 울타리를 별도로 설치해 접근을 막는다.'))
scene(21,'용접기 스위치는 껐어요. 이제 입력 쪽 선을 분리해도 될까요?',
      '이전할 용접기의 1차측 전기작업이다. 유자격자만 작업한다. 정전전로의 법정 절차를 게임에서 세 묶음으로 표시한다.',
      v('318 319','유자격자 정전 기록과 해당하는 추가 보호조치 확인','해당 설비의 잔류전하, 유도전압·역송전 위험에 대한 조치를 확인한다. 단자 분리나 재통전은 게임의 대상이 아니다.'),
      a(0,'318 319','유자격자에게 모든 공급원 확인과 1차측 차단 요청','본체 스위치만 꺼도 입력 단자는 충전돼 있을 수 있다. 담당자가 공급원을 파악하고 전로를 차단·확인한다.'),
      a(1,'319','차단점 잠금·꼬리표와 필요한 잔류전하 처리 확인','정전전로 작업 시에는 차단 후 재투입을 막고 남은 전기 에너지의 위험을 통제해야 한다.'),
      a(3,'318 319','담당자의 작업 대상 무전압 검전 결과 확인','다른 회로를 잘못 차단했을 수 있다. 차단·잠금과 필요한 잔류전하 처리 뒤 대상 기기의 상태를 확인한다.'))
scene(22,'팥앙금 교반기를 씻다가 세척건을 잡을 때 이상한 느낌이 들었어요.',
      '젖은 조림실의 이동식 저압 세척기다. 세척기와 교반기의 안전 상태를 분리해 확인하며 감전 우려가 있는 설비에 직접 접근하지 않는다.',
      v('302 304 313 C22','절연·외함 접지·누전차단기 동작 시험과 배선 확인','케이블 수리만으로 감전 보호장치가 갖춰지지는 않는다. 유자격자가 설비와 회로의 기능을 확인한다.'),
      a(0,'318 319 91','세척 중지·전기 담당자에게 격리와 검전 요청','세척건과 주변 금속부를 통해 전류가 흐를 수 있어 전기 에너지를 통제하고 확인한다.'),
      a(1,'313 91 C22','세척기 결함·손상 전선 수리 및 절연 확인','피복이나 내부 절연이 손상되면 세척건까지 누전될 수 있다. 사용 전에 결함을 해소한다.'),
      a(1,'302 304 C22','외함 접지·감전방지용 누전차단기 확보','습윤한 작업장에서 사용되는 해당 세척기의 접지와 회로 보호를 각각 확보한다. 최종 동작 시험은 수리 후 확인한다.'))
scene(23,'탑 하부 연결부를 풀어야 하는데 배출 기록이 비어 있어요.',
      '도장 배기처리용 활성탄탑의 고온 응축수를 가정한 정비 준비 단계다. 안전한 배출 경로와 작업 허가 기준은 해당 설비의 정비 절차와 책임자가 정한다.',
      v('92 278 Hot Permit','격리·배출 기록과 온도·압력·작업허가 범위 확인','밸브를 닫은 것만으로 내부가 비었다고 판단할 수 없다. 담당자 확인 전까지 분해는 금지한다.'),
      a(0,'92 278 LOTO Hot','유입원 격리·재유입 방지 확인 요청','응축수나 증기가 다시 들어올 수 있는 경로를 담당자가 격리하고 유지한다.'),
      a(1,'92 278 Hot','전문팀의 응축수 처리·냉각·잔압 해소 확인','격리 후에도 고온 액체와 압력이 남을 수 있다. 담당자가 정해진 경로로 처리한 결과를 확인한다.'),
      a(3,'278 Hot Permit','분해 전 온도·무압 상태와 허가 조건 최종 확인','배출 과정과 분해 가능한 상태는 구분된다. 담당자가 실제 잔류 위험과 작업 범위를 확인하기 전에는 열지 않는다.'))
scene(24,'용기 호스를 바꾸려는데 용기실 출입과 안전핀 점검 기록이 없어요.',
      '접안한 석탄 운반선의 호스 교체 정비다. 단순 육안점검이 아니다. 이 훈련은 밀폐공간 관리 대상인 용기실로 설정한다. 안전 확인 전에는 밖에서 조치한다.',
      v('628의2 619의2 623 625 C24','출입자 지정·기록, 교육·호흡보호·비상대응 확인','교체 작업에 필요한 공기호흡기 또는 송기마스크 착용과 교육, 외부 감시, 대피·구조 준비를 확인한다. 선박의 실제 적용 기준은 별도로 확인한다.'),
      a(0,'628의2 C24','설비 작동 격리·기동장치와 용기 안전핀·금지 표시 확인','호스 교체 중 이산화탄소가 방출되지 않도록 담당자가 작동을 차단한다. 공단 사고대책에서 용기에 맞는 안전핀도 짚었다.'),
      a(0,'628의2 620','외부에서 용기실 강제 환기와 유지 요청','이산화탄소가 쌓이면 질식 위험이 있다. 출입 전에 적정 공기 상태를 확보하고 유지한다.'),
      a(3,'619의2 623 628의2 C24','출입 전 최종 산소·CO₂ 평가와 외부 감시 확인','출입 승인용 측정은 조치 후의 공기 상태를 확인한다. 초기 측정과 감시 준비는 미리 한다. 산소 수치만으로 CO₂ 위험을 배제할 수 없다.'))

def build():
    verify_release()
    db=copy.deepcopy(DB)
    # Per-case minimum. cycles are retained only to read old checkpoints.
    db['pass']=6
    db['examSize']=5
    raw=sorted(json.loads((REV/'reviewed_cases.json').read_text('utf8'))['cases'],key=lambda x:x['scenario'])
    db.update(version=2,reviewed=DATE,rulesEdition='2026. 3. 2. 시행본',library=LIB,
        note='교육용 상황판단 훈련입니다. 조치는 담당자에게 요청하고 이행 결과를 확인합니다. 게임 점수와 인계 절차는 훈련 규칙이며 실제 작업을 허가하지 않습니다.',
        caseRelease={'source':ARCHIVE,'date':'2026-09-03','sha256':HASH,'records':1136})
    db['stop'].update(note('Stop Leave','산업재해가 임박하면 사업주는 즉시 작업을 중지시키고 근로자를 대피시켜야 한다. 근로자는 스스로 작업을 멈추고 대피할 수 있으며, 이때 지체 없이 관리감독자 등에게 보고한다.'))
    db['verify'].update(note('Leave','작업자가 확인한 위험을 보고하고 담당자의 조치 기록과 대조한다. 게임에서 반장에게 인계하는 동작은 훈련 절차다.'))
    checked=perms=seq=0
    for num,c in enumerate(db['cases'],1):
        b=BOOK[num]
        ident=raw[num-1]
        assert c['reference']==ident['id'] and c['caseTitle']==ident['title'] and c['id']==ident['scenario']
        assert len(c['fixes'])==len(b['actions'])
        c.update(speech=b['speech'],scope=b['scope'],close=b['close'],caseURL=CASES+c['reference'],caseDate=ident['retrievedAt'],
                 csvRow=CSV.get(num,0),caseSources=['C'+str(num)] if 'C'+str(num) in LIB else [],
                 primaryArticle=next((LIB[key]['short'] for q in [*b['actions'],b['close']] for key in q['refs'] if LIB[key]['kind']=='규칙'),None))
        assert c['primaryArticle']
        c['verify']=b['close']['label']
        c['originalOrdered']=c.pop('ordered')
        # Only these masks govern dependencies. Never infer an order from an array position.
        c['fullMask']=(1<<len(c['fixes']))-1+(64 if c['helper'] else 0)
        for j,(fix,d) in enumerate(zip(c['fixes'],b['actions'])):
            fix.update(d,bit=1<<j)
            if fix['other']:
                assert len(fix['other'])==1 and num==6
                fix['other'][0].update(b['alternative'],bit=1<<j)
        if c['helper']:
            assert len(c['helper'])==1
            c['helper'][0].update(b['assistant'],bit=64)
        steps=c['fixes']+c['helper']
        c['referenceList']=list(dict.fromkeys([s for d in [*steps,b["close"]] for s in d['refs']]))
        opts={o['action']:o['label'] for f in c['fixes'] for o in [f]+f['other']}
        for choice in c['choices']:
            code=choice['action']
            if code in opts:choice['label']=opts[code]
            elif code=='not_hazard':choice['label']='위험이 없다고 판단하고 작업 재개'
            elif code=='tag':choice['label']='주의 표지만 붙이고 점검 종료'
            elif code=='power_off' and num==9:choice['label']='담당자 확인 없이 직접 분전반 조작'
            elif code=='install' and num==1:choice['label']='전원 확인 없이 방호장치만 추가'
            elif code=='remove' and num==2:choice['label']='주변 정리만 하고 벨트 계속 운전'
            else:assert code=='instruct_worker',(num,code)
        if num==12:
            # A fixture constraint, not a claim about the historical incident.
            c['records'][2]['label']='습윤한 저압 구역의 분쇄기에 외함 접지와 감전방지용 누전차단기가 없음'
        if num==8:c['records'][2]['label']='충전실 차폐문이 열려 있는데도 충전이 멈추지 않음'
        if num==21:c['records'][1]['label']='전원 차단점에 재투입 방지 잠금과 꼬리표가 없음'
        if num==24:c['records'][0]['label']='정비 격리·기동장치와 용기 안전핀·임의 조작 금지 표시가 미확인'
        if num==16:c['records'][0]['label']='채광창 덮개와 운반 발판, 단부 방호가 없어 추락할 위험이 있음'
        if num==1:c['records'][2]['label']='슬라이드 안전 지지 확인 없이 금형 사이 스크랩을 제거하려 함'
        if num==13:c['records'][0]['label']='내부 검사 배관에 아르곤이 유입되고 있고 재유입 방지 조치가 없음'
        # Preserve original reason questions except where a new condition needs a more specific explanation.
        changes={
          (8,1):'고장 난 충전 설비에서 약액이 더 새어 나와 노출되는 것을 막기 위해서다.',
          (12,1):'수리 중 손상된 전선이나 외함을 통해 감전되는 것을 막기 위해서다.',
          (12,4):'외함 접촉에 따른 감전 위험을 줄이고 누전 시 전로를 차단하기 위해서다.',
          (21,1):'용접기 본체 스위치를 꺼도 입력 단자에 전압이 남을 수 있기 때문이다.',
          (24,4):'출입 전 산소와 이산화탄소 상태를 확인하고 이상 시 외부에서 대응하기 위해서다.'}
        for f in steps:
            reason=f['reason']
            key=num,f['bit']
            if key in changes:reason['options'][reason['index']]=changes[key]
            assert f['needs']&~c['fullMask']==0 and not f['needs']&f['bit'] and len(reason['options'])==3
            assert any(LIB[z]['kind'] in ('규칙','법률','공단 자료') for z in f['refs'])
        # Enumerate all linear extensions and verify that independent steps really commute.
        ok=[];bad=0
        for route in itertools.permutations(steps):
            m=0
            for f in route:
                if f['needs']&m != f['needs']:break
                m|=f['bit']
            if m==c['fullMask']:ok.append([f['bit'] for f in route])
            else:bad+=1
        assert ok and len(ok)+bad>0
        assert all(any(x['action']==o for x in c['choices']) for o in opts.keys())
        for f in steps:
            for t in steps:
                if f==t or (f['needs']&t['bit']) or (t['needs']&f['bit']):continue
                # No transitive edge is implicit in source order.
                if any(q.index(f['bit'])<q.index(t['bit']) for q in ok):
                    assert any(q.index(f['bit'])>q.index(t['bit']) for q in ok),(num,f,t)
        c['routes']=ok
        c['ordered']=bad!=0
        c['explanation']=' · '.join(f['label'] for f in steps)
        c['conclusion']='지정한 조치와 담당자 확인이 기록되었습니다. 작업 재개 여부는 별도 절차에 따릅니다.'
        checked+=len(steps)
        perms+=len(ok)+bad;seq+=len(ok)
    assert len(db['cases'])==len(BOOK)==24 and len(raw)==24
    assert len(db['cases'][0]['routes'])==2 and db['cases'][20]['routes']==[[1,2,4]]
    assert len(db['cases'][23]['routes'])==2
    db['validation']=dict(actions=checked,handovers=len(BOOK),orders=perms,accepted=seq,alternatives=1)
    db['tripMm']=trip_lengths()
    (DEST/'Training.json').write_text(json.dumps(db,ensure_ascii=False,indent=1)+'\n','utf8')
    print(db['validation'])
    return db
if __name__=='__main__':build()
