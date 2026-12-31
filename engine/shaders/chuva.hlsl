// Chuva em escala real: gotas soltas no mundo, cada uma com o diametro dela, e o respingo onde batem no chao.
// Tamanho pela distribuicao de Marshall-Palmer (1948): N(D) = 8000 exp(-4,1 R^-0,21 D) por m3 e mm. Queda pela velocidade terminal de Atlas (1973): 9,65 - 10,3 exp(-0,6 D) m/s: a miuda desce devagar e vai com o vento, a graudona cai quase reta.
// O risco e o caminho da gota em relacao a camera durante a exposicao; por isso inclina e estica com a velocidade do carro. cai: vento acumulado (m) e relogio (s); vrel: velocidade da camera e exposicao (s)
#include "cena.hlsl"
struct G { float4 pos : SV_Position; float2 q : Q; nointerpolation float4 cor : COR; nointerpolation float2 x : X; };
static const float2 C6[6] = {float2(-1, -1), float2(1, -1), float2(1, 1), float2(-1, -1), float2(1, 1), float2(-1, 1)};
uint mexe_(uint h) { h ^= h >> 16; h *= 0x7feb352du; h ^= h >> 15; h *= 0x846ca68bu; return h ^ (h >> 16); }
float4 sorte(uint i) { const uint a = mexe_(i * 2654435761u + 17), b = mexe_(a + 0x9e3779b9u); return float4(a & 65535, a >> 16, b & 65535, b >> 16) / 65536; }
float3 clareia(float3 p, float3 d) { float3 s = 0; if (nf.x <= 0) return s; [loop] for (int i = 0; i < 20; i++) { const float R = farois[i].p.w; if (R <= 0) continue; float3 l = farois[i].p.xyz - p; const float d2 = dot(l, l); if (d2 > R * R) continue; l /= max(sqrt(d2), .01); const float k = farois[i].d.w > -1 ? smoothstep(farois[i].d.w, 1, -dot(l, farois[i].d.xyz)) : 1, q = 1 - d2 / (R * R), c = dot(d, l); s += farois[i].c.rgb * (k * q * q / (1 + d2 * .06)) * (.12 + .88 * pow(saturate(c * .5 + .5), 6)); } return s; }
bool coberto(float3 p) { const float3 c = float3(dot(p, cabine[0].xyz) + cabine[0].w, dot(p, cabine[1].xyz) + cabine[1].w, dot(p, cabine[2].xyz) + cabine[2].w); return abs(c.x) < cabine[3].x && c.y < cabine[3].w && c.z > cabine[3].y && c.z < cabine[3].z; }
float px_(float d) { return d * 1.15 / tela.y; }      // tamanho de um ponto da tela a d metros (a tela ve ~60 graus)
G vs_chuva(uint v : SV_VertexID, uint i : SV_InstanceID) {
	G s; s.pos = float4(0, 0, -1, 1); s.q = 0; s.cor = 0; s.x = 0; const uint N = recorte, k = i / N, n = i % N; const float R = max(ceu_h.w, .3), B = k == 0 ? 3 : k == 1 ? 9 : 27, L = 4.1 * pow(R, -.21), D0 = .7;
	const float real = 8000 / L * exp(-D0 * L) * B * B * B, peso = real / N; const float4 r = sorte(i); if (peso < 1 && r.w > peso) return s;
	const float D = min(D0 - log(max(1 - sorte(i + 700001).x, 1e-4)) / L, 5.2), vt = 9.65 - 10.3 * exp(-.6 * D);
	const float3 p0 = r.xyz * B + float3(cai.x, -vt * cai.w, cai.z), q = frac((p0 - olho.xyz) / B) * B - B * .5, p = olho.xyz + q; const float d = length(q); const float some = smoothstep(B * .5, B * .38, d) * (k ? smoothstep(B / 6, B / 4.6, d) : smoothstep(.22, .5, d)); if (some <= .01 || coberto(p)) return s;
	const float3 e = (float3(vento_c.x, -vt, vento_c.y) - vrel.xyz) * vrel.w, dv = q / d; float3 x = cross(dv, e); const float lx = length(x); x = lx > 1e-5 ? x / lx : float3(1, 0, 0);
	const float w = D * .001, wt = max(w, px_(d) * 1.15), cob = w / wt; const float2 c = C6[v]; const float3 m = p + x * (c.x * wt * .5) + e * (c.y * .5) + normalize(e) * (c.y * w * .5); s.pos = mul(float4(m, 1), vp); s.q = c;
	const float rapido = saturate(w / max(length(e), w) * 9);      // gota esticada na exposicao deixa passar mais do fundo: risco comprido e fraco
	s.cor = float4(amb_c.rgb * 1.02 + amb_b.rgb * .20 + corsol.rgb * .05 + clareia(p, dv) * .30, saturate((.34 + .55 * rapido) * cob * sqrt(min(peso, 40))) * some); s.x = float2(cob, D); return s;
}
float4 ps_chuva(G s) : SV_Target {      // borda clara e miolo do fundo: a gota e uma lente
	const float a = 1 - s.q.x * s.q.x, t = smoothstep(1, .55, abs(s.q.y)); const float br = lerp(1, .72 + .62 * s.q.x * s.q.x, s.x.x); return float4(s.cor.rgb * br, s.cor.a * a * t);
}
// Respingo: a gota de 2 mm levanta uma coroa de ~1 cm por menos de um decimo de segundo e joga goticulas a 2 a 5 cm. Bate R / volume da gota por m2: 3.300 por segundo com 50 mm/h
G vs_respingo(uint v : SV_VertexID, uint i : SV_InstanceID) {
	G s; s.pos = float4(0, 0, -1, 1); s.q = 0; s.cor = 0; s.x = 0; const uint N = recorte, k = i / N; const float R = ceu_h.w, B = k ? 20 : 5, VIDA = .11; const float4 r0 = sorte(i + 40009); const float tt = cai.w / VIDA + r0.x * 31, vez = floor(tt), u = tt - vez; const float4 r = sorte(i * 7u + uint(vez) * 7919u + 3u);
	const float real = R * 66 * VIDA * B * B, peso = real / N; if (peso < 1 && r0.w > peso) return s;
	const float2 q = frac((r.xy * B - olho.xz) / B) * B - B * .5, p = olho.xz + q; float2 g; { const float2 c = (p - mapa.xy) / mapa.z * .5 + .5; if (any(c < .001) || any(c > .999)) return s; g = T[tx3.z].Load(int3(c * 2048, 0)).rg; } if (g.x < -900) return s;
	const float3 b = float3(p.x, g.x + .004, p.y); if (coberto(b)) return s; const float3 vd = b - olho.xyz; const float d = length(vd), some = smoothstep(B * .5, B * .36, length(q)) * (k ? smoothstep(1.7, 2.3, length(q)) : 1); if (some <= .01) return s;
	const float D = 1.2 + 2.2 * r.z * r.z, dentro = g.y > .5 ? .55 : 1, H = D * .0075 * dentro, W = max(H * .9, px_(d) * 1.3), cob = saturate(H * .9 / W); const float2 c = C6[v]; const float3 lado = normalize(cross(vd, float3(0, 1, 0)) + 1e-5); const float3 m = b + lado * (c.x * W) + float3(0, (c.y * .5 + .5) * max(H * 1.5, px_(d) * 1.7), 0);
	s.pos = mul(float4(m, 1), vp); s.q = float2(c.x, c.y * .5 + .5); s.cor = float4(amb_c.rgb * 1.05 + corsol.rgb * .06 + clareia(b, vd / d) * .30, some * .42 * cob * sqrt(min(peso, 9))); s.x = float2(u, r.w); return s;
}
float4 ps_respingo(G s) : SV_Target {
	const float u = s.x.x, y = s.q.y, x = s.q.x, r = .12 + .42 * sqrt(u), h = 1.1 * 4 * u * (1 - u) * .32; float a = smoothstep(.26, .0, abs(abs(x) - r * (.75 + .5 * y / max(h, .02)))) * step(y, h) * (1 - u) + smoothstep(.05, .0, y) * smoothstep(r, r * .6, abs(x)) * .5 * (1 - u);      // coroa que abre e baixa
	[unroll] for (int k = 0; k < 5; k++) { const float2 z = frac(sin(float2(k * 12.98 + s.x.y * 78.2, k * 37.7 + s.x.y * 91.3)) * 4375.5); const float2 o = float2((z.x * 2 - 1) * (.2 + .75 * u), (.35 + .6 * z.y) * 4 * u * (1 - u)); a += smoothstep(.075, .02, length((s.q - o) * float2(1, 1.4))) * (1 - .5 * u); }
	return float4(s.cor.rgb, saturate(a) * s.cor.a);
}
