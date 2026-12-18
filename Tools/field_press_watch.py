"""Read-only production views of the actors already placed in L_Press.
The running single-node animation is the clock source. The camera has no
authority to scrub the crew or to change the state of the training panel.
"""
from pathlib import Path
import json
from runpy import run_path
from field_observe import visitor

ROOT=Path(__file__).resolve().parents[1]
ASSETS=ROOT/'SourceArt/Press/Crew'
SHIFT=json.loads((ASSETS/'shift.json').read_text('utf8'))
DOCK=json.loads((ASSETS/'dock.json').read_text('utf8'))
NEAR={v[0]:v[3:6] for v in run_path(str(ROOT/'Tools/worker_cuts.py'))['cuts']}
def lens(label,eye,to=None,fov=60,bone=None):
    if isinstance(eye,str):eye,to,fov=NEAR[eye]
    assert to is not None and len(eye)==len(to)==3
    info=dict(fromPt=eye,to=to,fov=fov)
    if bone:info['bone']=bone
    return label,info
def watch(code,role,at,title,job,cameras,period,timing,zone='프레스',follow=''):
    mesh=DOCK['truck'] if role=='Truck' else SHIFT['roles'][role]
    assert 1<=len(cameras)<=4
    row=dict(code=code,plant='A1',zone=zone,at=at,job=job,title=title,period=period,
        clip=mesh['mesh'],follow=follow,cameras={},views=[],marks=[],cuts=[])
    assert 0<period<=120 and 120%period==0
    for i,(name,value) in enumerate(cameras,1):
        label=code+'-'+str(i)
        row['views'].append([label,name])
        row['cameras'][label]=value
    prev=-1;angle=-1;text=''
    for t,s,v in sorted(timing):
        stamp=round(t*30)
        assert (0==stamp if prev<0 else prev<stamp) and stamp<period*30 and 1<=v<=len(cameras),(code,prev,t,s,v)
        if s!=text:
            row['marks'].append([stamp,s])
            text=s
        if angle!=v:
            row['cuts'].append([stamp,v-1])
            angle=v
        prev=stamp
    return visitor(row)

def automatic():
    rows=[]
    rows.append(watch('P-05','Feed',[-48,-728,0],'코일 이송',
       '코일에서 강판을 풀어 성형 프레스로 공급',[
        lens('코일 이송','coil'),
        lens('이송 롤러',(-154,-882,193),(-39,-886,132),80),
        lens('여유 길이','slack'),
        lens('배출대','exit')],12,[
         (0,'강판 공급',1), (1.63,'프레스 입구 정지',1), (1.91,'금형 하강',1), (2.86,'다음 피치 공급',1),
         (4,'강판 공급',2),(5.54,'프레스 입구 정지',3),(6.05,'강판 처짐',3),(7.09,'롤러 이송',3),
         (8.74,'강판 공급',4),(9.78,'성형 중',4),(10.94,'성형품 배출',4)]))
    times=[]
    for i in range(5):
        a=8*i
        times.extend([(a,'소재 공급',4 if not i else 1),
                      (a+2.16,'금형 하강',2),(a+3.53,'2차 성형',2),
                      (a+4.57,'금형 복귀',2),(a+5.85,'받침대 전진',3),
                      (a+7.42,'트레이 적재   %d / 5'%(i+1),3)])
    # The first part is stacked at 7.667 s. Trays exchange at the seam.
    times[:4]=[(0.,'트레이 교환 준비',4),(1.56,'적재 트레이 이송',4),(4.64,'빈 트레이 정렬',4)]
    rows.append(watch('P-06','Hydro',[-72,531,0],'2차 성형',
       'HP-60 성형품을 다섯 장씩 모아 트레이째 회수',[
        lens('성형기','hydroPress'),lens('금형','hydroDie'),
        lens('받침대','hydroLift'),lens('트레이 교환','hydroRoll')],40,times))
    return rows

