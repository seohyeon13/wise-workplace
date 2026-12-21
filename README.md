# SafeFactoryUE · 슬기로운 현장생활

[게임 실행](Play-SafeFactory.cmd)　·　[웹 실행과 제출 안내](Web/README.md)　·　[조작 안내](Tools/START-HERE.txt)　·　[50개 공정과 24개 사례](Review/Field-Work.html)　·　[설비 참고 자료](Review/Field-References.md)

[직접 조작 미니게임 42종](SafeFactoryUE_UIUX_Candidates.html#MINI)　·　[물기 닦기](SafeFactoryUE_UIUX_Candidates.html#MINI-S09-09)　·　[볼트 조이기](SafeFactoryUE_UIUX_Candidates.html#MINI-S08-09)　·　[방호덮개 고정](SafeFactoryUE_UIUX_Candidates.html#MINI-S02-05)　·　[구획선 긋기](SafeFactoryUE_UIUX_Candidates.html#MINI-S03-02)　·　[작업허가서 서명](SafeFactoryUE_UIUX_Candidates.html#MINI-S23-06)

[자유 탐방 시작 지점](SafeFactoryUE_UIUX_Candidates.html#F05)　·　[자물쇠 잠그기](SafeFactoryUE_UIUX_Candidates.html#MINI-S01-03)　·　[사일로 스위치 돌리기](SafeFactoryUE_UIUX_Candidates.html#MINI-S19-02)

[기술 소개 · 교재 제작에 사용한 공공 API 5종과 AI 에이전트](SafeFactoryUE_Tech.html)　·　[외부 API 3종 연동 계획](Review/External-APIs.md)　·　[현재 프로젝트 UI/UX 화면 모음](SafeFactoryUE_UIUX_Picker.html)　·　[사고 재연 예시](SafeFactoryUE_UIUX_Picker.html#S01)　·　[화질 비교와 성능 측정](Review/Clarity.md)　·　[성능을 고려한 실사 표현](Review/Realism.md)


[길 안내 화살표 5안 비교](SafeFactoryUE_Arrow_Candidates.html)를 열면 게임에 적용한 **5번 하단 방향계**가 먼저 보입니다. HTML은 장면별 예시 각도를 보여 줍니다. 게임에서는 카메라와 다음 길목 사이의 각도에 맞춰 화살표가 계속 회전합니다.

[선택한 UI와 이전 화면 비교](SafeFactoryUE_UIUX_Candidates.html#ALL)에서 화면별 후보와 기존 조작 모습을 확인할 수 있습니다. [적용 화면](Review/AppliedUI.html)에는 실제 게임과 웹에서 캡처한 17개 화면을 모았습니다.

UI/UX 화면 모음은 HTML 파일 하나로 열립니다. [B02에서 사고 순간의 강조 효과](SafeFactoryUE_UIUX_Picker.html#B02)를, [A10에서 현장 화질과 평균 FPS](SafeFactoryUE_UIUX_Picker.html#A10-4)를 비교할 수 있습니다. 화면마다 디자인과 동작을 따로 선택하고 메모와 함께 저장할 수 있습니다. 기존 `SafeFactory_UIUX_Picker.html`은 참고 프로젝트 자료입니다.

## Windows에서 바로 플레이하기

Windows PC에 Git과 [Git LFS](https://git-lfs.com/)를 설치한 뒤 처음 한 번만 아래 명령을 실행합니다. 실행에 필요한 게임, Python, 웹 화면은 이 저장소의 `SafeFactory/`에 들어 있습니다. 별도 실행 ZIP이나 Unreal Engine 설치는 필요 없습니다.

```powershell
git lfs install
git clone https://github.com/seohyeon13/wise-workplace.git
cd wise-workplace
.\Play-SafeFactory.cmd
```

이미 `main`을 받아 둔 경우 실행 중인 게임과 서버를 종료하고 프로젝트 폴더에서 `git pull --ff-only`로 업데이트하세요. 루트의 **Play-SafeFactory.cmd**를 더블클릭하고 창을 열어 둔 채 [게임 화면](http://127.0.0.1:8790/)에서 로그인합니다. 개발 환경이 있는 PC에서도 `SafeFactory\Play-SafeFactory.cmd`를 열면 저장소에 포함된 실행판을 사용합니다.

- GitHub의 **Download ZIP**에는 대용량 파일 대신 포인터만 들어갈 수 있습니다. Git으로 받은 폴더에서 실행 파일이 누락됐다면 `git lfs pull` 후 `.\Play-SafeFactory.cmd --check`로 확인합니다.
- 계정과 학습 기록은 이 PC의 `SafeFactory\Web\runtime`에 저장하며 Git으로 공유하지 않습니다. 기존 별도 실행 폴더의 기록은 그 폴더에 남습니다.
- 배포할 때는 새로 빌드한 실행판과 대응하는 소스를 함께 커밋하세요. 소스만 갱신해도 기존 실행 파일이 자동으로 다시 빌드되지는 않습니다. 웹 빌드를 교체한 경우 `git add -f -- SafeFactory/Web/client/dist`로 새 파일도 포함하세요.

## 개발용 빌드 직접 만들기

Windows에서 Git LFS, Unreal Engine 5.9와 호환되는 Visual Studio C++ 도구 및 Windows SDK, Python 3.14, Node.js를 준비합니다. 아래 절차는 소스를 변경하고 직접 빌드할 때 사용합니다.

프로젝트 루트의 PowerShell에서 다음 명령을 실행합니다. 엔진을 다른 경로에 설치했다면 `Tools/Build-Field.ps1`의 `UE` 값과 `Tools/Package-Press.ps1`의 `uat` 경로를 조정하세요.

```powershell
git lfs install --local
git lfs pull
.\Tools\Set-ProjectTemp.ps1
python -m venv Web\.venv
.\Web\.venv\Scripts\python.exe -m pip install -r Web\requirements.txt
npm --prefix Web/client ci
npm --prefix Web/client run build
.\Tools\Build-Field.ps1 -Target SafeFactoryUEEditor
.\Tools\Build-Field.ps1 -Target SafeFactoryUE
.\Tools\Package-Press.ps1
```

패키징에 성공하면 마지막에 나온 `FIELD_ARCHIVE` 경로의 폴더 이름을 `Web/game-build.txt`에 한 줄로 기록합니다. 예를 들어 `Builds\20261218-155622`이면 `20261218-155622`만 넣습니다. `.\Play-SafeFactory.cmd --check`로 실행 환경을 확인합니다.

## 점검 시작

[유형별 배정 미리보기](Review/Field-Guide.html)에서 **시험 배정표**를 누르면 유형을 바꿔 보며 출제 예시를 확인할 수 있습니다.

실행판은 [8790번 포트](http://127.0.0.1:8790/)에서, 직접 빌드한 개발판은 [8788번 포트](http://127.0.0.1:8788/)에서 열립니다. 로그인 후 관리자는 **점검 시작하기 → 새 점검 시작**, 교육생은 **교육 시작하기 → 새 교육 시작**을 누르세요. 진행 중인 기록이 있으면 **점검 이어하기** 또는 **교육 이어하기**에서 다음 사업장과 점수를 볼 수 있습니다. 실행 창은 플레이하는 동안 열어 둡니다.

- **현장 안내**는 위쪽 한 줄에 목표와 진행도를 표시합니다. 오른쪽 아래에 이동 중에는 Q 포드와 M 지도가, 과제 중에는 Q 포드가 표시됩니다.
- **이수 기준**은 5건 모두 각각 10점 만점에 6점 이상입니다. 한 건이라도 미달하면 같은 유형으로 5건을 다시 배정받습니다.
- **작업자와 공정 책임자**의 대화는 같은 영화 화면비를 사용합니다. 조치 이유를 맞히면 초록색 칸에 O가 약 0.9초 표시됩니다. 조치가 끝나면 근거와 사례가 바로 보입니다.

- **종합 점검과 교육생 정식 평가**는 정문에서 출발합니다. 관리자가 선택한 유형에서 총 5건을 무작위로 뽑습니다. 정문에서 첫 현장까지, 각 인계 지점에서 다음 현장까지의 [보행 거리](Review/Travel/Routes.csv)를 더해 가장 짧은 순서를 정합니다. 이미 배정한 순서는 유지합니다.
- **교육생**이 현장에 도착하면 사고 영상이 시작됩니다. 조치를 마치고 작업반장에게 인계한 뒤 사례 결과표에서 **다음 사례**를 누르세요. 하단 방향계가 현재 위치에서 다음 현장까지 길을 안내합니다. 다섯 번째 사례에서 **최종 결과 보기**를 누르면 총점과 이수 여부가 표시됩니다. **내 점검 기록 → 정식 평가**에서 회차별 결과표를 다시 볼 수 있습니다.
- **안전점검 담당자**는 흰 안전모와 네이비 점검복, 라임색 반사띠, ‘안전점검’ 등판으로 구별할 수 있습니다. K로 배색을 바꿉니다. [도로와 복장 전후 비교](Review/Drive.html#compare)에서 사진을 볼 수 있습니다.
- **관리자 페이지**에서 회사 교육 유형을 2개 이상 저장합니다. 이후 관리자의 새 종합 점검과 교육생의 새 과정은 이 유형에서 5건을 뽑습니다. 진행 중인 점검과 과정은 기존 배정을 유지합니다.
- **초대코드** 탭에서 회사 코드를 확인하고 **교육생 현황** 탭에서 교육생의 진행도와 최근 결과를 확인합니다.
- **달리기**는 W 또는 ↑를 빠르게 두 번 누르고 두 번째 입력을 유지합니다. 실외 연결로에서 계속 전진하면 걷기는 1.64에서 2.02 m/s까지, 달리기는 4.62에서 5.80 m/s까지 빨라집니다. 출입문 앞에서는 다시 속도를 낮춥니다. [달리기 모션과 접지 확인](Review/Sprint.md)
- **공장 사이 이동**은 M 지도로 경로를 확인하세요. B2 산업기계 공장 중앙 통로의 북쪽 출구는 F1 선별동으로, 동쪽 출구는 A1 프레스동으로 이어집니다.
- **개별 연습**은 설정 → 사업장별 연습에서 시작합니다. 설정 → 사례별 체험에서는 S01부터 S24까지 검색해 재연이나 예방 조치 현장으로 직접 들어갈 수 있습니다.
- **사고 재연**은 각 사고 순간에 맞춰 영상 가장자리가 붉어집니다. Tab으로 넘길 수 있습니다. 사고 직전 안내에서 점검 시작을 클릭하거나 E 또는 Enter를 누르세요.
- **물기 닦기와 볼트 조이기**는 마우스를 놓았다가 이어서 할 수 있습니다. 물기는 파란 부분 위를 자유롭게 문지르세요. 볼트는 왼쪽의 큰 초록색 원 안에서 한 개당 시계 방향으로 두 바퀴씩 돌리세요.
- **스위치와 자물쇠**는 표시를 따라 조작하세요. 스위치는 빨간 손잡이의 흰 표시를 OFF까지 돌립니다. 자물쇠는 열린 걸쇠를 고리에 건 다음 빨간 본체를 위로 밀어 잠급니다.
- **흰색 E 키**로 대화하거나 출입문을 엽니다. 물건을 집거나 설치할 때, 설비를 조작할 때는 E를 빠르게 두 번 누르세요. 물건은 같은 층에서 벽이나 닫힌 문에 가로막히지 않으면 방향에 관계없이 반경 2.6m 안에서 집을 수 있습니다. 설치와 설비 조작은 표시된 위치에서 진행합니다.
- **직접 조작** 화면에서 밝은 원을 누르거나 점선을 따라 끌어 놓으면 해당 행동 장면이 재생됩니다.
- **[조작 방법과 검사 절차](Tools/Manual/README.md)**에서 미니게임 제작 방법과 [분말 사일로 청소 재연](Review/S19-Powder.mp4)을 확인할 수 있습니다.
- **설정 → 화질**의 기본값은 화질 우선입니다. FHD(1920×1080)와 QHD(2560×1440)도 선택할 수 있습니다. 직접 고른 모드는 다음에 현장을 열 때 적용되며, 브라우저에 저장된 선택은 유지됩니다.
- **음량**은 시작 화면의 설정과 현장의 Esc 메뉴에서 0~100%로 조절합니다. 0%로 내리면 음소거되고, 현장 소리를 다시 켜면 마지막 음량으로 돌아옵니다. 같은 브라우저에서는 다음 실행에도 설정이 유지됩니다. [플레이어 발소리 출처와 제작 방법](SourceArt/Press/Audio/OperatorBoot.md)
- **화면 하단 방향계**에 이동 방향, 목적지, 남은 보행 거리가 표시됩니다. 노란 화살표가 위를 향하도록 시점을 돌린 뒤 앞으로 걸으세요. M으로 전체 경로를 확인할 수 있습니다. 현장에 도착하면 방향계가 사라지고 다음 현장으로 이동할 때 다시 나타납니다.
- **현장 알림**은 종류별로 자리가 다릅니다. 감점은 화면 위에, 이동 안내는 오른쪽 위에 뜹니다. 물건을 집으면 해당 보관 칸이 강조됩니다.
- **포드**는 Q로 엽니다. **현장 메뉴**는 Esc로 엽니다. 메뉴에서 현장 수첩을 선택하세요. 종합 점검을 중단했다면 같은 브라우저의 점검 이어하기에서 재개합니다.
- **목재 연마실 S20**에서는 안전콘을 놓은 뒤 연마 작업대 오른쪽 바닥의 접이식 울타리를 집어 난로 앞 고정점에 설치합니다. [설치 전후와 30fps 측정 기록](Review/Joinery-30fps.md)을 확인할 수 있습니다.
- **FPS 표시**는 Esc 메뉴에서 켜고 계속하기를 누릅니다. 표시 목표는 35fps 이상입니다. [측정 결과와 조건](Review/Frame35.md)에서 실제 구간별 값을 확인하세요. 이 PC의 기존 평가를 이어가려면 위의 루트 실행 파일과 같은 브라우저를 사용하세요.
- **배포**할 때는 `Submission` 아래 해당 빌드의 `SafeFactory-Web.zip` 전체를 사용합니다. 실행본에 개인 저장 기록이나 키를 추가하지 마세요.
- Windows에서 직접 실행하는 기존 메뉴와 저장 경로도 유지합니다. PowerShell에서 `.\Play-SafeFactory.cmd --native`로 엽니다. 이 방식에는 브라우저 점검 기록과 서버 보고서가 연결되지 않습니다.

## Windows 단독판 메뉴

| 시작 메뉴 | 진행 방법 |
| --- | --- |
| 1 새 평가 | 1~6으로 사고 유형을 고르고 7로 전체 선택을 전환합니다. Enter로 점검을 시작합니다. |
| 2 자유 탐방 | 세이프팩토리 본단지 입구에서 바로 시작합니다. 해진조선까지는 보행 연결로를 따라 걸어갈 수 있습니다. |
| 3 개별 연습 | 공장과 사례를 선택합니다. 연습은 평가 기록과 분리됩니다. |
| 4 · 5 · 6 | 조작 도움말, 완료한 평가 검토, 저장한 평가 이어하기입니다. |

## PP보드 분쇄기 살펴보기

웹에서는 설정 → 사례별 체험에서 S12를 검색합니다. 아래 번호 조합은 Windows 단독 실행 메뉴 기준입니다.

* **[S12 확인 영상 · 37초](Review/S12-PP.mp4)**　17초부터 앞뒤로 접근했을 때 멈추는 위치를 보여줍니다. 23초에는 분쇄물이 배출되고 31초부터 판의 인쇄 자국과 절단면이 보입니다. 연습 화면을 녹화하고 근접 촬영에는 별도 카메라를 썼습니다. 소리는 게임의 사고 재연음과 설비음을 영상에 맞춰 넣었습니다.
* **사고 연습**　시작 메뉴에서 `3 → 3 → 3 → G`를 눌러 [S12 PP보드 분쇄](Review/Field-Work.html#S12)에 들어갑니다. R로 사고를 다시 보고 E로 현장의 작업자와 대화합니다.
* **공정 자료**　[FL-12 시료 계량](Review/Field-Work.html#FL-12)과 [분쇄물 배출구](Review/Field-Work.html#FL-12/4), [PP보드 절단면](Review/Field-Work.html#FL-12/5) 사진은 별도 자료에서 볼 수 있습니다.

## 현장 조작

WASD나 방향키로 움직입니다. W 또는 ↑를 연속으로 두 번 누른 뒤 두 번째 키를 유지하면 달립니다. V로 시점을 바꾸고 M으로 지도를 엽니다. Q를 눌러 도우미 포드에게 질문할 수 있습니다.

건물 사이 연결로에서 계속 직진하면 걷기는 최대 2.02 m/s, 달리기는 최대 5.8 m/s까지 빨라집니다. B2 산업기계 공장에서 중앙 통로를 따라 북쪽으로 나가면 F1 선별동, 동쪽으로 나가면 A1 프레스동입니다. [달리기 영상](Review/Drive/Running-2.mp4)과 [상체 보정 전후 영상](Review/Drive/Running-2-Steady.mp4)에서 게임 장면을 볼 수 있습니다.

사고 재연이 끝나면 사고 전으로 돌아옵니다. 작업자에게 직접 말을 걸어 대피를 요청한 다음 현장에 표시된 물건 가까이에서 E를 두 번 눌러 집으세요. 설치 위치에서 E를 두 번 더 누르면 조치가 시작됩니다. 끝나면 노란 안전모를 쓴 작업반장을 찾아가세요.

물건과 설비는 같은 대상에서 E를 빠르게 두 번 누르세요. 첫 입력 후에도 안내 문구는 그대로 유지됩니다. 현장 화면을 한 번 클릭해 두면 대화와 조치를 마친 뒤 마우스로 바로 주위를 둘러볼 수 있습니다. M으로 지도를 확인하고 안내 경로를 따라 걸어가세요.

이 게임은 교육용 모의 상황입니다. 실제 작업에는 각 현장의 작업 절차와 허가 기준을 적용하세요.

---

<details>
<summary>이전 프레스 단독 시연판 제작 기록</summary>

아래의 조작표, 성능 수치와 도구는 이전 시연판 기준입니다. 현재 평가판은 위의 조작 안내를 따르세요.

## S01 프레스 작업장

Unreal Engine 5.9.0용 Windows 안전교육 프로토타입이다. 화면에서 고르는 조치는 복사된 웹 시나리오의 판정 규칙이다. 실제 설비 작업 지침으로 사용할 수 없다.

## 실행과 조작

당시 프레스 시연판은 흰 안전모와 주황 조끼를 입은 작업자가 3인칭으로 등장했다.

| 키 | 동작 |
| --- | --- |
| V | 3인칭과 1인칭 전환. 이동 중이나 앉은 자세도 유지된다. |
| 마우스 이동 / 우클릭 유지 | 둘러보기 / 설비 확대. 3인칭에서 우클릭하면 몸도 카메라 방향을 향한다. |
| WASD 또는 방향키 | 카메라 방향을 기준으로 이동 |
| Shift 누른 채 이동 | 달리기. 앉아 있으면 일어나서 달린다. |
| Space / C | 제자리 또는 이동 중 점프 / 앉기와 일어서기 |
| F / Q | 손 흔들기 / 시선을 따라 가리키기. Q를 길게 누르면 팔을 뻗은 채로 유지한다. 이동 중에도 가능하다. |
| K | 조끼 색을 주황 → 형광 연두 → 짙은 청색 순으로 변경. 게임을 다시 시작하면 주황색이다. |
| 1 → 2 → 3 | CP-02 주변에서 전원 차단, 잠금, 표지 부착 순으로 실습 |
| E | P-05 또는 P-06 근처에서 정지 요청, 대기 중 요청 취소, 정지 후 재가동 |
| H / R | 안내 표시 전환 / 실습 진행과 설비 상태 초기화 |
| Alt+F4 | 종료 |

시작하면 서 있는 상태다. 3인칭에서는 마우스로 몸 주위를 둘러볼 수 있다. 1인칭으로 바꾸고 시선을 내리면 [내 작업복과 안전화](Review/Operator-PIE/boots.png)가 보인다. 우클릭으로 확대하거나 1인칭 시점을 사용할 때는 몸이 시선 방향을 유지한 채로 옆걸음과 뒷걸음을 한다.

진행 방향 왼쪽의 노란 ‘정비 중’ 표지와 CP-02 명판을 찾는다. 실습은 캐릭터의 위치와 입력 순서로 판정한다. 조작 지점에서 수평 거리 86cm 이내라면 손을 뻗을 때 스위치, 잠금장치, 표지가 차례로 바뀐다. 그보다 멀어도 기존 실습 허용 거리 안이면 해당 위치를 가리킨다. 손끝의 접촉 여부는 성공 판정에 사용하지 않는다.

[작업자 비교와 영상](Review/Characters.html)을 열면 같은 위치와 작업 시점에서 촬영한 작업자 사진을 겹쳐 볼 수 있다. [플레이어 비교](Review/Characters.html#paired)에서 같은 입력으로 촬영한 이전판과 현재판을 나란히 볼 수 있다. [돌아서기](Review/Characters.html#reversal)와 [통로에서 비켜가기](Review/Characters.html#passing)로 바로 이동하거나 0.5배속을 선택할 수 있다.

[전체 동작 영상](Review/Operator-Motion.mp4)은 에디터에서 게임 시간 기준 초당 30프레임으로 촬영한 무음 영상이다. 인사, 보행, 달리기, 점프, 시점 전환, 제어반 조작에 이어 운반, 조립, 태블릿 점검과 상자 포장을 보여 준다. 마지막 장면은 부품을 든 작업자가 플레이어를 피해 지나가는 모습이다. 장면 사이에는 카메라와 작업 시점을 옮겼다.

플레이어는 기본적으로 서서 걷는다. C로 몸을 낮추거나 Shift로 다시 일어날 때 발이 바닥 아래로 들어가지 않도록 발과 무릎을 따로 맞춘다. 점프는 제자리와 이동 중의 자세가 다르고 달릴 때는 보폭에 따라 내딛는 발이 바뀐다.

## 지게차 작업장으로 가는 길

[출발점부터 물류동까지 35초 · 자막](Review/FL01-Route.mp4) · [지게차 운전 영상 60초 · 소리 포함](Review/FL01-Delivery.mp4) · [후진 자세](Review/Dock-F02/FL-check.png) · [핸들 조작](Review/Dock-F02/FL-steer.png) · [상하차 사진](Review/Workcells.html#forklift)

처음 바라보는 방향으로 통로 끝까지 간다. [‘지게차 작업장’ 표지](Review/Dock-F02/directions.png)를 따라 오른쪽으로 이동해 [열린 셔터](Review/Dock-F02/entry.png)를 통과한다. 난간 뒤에서 왼쪽 A 공급대와 오른쪽 B 출하대를 볼 수 있다. V로 1인칭 시점으로 바꾸고 마우스 오른쪽 버튼을 누르면 운전석이 확대된다.

기존 공장을 15m 늘려 360㎡의 물류동을 만들었다. FL-01은 NPC가 운전하는 전동 지게차다. 플레이어는 보행자로 물류동을 둘러볼 수 있다. 직접 탑승해서 조작하는 기능은 없다. 상자 여덟 개를 묶은 팔레트가 한 번에 하나씩 이동한다. A-07과 A-08이 번갈아 나오며 운반 한 번에 60초가 걸린다. 출하대에 내려놓은 짐은 롤러를 따라 셔터 밖으로 이동한다. 포장 공정의 상자와 물류동의 팔레트는 각각 별도로 움직인다.

## 작업자 10명과 생산 라인

[작업자별 영상과 프레스 사진](Review/Workcells.html)에서 장면을 선택하면 해당 구간으로 이동한다. [무음 영상 파일](Review/Factory-Shift.mp4)도 따로 열 수 있다. 영상은 게임 시간 기준 초당 30프레임, 195.6초다. 장면 사이에는 시점과 카메라가 바뀐다.

작업자 10명과 플레이어의 기본 복장은 남색 작업복, 주황 반사조끼, 흰 안전모로 통일했다. 현재 게임에서는 작업자 등에 근무지 코드와 직무를 표시하지 않는다. 플레이어는 K로 조끼 색을 바꿀 수 있다.

| 근무지 코드 | 장면에서 하는 일 |
| --- | --- |
| [CP-01](Review/Workcells.html#CP-01) | 평판을 집어 성형하고 대차와 소재 수량을 확인한다. |
| [CP-03](Review/Workcells.html#CP-03) | U자형 브래킷 UB-2410을 성형해 이송용 대차에 놓는다. |
| [CP-04](Review/Workcells.html#CP-04) | 별도 프레스에서 완성품을 정리하고 생산 수량을 확인한다. |
| [LG-01](Review/Workcells.html#LG-01) | 손목 단말기를 확인하고 CP-03에서 품질검사대로 부품을 옮긴다. |
| [QC-01](Review/Workcells.html#QC-01) | 브래킷의 외폭을 재고 화면에서 160.0 mm 합격을 확인한 뒤 검사표에 표시한다. |
| [LG-02](Review/Workcells.html#LG-02) | 손목 단말기를 확인하고 검사한 부품을 포장대로 옮긴다. |
| [PK-01](Review/Workcells.html#PK-01) | 출하 상자의 라벨을 읽고 검사한 부품을 포장한 다음 이송대로 보낸다. |
| [AS-03](Review/Workcells.html#AS-03) | 별도 작업대에서 가이드 롤러의 두 나사를 체결하고 지그를 돌린다. |
| [MT-02](Review/Workcells.html#MT-02) | CP-02 정비 실습의 세 가지 확인 항목을 태블릿으로 점검한다. |
| [FL-01](Review/Workcells.html#FL-01) | 지게차로 공급대의 팔레트를 들어서 출하대로 운반한다. 후진할 때 몸을 돌려 뒤를 보고, 출하대에서 포크를 뺀 뒤 빈 차로 돌아간다. |

브래킷 한 개가 CP-03 → LG-01 → QC-01 → LG-02 → PK-01을 거친다. 공정 물류와 이송 담당자는 지정된 통로에서 플레이어가 앞을 막으면 옆으로 비켜가고, 인계 전에 원래 동선으로 돌아온다. 정해진 120초 일정이 끝나면 처음부터 반복한다. 임의 경로 탐색과 대화는 지원하지 않는다.

[여섯 프레스의 밝은 청회색 외장과 남색 보조 도색](Review/Workcells.html#photos)은 CP-03의 색을 기준으로 한다. [P-05 코일](Review/Workcells.html#P-05)은 계속 풀리며 오른쪽으로 강판을 공급한다. 프레스 입구는 가공이 진행되는 동안 잠시 멈춘다. 이때 남은 길이만큼 가운데 강판이 아래로 늘어진다. 한 주기마다 같은 상태로 이어지도록 코일 바깥지름은 일정하게 유지한다.

[P-06에서 가공한 부품은 어디로 가나?](Review/HP60-Delivery.mp4) HP-60에서 구멍이 뚫린 판이 앞으로 나오면 받침대가 한 장씩 내려놓는다. 다섯 장이 쌓인 트레이는 오른쪽에서 대기한다. 다음 트레이가 차면 앞서 대기하던 트레이가 회수함 안으로 들어가고 왼쪽에서 빈 트레이가 들어온다. [성형품 배출 장면](Review/Workcells.html#P-06) · [회수 순서 사진](Review/Workcells.html#recovery) · [한 장으로 보기](Review/HP60-Sequence.png)

한 주기에 판 15장과 트레이 3개를 사용한다. 회수함 문이 닫힌 뒤 내부에서 다음 주기를 준비한다. 게임은 회수 이후의 운송과 재고 누적을 따로 계산하지 않는다.

[성형 전후 수량](Review/Workcells.html#counts)에서 CP-01·03·04의 표시창을 비교할 수 있다. 한 개를 성형하면 숫자도 하나 늘어난다. 120초 주기가 새로 시작되면 처음 수량으로 돌아간다. 정비 실습 중인 CP-02는 수량이 고정돼 있다.

[작업자별 접촉 검사](Review/worker-duties.json) · [전체 주기 검사](Review/drive-live.json) · [수량 판독 결과](Review/press-counters.json) · [조립 나사 확대](Review/Workcells-U03/screwHead1.png) · [검사표와 펜](Review/Workcells-U03/page1.png)

## 실행 화면과 검증

[플레이어 동작 전후 영상](Review/Operator-Compare.mp4) · [프레임 간격별 보행과 착지 검사](Review/operator-playback.json) · [작업자 자세 검사](Review/shift-motion.json) · [상자와 손 접촉](Review/carton-grip.json) · [버튼, 공구, 태블릿 접촉](Review/grip-ue.json) · [통로에서 마주치기](Review/crew-passage.json) · [비켜갈 때 발과 운반물](Review/aisle-motion.json)

[작업자 정면](Review/Operator-PIE/front.png) · [인사](Review/Operator-PIE/wave.png) · [연두색 조끼](Review/Operator-PIE/lime.png) · [청색 조끼](Review/Operator-PIE/blue.png) · [가리키기](Review/Operator-PIE/point.png) · [동작 검사](Review/operator-motion.json) · [관절과 밑창 검사](Review/operator-kinematics.json)

[실행판 검사](Review/Operator-20261215-164057/verification.json) · [3인칭](Review/Operator-20261215-164057/third.png) · [1인칭](Review/Operator-20261215-164057/first.png) · [앉기](Review/Operator-20261215-164057/crouch.png) · [보행](Review/Operator-20261215-164057/walk.png) · [기립](Review/Operator-20261215-164057/standing.png) · [점프](Review/Operator-20261215-164057/jump.png) · [제어반 조작](Review/Operator-PIE/use.png) · [플레이어 입력 시험](Review/operator-input.json) · [작업자 충돌 시험](Review/crew-passage.json)

[실행판의 가리키기](Review/Operator-20261215-164057/point.png) · [운반](Review/Operator-20261215-164057/Crew/pickup.png) · [조립](Review/Operator-20261215-164057/Crew/bench.png) · [통로에서 비켜가기](Review/Operator-20261215-164057/Passing/beside.png) · [점검](Review/Operator-20261215-164057/Crew/tablet.png) · [조끼와 가리키기 검사](Review/operator-fit.json)

Windows 실행판에서 1인칭으로 직접 본 설비와 동작도 확인할 수 있다.

[CP-01](Review/Operator-20261215-164057/Cells/press01.png) · [CP-02](Review/Operator-20261215-164057/Cells/press02.png) · [CP-03](Review/Operator-20261215-164057/Cells/press03.png) · [CP-04](Review/Operator-20261215-164057/Cells/press04.png) · [P-05](Review/Operator-20261215-164057/Cells/press05.png) · [P-06](Review/Operator-20261215-164057/Cells/press06.png)

[성형 전 수량](Review/Operator-20261215-164057/Cells/meter03a.png) · [성형 후 수량](Review/Operator-20261215-164057/Cells/meter03b.png) · [조립](Review/Operator-20261215-164057/Cells/drive1.png) · [지그 회전](Review/Operator-20261215-164057/Cells/index.png) · [강판 이송](Review/Operator-20261215-164057/Cells/roll2.png) · [검사 중](Review/Operator-20261215-164057/Cells/measure.png) · [판정](Review/Operator-20261215-164057/Cells/accepted.png) · [검사표 작성](Review/Operator-20261215-164057/Cells/record.png)

[배출 받침대](Review/Operator-20261215-164057/Cells/forkDown.png) · [다섯 장 적재](Review/Operator-20261215-164057/Cells/fiveUp.png) · [트레이 교체](Review/Operator-20261215-164057/Cells/trayMoving.png) · [회수 대기](Review/Operator-20261215-164057/Cells/trayQueued.png) · [회수함 진입](Review/Operator-20261215-164057/Cells/trayInside.png) · [회수 완료](Review/Operator-20261215-164057/Cells/trayClosed.png)

[물류동 제작과 검사](Tools/DOCK.md) · [플레이어 이동과 난간](Review/dock-passage.json) · [운반 두 번의 손잡이·팔레트 접촉](Review/dock-cycle.json) · [공정별 43장 비교](Review/dock-contacts.json) · [실행판 후진](Review/Operator-20261215-164057/Cells/dockReverse.png) · [실행판 출하](Review/Operator-20261215-164057/Cells/dockAway.png)

이 PC의 Intel Iris Xe에서 1280×720 창 모드로 걷기, 인사, 1인칭 전환과 대기를 [세 번 측정](Review/Operator-20261215-164057/timing.json)했다. 소리를 켜고 게임 화면 캡처와 시간 간격 고정을 끈 상태에서 실행별 평균은 52.2, 45.2, 44.1fps였고 중앙값은 45.2fps였다. 짧은 시험 결과이며 실제 플레이에서는 상황에 따라 달라진다.

[플레이어 제작 및 검증](Tools/PLAYER.md)과 [현장 작업자 제작 및 검증](Tools/CREW.md)에 모델과 블루프린트 재생성 절차가 있다. 아래 성능 수치와 개발 기록은 이전 실행판 기준이다.

## 이전 실행판 성능

[이전 Windows 플레이 화면](Review/winStoresFinal.png)은 패키지에서 직접 촬영했다. [측정 기록](Review/packaged-runs.json)에서 winMillBase는 이전 빌드, winStock은 새 맵의 기본 설정, winStockTAA와 winStockHistory는 화질 시험이다. 당시 실행 스크립트는 TSR의 프레임 기록을 출력 해상도의 100%로 설정했다. 1280×720 창과 DirectX 12로 검증한 결과, 캡처를 포함한 StoresFinal12의 시작 평균은 8.3fps다. 캡처 없는 StoresPlay12에서는 시작 평균 16.9fps, 96~747프레임의 35.9초 동안 18.1fps였다. 시작 위치에 정지한 한 번의 측정이며 이동 중 속도와 다를 수 있다.

TSR 설정 조정 전 [Windows 실행 시험](Review/stores-test.json)에서 Intel Iris Xe, 1280×720 창 모드로 DirectX 12와 DirectX 11을 각각 실행했다. 두 실행 모두 맵과 훈련 HUD를 불러왔으며 종료 코드 0이다. HUD 초기화부터 종료 요청까지의 속도는 각각 10.4fps와 7.3fps였다. 첫 화면 준비 시간이 포함된 짧은 측정이고 장시간 플레이에서는 달라질 수 있다. 이 측정 당시 실행 스크립트는 DirectX 12를 사용했다. 지금의 플레이어 실행판은 DirectX 11과 TAA를 기본으로 사용한다. 다른 PC에서 네트워크를 분리한 시험은 남았다.

## 입고 구역과 작업대

[작업장 전경](Review/catalogStores2_travel.png)과 [근접 화면](Review/millStores_equipment.png)에서 선반 다섯 대의 화물 구성, 창호와 배선, 제어함을 확인할 수 있다. [작업대](Review/catalogStores2_work.png)에 소켓과 전동 공구, 호스를 더했다. [원자재](Review/catalogStores2_stock.png)와 [가공품](Review/catalogStores2_goods.png), 조립 부품과 완제품 위치의 현품표 14개는 가상 품번과 위치별 로트 번호를 사용한다. 창문과 출입구 밖 풍경은 없다.

[새 재질 출처](SourceArt/Press/Stores/CREDITS.md)와 [재생성 순서](Tools/PRESS_SURFACES.md)를 참고한다. 비교 사진은 catalogStores0, catalogStores1, catalogStores2의 순서로 기록했다. 각 단계마다 같은 18개 시점을 썼다.

## 프레스 주물과 조명

[실물 작업장 자료](Review/sources.html)를 참고해 프레스의 상부 덮개와 전선관, 받침, 계기판을 다시 만들었다. [실습 설비](Review/catalogStores2_press.png)와 [전체 라인](Review/catalogStores2_line.png)은 같은 위치에서 비교하기 위한 장면 캡처다. 플레이 중의 자동 노출과 차이가 있다. 표면의 마모는 설비 위치와 형상을 바탕으로 만든 시뮬레이션이다.

[표면 제작 절차](Tools/PRESS_SURFACES.md)는 기존 조립 순서에서 fit_press.py 뒤에 적용한다. 재생성할 때는 patina_press.py 다음에 install_stores.py까지 실행한다. 기본 맵에는 이미 적용되어 있다. 비교 접두어는 catalogMill0, catalogMill1, catalogMill2 순이다.

## 확인 자료

[비교 갤러리](Review/index.html)에서 같은 구도의 사진을 나란히 보거나 겹쳐 볼 수 있다. [배치 검증](Review/verification.json)과 [입력 시험](Review/input-test.json)은 저장된 레벨을 다시 열어 기록했다.

- 원본 배치 54개와 천장등 18개의 위치를 대조했다. 네 프레스의 모터 방열핀 때문에 높이가 279cm에서 280.06cm로 바뀌었다. 물품의 외곽 치수는 Blender에서 새로 내보낸 모델과 비교했다. 언리얼에서 읽은 외곽 오차는 최대 0.001cm다. 실물 제품의 공차를 의미하지 않는다.
- 홀과 구획선 외 물품 32종을 [작업장과 제품 사진](Review/sources.html)을 참고해 새로 모델링하거나 보완했다. 총 54건의 배치에 재질 슬롯 536개와 재질 인스턴스 96개를 사용한다. 닫힌 셔터는 SM_LoadingShutter로 분리했다. 덕트, 배선, 설비 번호와 포장 라벨은 별도 메시 SM_Gallery로 묶었다. 조명 18개의 반경은 8.7m다. 바닥과 주요 외장은 미리 계산한 가림과 마모를 사용한다. 천장등의 동적 그림자는 끈 상태다. 외부 풍경과 별도 저사양 모드는 없다.
- 바닥·벽·도장면에 밝기, 미세 요철과 거칠기 맵을 연결했다. [스캔 재질과 실내 반사광 출처](SourceArt/textures/CREDITS.md)를 확인할 수 있다. [플레이 전경](Review/millStores_after.png)과 [근접 장면](Review/millStores_equipment.png)은 에디터 플레이 시험에서 촬영했다.
- 홀은 삼각형 충돌, 지상 설비 등 47개 배치는 단순 상자 충돌을 쓴다. 세부 틈새와 실제 보행 캡슐의 통과 검증이 남아 있다.

## 도구

모든 경로는 이 폴더 기준이다. 기본 작업에는 재가져오기가 필요 없다. 기존 맵이 있으면 `Tools/import_press.py`는 중단된다. `SourceArt`와 `Reference`는 이 프로젝트의 독립 사본이다.

1. 최초 조립용 데이터는 `Tools/stage_press.py`로 생성했다. `Tools/press_reference.py`는 Blender의 PressLayout.blend에서 경계와 재질을 추출하고, `python Tools/press_signs.py`는 GLB에 포함된 PNG를 추출한다.
2. 새 복사본에 처음 조립할 때는 UE 에디터의 Python으로 `import_press.py`, `finish_press.py`, `lighting_press.py`, `training_press.py` 순으로 실행한다. FBX는 레거시 임포터 설정 `-ini:Engine:[ConsoleVariables]:Interchange.FeatureFlags.Import.FBX=False`로 가져왔다. 후처리 스크립트는 생성한 에셋과 맵을 수정하므로 수동 편집본을 먼저 보존한다.
3. 아래 PowerShell 명령은 새 에디터 세션에서 시작 맵으로 진입해 입력 시험 후 닫는다. `Saved/pie.txt` 마지막 줄이 PASSED인지 확인한다. `python Tools/verify_review.py`는 저장된 검증값과 에셋, 비교 이미지, 입력 결과를 대조한다.

```powershell
$editor = 'D:\Epic Games\UE_5.9\Engine\Binaries\Win64\UnrealEditor-Cmd.exe'
& $editor "$PWD\SafeFactoryUE.uproject" "-ExecutePythonScript=$PWD\Tools\test_press.py" -windowed -unattended -NoSplash -NoSound -NoP4 -NoLiveCoding -NoRestoreOpenAssetTabs "-ExecCmds=t.MaxFPS 20"
Get-Content Saved/pie.txt
python Tools/verify_review.py
```

4. 전후 기록은 에디터가 열린 상태에서 `Saved/capture.txt`에 새 접두어를 쓰고 `Tools/capture_press.py`를 실행한다. 두 PNG 저장이 끝난 뒤 변경하고 다른 접두어로 같은 절차를 반복한다. `python Tools/review.py 이전접두어 이후접두어 "제목" "설명"`으로 기록을 늘린다. 플레이 화면 파일 두 개는 확장자를 뺀 이름과 `--play`를 쓴다.
5. 세부 형상 재생성은 Blender에서 PressLayout.blend를 열고 `Tools/detail_press.py`를 실행한 뒤 로컬 Python에서 `python Tools/floor_response.py`를 실행한다. NumPy와 OpenCV가 필요하다. UE 편집기에서 `Tools/photo_press.py`가 기본 재질 위에 새 형상과 표면을 연결한다. 이 스크립트는 기존 세부 메시와 텍스처를 재사용한다. FBX가 바뀌었다면 해당 에셋을 먼저 재임포트한다. `Review/prototype.json`은 부품별 초기 재질 매핑이다.
6. 실물 사진을 반영하는 단계에서는 PressLayout.blend를 Blender로 열어 `Tools/catalog_blender.py`를 실행한다. 이때 읽기 전용 기준 자료로 `SourceArt/Press/Detail/parts.json`과 `SourceArt/Press/Catalog/prior.json`을 사용한다. 이후 UE에서 `Tools/fit_press.py`를 적용하고 `Tools/check_press.py`로 검증한다. 기존 Catalog 에셋은 재사용하므로 모델을 수정했을 때는 바뀐 FBX를 먼저 재임포트한다. 최종 적용 이후 `photo_press.py`를 단독 실행하면 이전 단계로 돌아갈 수 있다.
7. 새 18개 시점은 [표면 제작 절차](Tools/PRESS_SURFACES.md)를 따른다. 기존 14개 시점을 촬영하려면 접두어를 catalog로 시작한다. 촬영 완료 후 비교 명령 끝에 `--angles press line work dies truck stock tools cart goods crane fire wall door racks`를 붙이면 된다. 비교 갤러리와 PNG 파일은 오프라인에서 볼 수 있다.
8. `Tools/Package-Press.ps1`은 Win64 Development 빌드를 만든다. 출력된 폴더 이름을 `Web/game-build.txt`에 기록한다.

</details>
