# S01 · 프레스 생산 라인과 실습용 제어반

## 이미 조립된 레벨

D 드라이브의 SafeFactoryUE 프로젝트에서 `Play-SafeFactory.cmd`를 실행한다. 기존 에셋과 레벨이 있으면 가져오기를 다시 할 필요가 없다. 레벨은 `/Game/SafeFactory/Press/L_Press`이고 엔진 연결은 5.9다. 기본 맵과 Content 폴더를 함께 보존한다. `SourceArt/Press/scene.json`과 Reference는 기준 자료다. 별도 배치 `SourceArt/Press/Flow/site.json`과 `Lesson/panel.json`이 현재 레벨의 조립 정보다.

- [이전 단계 제작 절차](PRESS_SURFACES.md)는 입고 구역과 공구까지 다룬다. [현재 배치](../Review/layout.html)에서 작업장과 통로를 확인한다.
- [제어함 비교](../Review/panel.html)에서 실제 키 입력 결과를 연다. 실습은 Reference의 S01 판정 규칙을 따른다. 실제 작업의 허가나 절차를 판단하는 자료로 사용할 수 없다.
- 변경 전 레벨과 훈련 블루프린트는 `Saved/FlowBackup/validated152301`에 있다. 장면을 다시 만들기 전 별도의 이름으로 새 스냅샷을 남긴다.

## 형상 재생성 순서

현재 레벨을 편집할 때는 바뀐 부분만 재생성한다. 설치 도구가 이미 있는 에셋을 그대로 반환하므로 교체할 메시나 텍스처는 새 이름으로 내보낸다. 이전 비교용 에셋과 PNG를 덮어쓰지 않는다. 명령 위치는 프로젝트 루트다. 일반 Python은 NumPy, Pillow, OpenCV, SciPy, Shapely, 로컬 `Saved/BakeLib`의 embreex를 사용한다. Blender 스크립트는 Blender 5.3에서 실행한다. 모든 캐시와 임시 파일은 프로젝트의 Saved에 둔다.

1. 기존 Catalog, Patina, Stores 자료와 `Saved/SM_Bay0*.npz`를 먼저 확인한다. `python Tools/flow_layout.py`가 기준 배치를 읽고 변경된 54개 배치 정보를 별도 파일에 쓴다. 실습 설비 CP–02는 웹 시나리오와 같은 위치다.
2. Blender의 백그라운드 모드에서 `Tools/stores_model.py`에 `-- --flow`를 붙여 배관과 고정 명판을 만든다. 이어서 Blender로 `Tools/flow_occluders.py`를 실행한다. 이전 FBX의 삼각형을 현장 좌표로 복원한다.
3. 일반 Python으로 `flow_machines.py`, `flow_fittings.py`, `flow_logistics.py`, `flow_shell.py`, `flow_aux.py`를 실행한다. 부속은 `flow_detail.py`를 통해 조립된다. `flow_print.py`, `flow_marks.py`, `flow_wear.py`에서 명판과 구획선, 이동 흔적을 만든다.
4. `flow_bake.py`가 실제 메시 기준의 접촉과 간접 음영을 계산한다. `flow_charts.py`와 `flow_iron.py`가 22개 주요 설비의 표면 마스크를 만들고 `flow_slab.py`가 바닥을 만든다. Blender `Tools/flow_export.py`로 FBX를 내보낸다. 변경분 이름은 `Flow/revisions.json`에 반영한다. 고정된 물체를 이동하면 해당 음영과 바닥을 다시 계산한다.
5. 실습 제어반은 `python Tools/lesson_model.py C`와 Blender `Tools/flow_export.py -- --panel`로 내보냈다. C는 이번 버전이다. 변경 시 새 접미어를 쓴다. 4대의 기본 외함과 손잡이를 공유하고 식별 명판과 계수기 숫자를 별도 모델로 만든다. `lesson_print.py`는 게임 표기만 생성한다.
6. 에디터에서 `install_flow.py`, `flow_tune.py`, `lesson_install.py` 순으로 조립한다. 제어반만 바꿀 때는 마지막 스크립트만 실행한다. 이때 `training_press.py`가 S01 입력 처리와 화면 표시를 다시 만든다. 기존 재질 그래프를 유지할 때는 `Saved/flow-rebuild.txt`를 비워 둔다. 새 그래프가 필요한 경우에만 재질 이름을 지정한다.
7. `check_press.py`로 저장된 장면을 읽고 `python Tools/flow_routes.py --live`로 경로를 작성한다. `verify_flow_world.py`에서 19개 경로를 세 높이로 시험하고 양성 대조 세 곳에 충돌이 발생하는지 확인한다. 검사는 게임 안에서만 유효하다.

