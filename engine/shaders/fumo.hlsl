// Nuvens de agua, fumaca e poeira: um quadrado virado para o olho por nuvem, com borda macia
#include "cena.hlsl"
struct F { float4 pos : SV_Position; float2 q : Q; nointerpolation float4 cor : COR; nointerpolation float2 x : X; float dist : D; };
F vs_fumo(uint v : SV_VertexID, uint i : SV_InstanceID) {
	F s; float4x4 m = mundos[inst + i].m; static const float2 C[6] = {float2(-1, -1), float2(1, -1), float2(1, 1), float2(-1, -1), float2(1, 1), float2(-1, 1)}; float3 p = m[0].xyz, d = p - olho.xyz; float l = length(d); d /= max(l, .01);
	float3 lado = normalize(cross(d, float3(0, 1, .001))), cima = cross(lado, d); float a = m[2].x * 6.28 + m[2].y * (m[2].x - .5) * .8; float2 c = C[v], r = float2(c.x * cos(a) - c.y * sin(a), c.x * sin(a) + c.y * cos(a)); float3 w = p + (lado * r.x + cima * r.y) * m[0].w;
	s.pos = mul(float4(w, 1), vp); s.q = c; s.dist = l; s.x = m[2].xy; s.cor = float4(m[1].rgb, m[1].w * smoothstep(1.2, 3.5, l)); return s;
}
float4 ps_fumo(F s) : SV_Target {
	float r = length(s.q), n = fbm(s.q * 1.6 + s.x.x * 37 + s.x.y * .35), a = s.cor.a * smoothstep(1, .15, r + (n - .5) * .9) * (.55 + .9 * n); if (a < .004) discard;
	float3 l = amb_c.rgb * .95 + amb_b.rgb * .35 + corsol.rgb * .20; return float4(ar(s.cor.rgb * l, s.dist), saturate(a));
}
