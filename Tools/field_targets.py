"""Site-space objectives in cm. Each part follows a bit in Training.json.
Keep the actual machine separate from the safe crew, service and reporting spots.
"""
import json
from pathlib import Path
# Object XY, top, then part labels at the operation itself. No answers in the HUD.
MACHINES={
1:('프레스 CP-02',(-640,-400,365),
   (1,'주전원 스위치',-576,-290,128),(2,'잠금 고리',-574,-296,119),(4,'표지 걸이',-575,-323,118)),
2:('선별 컨베이어',(-14025,-7116,231),
   (1,'운전반',-14336,-6894,151),(2,'전원 개폐기',-14405,-6871,124),(4,'구동 풀리',-13686,-6989,147)),
3:('지게차 통로',(-11029,339,220),
   (1,'보행 통로',-11094,651,9),(2,'차량 통로 경계',-10917,492,81)),
4:('분쇄선별기 점검 데크',(-14201,-10083,326),
   (1,'발판 단부',-14150,-10078,219),(2,'안전대 부착 지점',-14512,-10041,393)),
5:('배관 통로 개구부',(11078,-2042,467),
   (1,'점검로 개구부',11078,-2042,314),(2,'경계 표시부',11153,-1981,332)),
6:('창고 조명 설치대',(-4589,8132,343),
   (1,'작업대',-4589,8132,154)),
7:('조립동 폴딩도어',(-1455,-10646,493),
   (1,'청소 작업대',-1394,-10455,115),(2,'용접 작업 구획',-1306,-10473,167)),
8:('약액 충전기',(14842,308,382),
   (1,'충전 제어반',14423,622,111),(2,'전면 시창',14856,461,211),(4,'충전 연결부',14914,420,187),
   (64,'약액 공급부',15146,527,207)),
9:('수변전실 분전반',(14808,-2226,423),
   (1,'분전반 전면',14712,-2101,192),(2,'통행로 바닥',14924,-2050,14),(64,'수전 개폐기',14210,-1958,146)),
10:('곡물 톤백',(11210,-7853,509),
   (1,'상단 톤백',11210,-7853,443)),
11:('공드럼통 가공대',(-11069,-7217,237),
    (1,'용접 장비',-11268,-7106,128),(2,'회수 용기',-11018,-7142,149),(4,'측정 기록',-11098,-7153,167)),
12:('PP보드 분쇄기',(-11198,-10289,485),
    (1,'분쇄기 제어함',-10633,-10223,109),(2,'전원 케이블',-10811,-10128,63),(4,'보호 회로',-10949,-10219,120)),
13:('대구경 검사 배관',(-14394,-2116,565),
    (1,'공급 밸브',-14925,-1739,187),(2,'배관 개방부',-14346,-1783,173),(4,'측정 기록판',-13917,-1677,67)),
14:('실린더 가공 선반',(-14949,-269,263),
    (1,'주전원',-15120,-155,94),(2,'개폐기 고리',-15124,-147,66),(4,'연마 작업대',-14152,-187,94)),
15:('곡물 압연기',(11174,-10556,417),
    (1,'동력 개폐기',11383,-10349,126),(2,'잠금 고리',11379,-10341,98),(4,'롤러 전면',11174,-10392,223)),
16:('태양광 자재 운반로',(15059,-5304,583),
    (1,'채광창·지붕 단부',15138,-5285,493),(2,'안전대 부착 지점',14996,-5304,609)),
17:('천장크레인 인양물',(6530,112,692),
    (64,'받침목',6741,194,52),(1,'줄걸이',6577,112,436),(2,'작업 구획',6444,557,97)),
18:('강판 코일카',(-4022,-10220,292),
    (1,'코일카 고정 홈',-3988,-10091,112),(2,'반입로 게이트',-3807,-9902,90)),
19:('원료 사일로',(11008,279,862),
    (1,'공급 전원',10796,600,120),(2,'집진 계통',10531,486,116),(4,'청소 작업 기록',10744,582,43)),
20:('목공실 난방기',(-10764,-2097,270),
    (1,'연료 용기',-10934,-2047,67),(2,'난방기 본체',-10764,-2097,124)),
21:('CO₂ 용접기',(-4233,647,220),
    (1,'1차측 전원',-4000,649,139),(2,'개폐기 고리',-4004,657,111),(4,'검전 기록',-3994,627,79)),
22:('진공교반기',(14474,-10752,457),
    (1,'동력반',15134,-10314,152),(2,'세척기 전원선',14928,-10289,82),(4,'보호 회로',15191,-10321,93)),
23:('활성탄 흡착탑',(3579,-10568,1000),
    (1,'공급 배관',3579,-10239,98),(2,'온도·압력계',3600,-10250,165),(4,'작업 기록',3760,-10259,99)),
24:('선박 CO₂ 용기실',(2916,-10442,1063),
    (1,'외부 기동함',2617,-10150,798),(2,'용기실 출입구',3248,-10019,796),(4,'외부 감시 위치',2365,-9978,748)),
}