## 에디터 실행 및 검증

언리얼의 Python은 에디터에서만 실행한다. 아래 명령은 여러 검사를 같은 세션에서 순서대로 수행할 때 사용한다. 에디터 실행 전에 기존 세션의 작업이 끝났는지 확인한다. FBX 가져오기는 기존 방식으로 고정한다.

```powershell
$env:TEMP = "$PWD\Saved\Tmp"
$env:TMP = $env:TEMP
$editor = 'D:\Epic Games\UE_5.9\Engine\Binaries\Win64\UnrealEditor.exe'
& $editor "$PWD\SafeFactoryUE.uproject" "-ExecutePythonScript=$PWD\Tools\surface_session.py" -d3d11 -norhithread -windowed -unattended -NoSplash -NoSound -NoP4 -NoAnalytics -NoLiveCoding -NoRestoreOpenAssetTabs -NoCrashDialog "-ExecCmds=t.MaxFPS 16" "-ini:Engine:[ConsoleVariables]:Interchange.FeatureFlags.Import.FBX=False"
```

`Saved/flow-session.log`에 ready가 기록되면 `Set-Content Saved/surface.request -Encoding ascii -Value check_press`와 같이 실행한다. 작업 이름은 파일명에서 확장자를 뺀다. 각 작업의 완료를 확인한 다음 요청 하나만 보낸다. PIE는 요청 접수 후에도 계속되므로 `Saved/pie.txt` 또는 `Saved/lesson-test.txt`의 PASSED와 플레이 종료까지 확인한다. 세션 종료 명령은 done이다.

- 변경 전과 후에 `Saved/lesson-series.txt`에 다른 이름을 적고 `lesson_capture`를 실행한다. 일반 세트는 panel로, 제어반과 세 대의 다른 기계를 촬영하는 세트는 panelRow로 시작한다. 카메라 위치, 회전, 수평 화각과 HUD 및 각 부품 상태가 `Saved/*_poses.json`에 남는다.
- `Saved/series.txt`에 millFlow로 시작하는 새 이름을 쓰고 `test_press`를 실행한다. 동일한 10개 시점에서 실제 보행과 훈련 키를 점검한다. [보행 기록](../Review/walk-test.json)과 [순서 검사](../Review/input-test.json)를 확인한다.
- `python Tools/review.py 변경전파일명 변경후파일명 "제목" "설명" --play`에서 PNG 확장자는 뺀다. 개별 뷰에 대한 비교를 누적한다. 전체 배치도는 `python Tools/review_layout.py catalogFlow3`로 생성한다. 이 배치도의 사진은 제어반 교체 직전의 기록이다.
- `python Tools/verify_review.py`, `python Tools/verify_lesson.py`, `node Tools/test_layout.cjs`, `node Tools/test_panel.cjs`로 기존 기록과 링크, 제어 동작을 확인한다. 두 Node 검사는 로컬 스크립트와 데이터의 일치 여부를 시험한다.
- 에디터가 종료되면 `Tools/Package-Press.ps1`로 별도 Windows 폴더에 패키징한다. `python Tools/verify_mill.py 빌드폴더이름 --lesson`은 현재 쿠킹 결과의 실제 참조 목록을 사용한다. 이후 시간 제한을 둔 테스트 실행의 로그 파일명을 `--log` 뒤에 추가해 점검한다. 이전 패키지는 별도 디렉터리로 유지하고 검증을 통과한 최신 실행 스크립트만 루트에 연결한다.

