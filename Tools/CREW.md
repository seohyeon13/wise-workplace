# 현장 작업자 모델과 동작

맵에 저장한 작업자를 실행할 때는 아래의 제작 도구가 필요 없다. [10명 작업 영상과 설비 사진](../Review/Workcells.html), [이전 작업복과 비교](../Review/Characters.html)를 브라우저에서 로컬로 열 수 있다.

물류동의 열 번째 작업자 [FL-01 제작과 재검사](DOCK.md)는 아래의 U03 작업복과 맵을 사용한다. 지게차·운전자·출하 설비는 별도의 두 애니메이션에 기록하며 아래 프레스동 아홉 명의 동작에 영향을 주지 않는다.

## 모델과 작업 주기

- `shift_body.py`는 프로젝트의 `SourceArt/models/characters/real/ch17.glb`에서 공통 작업복을 가져온다. 얼굴은 ch17과 ch18을 사용하며 체형에 맞춰 보호구, 손과 옷을 조정한다. 기존 데이터의 등판 글씨는 게임에서 표시하지 않는다. 작업자 전원은 플레이어 기본 복장과 같은 SF01 계열을 사용한다.
- `shift_steps.py`가 통로와 작업대 주변의 발 디딜 위치와 방향을 정한다. `shift_motion.py`가 이동, 팔과 몸통의 반대 회전, 작업 중 자세와 손목 방향을 계산한다. 각 작업자는 같은 120초 일정에 맞춰 24Hz로 움직인다. 2,881번째 표본은 첫 자세와 이어지는 끝점이다.
- 손으로 들어 옮기는 소재, 공구, 장비의 위치는 `crew_timing.py`의 일정과 연결된다. 상자 덮개를 접을 때는 덮개의 회전축을 기준으로 손끝을 맞춘다. 보내는 동작의 기준은 이동 중인 상자의 뒷면이다.
- 프레스동 작업자 9명 중 정비 기록 담당자는 Service와 Signed 두 상태를 사용한다. 실습 완료와 초기화 때 몸과 태블릿이 튀지 않도록 두 상태의 모든 관절 위치와 회전이 같다. 태블릿 표시만 달라지며 충돌은 Service에서 한 번만 계산한다. 사람 외에 소재와 공구용 Trace, 기존 설비용 Feed, Hydro, Drive가 있다.
- 공정 물류 담당자 Runner와 출하 담당자 Dispatch는 두 긴 통로에서 플레이어가 길을 막으면 옆으로 비켜간다. Runner는 북쪽 연결 통로에서도 비켜간다. 인계 지점 앞에서 원래 동선으로 복귀한다. 120초 일정에 맞춘 정해진 구간에서만 반응한다. 임의 경로 탐색이나 대화는 지원하지 않는다.

## 통로에서 마주칠 때

- `aisle_graph.py`는 통로의 여유 폭과 접근 방향에 따라 비켜설 쪽을 고른다. 플레이어가 다가올 때는 최대 0.55초 뒤의 위치를 작업자의 진행선까지 예측한다. 디딘 쪽의 발목 위치를 기억하고 발이 들릴 때 다음 위치를 정한다. `aisle_install.py`가 연결하는 ABP_PassRunner와 ABP_PassDispatch는 원본 자세에 이동량과 양다리의 관절 보정을 적용한다. ABP_PassTrace가 부품을 손으로 옮기는 동안에만 같은 이동량을 적용해 장비와 작업대는 제자리에 남는다.
- `worker_bounds.py`는 운반자 두 명의 허리뼈에 PH_AisleRunnerU03와 PH_AisleDispatchU03의 이동 충돌체를 연결한다. 작업자는 플레이어의 이동을 막고 3인칭 카메라에는 간섭하지 않는다. 벽과 설비의 카메라 충돌은 유지한다.
- [통로 검사](../Review/crew-passage.json)는 플레이어가 서 있는 8개 장면과 옆걸음에서 뒷걸음으로 바꾸는 7개 장면을 실행한다. 이동 시험에서는 마주치는 시점과 프레임 간격을 바꿔 가며 같은 입력과 시작 위치에서 운반자 충돌을 끈 경우와 켠 경우를 비교한다. [디딘 발과 운반물 검사](../Review/aisle-motion.json)에서는 실시간 관절 좌표를 원본 동작과 비교한다. 원본 발목이 두 표본 사이 1.8mm 미만으로 움직인 경우를 디딘 발로 본다. 손과 부품의 오차는 원본 잡기 자세를 기준으로 계산한다.

