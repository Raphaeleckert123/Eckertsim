// Grama de verdade: cada lamina nasce aqui, sem malha guardada. O mapa do chao diz a altura e onde ha grama.
#include "cena.hlsl"
struct M { float4 pos : SV_Position; float3 w : W; float3 n : N; float2 uv : UV; };
M vs_mapa(Ent e) { M s; float4x4 m = mundos[inst + e.i].m; s.w = mul(float4(e.p, 1), m).xyz; s.n = mul(e.n, (float3x3)m); s.uv = e.uv; float2 p = (s.w.xz - mapa.xy) / mapa.z; s.pos = float4(p.x, -p.y, .5 + s.w.y / 1600, 1); return s; }
float2 ps_mapa(M s) : SV_Target { float t, d; float3 n = normalize(s.n); if (n.y < 0) n = -n; return float2(s.w.y, grama_quanto(mats[mat], s.w, n, s.uv, t, d)); }
struct L { float4 pos : SV_Position; float3 w : W; float3 c : C; float3 n : N; float h : H; };
float2 chao_em(float2 p) { float2 u = (p - mapa.xy) / mapa.z * .5 + .5; if (any(u < .001) || any(u > .999)) return float2(-999, 0); return T[tx3.z].Load(int3(u * 2048, 0)).rg; }
// Mapa do chao resumido: um ponto por ladrilho de 4 m com a maior quantidade de grama dali. O processador le e nao manda ladrilho sem grama
float4 vs_ladrilho(uint i : SV_VertexID) : SV_Position { float2 t = float2((i << 1) & 2, i & 2); return float4(t * float2(2, -2) + float2(-1, 1), 0, 1); }
float ps_ladrilho(float4 q : SV_Position) : SV_Target { const float L = 2048 / 46.; int2 p = int2(q.xy), a = max(int2(floor(p * L)) - 1, 0), b = min(int2(ceil((p + 1) * L)) + 1, 2047); float m = 0; [loop] for (int y = a.y; y <= b.y; y++) [loop] for (int x = a.x; x <= b.x; x++) m = max(m, T[tx3.z].Load(int3(x, y, 0)).g); return m; }
uint mistura(uint h) { h ^= h >> 16; h *= 0x7feb352du; h ^= h >> 15; h *= 0x846ca68bu; return h ^ (h >> 16); }
L vs_relva(uint v : SV_VertexID, uint i : SV_InstanceID) {      // cinco pontos por lamina; a lista de indices (Desenho) monta os tres triangulos
	L s; s.pos = float4(0, 0, -1, 1); s.w = s.c = s.n = 0; s.h = 0; float4x4 m = mundos[inst + i].m; const float T_ = m[0].z, r0 = m[0].w, r1 = m[1].x; const uint N = recorte, k = v / 5, c = v % 5;
	uint a = mistura(asuint(int(m[0].x) * 73856093 ^ int(m[0].y) * 19349663) + k * 2654435761u), b = mistura(a + 1), e = mistura(b + 2); float2 r = float2(a & 65535, a >> 16) / 65536, q = float2(b & 65535, b >> 16) / 65536, z = float2(e & 65535, e >> 16) / 65536;
	float2 p = m[0].xy + r * T_; float d = distance(p, olho.xz); if (d < r0 || d >= r1) return s; float posto = (k + .5) / N, fr = faixa ? lerp(1, .24, saturate((d - r0) / (r1 - r0))) : lerp(1, .09, saturate((d - 4) / (r1 - 4))); fr *= relva.z; if (posto > fr) return s;
	float2 g = chao_em(p); if (g.y < .25 + .5 * q.x) return s; float borda_ = min(min(chao_em(p + float2(.7, 0)).y, chao_em(p - float2(.7, 0)).y), min(chao_em(p + float2(0, .7)).y, chao_em(p - float2(0, .7)).y));      // junto do asfalto e mais baixa
	float tufo = fbm(p * .16 + 5), alto = relva.x * lerp(.55 + .7 * tufo, .25 + 2.6 * tufo * tufo * 1.6, 1 - relva.y) * lerp(.55, 1, borda_) * (.6 + .7 * z.x) * (1 - smoothstep(r1 * .7, r1, d));      // lamina encolhe na borda dos dois aneis: o raio da grama nao anda como parede junto do carro
	float dens = (faixa ? 90 : 1000) * fr, larg = max(.0042 * sqrt(1000 / dens) * (.7 + .6 * z.y), d * .0009); float an = q.y * 6.2831853; float2 dir = float2(cos(an), sin(an)), vis = normalize(p - olho.xz + 1e-4), lado = normalize(lerp(float2(-dir.y, dir.x), float2(-vis.y, vis.x), .55));
	float2 wdir = bafo.yz; float wforca = length(wdir); wdir = wforca > .01 ? wdir / wforca : float2(.8, .6);
	float onda = ruido(p * .10 - wdir * tela.w * (1.2 + wforca * .55));      // rajada viajando na direcao do vento da sessao
	float vento = (onda - .35) * (.25 + .16 * wforca) + .05 * sin(tela.w * 5 + q.x * 40) * saturate(wforca / 5);
	float2 dobra = dir * alto * (.25 + .55 * z.y) + wdir * vento * alto + bafo.yz * alto * .012;      // inclinacao media a favor do vento + rajada
	static const float2 F[5] = {float2(-1, 0), float2(1, 0), float2(.75, .55), float2(-.75, .55), float2(0, 1)}; float2 f = F[c]; float3 w = float3(p.x, g.x - .01, p.y); w.xz += lado * f.x * larg * .5 + dobra * f.y * f.y; w.y += alto * f.y * (1 - .18 * f.y);
	s.w = w; s.pos = mul(float4(w, 1), vp); s.h = f.y; s.n = normalize(float3(dir.x * .45 + lado.x * f.x * .3, 1, dir.y * .45 + lado.y * f.x * .3)); float seca = smoothstep(.80, .95, q.x) * (1 - relva.y * .7);
	s.c = grama_cor(p) * lerp(float3(.85, .95, .8), float3(1.2, 1.12, 1.05), z.x) * lerp(1, float3(1.5, 1.15, 1.2), seca); return s;
}
float4 ps_relva(L s) : SV_Target {
	float3 v = olho.xyz - s.w; float dist = length(v); v /= dist; const float al = empoca(s.w.xz); if (al > .3 && s.h < .50 + .45 * al * step(.35, h21(floor(s.w.xz * 9)))) discard;      /* na poca so as pontas passam da agua */ float3 n = normalize(s.n), l = sol.xyz; float sm = sombra(s.w, n, dist); const float um = smoothstep(.02, .5, amb_c.w); float3 c = s.c * lerp(.55, 1.4, s.h) * lerp(1, .66, um);
	float3 r = c * saturate((dot(n, l) + .3) / 1.3) * corsol.rgb * sm; r += c * float3(1.15, 1.2, .55) * saturate(-dot(v, l) * .7 + .15) * corsol.rgb * sm * s.h * .5; r += c * lerp(amb_b.rgb, amb_c.rgb, .85) * lerp(.5, 1, s.h); if (um > 0) r += ceu(reflect(-v, n), .45, false) * um * s.h * (.03 + .30 * pow(1 - saturate(dot(n, v)), 5));      /* lamina molhada */ if (nf.x > 0) { g_px = s.pos.xy / tela.xy; } if (nf.x > 0) r += lampadas(s.w, n, v, c, 0, 1, .5, 0); return float4(ar(r, dist), 1);
}
