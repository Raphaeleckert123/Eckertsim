// Ceu ao fundo, e a passagem final: junta as amostras, exposicao, curva de filme.
#include "cena.hlsl"
Texture2DMS<float4> hdr : register(t0, space3);
struct Q { float4 pos : SV_Position; float2 t : T; };
Q vs_tela(uint i : SV_VertexID) { Q q; q.t = float2((i << 1) & 2, i & 2); q.pos = float4(q.t * float2(2, -2) + float2(-1, 1), 0, 1); return q; }
cbuffer Raio : register(b2) { float4 rx, ry, rz; };
float4 ps_ceu(Q q) : SV_Target { float2 p = q.t * 2 - 1; float3 d = normalize(rx.xyz * p.x - ry.xyz * p.y - rz.xyz); float3 c = ceu(d, 0, true); float s = dot(d, sol.xyz); c += corsol.rgb * 6 * smoothstep(.99985, .99996, s); return float4(c, 1); }
float3 filme(float3 x) { x *= 1.12; const float3x3 a = {.59719, .35458, .04823, .07600, .90834, .01566, .02840, .13383, .83777}, b = {1.60475, -.53108, -.07367, -.10208, 1.10813, -.00605, -.00327, -.07276, 1.07602}; x = mul(a, x); x = (x * (x + .0245786) - .000090537) / (x * (.983729 * x + .4329510) + .238081); return saturate(mul(b, x)); }
float4 ps_final(Q q) : SV_Target {
	float3 c = 0; float p = 0; for (int k = 0; k < (int)tela.z; k++) { float3 x = hdr.Load(int2(q.pos.xy), k).rgb; float w = 1 / (1 + max(x.r, max(x.g, x.b))); c += x * w; p += w; } c = filme(c / p);
	float2 u = q.t - .5; c *= 1 - .22 * dot(u, u); float3 s = lerp(c * 12.92, 1.055 * pow(max(c, 1e-6), 1 / 2.4) - .055, step(.0031308, c)); return float4(s + (h21(q.pos.xy) - .5) / 255, 1);
}