## 설비와 작업 시점

- `shift_duties.py`에서 성형 소재와 생산 수량 확인, 양쪽 운반자의 손목 단말기, 포장 전 준비와 출하 상자 판독을 계산한다. `check_duties.py`는 9명의 역할별로 장갑 접촉 위치를 검사한다. 포장대에서는 라벨의 바코드 인쇄 범위와 판독선의 윗변 및 아랫변도 대조한다.
- `workcell_motion.py`와 `workcell_parts.py`는 AS-03의 가이드 롤러와 회전 지그를 만든다. 양쪽 지그가 번갈아 8회 작업하며, 한 위치의 나사 2개를 각각 4회전시켜 10.8 mm 내린다. QC-01의 검사표는 펜 끝을 따라 체크 표시가 나타난다. `inspection_surface.py`와 `cell_surfaces.py`는 게이지 위치와 검사 진행 단계에 맞춰 표시 화면을 갱신한다.
- `drive_line.py`는 P-05의 코일과 롤러, 자동 성형 및 배출을 연결한다. `workshop_meshes.py`가 강판에 길이 좌표를 추가하고 `M_MillBandU03`이 공급과 소비의 차이로 휨과 표면 이동을 계산한다. `line_hud.py`에서 게임 안의 Feed와 Trace 시간을 읽어 이송과 검사 화면에 전달한다.
- `press_counts.py`는 CP-01·03·04의 기존 숫자 표시창에 성형 시각을 연결한다. 생산 수량은 120초 작업 주기 안에서 설비별로 한 개씩 증가한다. 정비 중인 CP-02의 수량은 고정한다.
- `press_finish.py`에 CP-03의 청회색 도료와 남색 보조색이 정의되어 있다. CP-02는 실습용 표면 마모 무늬를 유지한다. 자동 프레스 두 대는 프레임의 도료와 조작함 및 보조 덮개 색을 바꾼다. 인쇄면, 버튼과 신호등은 원래 색을 유지하며 P-05와 P-06의 슬라이드는 주황색이다.

### HP-60 성형품 회수

