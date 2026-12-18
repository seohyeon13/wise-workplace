# 작업장 플레이어

전방 전력 질주에는 참고 프로젝트의 Mixamo Standard Run을 적용했다. 53개 뼈의 회전과 안전화의 접지를 한 주기 121개 키로 옮겼다. 최고 속도는 462 cm/s, 좌우 두 걸음은 308 cm다. 보행은 164 cm/s다. [실제 게임 비교와 접지 측정](../Review/Sprint.md)에서 24·30·60fps 결과를 확인할 수 있다. G1에서는 같은 작업자 골격을 사용해 [승차와 조향](../Review/Drive.md)을 재생한다.

기본 캐릭터는 BP_PressMode가 지정한 BP_FloorOperator다. 이동과 충돌은 CharacterMovement가 처리한다. 3인칭에서는 이동 방향을 따라 몸을 돌린다. 우클릭 중이거나 1인칭일 때는 시선을 유지하며 옆걸음과 뒷걸음을 할 수 있다. V는 스프링 암과 시야각을 조절해 두 시점을 전환한다. 1인칭에서 얼굴과 안전모를 숨겨도 몸과 손은 같은 모형을 사용한다. 현장에 입장하면 [Sprint.inl](../Source/SafeFactoryUE/Field/Sprint.inl)에서 플레이어의 OperatorFabric 슬롯에만 M_FieldInspector를 입힌다. 주황 조끼를 입은 일반 작업자는 기존 재질을 쓴다. 플레이어는 네이비 점검복과 라임색 반사띠, 흰 안전모로 시작한다. K로 청록, 회색과 주황 반사띠, 네이비 순으로 바꿀 수 있다. 등판의 ‘안전점검’ 표시는 계속 유지된다. 조향과 승하차 때는 플레이어의 현재 재질을 운전자에게 옮긴다.

## 모델과 동작

- `SourceArt/models/characters/real/ch17.glb`와 같은 폴더의 `anim` 자료를 사용한다. `player_source.mjs`가 압축된 데이터를 풀고 원본 텍스처 네 장을 추출한다. `player_source.py`는 모델의 기준 자세와 대기, 걷기, 달리기의 상체 움직임을 읽는다.
- `player_body.py`가 팔다리와 손가락의 관절을 맞추고 귀마개, 안경, 장갑 소매와 무전기를 붙인다. `player_materials.py`는 작업복과 머리카락에 별도 재질을 적용한다. UV0은 원래의 텍스처 좌표이고 UV1~3에는 옷의 부위와 기준 자세의 좌표를 저장한다.
- `player_model.py`는 49개 뼈와 발목, 무릎의 보조 뼈 4개에 대해 초당 30개 표본을 계산한다. `SourceArt/Press/Crew/operator.json`에 SK_Operator07과 30개 동작의 시작 시각, 길이, 보폭을 기록한다. `crew_export.py`에서 부모 관절 기준으로 변환해 하나의 FBX로 내보낸다.
- 가리키는 자세(`indicate`)와 설비 버튼을 누르는 자세(`buttons`)를 따로 조정한다. 가리킬 때는 오른쪽 팔뚝부터 돌리고 엄지를 접어 검지가 잘 보이게 했다. `fit_waist`는 플레이어의 조끼 밑단에 여유를 주고 바지 허리 부분이 허벅지보다 골반을 따라 움직이게 한다.
- `check_operator_fit.py`는 바지 표본에서 허리 바깥쪽으로 나아갈 때 만나는 조끼 표면과의 간격을 측정하고, 가리키기 중간 자세를 1인칭 화면에 투영한다. 기본 검사는 동작마다 7프레임이고 `--full`은 전 프레임을 검사한다. [검사 결과](../Review/operator-fit.json)는 블렌딩 전 원본 기준이며, 실제 모습은 [실행 영상](../Review/Operator-Motion.mp4)에서 확인한다.
- `player_capture.py`는 원본 걷기, 달리기, 점프의 동작 구간을 읽는다. `player_graph.py`가 실제 이동 거리로 걸음 주기를 정한다. 일반 보행은 초속 164cm이고 좌우 두 걸음은 151cm다. 달리기는 초속 308cm이고 두 걸음은 221cm다. 신발 밑창을 기준으로 발이 굴러가고, 자세 전환 중에는 두 발의 목표 위치에 무릎과 발목을 맞춘다. 이 보정은 평지용이다.
- Space를 누르면 한 번 몸을 낮춘 뒤 뛴다. 앞으로 달릴 때는 직전 보행 단계에 따라 좌우 점프 동작을 선택한다. 1인칭과 3인칭에서 같은 동작과 충돌을 사용한다. 앉기, 시점, 의상, 손짓, 점프는 키를 떼면 다음 입력을 받는다. Q를 계속 누르면 가리키기를 유지한다.
- 하강 중에는 CharacterMovement의 FindFloor로 캡슐과 보행 가능한 바닥 사이의 간격을 구한다. 이 간격이 보행 중 기준값 2.15cm보다 좁아진 만큼만 루트 뼈를 들어 올린다. 보정값 LandingOffset은 매 프레임 초기화하고, 카메라나 충돌체 위치에는 적용하지 않는다.
- `player_install.py`가 만드는 ABP_Operator는 이동 방향, 속도, 착지와 앉기 상태에 따라 자세를 섞는다. 인사와 가리키기는 몸통과 오른팔에 나눠 적용한다. 반대쪽 팔은 보행을 계속한다. 가리키는 팔과 시선은 카메라 방향에 맞춘다.
- 3인칭에서 급히 방향을 바꾸면 입력 방향과 몸이 향한 방향의 차이에 따라 보행 속도를 조절한다. 평지에서 걷는 동안에는 바닥에 닿은 발의 목표 위치를 기억해 방향이 바뀌어도 발이 덜 밀리도록 발목을 수평으로 보정한다. 다리가 더 뻗어야 할 때는 골반을 최대 1.6cm 내려서 닿는 거리를 맞춘다. 발이 들리면 보정을 풀고 다음 발로 넘어간다.
- [재생 결과](../Review/operator-playback.json)의 `stanceMax`는 등속 직진 구간만 검사한다. `turnMax`는 몸이 한 프레임에 0.1도 넘게 회전하는 동안 발을 디딘 구간에서의 최대 발 이동 거리다. `projectedShoeGapCm`는 양쪽 신발의 가장 낮은 부분이 각각 바닥에서 12cm 이내일 때 신발 외곽을 바닥에 투영해 측정한 최소 여유다. 거리는 cm 단위다.
- BP_PressHUD가 훈련 입력을 허용하면 가까운 설비에는 손목을 맞추고 멀면 가리킨다. 기준은 입력 시점에 캐릭터 중심에서 조작 지점까지의 수평 거리 86cm다. 손이 닿는 정도는 접근 방향과 자세에 따라 달라진다. CP-02는 진행 상태를 즉시 기록하고 화면에서 부품이 바뀌는 시점은 손이 닿는 동작에 맞춘다. R을 누르면 대기 중인 화면 변경을 취소한다.
- 작업자 9명은 플레이어의 이동을 막고, 캐릭터가 사람을 발판처럼 밟을 수 없게 했다. 운반 중인 두 사람은 흔들리는 팔이나 발이 플레이어를 밀어내지 않도록 몸통에만 충돌체를 둔다. 3인칭 카메라는 작업자를 통과하며 벽과 설비 앞에서는 당겨진다. 훈련 완료 후 바뀌는 Signed와 Service는 같은 위치에 있으므로 Service 한 개만 충돌을 담당한다. [작업자 모델과 동작](CREW.md)에 통로에서 비켜가는 조건과 접촉 검사를 정리했다.

