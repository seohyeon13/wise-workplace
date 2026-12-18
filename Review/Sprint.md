# 안전점검 담당자의 복장과 달리기

[달리는 속도와 보폭 비교](Drive/Sprint.mp4) · [달리기 원본](../SourceArt/models/characters/real/anim/run.glb) · [변환 코드](../Tools/player_sprint.py) · [입력 검사](../Tools/test_field_sprint.py) · [접지 측정](../Tools/check_sprint.py)

W 또는 ↑를 0.34초 안에 두 번 누르고 두 번째 입력을 유지한다. 정면으로 가속하면 전용 클립이 재생된다. 이번 변경으로 달리기 최고 속도는 **9.24 m/s에서 4.62 m/s**로 줄었다. 걷기는 기존 1.64 m/s다. 왼쪽과 오른쪽은 같은 위치에서 출발한다. 앞부분은 정상 속도이며 측면 비교는 1/3 속도로 보여 준다.

![안전점검 담당자와 일반 작업자](Drive/Park.png)

기본 복장은 네이비 점검복, 라임색 반사띠, 흰 안전모다. K를 누르면 청록색 점검복, 주황색 반사띠가 있는 짙은 회색 점검복, 네이비 점검복 순으로 순환한다. 등판은 세 가지 모두 ‘안전점검’이다. 일반 작업자는 기존 복장을 유지한다. [승차](Drive/Threshold.png)와 [조선소 하차](Drive/FootPort.png) 장면에서도 같은 기준으로 구분할 수 있다.

| 기본 네이비 | 청록 | 회색과 주황 반사띠 |
|---|---|---|
| ![기본 점검복](Drive/Web-InspectNavy.jpg) | ![청록색 점검복](Drive/Web-InspectTeal.jpg) | ![회색 점검복](Drive/Web-InspectGraphite.jpg) |

웹 배포본에서도 운전석 앞에서 F를 누르면 [손만 흔들고](Drive/Web-IgnoreF.jpg), E로 승하차하는 것을 확인했다.

## 어디에서 가져왔나

참고 프로젝트의 `client/public/models/characters/real/anim/run.glb`와 이 프로젝트의 원본은 SHA-256이 같다. 참고 프로젝트의 변환 도구에서 이 클립의 이름은 Mixamo **Standard Run**이다.

```text
90861648a629d8160cfb7782f23e72f17f7d5622c53b2dacc5bcb0dd5fbf47fb
```

원본의 골반, 상체, 어깨, 팔꿈치, 손목, 손가락과 다리 회전을 작업자 체형으로 옮겼다. 전진은 플레이어 이동에 맡기고 골반의 상하 움직임과 몸통 회전은 동작에 남겼다. 원본 캐릭터와 다른 허리 관절 높이와 팔다리 길이를 보정했다. 안전화는 발가락이 굽지 않아 실제 밑창의 최저점에 맞춰 체중을 옮기고, 발끝이 뜬 다음 다리를 회수한다.

## 움직임과 접지

좌우 두 걸음은 3.08 m이며 최고 속도에서 약 0.667초다. 발 하나가 땅에 닿는 기준 구간은 한 주기의 32/120, 약 26.7%다. 53개 뼈에 주기당 121개 키를 기록했다. 언리얼은 한 주기의 시간을 0~1초로 정규화해 저장하고, 실제 이동 거리로 재생 위치를 고른다. 캐릭터의 기본 애니메이션 그래프는 그대로 사용한다.

| 동작 | 표본 fps | 최고 속도 부근 프레임 수 | 접지 프레임 쌍 | 밀림 중앙값 | 밀림 최댓값 |
|---|---:|---:|---:|---:|---:|
| Standard Run | 24 | 52 | 26 | 0.05 cm | 1.77 cm |
| Standard Run | 30 | 64 | 33 | 0.19 cm | 1.01 cm |
| Standard Run | 60 | 127 | 72 | 0.02 cm | 0.77 cm |

Windows 실행본에서 본단지 정문 평지를 달렸다. 초속 4.60 m 이상에서 같은 안전화의 밑바닥이 연속 두 프레임 동안 지면에서 1.5 cm 미만일 때, 두 시점에서 가장 낮은 공통 밑창 점이 수평으로 이동한 거리를 쟀다. 이 표의 fps는 애니메이션 분석용으로 고정한 표본 속도다. 실시간 주행 성능은 [웹판 측정](Drive.md)에서 확인할 수 있다.

## 다시 만들기

1. 프로젝트 루트에서 `node Tools/player_source.mjs --run`으로 원본을 읽는다.
2. 작업자 골격 데이터가 있는 상태에서 `python Tools/player_sprint.py`를 실행한다. `Saved/RunReview/Sprint.json`에 골격 키가 생성된다.
3. 언리얼 에디터의 Python 명령으로 `Tools/player_sprint_import.py`를 실행해 `A_OperatorSprint`를 저장한다. 기존 그래프의 SprintAlpha와 두 발의 IK 연결도 확인한다.
4. `python Tools/inspector_patch.py`로 등판을 만들고 언리얼 Python 명령으로 `Tools/player_inspector.py`를 실행한다. `M_FieldInspector`는 플레이어의 몸에만 적용되고 원래 작업자 재질을 덮어쓰지 않는다.
5. Windows용으로 패키징한 뒤 `python Tools/test_field_sprint.py 빌드번호 새검사명 --fps 30 --capture`로 영상 프레임을 얻는다. `--side`로 측면도 볼 수 있다. 수치는 `python Tools/check_sprint.py 새검사명`으로 다시 계산할 수 있다.