def assembly():
    # Synchronize the two fasteners with workcell_motion.py.
    starts=(.33,16.245,31.43,46.71,61.23,77.126,92.18,107.106)
    events=[(0,'조립 준비',1)]
    for a in starts:
        events.extend([(a,'전동 공구 인출',1),(a+2.63,'첫 번째 위치 정렬',2),
                       (a+3.934,'1번 나사 체결',2),(a+5.39,'다음 위치로 이동',3),
                       (a+7.61,'2번 나사 체결',3),(a+9.47,'공구 복귀',1),
                       (a+11.37,'치구 반 바퀴 회전',4)])
        if a+12.85<120:events.append((a+12.85,'다음 조립 준비',4))
    return watch('AS-03','Assembly',[672,553,0],'가이드 롤러',
       '가이드 롤러 나사 두 개를 조이고 회전 치구 인덱싱',[
        lens('조립대','jig'),lens('1번 나사','thread'),
        lens('2번 나사',(704,533,123),(739.9,561.575,100.16),35),
        lens('회전 치구','index')],120,events,'조립·검사')

def manual(code,name,role,zero,y,load,deliver,work):
    # Frames with the work outside the machine show the operator or the trolley.
    other=[(t,s,v) for t,s,v in work]
    a,b=load
    c,d=deliver
    timeline=[(0,'소재 확인',1)]
    if a>7:timeline.extend([(.25,'소재 수량 대조',2),(4.24,'소재 준비',1)])
    timeline.extend([(a,'평판 인출',2),(b-1.57,'금형에 소재 안착',1),(b+.52,'성형 준비',3),
                  (zero-.52,'프레스 하강',3),(zero,'브래킷 성형',3),
                  (zero+1.2,'금형 복귀',3),(c+.48,'가공품 인출',1),(d-1.42,'대차에 적재',4)])
    timeline.extend(other)
    return watch(code,role,[-498,y,0],name,
        name+' 소재 투입과 성형품 정리',[
        lens('작업 구역',(-166,y+20,194),(-528,y,115),82),
        lens('소재 대차',(-412,y+311,153),(-514,y+204,109),62),
        lens('프레스',(-373,y+130,162),(-554,y+13,125),65),
        lens('완성 대차',(-389,y-59,160),(-499,y-159,108),60)],120,timeline)
def manual_line():
    return [
       manual('CP-01','1호기','First',10.092,-910,(1.149,6.573),(13.442,18.472),[
          (19.34,'완성품 수량 대조',4),(22.39,'재고 확인',1),(26.6,'성형면 확인',3),
          (31.08,'현장 순회',1),(34.61,'생산 수량 확인',3),(40.25,'소재 위치 확인',1),
          (44.53,'소재 수량 대조',2),(50.79,'작업대 이동',1),(55.28,'성형면 확인',3),
          (61.22,'대차 위치 확인',1),(65.26,'완성품 수량 대조',4),(70.31,'현장 순회',1),
          (75.01,'성형면 확인',3),(81.95,'현장 순회',1),(85.82,'생산 수량 확인',3),
          (91.72,'프레스 확인',1),(95.79,'성형면 확인',3),(103.36,'투입대 이동',1),
          (108.78,'소재 수량 대조',2),(116.41,'다음 소재 준비',1)]),
       manual('CP-03','UB-2410','Press',10.305,115,(1.409,6.918),(13.291,18.019),[
          (20.2,'검사대 이송 인계',4),(23.2,'치구 확인',1),(28.14,'수량 표시 확인',3),
          (33.03,'소재 위치 확인',1),(44.22,'소재 수량 대조',2),(49.32,'작업대 이동',1),
          (53.28,'성형면 확인',3),(60.64,'대차 위치 확인',1),(65.,'완성품 수량 대조',4),
          (70.37,'현장 순회',1),(75.26,'성형면 확인',3),(80.63,'프레스 확인',1),
          (84.36,'수량 표시 확인',3),(89.27,'현장 순회',1),(95.,'성형면 확인',3),
          (100.,'투입대 이동',1),(104.41,'소재 수량 대조',2),(110.97,'치구 확인',1)]),
       manual('CP-04','4호기','Line',20.545,621,(11.521,16.924),(23.467,28.291),[
          (29.1,'완성품 수량 대조',4),(34.11,'치구 위치 확인',1),(38.39,'성형면 확인',3),
          (41.42,'현장 순회',1),(46.66,'수량 표시 확인',3),(54.88,'투입대 이동',1),
          (59.09,'소재 수량 대조',2),(63.56,'치구 확인',1),(68.6,'성형면 확인',3),
          (73.61,'대차 위치 확인',1),(78.19,'완성품 수량 대조',4),(85.57,'현장 순회',1),
          (90.63,'성형면 확인',3),(94.94,'프레스 확인',1),(98.3,'수량 표시 확인',3),
          (107.,'투입대 이동',1),(111.59,'소재 수량 대조',2),(118.28,'다음 소재 준비',1)])]