## 재생성

저장된 에셋으로 게임을 실행할 때는 이 과정이 필요 없다. 그래프를 수동 편집했다면 먼저 보관한다. 모델을 변경할 때는 `player_model.py`의 에셋 이름에 새 버전을 붙이고 아래 Blender 인자도 맞춘다. FBX 가져오기는 디스크에 같은 이름이 있으면 기존 에셋을 사용한다. 텍스처 자체를 바꿀 때는 에디터에서 텍스처를 다시 가져온다.

프로젝트 루트에서 Node.js와 프로젝트의 Python 환경, Blender 5.3을 사용한다. 이미 디코딩 캐시가 있다면 앞의 두 명령은 건너뛸 수 있다.

```powershell
npm install --ignore-scripts --no-audit --no-fund --prefix Saved/OperatorTools meshoptimizer@1.1.1
node Tools/player_source.mjs
python Tools/player_model.py
python Tools/check_player_motion.py
python Tools/check_operator_fit.py --full
& 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe' -b --factory-startup --python-exit-code 1 -P Tools/crew_export.py -- SK_Operator07
.\Tools\Player-Editor.ps1
```

`Saved/flow-session.log`에 `ready`가 남으면 별도 PowerShell에서 `Set-Content Saved/surface.request -Encoding ascii -Value player_install`을 실행한다. 이 요청은 BP_FloorOperator, ABP_Operator, BP_PressHUD와 작업복 재질을 다시 만들고 L_Press에서 작업자 충돌을 설정해 저장한다. Runner, Dispatch, Trace에 연결할 후처리 애니메이션 세 개도 생성하므로 작업자 모델까지 교체할 때는 먼저 `shift_install`을 마친다.

## 검증

같은 방식으로 `-Value` 뒤의 작업명을 바꿔 한 번에 하나씩 요청한다. 플레이 테스트의 경우 `OK`는 작업이 등록됐음을 뜻한다. 개별 로그에 `PASSED`가 남고 플레이가 끝난 뒤에 다음 작업을 요청한다.

