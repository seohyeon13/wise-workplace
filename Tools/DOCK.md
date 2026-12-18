# FL-01 지게차와 물류동

[찾아가는 길](../Review/FL01-Route.mp4) · [소리 있는 한 바퀴](../Review/FL01-Delivery.mp4) · [작업별 영상](../Review/Workcells.html#FL-01) · [상하차 사진](../Review/Workcells.html#forklift) · [찾아가는 표지](../Review/Dock-F02/directions.png)

## 플레이할 때

시작 지점에서 정면 통로를 따라간다. 천장에 ‘지게차 작업장’ 표지가 보이면 오른쪽으로 이동해 열린 셔터 안으로 들어간다. 관람 통로를 따라 왼쪽 A 공급대부터 오른쪽 B 출하대까지 걸어갈 수 있다. V로 시점을 바꾸고 마우스 오른쪽 버튼으로 운전석을 확대할 수 있다.

운전자는 NPC다. 플레이어가 탑승하거나 물류동의 난간을 넘어 차량을 조작하는 기능은 없다. 차량은 정해진 경로에서 움직인다. 주행과 상하차는 게임의 연출이며 실차 조작 교육이나 현장 주행 검증을 위한 물리 모델이 아니다.

## 공간과 동작

- 기존 24 × 40m 공장 끝에 24 × 15m 물류동을 붙였다. 원본 Hall.fbx는 그대로 둔다. 별도 모델 SM_DockLinkF01로 출입구를 열고 바닥과 난간, 랙과 조명 6개를 추가했다.
- 120초에 두 번 운반한다. A-07과 A-08이 번갈아 나오고 한 팔레트에 BR-0412 상자 여덟 개가 놓인다. 공급대와 출하대 밖의 이동은 셔터 뒤에서 처리한다. 제자리에서 다음 상자로 바뀌는 장면이 보이지 않도록 했다. 포장대 개별 상자를 실시간으로 추적해 쌓는 시스템은 없다.
- 차량과 운전자의 애니메이션은 초당 24개 표본으로 각각 만들며 동일한 시간과 경로를 공유한다. 앞차축 중심을 기준으로 각 바퀴의 주행 거리와 후륜 조향각을 구한다. 조향 손잡이, 오른손 레버, 후방 손잡이와 페달에 맞춰 팔과 다리의 관절을 계산한다.
- 모터 회전음, 후진음, 레버와 유압 장치, 팔레트 안착, 셔터와 롤러 소리는 12개 음원을 사용한다. 차량과 이송대 뼈대에 연결된 이벤트 64개가 두 번의 운반에 걸쳐 재생된다.

| 첫 운반 경과 시간 | 확인할 장면 |
| --- | --- |
| 0~6.23초 | 공급대에 직진해 포크를 팔레트 아래로 넣는다. |
| 7.38~10.87초 | 레버를 당겨 받침대에서 짐을 들어 올린다. |
| 10.87~19.01초 | 오른손으로 후방 손잡이를 잡고 몸을 돌려 후진한다. 정지한 뒤 전진으로 전환한다. |
| 19.01~32.10초 | 짐을 실은 채 직선 구간을 지나 B 출하대에 진입한다. |
| 32.10~39.88초 | 팔레트를 내려놓고 빈 포크를 뺀다. |
| 39.88~45.44초 | 팔레트가 롤러 위에서 출하구로 이동한다. |
| 45.44~60초 | 빈 차가 복귀하는 동안 공급구에서 다음 짐이 들어온다. |

## 제작과 재검사

[작업자 제작](CREW.md)에서 U03 작업복과 기존 맵을 준비한 상태가 기준이다. 사용자 실행판에는 아래 도구가 필요 없다. 모델별 버전과 시각은 [dock.json](../SourceArt/Press/Crew/dock.json)에 기록한다. 모델이나 동작을 바꿨을 때는 언리얼에 남은 에셋을 덮어쓰지 않도록 새 버전 이름으로 가져온다. 아래는 저장된 F01 바닥과 출입구, F02 차와 운전석을 처음부터 다시 만드는 순서다.

~~~powershell
$blender='C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'
python Tools/dock_build.py F01 bay slab link
& $blender -b --factory-startup --python-exit-code 1 -P Tools/dock_link.py -- F01
python Tools/dock_build.py F02 truck driver bay cards
$models='SK_DockTruckF02','SK_DockDriverF02','SM_StationDockF02','SM_StationDockSlabF01'
& $blender -b --factory-startup --python-exit-code 1 -P Tools/crew_export.py -- @models
python Tools/dock_audio.py F01
python Tools/dock_cuts.py
python Tools/check_dock.py --source
.\Tools\Player-Editor.ps1
~~~

편집기에서 Saved/flow-session.log의 ready를 확인한 뒤 다른 PowerShell에서 아래처럼 작업을 한 개씩 보낸다. 플레이 검사는 개별 로그의 PASSED와 플레이 종료를 확인하고 진행한다.

~~~powershell
Set-Content -LiteralPath Saved/surface.request -Encoding ascii -Value dock_install
~~~

| 요청 | 확인 내용 |
| --- | --- |
| dock_install | 물류동, 차량, 운전자, 조명, 소리를 기존 맵에 연결한다. Saved/dock-install.log와 Saved/dock-sound.log를 확인한다. |
| check_press | 저장한 맵을 다시 열고 [검사 기록](../Review/verification.json)의 dock과 lights를 확인한다. |
| dock_pass | 실제 플레이어가 출발점에서 물류동까지 왕복한다. [난간 검사](../Review/dock-passage.json)에는 높이 두 곳에서 측정한 접촉점 58개가 담긴다. |
| dock_view | [사진 43장](../Review/Dock-F02/)과 뼈대 위치를 저장한다. python Tools/check_dock.py로 [동작 검사](../Review/dock-contacts.json)를 갱신한다. |
| dock_play | 실제 출발점에서 W, Shift, 시선 이동, V와 우클릭 입력으로 물류동까지 이동한다. Saved/dock-play.log가 closed로 끝나면 python Tools/dock_route_video.py로 한국어 자막을 넣은 무음 영상을 만든다. |
| dock_probe | 프레스와 물류동을 함께 초당 24번 측정한다. Saved/drive-probe.log 통과 후 python Tools/verify_drive.py live와 python Tools/check_dock.py --cycle을 실행한다. [운반 두 회의 접촉 기록](../Review/dock-cycle.json)에서 운전자와 손잡이, 포크와 짐, 양쪽 이송대의 오차를 확인한다. |
| dock_reel | Saved/dock-reel.log 통과 후 python Tools/dock_film.py로 운반 영상 1,800프레임을 만든다. |
| worker_reel | 다른 작업자까지 모두 촬영한 뒤 python Tools/encode_workers.py로 전체 영상과 장면별 시간을 갱신한다. |

촬영은 언리얼 게임의 시간을 초당 30프레임에 맞추고 카메라를 옮긴다. 각 운반 영상은 60초이며 18개 시점이 이어진다. 별도 영상에는 게임과 같은 지게차 음원을 이벤트 시각과 카메라 위치에 맞춰 스테레오로 섞었다. 전체 공장 영상은 무음이다. 마지막에 done으로 편집기를 닫고 [Windows 검사](PLAYER.md#검증)를 진행한다. Test-WorkcellsBuild.ps1의 Loading과 Dispatch는 실행판에서 앞뒤 바퀴, 적재 상태, 후진 및 출하 동작을 확인할 사진 아홉 장을 저장한다.
