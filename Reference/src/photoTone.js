import { ShaderChunk } from 'three'

// ── 플레이 화면용 사진 톤 ─────────────────────────────────────────
// 플레이 중에는 후처리(EffectComposer)를 끄므로 LUT 그레이딩이 없다. 대신 three 의 CustomToneMapping 자리에
// Neutral(Khronos) 톤 매핑 + 그레이딩을 넣어, 재질 셰이더가 톤 매핑할 때 함께 계산되게 한다 (추가 패스 없음).
//  1) Neutral : 중간 밝기의 대비를 유지하고 밝은 형광등·창만 흰색 쪽으로 누른다 (ACES 는 노랗고 진하게 뜸)
//  2) 선형 공간 채도 32% ↓ (sRGB 화면 기준으로 ACES 와 비슷한 채도가 되는 값), 초록이 다른 채널보다 강한 색(에폭시 바닥의 민트색)은 추가로 ↓
//  3) 그림자는 약간 차갑게, 하이라이트는 약간 따뜻하게 (형광등 + 햇빛)
// PostFX.jsx 의 ToneMapping(NEUTRAL) + gradeColor LUT 와 같은 방향의 톤이다.
export const PHOTO_TONE_GLSL = /* glsl */`
vec3 CustomToneMapping( vec3 color ) {
	color = NeutralToneMapping( color );
	float l = dot( color, vec3( 0.2126, 0.7152, 0.0722 ) );
	float greenish = max( 0.0, color.g - max( color.r, color.b ) ) * 2.2;
	float sat = 0.68 - min( 0.12, greenish * 0.5 );
	color = mix( vec3( l ), color, sat );
	float shadow = 1.0 - smoothstep( 0.0, 0.25, l );
	float high = smoothstep( 0.35, 0.9, l );
	color += vec3( -0.006, 0.001, 0.008 ) * shadow + vec3( 0.010, 0.003, -0.010 ) * high;
	return clamp( color, 0.0, 1.0 );
}`

const DEFAULT_CUSTOM = 'vec3 CustomToneMapping( vec3 color ) { return color; }'

/** 앱 시작 시 한 번 호출. 셰이더가 컴파일되기 전에 불러야 한다 */
export function installPhotoTone() {
  const chunk = ShaderChunk.tonemapping_pars_fragment
  if (chunk.includes(DEFAULT_CUSTOM)) ShaderChunk.tonemapping_pars_fragment = chunk.replace(DEFAULT_CUSTOM, PHOTO_TONE_GLSL)
  return ShaderChunk.tonemapping_pars_fragment.includes('NeutralToneMapping( color );\n\tfloat l')
}
