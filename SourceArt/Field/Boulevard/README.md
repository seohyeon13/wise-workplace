# 외부 도로용 원본

[Poly Haven의 CC0 라이선스](https://polyhaven.com/license)로 공개된 표면 스캔을 사용했다. 아래 항목은 배포 게임에서 쓰는 파생 재질의 원본 페이지다. 원본 사진을 웹에서 실시간으로 불러오지 않는다.

| 표면 | 내려받은 파일 |
|---|---|
| [worn asphalt](https://polyhaven.com/a/worn_asphalt) | [worn_asphalt_diff_1k.jpg](worn_asphalt_diff_1k.jpg) · [worn_asphalt_arm_1k.jpg](worn_asphalt_arm_1k.jpg) · [worn_asphalt_nor_dx_1k.jpg](worn_asphalt_nor_dx_1k.jpg) |
| [asphalt 01](https://polyhaven.com/a/asphalt_01) | [asphalt_01_diff_1k.jpg](asphalt_01_diff_1k.jpg) |
| [road damaged clean](https://polyhaven.com/a/road_damaged_clean) | [road_damaged_clean_diff_1k.jpg](road_damaged_clean_diff_1k.jpg) |
| [concrete pavement](https://polyhaven.com/a/concrete_pavement) | [concrete_pavement_diff_1k.jpg](concrete_pavement_diff_1k.jpg) |
| [concrete layers](https://polyhaven.com/a/concrete_layers) | [concrete_layers_diff_1k.jpg](concrete_layers_diff_1k.jpg) |
| [rusty metal shutter 02](https://polyhaven.com/a/rusty_metal_shutter_02) | [rusty_metal_shutter_02_diff_1k.jpg](rusty_metal_shutter_02_diff_1k.jpg) |
| [withered grass](https://polyhaven.com/a/withered_grass) | [withered_grass_diff_1k.jpg](withered_grass_diff_1k.jpg) |
| [interlocking concrete pavers](https://polyhaven.com/a/interlocking_concrete_pavers) | [interlocking_concrete_pavers_diff_1k.jpg](interlocking_concrete_pavers_diff_1k.jpg) |
| [brown mud leaves 01](https://polyhaven.com/a/brown_mud_leaves_01) | [brown_mud_leaves_01_diff_1k.jpg](brown_mud_leaves_01_diff_1k.jpg) |
| [box profile metal sheet](https://polyhaven.com/a/box_profile_metal_sheet) | [box_profile_metal_sheet_diff_1k.jpg](../Surfaces/box_profile_metal_sheet_diff_1k.jpg) |
| [factory wall](https://polyhaven.com/a/factory_wall) | [factory_wall_diff_1k.jpg](../Surfaces/factory_wall_diff_1k.jpg) |

[도로 생성 코드](../../../Tools/veyron/street_surface.py)가 이 표면들을 높낮이와 색상에 맞게 조합한다. 두 번째 공장과 표지판의 명칭은 게임 안의 해진조선을 기준으로 제작했다. 차선, 글자, 노면 균열, 타이어 자국, 고정 그림자, 창문, 건물의 노후 흔적을 함께 구웠다. [완성본](T_Approach_diff_4k.png)은 4096×4096 이미지이며 위쪽 2560픽셀이 바닥이다. 나머지 영역은 연석과 도로 시설물, 건물 외피와 표지판에 쓴다.

현장 배치, 검증, 제작 절차는 [도로와 조선소](../../../Review/Street.md)를 참고한다.