def bench():
    quality=watch('QC-01','Quality',[658,856,0],'브래킷 검사',
        'UB-2410의 외폭을 측정하고 검사표에 기록',[
           lens('검사대',(542,1050,171),(714,886,126),54),
           lens('측정기','gauge'),lens('치수 표시','read'),lens('검사표','paper')],120,[
           (0,'검사대 확인',1),(1.2,'측정기 확인',2),(7.95,'검사 준비',1),
           (12.14,'검사표 확인',1),(14.41,'기록지 작성',4),(19.45,'기록 대조',1),
           (24.75,'측정기 확인',2),(33.23,'검사대 정리',1),(40.1,'측정 준비',2),
           (43.91,'브래킷 입고',1),(49.09,'시편 인수',1),(52.37,'정반 위에 배치',2),
           (54.49,'외폭 측정',3),(57.64,'합격 판정',3),(59.48,'완성품 이송',1),
           (63.19,'검사품 인계',1),(67.75,'검사 결과 작성',1),(69.83,'검사표 기록',4),
           (77.71,'기록 대조',1),(82.62,'측정기 확인',2),(89.86,'기록 준비',1),
           (94.83,'검사표 확인',1),(97.16,'기록지 작성',4),(102.13,'기록 대조',1),
           (109.15,'측정기 확인',2),(115.89,'다음 검사 대기',1)],'조립·검사')
    package=watch('PK-01','Packing',[655,-1102,0],'출하 포장',
        '상자 라벨을 읽고 검사한 부품을 포장해 이송',[
           lens('작업대',(376,-1091,203),(722,-1084,123),84),
           lens('바코드',(681,-926,148),(757,-854,116),55),
           lens('포장대','place'),lens('배출대','push')],120,[
           (0,'포장대 확인',1),(9.13,'상자 라벨 읽기',2),(15.66,'입고 위치 확인',1),
           (20.24,'상자 확인',3),(25.31,'출고 위치 확인',1),(43.46,'포장대 대조',1),
           (49.74,'상자 라벨 읽기',2),(54.93,'라벨 대조',1),(59.14,'봉합부 확인',1),
           (66.86,'출하 준비',1),(71.,'상자 라벨 읽기',2),(78.,'출하 준비',1),
           (82.4,'봉합부 확인',1),(89.94,'상자 라벨 읽기',2),(93.96,'부품 인수',1),
           (98.95,'브래킷 담기',3),(104.46,'덮개 닫기',3),(108.39,'밀봉 상자 밀기',4),
           (112.48,'완성 상자 배출',1),(116.25,'빈 상자 공급',4)],'조립·검사')
    mt=watch('MT-02','Signed',[-480,-276,0],'정비 점검',
        'CP-02 정비 인계 내역을 태블릿으로 대조',[
           lens('점검자','service'),lens('기록 화면',(-471,-293,169),(-515,-285,121),39),
           lens('설비 표시',(-404,-183,157),(-563,-321,133),62)],10,[
           (0,'인계 내용 검토',1),(2.11,'확인란 대조',2),(4.63,'기록 확인',2),(6.78,'정비 설비 확인',3)])
    return [quality,package,assembly(),mt]

