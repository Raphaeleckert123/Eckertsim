// Nuvens de agua, fumaca e poeira: um quadrado virado para o olho por nuvem, com borda macia
#include "cena.hlsl"
struct F { float4 pos : SV_Position; float2 q : Q; nointerpolation float4 cor : COR; nointerpolation float3 x : X; float dist : D; nointerpolation float3 fl : FL; };
// Luz dos farois e lanternas espalhada pela agua (por nuvem, no vertice): a gota joga a luz para a frente, entao farol de quem vem atras de nos ilumina pouco e lanterna ou farol contra nos acende a nevoa.
float3 espalha(float3 p, float3 d) { float3 s = 0; if (nf.x <= 0) return s; [loop] for (int i = 0; i < 20; i++) { const float R = farois[i].p.w; if (R <= 0) continue; float3 l = farois[i].p.xyz - p; const float d2 = dot(l, l); if (d2 > R * R) continue; l /= max(sqrt(d2), .01); float k = 1; if (farois[i].d.w > -1) k = smoothstep(farois[i].d.w, 1, -dot(l, farois[i].d.xyz)); const float q = 1 - d2 / (R * R), c = dot(d, l), g = .16 + .84 * pow(saturate(c * .5 + .5), 5); s += farois[i].c.rgb * (k * k * q * q / (1 + d2 / 49) * g); } return s; }
F vs_fumo(uint v : SV_VertexID, uint i : SV_InstanceID) {
	F s; float4x4 m = mundos[inst + i].m; static const float2 C[6] = {float2(-1, -1), float2(1, -1), float2(1, 1), float2(-1, -1), float2(1, 1), float2(-1, 1)}; float3 p = m[0].xyz, d = p - olho.xyz; float l = length(d); d /= max(l, .01);
	float3 lado = normalize(cross(d, float3(0, 1, .001))), cima = cross(lado, d); float a = m[2].x * 6.28 + m[2].y * (m[2].x - .5) * .8; float2 c = C[v], r = float2(c.x * cos(a) - c.y * sin(a), c.x * sin(a) + c.y * cos(a)); float3 w = p + (lado * r.x + cima * r.y) * m[0].w;
	if (dot(m[3].xyz, m[3].xyz) > 1e-4) { float3 e = m[3].xyz, x = cross(d, e); x /= max(length(x), 1e-4); float g = max(m[0].w, l * .0009); w = p + x * (c.x * g) + (c.y > 0 ? normalize(e) * g : -e - normalize(e) * g); }      // risco: faisca alongada no sentido do movimento
	s.pos = mul(float4(w, 1), vp); s.q = c; s.dist = l; s.x = m[2].xyz; s.cor = float4(m[1].rgb, m[1].w * (m[2].z > 0 ? 1 : smoothstep(1.2, 3.5, l))); s.fl = m[2].z > 0 ? 0 : espalha(p, d); return s;
}
float4 ps_fumo(F s) : SV_Target {
	if (s.x.z > 0) { float q = saturate(1 - length(s.q)); return float4(ar(s.cor.rgb * (amb_b.rgb.r * 9 + .5), s.dist), saturate(s.cor.a * q * q)); }      // luz de chuva: brilho proprio
	float r = length(s.q), n = fbm(s.q * 1.6 + s.x.x * 37 + s.x.y * .35), a = s.cor.a * smoothstep(1, .15, r + (n - .5) * .9) * (.55 + .9 * n); if (a < .004) discard;
	float3 l = amb_c.rgb * .95 + amb_b.rgb * .35 + corsol.rgb * .20; if (s.cor.r > .99) l = min(l * .62, veu() * .92);      /* agua: espalha a luz do ceu, nunca brilha mais que a nevoa do horizonte atras dela */ l += s.fl * .16; return float4(ar(s.cor.rgb * l, s.dist), saturate(a));
}
struct FM { float4 cor : SV_Target0; float4 z : SV_Target1; };
FM ps_fumo_meio(F s) { float4 c = ps_fumo(s); FM r; r.cor = float4(c.rgb * c.a, c.a); r.z = float4(s.dist, 0, 0, 1); return r; }      // meia resolucao: cor premultiplicada e a distancia da nuvem, para compor com profundidade e borda macia