# Surveyed top of each switch box, rail, valve, cradle or form in site cm.
# These are not stand points. Keep the X/Y of the actual point of operation
# and never use the bounding box of a whole aggregated production line.
POINTER_TOP = {
    1: {2: 148, 3: 148, 4: 148},
    2: {2: 112, 3: 141, 4: 141, 5: 237},
    3: {2: 97, 3: 94},
    4: {2: 308, 3: 398},
    5: {2: 455, 3: 455},
    6: {1: 92.3, 2: 92.3},
    7: {3: 96, 4: 152, 5: 152, 7: 226},
    8: {4: 156, 5: 148, 6: 138, 7: 138, 8: 119, 9: 120},
    9: {4: 163, 5: 163, 6: 158, 7: 134, 8: 123, 9: 39},
    10: {0: 164},
    11: {3: 172, 4: 172, 5: 95, 6: 129, 7: 131},
    12: {4: 148, 5: 148, 6: 149, 7: 129, 8: 132},
    13: {3: 146, 4: 146, 5: 51, 6: 119},
    14: {2: 111, 3: 111, 4: 106},
    15: {2: 143, 3: 143, 4: 316},
    16: {2: 515, 3: 515},
    17: {2: 156, 3: 135, 4: 93},
    18: {2: 144, 3: 130},
    19: {2: 137, 3: 137, 4: 91, 5: 95},
    20: {2: 152, 3: 152, 5: 32, 7: 94},
    21: {3: 165, 4: 165, 5: 165, 6: 142},
    22: {4: 169, 5: 169, 6: 170, 7: 133, 8: 118},
    23: {3: 143, 4: 112, 5: 140, 6: 72},
    24: {4: 764, 5: 753, 6: 693, 7: 801},
}

def action_pointers(job):
    n=job['number']
    for part in job['objects']:
        if part['take']:continue  # exact packed bounds travel with the item
        x,y,z=part['at']
        top=POINTER_TOP[n][part['token']]
        assert -.5<=top-z<=137.,(n,part['label'],z,top)
        part['pointer']=[x,y,max(z,top)]
    assert {part['token'] for part in job['objects'] if not part['take']}==POINTER_TOP[n].keys()

def assign_targets(data):
    cases=json.loads((Path(__file__).resolve().parents[1]/'Content/FieldData/Training.json').read_text('utf8'))['cases']
    for job in data['stations']:
        n=job['number']
        label,point,*parts=MACHINES[n]
        ground=job['lead'][2]
        # Cap the rise relative to the actual deck / rooftop, not sea level.
        x,y,h=point
        obj=dict(label=label,at=[x,y,ground+min(700,max(220,h-ground))],parts=[])
        if n in (10,17):obj['settled']=[x,y,(h-109 if n==17 else 314)]
        allbits=0
        for bit,caption,px,py,pz in parts:
            assert 0<(px-job['lead'][0])**2+(py-job['lead'][1])**2<1720**2,n
            assert not (bit&allbits) and bit and (bit & (bit-1))==0
            allbits|=bit
            obj['parts'].append(dict(bit=bit,at=[px,py,pz],label=caption))
        assert cases[n-1]['fullMask']==allbits,(n,allbits,cases[n-1]['fullMask'])
        job['marker']=obj
        near=data['anchors'][job['start']]
        # The narrow CP-02 aisle has a tall return wall on the camera side.
        # Look down the open aisle so the shoulder camera can fully extend.
        if n==1:near.update(at=[-329,-28,0],yaw=-116.)

if __name__=='__main__':
    # Update anchors independently during layout review, without repacking meshes.
    for site in ['Main','Port']:
        f=Path(__file__).resolve().parents[1]/'Content/FieldData'/(site+'.json')
        d=json.loads(f.read_text('utf8'))
        assign_targets(d)
        f.write_text(json.dumps(d,ensure_ascii=False,separators=(',',':')),'utf8')
        print(site,len(d['stations']),'machines',sum(len(j['marker']['parts']) for j in d['stations']),'components')