| 요청 | 결과 |
| --- | --- |
| player_test | `Saved/operator-test.txt`, `Review/operator-input.json`, `Review/operator-motion.json`에 조작 상태, 키 반복, 보행 접지, 손목과 제어반 위치를 기록한다. |
| motion_series | `Saved/operator-series.log`가 통과하면 `python Tools/check_motion_series.py`로 게임 시간 기준 14·17·30fps에서 급회전과 양방향 곡선 보행을 포함한 12가지 동작을 검사한다. 15·20·24·60·90fps에서 제자리 점프를, 15·20·60fps에서 이동 점프도 검사한다. 기존 04의 기록이 있으면 함께 표시한다. |
| test_passage | `Saved/passage-test.log`와 [통로 검사](../Review/crew-passage.json)에 충돌, 카메라, 운반자 이동 결과를 남긴다. 종료 뒤 `python Tools/check_crossings.py`로 [손, 부품과 디딘 발](../Review/aisle-motion.json)을 검사한다. |
| test_controls | `Saved/controls-test.log`에 P-05와 P-06 상태 전환 및 실습을 기록한다. |
| check_press | `Review/verification.json`에 맵과 에셋 참조를 기록한다. |
| player_clarity | `Saved/operator-clarity.log`에 표시한 경로에 같은 속도로 이동하면서 잔상과 윤곽을 비교할 수 있는 화면을 저장한다. |
| player_shots | `Saved/ReviewAttempts/operator_*.png`에 게임 카메라 화면을 저장한다. |
| player_reel | `Saved/operator-reel.log`가 가리키는 폴더에 게임 시간 기준 초당 30장의 연속 PNG와 `trace.json`을 저장한다. 실제 컴퓨터의 초당 렌더링 성능은 측정하지 않는다. |
| done | 편집기 세션을 닫는다. |

`-Author` 옵션은 그림을 그리지 않고 빈 레벨에서 실행한다. 이때 player_install은 레벨을 수정하지 않으며 player_test가 실제 맵을 불러온다. 촬영은 기본 모드에서 한다.

`player_reel`이 통과하면 `.\Tools\Encode-OperatorReel.ps1`로 직전 촬영분을 `Review/Operator-Motion.mp4`에 인코딩한다. 이 명령은 설치된 FFmpeg나 `Saved/MediaTools/ffmpeg.exe`를 사용하며, 결과를 다시 디코딩해 프레임 수를 확인한다. 카메라 동작 예시는 실제 게임 입력으로 촬영하며 장면 사이에는 재배치가 있다.

`python Tools/compare_operator.py`는 이전 촬영본과 현재 촬영본에서 입력이 같은 첫 세 장면을 나란히 붙여 `Review/Operator-Compare.mp4`를 만든다. 이전 영상은 `Saved/FlowBackup/workers004614/Review`에 있다.

편집기가 종료되면 `.\Tools\Package-Press.ps1`로 패키징한다. `.\Tools\Test-OperatorBuild.ps1 -Build 빌드번호`로 플레이어를, `.\Tools\Test-CrewBuild.ps1 -Build 빌드번호`로 현장 작업자를 촬영한다. `.\Tools\Test-PassageBuild.ps1 -Build 빌드번호`는 북쪽 통로에서 작업자가 다가와 비켜가는 과정을 촬영한다. `.\Tools\Test-WorkcellsBuild.ps1 -Build 빌드번호`로 조립대, 코일, 품질검사 화면, 프레스 여섯 대와 성형 전후의 생산 수량을 촬영한다. P-06에서 `-Only Collector`로 받침대와 다섯 장 적재를, `-Only Transfer`로 회수 대기와 다음 트레이의 진입을, `-Only Recovery`로 회수함 내부로 들어가는 순간과 문이 닫힌 상태를 재검사할 수 있다. 물류동은 `-Only Loading`과 `-Only Dispatch`로 적재와 출하를 나누어 검사한다. `python Tools/verify_operator.py 빌드번호`로 최신 쿠킹 참조와 실행 로그, 1280×720 화면 57장을 확인한다. 실행판 시험은 새 이름의 폴더를 사용한다. 프로젝트 루트의 실행 스크립트는 검증한 빌드로 갱신한다.

루트 실행 스크립트까지 연결한 후 `.\Tools\Test-OperatorPace.ps1 -Build 빌드번호 -RootLaunch`로 측정한다. DirectX 11과 1280×720 창 모드에서 소리를 켜고 프레임 상한을 60으로 설정한다. 처음 약 65프레임을 제외한 후 보행, 인사, 1인칭 전환과 정지 구간을 합친 시간을 측정해 `Review/Operator-빌드번호/pace.json`에 남긴다. 이때는 캡처나 시간 간격 고정 기능을 사용하지 않는다.
