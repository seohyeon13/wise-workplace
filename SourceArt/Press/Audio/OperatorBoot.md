# 플레이어 발소리

[Concrete Footsteps](https://freesound.org/people/SoftDistortionFX/sounds/465299/) · SoftDistortionFX · [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/)

콘크리트 위에서 부츠로 걷는 녹음의 [고음질 미리 듣기](https://cdn.freesound.org/previews/465/465299_5993580-hq.mp3)에서 발을 디디는 소리를 잘라 저역 잡음과 높은 주파수를 정리하고 음량을 맞췄다. 각 파일은 44.1 kHz, 16비트 모노 PCM이다.

| 파일 | 원본에서 발을 디딘 시점(초) | 용도 |
| --- | --- | --- |
| SW_OperatorBoot0, 2, 4, 6 | 1.265, 2.103, 3.794, 6.325 | 첫 번째 발 |
| SW_OperatorBoot1, 3, 5, 7 | 1.685, 2.540, 4.223, 6.752 | 반대쪽 발 |
| SW_OperatorBoot8 | 5.905, 8.814 | 두 소리를 42 ms 간격으로 겹친 착지음 |

발소리를 교체할 때는 언리얼 에디터에서 `Tools/operator_audio.py`를 실행한다. 이 스크립트는 위 아홉 파일을 가져오고 `BP_FloorOperator`의 동작 그래프를 갱신한다. 현장 작업자의 공간 음향은 별도로 유지한다.
