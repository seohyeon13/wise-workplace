# SafeFactoryUE 화면 모음 관리

[완성된 HTML](../../SafeFactoryUE_UIUX_Picker.html)은 Chrome 또는 Edge에서 파일 하나로 열 수 있습니다. 실행용 게임 ZIP과 별도로 둡니다. [A10에서 화질](../../SafeFactoryUE_UIUX_Picker.html#A10-4)을, [B02에서 사고 강조 효과](../../SafeFactoryUE_UIUX_Picker.html#B02)를 비교합니다. 검토 목록은 브라우저에 저장됩니다. 다른 PC로 옮기기 전에는 선택 목록에서 JSON을 저장하세요.

특정 화면으로 연결하려면 파일 주소에 화면 ID를 붙입니다. 예를 들어 `#B02`는 B02의 첫 상태, `#A10-4`는 A10의 네 번째 상태입니다. A10에 들어가는 측정표는 [S20-fps.json](../../Review/Clarity/S20-fps.json)에서 읽습니다. 실측을 다시 하면 정지, 걷기, 회전의 구간 평균을 표와 측정 문서에 함께 반영하세요.

C01의 Esc 메뉴에서 현장 수첩을 엽니다. F05의 사업장 선택에서 1을 누르면 출발 위치가 열리고, 9를 누르면 차량 앞을 볼 수 있습니다. 사고 재연 중 Space, R, Enter는 게임에 영향을 주지 않습니다. 피커에서 특정 장면을 찾을 때는 영상 아래 재생 막대를 사용하세요.

## 제작 환경

F03은 탑승부터 G1 출구, 교차로 우회전, 해진조선 정문 좌회전, 단지 안 주차와 하차까지 17개 상태를 보여 준다. E로 탑승한 뒤 W로 주행 캡처를 넘긴다. D와 A는 회전 장면, V는 시점 전환, 주차 후 E는 하차에 대응한다. 캡처는 `Review/Drive`에 보관한다. 게임 내용이 바뀌면 `Tools/test_field_drive.py`의 controls와 guide 경로를 실행해 교체하고 `node Tools/UIUX/build.cjs --assets`로 조립한다. `node Tools/UIUX/test.cjs links`는 승차부터 도착까지 키 이동을 검사한다.

명령은 Windows PowerShell에서 프로젝트 루트를 기준으로 실행합니다. `Web/client/node_modules`에 Vue, Vue SFC 컴파일러, esbuild, Noto Serif KR이 필요합니다. Node에서 `sharp`, `playwright`를 찾을 수 있어야 하며 설치된 Chrome을 사용합니다. 별도 경로에 설치한 경우 해당 `node_modules` 경로를 `NODE_PATH`로 지정합니다.

- `catalog.cjs`에 화면, 진행 순서, 스타일, 입력과 파일 경로를 정의합니다.
- `fixture.py`가 Django의 메모리 데이터베이스와 프로젝트의 채점 코드를 사용해 가상 학습 기록을 만듭니다. `preview.js`는 이 예시로 Vue 화면을 엽니다. 실제 계정과 서버로 연결하지 않습니다.
- `Stage.vue`는 Vue 미리보기와 언리얼 캡처, 사고 재연 동영상을 표시합니다. 현장 조작은 캡처 사이의 이동으로 재현합니다.
- 기존 `SafeFactory_UIUX_Picker.html`에서 비교용 화면과 글꼴, 이용 조건을 읽습니다. 기존 HTML은 유지합니다.
- `Saved/UEPicker`의 `example.json`, `images`, `web`, `movies`, `poster`는 다시 조립할 때 사용하는 자료입니다. 완성한 HTML에는 이 자료가 포함됩니다.

## 다시 만들기

목록의 설명, 바깥 UI, CSS 또는 동작만 바뀌었다면 아래 명령으로 조립합니다.

```powershell
node Tools/UIUX/build.cjs
python Tools/UIUX/verify_movies.py --decode
```

`verify_movies.py`는 각 사례의 MP4와 HTML 안에 저장된 바이트를 대조한 뒤 실제 프레임 수와 영상·오디오 형식을 검사합니다. `--decode`는 24편 전부를 디코딩합니다. 검토용 사본은 `--html Saved/UEPicker/review-preview.html`을 추가해 같은 방식으로 검사합니다.

게임의 웹 화면, 샘플 기록이나 캡처 구성이 바뀌었다면 아래 명령으로 웹 미리보기와 이미지를 갱신합니다.

```powershell
& .\Web\.venv\Scripts\python.exe Tools/UIUX/fixture.py
node Tools/UIUX/build.cjs --web --assets
```

장면 캡처만 바뀌었다면 `node Tools/UIUX/build.cjs --assets`를 사용합니다. `Web/runtime/proofs`, `Web/media/stills`, `Review/Clarity`와 `Saved/FieldReview/Tests` 아래의 `KeyScreensD`, `KeyCallC`, `JoineryFinal`, `ShiftBaseline24`, `KeyImpact24`가 이미지 입력입니다.

## 게임 재촬영과 비교

기존 화면은 `KeyScreensD`, `KeyCallC`에, [가장자리 효과 비교](../../Review/Clarity.md)에 쓴 두 촬영본은 `ShiftBaseline24`와 `KeyImpact24`에 보관합니다. 두 기록을 다시 비교하려면 아래 명령만 실행합니다.

```powershell
python Tools/UIUX/verify_impact.py ShiftBaseline24 KeyImpact24
```

새 빌드를 촬영하려면 게임을 종료한 상태에서 실행합니다. 결과가 겹치지 않도록 별도 이름을 씁니다. 화면 모음에 채택할 때만 `build.cjs`의 입력 경로를 변경합니다.

```powershell
$activeBuild = (Get-Content -LiteralPath Web/game-build.txt -Raw).Trim()
$stamp = Get-Date -Format yyyyMMddHHmmss
$cases = 1..24
python Tools/UIUX/capture.py "PickerScreens$stamp" --build $activeBuild
python Tools/test_replay_impact.py $activeBuild "Impact$stamp" @cases
python Tools/UIUX/verify_impact.py ShiftBaseline24 "Impact$stamp"
```

비교에는 NumPy와 Pillow가 필요합니다. `--cases 1 20 24`를 추가하면 대표 사례 세 개만 비교합니다. `--json`에 저장 경로를 지정하면 가장자리 불투명도와 가장자리·중앙·자막 영역의 RGB 평균 절대 차이가 순서대로 기록됩니다.

## 재연 동영상 갱신

`Saved/MediaTools/ffmpeg.exe`와 게임의 `Content/FieldData/Cues` 음원을 사용합니다. 아래 여섯 묶음은 `build.cjs`의 표지 추출 경로와 맞습니다. 전체 재촬영에는 중간 PNG만 약 4.6GiB가 필요합니다. 기존 MP4를 다시 쓰므로 바뀐 사례만 촬영해도 됩니다.

```powershell
python Tools/UIUX/record.py ShiftClipA 1
python Tools/UIUX/record.py ShiftClipB 2 3 4 5
python Tools/UIUX/record.py ShiftClipC 7 8 9 10 11
python Tools/UIUX/record.py ShiftClipD 12 13 14 15 16
python Tools/UIUX/record.py ShiftClipE 18 19 20 22 23
python Tools/UIUX/record.py ShiftClipY 6 17 21 24
node Tools/UIUX/build.cjs --assets
```

## 브라우저 검사

```powershell
foreach ($mode in 'smoke','all','interact','revision','choices','layout','links') {
    node Tools/UIUX/test.cjs $mode
    if ($LASTEXITCODE) { throw $mode }
}
```

루트 파일을 덮어쓰기 전에 검사할 때는 `node Tools/UIUX/build.cjs --assets --preview`로 검토본을 만들고 위 검사에 한해 `$env:SF_PREVIEW="1"`을 설정합니다. 검사가 끝나면 `Remove-Item Env:SF_PREVIEW`로 해제합니다. 기존 메모는 `node Tools/UIUX/test.cjs notes <내보낸 JSON 경로>`로 원본 메모를 건드리지 않고 별도 브라우저에서 확인할 수 있습니다.

대표 화면과 전체 상태, 재연 24개, 진행 순서, 화질 비교, 기록 내보내기·가져오기와 작은 화면 배치를 검사합니다. 오류나 외부 HTTP 요청이 발생하면 실패합니다. 결과 캡처는 `Saved/UEPicker/check`에 저장됩니다.