def logistics():
    rows=[]
    for index,(role,at) in enumerate([('Runner',[-308,-196,0]),('Dispatch',[581,-1182,0])]):
        first=index==0
        times=([(0,'검사 의뢰 확인',1),(6.44,'손목 단말 대조',2),(11.,'성형기 이동',1),
           (16.05,'공정 위치 확인',3),(19.,'성형품 인수 준비',1),(22.33,'성형품 인수',3),
           (26.81,'검사대로 이송',1),(33.23,'교차 통로',3),(37.21,'입고대 접근',1),
           (41.98,'검사대에 인계',4),(44.71,'통로 복귀',1),(50.34,'전산 기록 확인',3),
           (53.24,'다음 작업장 이동',1),(67.74,'단말기 확인',3),(72.77,'운반 통로 순회',1),
           (80.57,'다음 작업 확인',3),(84.98,'이송 구역 확인',1),
           (95.31,'단말기 확인',3),(101.12,'출발점 복귀',1),(113.51,'운반 기록 확인',3),
           (119.01,'다음 이송 준비',1)] if first else
           [(0,'출하 목록 확인',1),(6.68,'손목 단말 대조',2),(12.36,'검사실 이동',1),
           (23.05,'단말기 확인',3),(26.92,'수거 통로 이동',1),(37.22,'단말기 확인',3),
           (44.91,'검사실 접근',1),(52.3,'검사 대기 확인',3),(55.84,'검사대 이동',1),
           (61.14,'수거 지시 대조',3),(64.94,'인수 준비',1),(68.16,'합격품 인수',3),
           (71.02,'포장대로 이송',1),(80.01,'이송 통로 통과',3),(85.34,'출하 구역 접근',1),
           (93.32,'포장대에 인계',4),(95.92,'통로 복귀',1),(99.47,'인계 내역 확인',3),
           (104.4,'출하대 확인',1),(111.22,'운반 기록 확인',3),(114.4,'출발점 복귀',1)])
        # Follow the real belt transform, including small detours around a player.
        direction=1 if first else -1
        angles=[lens('운반 통로',(direction*126,161,117),(0,0,22),72,'belt'),
          lens('손목 단말','wrist' if first else 'wrist2'),
          lens('이동 경로',(direction*151,-112,165),(0,0,16),72,'belt'),
          lens('인계 위치','inbox' if first else 'deliver')]
        rows.append(watch('LG-0'+str(index+1),role,at,'성형품 이송' if first else '합격품 이송',
          'CP-03 성형품을 품질검사대로 이송' if first else '검사 통과 부품을 출하 포장대에 인계',
          angles,120,times,'공정 물류','belt'))
    # One route per minute, with a second pallet during the next minute.
    # The loading zone spans the supply and dispatch bays. The moving
    # truck is followed by its socket after the very first animation tick.
    stops=[NEAR[key][1] for key in ('FL-A','FL-B')]
    lane=[(stops[0][i]+stops[1][i])*.5 for i in range(2)]+[0]
    rows.append(watch('FL-01','Truck',lane,'지게차 이송',
       '공급대에서 팔레트를 받아 출하대로 옮기고 복귀',[
         lens('차량 추적',(297,373,201),(0,0,94),65,'truck'),
         lens('공급대','FL-A'),lens('운전 조작',(-143,12,167),(0,-56,117),57,'truck'),
         lens('출하대','FL-B')],60,[
           (0,'공급대 진입',2),(3.5,'포크 위치 정렬',2),(6.23,'인수 위치 정지',3),
           (7.38,'팔레트 인상',3),(9.69,'후방 확인',3),(11.66,'공급대에서 후진',1),
           (19.01,'출하대로 이송',1),(25.59,'출하대 방향 전환',1),(29.14,'출하대 진입',4),
           (32.1,'팔레트 하강',4),(34.96,'적재 완료',4),(36.73,'포크 인출',4),
           (39.88,'이송대에 인계',4),(43.56,'빈 차 복귀',1),(52.28,'다음 팔레트 공급',2),
           (58.39,'공급 위치 대기',2)],'공정 물류','truck'))
    return rows

def build():
    data=automatic()+manual_line()+bench()+logistics()
    assert len(data)==len(set(r['code'] for r in data))==12
    path=ROOT/'Content/FieldData/PressWatch.json'
    path.write_text(json.dumps(dict(press=data),ensure_ascii=False,separators=(',',':')),'utf8')
    print('Press views',len(data),sum(len(r['views']) for r in data),'cuts',sum(len(r['cuts']) for r in data))
    return data

if __name__=='__main__':build()
