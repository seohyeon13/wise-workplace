# 현장 직접 조작 검증

물건에 다가가 E를 빠르게 두 번 누르면 즉시 소지품에 들어갑니다. 집는 동안 시점이 바뀌지 않으며 영상과 획득 알림은 생략합니다. [검전기 집기](../../SafeFactoryUE_UIUX_Candidates.html#E01)에서 집기 전후를 비교할 수 있습니다.

설비 조작과 물품 설치는 필요한 경우 이유를 먼저 고르고 직접 조작합니다. 점을 길게 누르거나 손잡이를 옮기고, 선이 나오면 순서대로 따라갑니다. 방향키가 표시된 이동과 경로 따라가기 단계에서는 방향키도 쓸 수 있습니다. 확인, 닦기, 볼트 조이기, 스위치 돌리기는 표시된 지점을 마우스로 직접 조작합니다. 조작을 마치면 기존 장면이 실행되고 조치가 반영됩니다. 조작 중 Esc로 나가거나 선에서 벗어나도 점수는 깎이지 않습니다. [현장 알림](../../SafeFactoryUE_UIUX_Candidates.html#E06)은 실제로 감점된 경우에만 표시합니다.

[적용 화면과 직접 조작](../../SafeFactoryUE_UIUX_Candidates.html#MINI)에서 42개 조작과 각 사례의 적용 화면 84개를 확인할 수 있습니다. 시험 기록을 남기지 않는 연습용 화면입니다.

[전체 화면](../../SafeFactoryUE_UIUX_Candidates.html#ALL)과 확대 화면, 직접 조작에서 수정할 항목을 체크하고 메모를 적을 수 있습니다. [수정 필요](../../SafeFactoryUE_UIUX_Candidates.html#CHECKED)에는 체크한 항목만 모입니다. 체크를 풀어도 메모는 남습니다. 이 기록은 같은 브라우저에서 같은 파일을 열 때 사용할 수 있습니다.

전체 화면 상단 또는 확대 화면에서 **노란색**과 **하얀색**을 각각 누르면 UI 색상판이 열립니다. 색조 막대에서 색을 고르고 사각형에서 채도와 밝기를 조절합니다. HEX나 RGB를 직접 입력해도 됩니다. 모든 화면에 바로 반영되고 같은 브라우저에 저장됩니다. **두 색 모두 초기화**를 누르면 체크, 메모, 후보 선택은 유지하고 원래 색으로 돌아갑니다. 캡처 이미지의 UI 영역에서 색이 가까운 픽셀을 골라 바꾸는 미리보기이므로 글자 가장자리에는 원래 색이 일부 남을 수 있습니다. 게임과 웹의 색상 설정은 그대로 유지됩니다.

[화면 후보](../../SafeFactoryUE_UIUX_Candidates.html#DESIGN)에서 20개 화면의 시안 86개를 비교합니다. [진행도와 집기 안내](../../SafeFactoryUE_UIUX_Candidates.html#DESIGN-13)는 A~F, [물건과 설비 이름표](../../SafeFactoryUE_UIUX_Candidates.html#DESIGN-20)는 A~H, 나머지 화면은 A~D를 제공합니다. 각 화면 아래의 **후보 비교**로도 열 수 있습니다. 숫자 0으로 현재 화면을, 알파벳 키로 각 후보를 확대합니다. **선택**을 누르면 기존 체크와 메모를 유지한 채 후보만 저장하며, **내 선택**에서 결과를 텍스트 파일로 내려받을 수 있습니다.

- [물기 닦기](../../SafeFactoryUE_UIUX_Candidates.html#MINI-S09-09)는 젖은 부분을 순서 없이 문지르면 됩니다. 패드가 지나간 구간의 물기만 사라지고, 젖은 면적의 98%를 닦으면 남은 작은 물방울을 정리하고 행동 장면으로 넘어갑니다.
- [연결부 볼트](../../SafeFactoryUE_UIUX_Candidates.html#MINI-S08-09)와 [방호덮개 고정](../../SafeFactoryUE_UIUX_Candidates.html#MINI-S02-05) 등은 왼쪽의 큰 초록색 원 안에서 시계 방향으로 볼트당 두 바퀴씩 돌립니다. 노란 테두리가 현재 작업 중인 볼트를 가리킵니다.
- 두 작업 모두 마우스를 놓거나 원에서 벗어나도 진행한 만큼 남습니다. 체험판의 **처음부터**를 누르거나 게임에서 조작을 취소하고 다시 열면 처음부터 시작합니다.
- [스위치 돌리기](../../SafeFactoryUE_UIUX_Candidates.html#MINI-S19-02)는 흰 표시를 오른쪽에서 위로 돌립니다. [프레스 주전원](../../SafeFactoryUE_UIUX_Candidates.html#MINI-S01-02)은 위에서 오른쪽으로 돌린 다음 표시등을 확인합니다.
- [자물쇠 잠금](../../SafeFactoryUE_UIUX_Candidates.html#MINI-S01-03)은 고리에 걸고 본체를 밀어 잠그는 두 단계입니다.

## 자료 갱신

저장소 루트에서 실행합니다. 그림 생성에는 Node.js와 sharp, 브라우저 검사에는 Playwright와 Chrome이 필요합니다. 게임 검사는 Windows 게임 빌드와 기존 현장 영상 제작 도구의 Python 환경을 사용합니다. 녹화본을 만들 때는 FFmpeg도 준비합니다.

1. `node Tools/Manual/build.cjs`로 `Content/FieldData/Manual.json`과 조작 그림을 생성합니다. 저장한 게임 자료와 같은 버전으로 Windows 실행본을 빌드하고 패키징합니다.
2. 아래 명령에서 BUILD를 Builds 폴더 안의 빌드 번호로 바꿉니다. -6은 S06의 대체 조치입니다. 각 명령은 별도 검사 프로필을 사용합니다. `--keyboard`는 스페이스 바를 2초 이상 눌러도 진행되지 않는지 확인한 뒤, 방향키를 지원하는 단계는 방향키로, 나머지는 마우스로 검사합니다. 녹화는 실제 게임에서 조작 직후 재생되는 장면을 캡처합니다.

```powershell
python Tools/Manual/verify.py BUILD PierManualA 1 2 3 --capture
python Tools/Manual/verify.py BUILD PierManualB 4 5 6 -6 7 8 9 10 --capture
python Tools/Manual/verify.py BUILD PierManualC 11 12 13 14 15 16 17 18 --capture --fps 15
python Tools/Manual/verify.py BUILD PierManualD 19 20 21 22 23 24 --capture --fps 15
node Tools/Manual/pack.cjs
node Tools/Manual/test.cjs --all
python Tools/Manual/verify.py BUILD ManualDrag 2 4 5 8 9 11 13 14 15 16 18 24 --pointer
python Tools/Manual/verify.py BUILD ManualKeys 1 2 8 9 19 --keyboard
```

색상판이나 미니게임 조작 코드만 바꾼 경우 저장소 루트에서 `node Tools/UIUX/pack-palette.cjs`를 실행하면 화면과 영상을 다시 만들지 않고 갱신합니다. `node Tools/UIUX/pack-palette.cjs --verify`로 HTML이 최신인지 확인하고 `node Tools/UIUX/test-palette.cjs`로 색상 변경과 초기화, 메모 유지를 검사합니다.

`pack.cjs`는 [전체 화면 HTML](../../SafeFactoryUE_UIUX_Candidates.html#ALL)의 조작 섹션을 갱신하고 영상 84개를 파일 안에 넣습니다. 기존 파일에 포함된 영상은 다시 사용할 수 있습니다. 미니게임의 이미지와 규칙은 게임과 같은 자료에서 읽습니다. [분말 사일로 청소](../../Review/S19-Powder.mp4)에서 가연성 분말과 조치 장면을 확인할 수 있습니다.
