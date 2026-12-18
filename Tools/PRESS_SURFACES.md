# 프레스 표면과 인쇄물 재생성

생성 결과는 SourceArt/Press/Patina 및 Content/SafeFactory/Press/Patina에 보존했다. 게임 실행에는 아래 도구가 필요 없다.

## 모델과 광선 계산

- Blender 5.3.1에서 SourceArt/PressLayout.blend를 읽어 Tools/patina_model.py를 실행한다. 환경 변수 BAKE_PYTHON은 외부 Python 3.11의 실행 파일이다. UV 전개 도구 xatlas 0.0.11과 광선 교차 계산용 embreex 4.4.0.post1은 이 프로젝트의 Saved/BakeLib에만 설치했다. 소스 재생성에는 NumPy, OpenCV와 Pillow도 사용한다.
- 형상은 cm 단위로 만들고 접지부와 배선까지 반영한다. 각 면의 제1 UV에 표면 마스크를 배치한다. 기존 표지에 사용된 UV는 유지한다. patina_unwrap.py는 삼각형 대응 관계를 검사하고 작은 부품의 마스크는 중립값으로 둔다.
- 프로젝트에서 `python Tools/bake_cast.py`를 실행한다. 두 프레스의 표면마다 반구 방향 광선 32개로 빛의 가림을, 접선 방향으로 7곳을 검사해 모서리 노출을 계산한다. T_Cast01_AO와 T_Cast02_AO는 각각 일반 설비와 실습 설비용이다. 색 채널은 가시성, 모서리, 오염 순이다.
- `python Tools/bake_slab.py`는 표면 모델과 기존 물품의 바닥 투영 데이터를 합친다. 천장등 18곳을 향하는 광선을 계산해 T_Foundry에 바닥의 정적 가림, 통행 마모와 광택 변화를 기록한다. 재질에 적용하는 근사 그림자이므로 설비 배치나 조명 위치를 변경하면 다시 계산한다. 이동하는 물체에는 이 그림자가 따라가지 않는다.
- `python Tools/press_type.py`로 한국어 표지와 설비 번호를 조판한다. Blender에서 Tools/plate_mesh.py로 인쇄물 배치용 SM_PlateSet을 만든다. 명판과 계기 수치는 가상의 교육용 표시다.
- UE에서 Tools/patina_press.py를 실행한다. 기존 FBX와 텍스처는 재사용하므로 바뀐 파일만 재임포트한다. 셰이더 그래프까지 다시 생성할 때는 Saved/refresh_cast.flag 파일의 유무를 확인한다. 기본 실행은 기존 그래프를 보존한다.
- Tools/check_press.py와 Tools/test_press.py로 검증한다. 고정 카메라 비교는 README를 따른다. 다시 생성할 때에는 파일을 덮어쓰기 전에 별도 접두어로 변경 전 화면부터 남긴다.


## 입고 구역과 작업대

프로젝트에 이미 적용된 마지막 단계를 재생성할 때는 아래 순서로 진행한다. 게임 플레이에는 제작 도구가 필요 없다.

1. 기존 프레스 표면을 준비한 뒤 `python Tools/bake_stores.py`를 실행한다. 선반 5개의 메시는 Saved 아래의 개별 npz 파일로 만들어지며, 두 번째 UV에 정적 가림과 소재 분류를 기록한다. 재질 출처는 [기록](../SourceArt/Press/Stores/CREDITS.md)을 참고한다.
2. Blender에서 SourceArt/PressLayout.blend를 열고 Tools/stores_model.py를 배경 실행한다. 선반 5개와 SM_Utilities, SM_PressTags를 내보낸다. 실내 배관, 창틀, 공구, 제어함만 바꿀 때는 스크립트 인수로 `-- --utilities-only`를 추가한다. 해당 부품은 고정된 월드 좌표를 사용한다. 작업대나 소화기를 옮길 때 부속물도 함께 옮긴다.
3. `python Tools/bake_slab.py --stores`, `python Tools/depot_wear.py`, `python Tools/lot_cards.py`로 바닥의 정적 조명과 마모, 현품표 원본을 계산한다. 현품표는 4개 프레스와 3개 조립 위치에 각 2장씩 배치하며 시뮬레이션용 번호를 사용한다.
4. UE에서 Tools/install_stores.py를 실행하고 Tools/check_press.py로 저장된 상태를 확인한다. 기존 이름의 에셋은 재사용한다. 입력 파일을 변경했으면 해당 파일을 다시 임포트한다. Saved/recoat.stores 파일이 있으면 목재·골판지와 바닥 셰이더 그래프를 다시 쓴다. 완료 후 해당 파일은 다른 이름으로 옮긴다.
5. 캡처 접두어는 catalogStores로 시작하는 새 이름으로 정한다. Tools/capture_press.py로 18곳을 고정 촬영하고 Tools/review.py에 `--angles aisle racks loading press line work glass travel dies truck stock tools cart goods crane fire wall door`를 전달한다. PIE 입력 시험과 패키징 후 `python Tools/verify_mill.py 빌드폴더명 --stores`로 최신 쿠킹 결과와 참조를 검증한다.
