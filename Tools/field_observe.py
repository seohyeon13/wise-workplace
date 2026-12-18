"""Authored cuts for observing the real production clocks.
Each cut refers to an existing physical camera in the same district.
Manual view slots keep the same position regardless of worker phase.
"""
# Floor, shot suffixes, Korean captions, seconds at which to cut to each view.
VIEWS={
'AS-07':('A1','· close wide','조립대 나사·비트 조립라인',(0,2.32,9.25)),
'IN-18':('A1','· l read','입고대 라벨·리더기 수량확인',(0,2.38,7.81)),
'AC-23':('A1','wide · close','배기반 작업자 계기판',(0,2.65,7.3)),
'QC-14':('B2','· read pen','외경검사 측정자 검사표',(0,2.78,7.57)),
'PI-13':('B2','wide reel lens close','배관검사 케이블릴 관내주행 조작반',(0,2.01,4.21,8.39)),
'WD-20':('B2','· read pen','검사대 목재두께 점검표',(0,2.78,7.57)),
'LB-03':('B2','wide pad read','출하라인 상자라벨 출고확인',(0,1.91,6.78)),
'QS-02':('F1','· pan front','금속시료 계량판 기록화면',(0,2.71,6.97)),
'SC-04':('F1','wide drive close','선별기 구동부 진동계',(0,2.19,6.23)),
'FL-12':('F1','tank pan front chips board','분리조 수지계량 측정기록 배출구 절단면',(0,2.77,7.38,10.24,12.13)),
'VI-11':('F1','wide drum head close','검사대 용기회전 촬영부 검사기록',(0,2.03,6.27,9.03)),
'RC-10':('F2','· pan front','입고검사 곡물계량 입고기록',(0,2.43,7.12)),
'RM-15':('F2','wide rolls close','압연실 공급부 운전반',(0,2.22,7.56)),
'KQ-22':('F2','wide kettle close','조림실 교반조 계측반',(0,2.63,7.72)),
'PK-22':('F2','· fill lid out','포장기 충전노즐 상부밀봉 이송대',(0,1.46,4.18,7.24)),
'PV-16':('F2','supply · l read','보관위치 입고대 품번대조 수량입력',(0,2.21,5.16,7.91)),
'PC-05':('F3','wide filter close','순환계통 여과부 유량·차압',(0,2.31,6.08)),
'PB-19':('F3','· pan front','분말시료 계량판 계량기록',(0,2.48,7.13)),
'PL-08':('F3','bay drive close','충전실 공급펌프 감시반',(0,2.13,6.51)),
'TH-09':('F3','hall camera ·','전기실 열화상 작업자',(0,2.12,9.26)),
'MK-31':('Y1','floor ink head','강판이송 문자마킹 헤드이동',(0,2.31,7.39)),
'UT-04':('Y1','wide rolls close','배관검사 회전롤러 검사기록',(0,2.58,8.37)),
'FL-72':('Y1','wide end close','맞춤작업 접합면 간격대조',(0,3.18,9.22)),
'SP-12':('Y1','wide end close','배관가공 가공헤드 조작반',(0,2.51,9.93)),
'IN-06':('Y1','· l read','입고대 자재확인 수량입력',(0,2.4,7.98)),
'QC-18':('Y1','· read pen','검수대 높이측정 검수표',(0,2.78,7.57)),
'WS-21':('Y1','· l read','제관자재 입고표 수량입력',(0,2.32,7.98)),
'BJ-03':('Y1','· l read','취부자재 품번확인 수량입력',(0,2.32,7.98)),
'BJ-19':('Y1','wide line close','대조립장 기준점 측정값',(0,2.22,8.73)),
'AH-02':('Y1','duct fan close','급배기 송풍기 차압계',(0,2.13,6.62)),
}
for _id in ['ST-41','BA-56','BK-03','DL-11','DK-15','DK-16','PS-06','HY-24']:
    VIEWS[_id]=('Y1','· front pad','현장 작업자 작업표',(0,3.4,7.74))

# Rows on the free tour card are ordered by physical work area. Guide
# positions mark the visitor aisle, never the moving part, vehicle or worker.
SECTIONS=[
    ('A1   소재 · 조립','AS-07 IN-18 AC-23'),
    ('B2   가공 · 수출','QC-14 PI-13 WD-20 LB-03'),
    ('F1   자원 재활용','QS-02 SC-04 FL-12 VI-11'),
    ('F2   곡물 가공','RC-10 RM-15 KQ-22 PK-22 PV-16'),
    ('F3   화학소재','PC-05 PB-19 PL-08 TH-09'),
    ('A1   프레스동','P-05 P-06 CP-01 CP-03 CP-04 QC-01 PK-01 AS-03 MT-02 LG-01 LG-02 FL-01'),
    ('선각 · 배관 제작','MK-31 UT-04 FL-72 SP-12'),
    ('자재 · 대조립','IN-06 QC-18 WS-21 BJ-03 BJ-19 AH-02'),
    ('강재 · 선행 의장','ST-41 BA-56 BK-03 DL-11'),
    ('도크 · 의장 안벽','DK-15 DK-16 PS-06 HY-24'),
]
# FL-01 is observed from behind the pedestrian fence. Each material
# handler is met at a hand-off rather than chased through the factory.
AISLES={
    'P-05':(-260,-500),'P-06':(-235,508),
    'CP-01':(-323,-930),'CP-03':(-327,146),'CP-04':(-338,676),
    'QC-01':(360,860),'PK-01':(421,-1168),'AS-03':(600,500),
    'MT-02':(-368,-318),'LG-01':(-345,8),'LG-02':(404,-1268),'FL-01':(300,-2164),
    'TH-09':(15743,-1536),'QC-18':(-4111,10086),'WS-21':(-3040,1560)
}
def visitor(row):
    import math
    code=row['code']
    row['section'],=tuple(label for label,keys in SECTIONS if code in keys.split())
    x,y,z=row['at']
    a=math.radians(row.get('yaw',0))
    x,y=AISLES.get(code,(round(x-155.*math.sin(a)),round(y+155.*math.cos(a))))
    row['visitor']=[x,y,z]
    return row

def attach(d):
    for row in d['cells']:
        key=row['code']
        name,suffixes,labels,starts=VIEWS[key]
        row['plant']=name
        assert len(suffixes.split())==len(labels.split())==len(starts)
        assert tuple(sorted(starts))==starts and max(starts)<row['period']
        views=[]
        for suffix,label,begin in zip(suffixes.split(),labels.split(),starts):
            camera=key+('' if suffix=='·' else '-'+suffix)
            assert camera in d['cameras'],(key,camera)
            views.append([camera,label,round(begin*30)])
        row['views']=views
        visitor(row)