[P-06 영상](../Review/HP60-Delivery.mp4)은 01번 트레이에 마지막 판이 쌓이고, 한 구간을 이동해 대기한 뒤 회수함에 들어가는 과정을 따라간다. 영상에서는 02번 트레이를 채우는 동안을 건너뛴다. [회수 순서](../Review/Workcells.html#recovery)에서 원하는 장면을 확대할 수 있다.

- `hydro_delivery.py`에서 판과 중앙 원판, 받침대, 트레이 세 개, 롤러, 회수함 문과 수량 표시를 만든다. 고정 외장은 Collector, 움직이는 부분은 Hydro에 속한다. 두 모델과 라벨 재질은 `shift.json`의 `collector.revision`을 사용한다. 현재 버전은 U03R2다.
- 8초마다 같은 판이 투입, 성형, 배출, 적재를 거친다. 가공할 때 중앙 원판이 분리되고, 7.67초에 받침대가 해당 판을 트레이에 놓는다. 트레이에는 다섯 장이 들어간다. 오른쪽으로 80cm씩 이동해 첫 번째 이동 때는 대기 위치에, 두 번째 이동 때는 회수함에 도착한다. 닫힌 외장 안에서만 다음 주기에 사용할 모델을 되돌린다. 120초를 넘어 재고를 누적하지 않는다.
- `verify_drive.py design`은 `verify_collector.py`로 전체 키프레임을 검사한다. `drive_probe`를 실행하고 `python Tools/verify_drive.py live`를 호출하면 [게임에서 측정한 결과](../Review/drive-live.json)의 `collector`에 열다섯 장의 이동과 적재 오차, 배출 포크의 정렬 오차, 표시 수량, 문과 트레이의 간섭 여부가 기록된다. `test_controls`에서는 일시 정지와 재개 시 설비 시계가 함께 움직이는지 확인한다.

## 다시 만들기

원본 추출은 [플레이어 절차](PLAYER.md)를 참고한다. 제작용 캐시인 `Saved/FlowData`에는 조립대와 설비를 분리해 둔 원본 모델이 있어야 한다. `shift.json`에서 `version`은 공용 재질과 기존 설비 버전 D, `castRevision`은 작업자 버전 U03이다. 자동 설비 모델에는 도색 버전 P1, 소품 묶음에는 판독선 버전 B1이 붙는다. 실제 파일명은 해당 행의 `mesh`에서 읽는다.

같은 이름의 에셋을 이미 가져왔다면 언리얼 가져오기 단계에서 재사용한다. 모델을 다시 만들 때는 `shift_motion.py`의 `REVISION`과 아래의 U03을 함께 바꾼다. `--publish`는 작업자, 공구와 설비 명세 및 발소리를 갱신한다.

```powershell
$env:OPENBLAS_NUM_THREADS='1'
$blender='C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'
python Tools/workshop_meshes.py U03
python Tools/shift_motion.py --publish
python Tools/check_shift_motion.py --strict
python Tools/check_shift_skin.py
python Tools/check_carton.py --baked
python Tools/verify_handoffs.py
python Tools/check_duties.py
python Tools/verify_drive.py design
$models=(Get-Content -LiteralPath Saved/FlowData/cast-meshes.txt -Raw).Trim().Split(' ')
& $blender -b --factory-startup --python-exit-code 1 -P Tools/crew_export.py -- @models
& $blender -b --factory-startup --python-exit-code 1 -P Tools/flow_export.py -- --workcells
.\Tools\Player-Editor.ps1
```

`Saved/flow-session.log`에 `ready`가 뜨면 별도 PowerShell에서 요청을 한 번에 하나씩 보낸다. 작업명을 바꾸려면 아래 명령의 마지막 단어를 교체한다.

```powershell
Set-Content -LiteralPath Saved/surface.request -Encoding ascii -Value workcell_stage
```

1. 그래픽 모드의 `workcell_stage`는 작업자와 표시기 재질을 준비한다. `Saved/shift-materials-U03.json`에 입력 파일의 해시와 에셋 이름이 기록된다. 작업자와 재질이 이미 최신이라면 기존 화면과 충돌을 다시 연결한다.
2. `done`으로 닫고 `.\Tools\Player-Editor.ps1 -Author`로 연다. `shift_install`이 애니메이션 모델 13개와 고정 모델 10개를 연결한다. `Saved/cast-install.log`의 `PASSED`와 세션 로그의 `OK shift_install`을 확인한다. `done`으로 닫는다.
3. `.\Tools\Player-Editor.ps1`로 그래픽 모드를 다시 연다. `player_install`과 `crew_reload`를 차례로 요청한다. 이미 같은 작업자를 사용하는 맵에서 자동 프레스와 소품만 바꾸려면 1, 2 단계 대신 그래픽 모드에서 `worker_probe`를 요청한다. 이 작업은 설비 모델과 회수대의 충돌을 연결하고 `crew_reload`까지 실행한다.
4. 게임 플레이가 필요한 검사는 등록 직후 `OK`가 찍힌다. 해당 개별 로그의 `PASSED`와 플레이 종료를 확인한 뒤 다음 작업을 시작한다.

| 요청 | 로그와 후속 확인 |
| --- | --- |
| check_press | 맵을 다시 연 뒤 [도료 검사](../Review/verification.json)의 `pressFinish`에서 CP-01~04의 재질 16곳과 P-05·06 모델에 저장한 색, 거칠기, 금속성까지 대조한다. |
| workcell_review | `Saved/cells-photos.log`와 `python Tools/verify_drive.py cellsU03`로 사진 151장의 부품 위치와 회전, [표시창에 보이는 여섯 자리](../Review/press-counters.json)를 검사한다. |
| shift_review | `Saved/cast-photos.log`와 `python Tools/verify_grip.py castU03` |
| drive_probe | `Saved/drive-probe.log`와 `python Tools/verify_drive.py live` |
| test_passage | `Saved/passage-test.log`와 `python Tools/check_crossings.py` |
| test_controls | `Saved/controls-test.log`에서 동작, 설비 정지와 재개를 확인한다. |
| worker_reel | `Saved/worker-reel.log`가 통과하면 `python Tools/encode_workers.py`를 실행한다. 장면 목록은 `worker_cuts.py`에 있다. 성형품 회수와 지게차 상하차 장면은 개별 영상으로도 저장한다. 세 영상의 프레임과 전체 영상의 12개 구간을 다시 읽어 확인하고 로컬 페이지의 장면별 시작 시간을 갱신한다. |

`done`으로 편집기를 닫고 [Windows 실행판 검증](PLAYER.md#검증)을 진행한다. 작업복 전후 비교는 `Review/Crew-E02`와 `Review/Crew-U03`의 동일 시점과 카메라를 사용한다. 회수대 추가 전 실행판은 `Builds/20261215-122824`에 보관했다.
