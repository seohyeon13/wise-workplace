# 본단지 정문에서 해진조선까지

[주행 영상](Drive/Departure.mp4) · [조작 안내](Drive.md) · [외부 도로에서 정차](Drive/OutsideStop.png) · [옷과 달리기](Sprint.md)

본단지 1번을 선택하고 **9 → E**를 누른다. 주차장에서 출발해 정문 밖에서 우회전하면 왼쪽에 크레인과 해진조선의 긴 지붕이 보인다. 좌회전 화살표를 따라 Y1 방문 차량 입차로로 들어간다. 차 뒷부분까지 지나가면 화면이 전환된다. 방문 주차장에서 **E**로 내린 순간부터 도보 안내가 이어진다.

| 출구에서 바라본 조선소 | 큰길을 달리는 시점 |
|---|---|
| ![크레인과 경비실이 보이는 우회전 구간](Drive/Street.png) | ![차선과 좌회전 표지](Drive/Turn.png) |
| [본단지 철문](Drive/Gate.png) · [교차로](Drive/Cross.png) | [좌회전](Drive/Entry.png) · [방문차량 입차](Drive/Entrance.png) |

[슬라이더로 변경 전후 비교하기](Drive.html#compare)

## 달라진 부분

- 아스팔트의 잔골재는 월드 좌표에 맞춘 표면 스캔을 쓴다. 덧씌운 구간, 갈라진 틈, 자동차 바퀴 자국, 손상된 페인트와 종방향 이음매는 [노면과 구조물 이미지](../SourceArt/Field/Boulevard/T_Approach_diff_4k.png)에 함께 담았다. 차선 위를 지날 때 높이가 비슷한 면이 서로 깜박이지 않도록 겹친 페인트를 걷어냈다.
- 보도 쪽에 연석, 배수구, 맨홀, 전신주, 처진 전선, 굽은 가로등과 반사판을 더했다. 가로수와 관목, 풀, 원경의 수목은 기존 식생 묶음에 682개를 추가했다. 입차로로 향하는 시선과 배 뒤쪽 풍경에 맞춰 키와 위치를 조정했다.
- 공장 외벽에는 골판, 셔터, 환기구, 창호와 처마를 입혔다. 방문 등록 부스 양쪽으로 화물차가 보인다. 안쪽에는 작업장, 컨테이너, 선박과 대형 크레인이 보인다. 실제 사업장의 분위기는 [옥포조선소 사진](https://biz.chosun.com/industry/company/2023/06/05/42PSZB54AJCCTDQLTG3XM7DXZA/)과 [울산 조선소 사진](https://www.ohmynews.com/NWS_Web/View/img_pg.aspx?CNTN_CD=IE002232920)을 참고했다. 장면과 동선은 게임에 맞춰 만들었다.

## 충돌과 성능

새 표면과 구조물은 한 가지 재질로 묶었다. 차량과 닿는 실제 구조물과 장식물은 별도 메시다. 케이블과 표지의 글자, 도색, 접지 그림자에는 충돌이 없다. 정지한 시설물의 그림자는 미리 계산한다. 실시간 성능은 기기와 브라우저 상태에 따라 달라진다. [측정 구간과 결과](Drive.md#웹판-주행-성능)에서 확인할 수 있다.

기본 경로와 조향 보조, 운전자 시점, 정차와 재탑승, 도로 공사 구간과 복귀를 Windows 빌드로 검사했다. 종합 점검의 별도 테스트 슬롯에서 5개 현장의 50점을 유지한 채 도착하고, 하차 후 여섯 번째 현장까지 걸었다. [도착](Drive/Arrival.png) · [운전석](Drive/ParkCabin.png) · [하차](Drive/FootPort.png) · [다음 점검](Drive/AssignedSite.png)

## 제작 절차

[표면 원본과 라이선스](../SourceArt/Field/Boulevard/README.md)를 확인한 뒤 Tools를 PYTHONPATH에 추가한다. 노면과 표면을 업데이트할 때는 아래 순서로 실행한다.

```powershell
$env:PYTHONPATH = "$PWD\Tools"
python -m veyron.street_surface
python -m veyron.street
python -m veyron.gate
```

도로의 식생 좌표를 바꾸는 경우 [식생 생성기](../Tools/field_flora.py)로 원본 지형과 함께 다시 생성한다. `street`는 기존 좌표의 중복 추가를 건너뛴다. [도로 재질](../Tools/field_materials.py)은 언리얼 Python 명령과 `-OnlyFieldStreet` 옵션으로 저장한다. 재질을 바꾸면 Windows용 콘텐츠도 다시 쿠킹한다. [주행 검사](../Tools/test_field_drive.py)의 guide, manual --formal, roadstop, controls, detour로 입차와 도착을 확인한다.
