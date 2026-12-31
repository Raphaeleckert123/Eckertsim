// Ceu ao fundo e a passagem final: oclusao de contato, brilho, exposicao automatica e curva de filme.
#include "cena.hlsl"
Texture2DMS<float4> hdr : register(t0, space3); Texture2DMS<float> prof : register(t1, space3);
struct Q { float4 pos : SV_Position; float2 t : T; };
Q vs_tela(uint i : SV_VertexID) { Q q; q.t = float2((i << 1) & 2, i & 2); q.pos = float4(q.t * float2(2, -2) + float2(-1, 1), 0, 1); return q; }
cbuffer Raio : register(b2) { float4 rx, ry, rz; };
float4 ps_ceu(Q q) : SV_Target {
	float2 p = q.t * 2 - 1; float3 d = normalize(rx.xyz * p.x - ry.xyz * p.y - rz.xyz); float3 c = ceu(d, 0, true); float s = dot(d, sol.xyz); c += corsol.rgb * 6 * smoothstep(.99985, .99996, s);
	if (nf.w > .3 && d.y > .02) { float3 g = d * 210; float3 k = floor(g); float h = h21(k.xz + k.y * 57.3); c += step(.9965, h) * smoothstep(.45, .1, length(frac(g) - .5)) * (h - .9965) * 14 * smoothstep(.02, .3, d.y) * nf.w; }
	return float4(c, 1);
}
float peso(float3 x) { return 1 / (1 + max(x.r, max(x.g, x.b))); }
float lum(float3 c) { return dot(c, float3(.2126, .7152, .0722)); }
// Oclusao: quanto do ceu cada ponto deixa de ver por causa do que esta a menos de um metro. x: aberto, y: distancia
float fundo(int2 p) { float d = prof.Load(clamp(p, 0, int2(tela.xy) - 1), 0); return d > 1e-7 ? .06 / d : 1e6; }
float3 lugar(int2 p) { float z = fundo(p); float2 n = (float2(p) + .5) / tela.xy * 2 - 1; return float3(n.x * length(rx.xyz) * z, -n.y * length(ry.xyz) * z, z); }
float4 ps_oclusao(Q q) : SV_Target {
	int2 p = int2(q.pos.xy) * 2; float3 o = lugar(p); if (o.z > 250) return float4(1, o.z, 0, 0);
	float3 a = lugar(p + int2(1, 0)) - o, b = o - lugar(p - int2(1, 0)), c = lugar(p + int2(0, 1)) - o, d = o - lugar(p - int2(0, 1)); float3 n = normalize(cross(abs(a.z) < abs(b.z) ? a : b, abs(c.z) < abs(d.z) ? c : d)); if (n.z > 0) n = -n;
	const float R = .9; float raio = min(R / o.z / length(ry.xyz) * tela.y * .5, tela.y * .09); if (raio < 2) return float4(1, o.z, 0, 0);
	float g = frac(52.9829189 * frac(dot(floor(q.pos.xy), float2(.06711056, .00583715)))) * 6.2831853, s = 0; const int N = 14;
	for (int k = 0; k < N; k++) { float t = (k + .5) / N, an = g + k * 2.399963; float3 v = lugar(p + int2(float2(cos(an), sin(an)) * sqrt(t) * raio)) - o; float q2 = dot(v, v), f = saturate(1 - q2 / (R * R)); s += f * f * max(0, dot(v, n) - .004 * o.z - .008) / (q2 + .0025) * sqrt(q2 + .0025); }
	return float4(saturate(1 - s * 2.6 / N), o.z, 0, 0);
}
float4 ps_alisa(Q q) : SV_Target { int2 p = int2(q.pos.xy), m = int2(tela.xy) / 2 - 1; float z = T[inst].Load(int3(p, 0)).y, s = 0, w = 0; for (int j = -2; j < 2; j++) for (int i = -2; i < 2; i++) { float2 v = T[inst].Load(int3(clamp(p + int2(i, j), 0, m), 0)).xy; float k = exp(-abs(v.y - z) / (.03 * z + .02)); s += v.x * k; w += k; } return float4(w > 0 ? s / w : 1, z, 0, 0); }
// Brilho: desce pela metade seis vezes e sobe somando
float4 ps_junta(Q q) : SV_Target { float3 c = 0; float w = 0; int2 p = int2(q.pos.xy) * 2; for (int k = 0; k < 4; k++) for (int j = 0; j < 4; j += 2) { float3 x = min(hdr.Load(min(p + int2(k & 1, k >> 1), int2(tela.xy) - 1), j).rgb, 60); float f = peso(x); c += x * f; w += f; } return float4(c / w, 1); }
float4 ps_desce(Q q) : SV_Target { float2 t = asfloat(uint2(mat, faixa)); float3 c = T[inst].SampleLevel(borda, q.t, 0).rgb * .5; for (int k = 0; k < 4; k++) c += T[inst].SampleLevel(borda, q.t + (float2(k & 1, k >> 1) * 2 - 1) * t, 0).rgb * .125; return float4(c, 1); }
float4 ps_sobe(Q q) : SV_Target { float2 t = asfloat(uint2(mat, faixa)); float3 c = 0; for (int j = -1; j <= 1; j++) for (int i = -1; i <= 1; i++) c += T[inst].SampleLevel(borda, q.t + float2(i, j) * t, 0).rgb * (2 - abs(i)) * (2 - abs(j)) / 16; return float4(c, 1); }
// Exposicao: media do logaritmo da luz, com mais peso no centro. O alfa mistura com a anterior, como o olho se acostumando
float4 ps_mede(Q q) : SV_Target { float s = 0, w = 0; for (int j = 0; j < 12; j++) for (int i = 0; i < 16; i++) { float2 u = (float2(i, j) + .5) / float2(16, 12), e = u - float2(.5, .45); float k = exp(-dot(e, e) * 5); s += log(max(lum(T[inst].SampleLevel(borda, u, 0).rgb), 1e-4)) * k; w += k; } float m = exp(s / w); return float4(clamp(pow(lerp(.33, .43, smoothstep(.35, .80, sol.y) * smoothstep(1.2, 2.4, corsol.r)) / m, .55), .62, lerp(1.35, 2.3, nf.w)), m, 0, asfloat(mat)); }
float3 filme(float3 x) { x *= 1.12; const float3x3 a = {.59719, .35458, .04823, .07600, .90834, .01566, .02840, .13383, .83777}, b = {1.60475, -.53108, -.07367, -.10208, 1.10813, -.00605, -.00327, -.07276, 1.07602}; x = mul(a, x); x = (x * (x + .0245786) - .000090537) / (x * (.983729 * x + .4329510) + .238081); return saturate(mul(b, x)); }
float aberto(int2 p) {      // junta os quatro vizinhos da oclusao que estao na mesma distancia
	float z = fundo(p); float2 u = (float2(p) + .5) / 2 - .5; int2 b = int2(floor(u)), m = int2(tela.xy) / 2 - 1; float2 f = u - b; float s = 0, w = 1e-5; for (int k = 0; k < 4; k++) { int2 o = int2(k & 1, k >> 1); float2 v = T[faixa].Load(int3(clamp(b + o, 0, m), 0)).xy, g = lerp(1 - f, f, float2(o)); float x = (g.x * g.y + .01) * exp(-abs(v.y - z) / (.04 * z + .02)); s += v.x * x; w += x; } return w > 2e-5 ? s / w : 1;
}
// Chuva: gotas em tubos em volta da direcao por onde elas chegam na camera. Parado caem de cima; andando vem de frente.
float gotas(float3 d, float z) {
	float3 R = normalize(float3(rx.w, ry.w, rz.w)), U = normalize(cross(R, abs(R.y) > .9 ? float3(1, 0, 0) : float3(0, 1, 0))), V = cross(R, U); float cs = dot(d, R), sn = sqrt(max(1e-4, 1 - cs * cs)), fi = atan2(dot(d, V), dot(d, U)) / 6.2831853 + .5, s = 0; static const float D[4] = {1.3, 2.6, 5, 9};
	for (int k = 0; k < 4; k++) { if (z < D[k] / sn) continue; float n = floor(D[k] * 62), x = fi * n, ce = floor(x), h = h21(float2(ce, k * 17.3)), c = 1.9, t = (D[k] * cs / sn + sol.w) / c + h * 13; float h2 = h21(float2(ce + k * 91.1, floor(t))), comp = clamp(corsol.w * .014, .10, .9) / c, u = frac(t) - h2 * (1 - comp);
		float larg = max(.0016 / D[k] / 6.2831853 * n, fwidth(x) * .6); if (larg > .5) continue; s += step(h2 * .999, saturate(.05 + ceu_h.w * .035)) * step(0, u) * step(u, comp) * smoothstep(larg, 0, abs(x - ce - .5)) * saturate(.0016 / D[k] / 6.2831853 * n / larg * 2.2) * smoothstep(.03, .2, sn); }
	return s;
}
float3 resolve(int2 p) { p = clamp(p, int2(0, 0), int2(tela.xy) - 1); float3 c = 0; float w = 0; for (int k = 0; k < (int)tela.z; k++) { float3 x = hdr.Load(p, k).rgb; float f = peso(x); c += x * f; w += f; } return c / w; }
// Temporal (TAA): junta o quadro resolvido com o historico reprojetado pela profundidade. Sem vetores de movimento: o que se mexe sozinho (carro rival, spray) e contido pelo corte na vizinhanca do quadro atual, pela rejeicao quando a distancia nao bate (desoclusao) e por menos peso do historico onde a imagem anda depressa. Custo: um passe em tela cheia com 5 resolucoes MSAA por ponto, mais dois historicos em HDR; com escala abaixo de 100% a passagem final amplia o historico acumulado (ampliacao temporal, sem reconstrucao aprendida)
float4 ps_taa(Q q) : SV_Target {      // inst: historico do quadro anterior; alfa do alvo: distancia da vista, para a rejeicao do quadro seguinte
	int2 p = int2(q.pos.xy); float3 c = resolve(p); float d = 0; for (int k = 0; k < (int)tela.z; k++) d = max(d, prof.Load(p, k)); float dist = d > 1e-7 ? min(.06 / d, 900) : 900;
	if (taa.w < .5) return float4(c, dist);
	float2 n = (float2(p) + .5) / tela.xy * 2 - 1 + taa.xy; float3 w = olho.xyz + (rx.xyz * n.x - ry.xyz * n.y - rz.xyz) * dist; float4 h = mul(float4(w, 1), vp0); if (h.w < .06) return float4(c, dist);
	float2 u = h.xy / h.w * float2(.5, -.5) + .5; if (any(u < 0) || any(u > 1)) return float4(c, dist);
	float4 ant = T[inst].SampleLevel(borda, u, 0); if (abs(ant.a - h.w) > max(.6, .03 * h.w)) return float4(c, dist);      // o que estava ali nao e o que esta aqui: nao arrasta fantasma
	float3 mn = c, mx = c; const int2 V[4] = {int2(1, 0), int2(-1, 0), int2(0, 1), int2(0, -1)}; for (int k = 0; k < 4; k++) { float3 v = resolve(p + V[k]); mn = min(mn, v); mx = max(mx, v); }
	float3 meio = (mn + mx) * .5, metade = (mx - mn) * .575 + .01 + meio * .03; float3 hist = clamp(ant.rgb, meio - metade, meio + metade);
	float vel = length((u - q.t) * tela.xy); float w_hist = lerp(.86, .45, saturate(vel / 28));
	return float4(lerp(c, hist, w_hist), dist);
}
struct FC { float4 cor : SV_Target; float z : SV_Depth; };
FC ps_fumo_comp(Q q) {      // inst: spray premultiplicado em meia resolucao; faixa: distancia da nuvem mais perto, idem
	float4 s = T[inst].SampleLevel(borda, q.t, 0); if (s.a < .004) discard;
	float zd = T[faixa].Load(int3(min(int2(q.t * tela.xy * .5), int2(tela.xy * .5) - 1), 0)).r;
	float suave = saturate((fundo(min(int2(q.t * tela.xy), int2(tela.xy) - 1)) - zd) / max(.35, zd * .04));      // nuvem encostando no carro ou no chao some aos poucos em vez de cortar seca
	FC r; r.cor = float4(s.rgb * suave, s.a * suave); r.z = zd > 0 && zd < 1e3 ? .06 / zd : 0; return r;      // a profundidade do spray testa contra a da cena amostra a amostra
}
float4 ps_final(Q q) : SV_Target {      // recorte = 1: a cena foi feita em outro tamanho; junta os quatro pontos vizinhos
	const int2 px = recorte ? min(int2(q.t * tela.xy), int2(tela.xy) - 1) : int2(q.pos.xy); float3 c;
	if (taa.z >= 0) { c = T[(uint)taa.z].SampleLevel(borda, q.t, 0).rgb; const float2 d = 1 / tela.xy; const float3 a = T[(uint)taa.z].SampleLevel(borda, q.t + float2(d.x, 0), 0).rgb, b = T[(uint)taa.z].SampleLevel(borda, q.t - float2(d.x, 0), 0).rgb, g = T[(uint)taa.z].SampleLevel(borda, q.t + float2(0, d.y), 0).rgb, f = T[(uint)taa.z].SampleLevel(borda, q.t - float2(0, d.y), 0).rgb; c = clamp(c + (c - (a + b + g + f) * .25) * .18, min(c, min(min(a, b), min(g, f))), max(c, max(max(a, b), max(g, f)))); }      // historico ja resolvido e acumulado; a mesma nitidez leve, sem halo
	else { float p = 0; c = 0; if (recorte) { const float2 g = q.t * tela.xy - .5, f = frac(g); const int2 b = int2(floor(g)); for (int j = 0; j < 4; j++) { const int2 o = int2(j & 1, j >> 1); const float2 m = lerp(1 - f, f, float2(o)); for (int k = 0; k < (int)tela.z; k++) { float3 x = hdr.Load(clamp(b + o, 0, int2(tela.xy) - 1), k).rgb; float w = peso(x) * (m.x * m.y + 1e-4); c += x * w; p += w; } } } else for (int k = 0; k < (int)tela.z; k++) { float3 x = hdr.Load(px, k).rgb; float w = peso(x); c += x * w; p += w; } c /= p;
		if (!recorte) { const float3 a = resolve(px + int2(1, 0)), b = resolve(px - int2(1, 0)), d = resolve(px + int2(0, 1)), f = resolve(px - int2(0, 1)); c = clamp(c + (c - (a + b + d + f) * .25) * .18, min(c, min(min(a, b), min(d, f))), max(c, max(max(a, b), max(d, f)))); } }      // nitidez leve: compara com os vizinhos ja com o serrilhado resolvido, antes da oclusao e da chuva, e nunca passa do mais claro nem do mais escuro deles (sem halo)
	const float e = T[mat].Load(int3(0, 0, 0)).x;
	c *= lerp(1, aberto(px), .92 - .50 * smoothstep(.20, .9, lum(c) * e));      // o sol direto quase nao sente a oclusao
	if (ceu_h.w > .05 && tom.y < .5) { float2 p2 = q.t * 2 - 1; float3 d = rx.xyz * p2.x - ry.xyz * p2.y - rz.xyz; float l = length(d); const float go = saturate(gotas(d / l, fundo(px) * l) * .42); float3 cg = amb_c.rgb * 1.15; if (otica.y > .5 && go > .002) cg = max(T[inst].SampleLevel(borda, float2(1 - q.t.x, lerp(.55, .10, q.t.y)), 0).rgb * .40, amb_c.rgb * .35) * .55 + cg * .55;      /* a gota que cai mostra o ceu e as luzes da cena, invertidos e borrados */ c = lerp(c, cg, go); }
	c = filme(lerp(c, T[inst].SampleLevel(borda, q.t, 0).rgb / 3, .045 + .05 * nf.w) * e);
	{ const float p = smoothstep(.35, .80, sol.y) * smoothstep(1.2, 2.4, corsol.r); c = lerp(c, c * smoothstep(-.10, .42, lum(c)) * 1.10, .55 * p); c = max(0, lerp(lum(c), c, 1 + .16 * p)); }      // sol a pino: preto mais fundo e cor mais viva
	if (tom.x > 0) {      // correcao de cor, calibrada em 31/12/2026 pela grama e pelo asfalto de seis fotos de corrida: tira o amarelo do sol alto, leva a grama do limao para o verde e firma as sombras
		const float p = smoothstep(.35, .80, sol.y) * smoothstep(1.2, 2.4, corsol.r); float3 g = c * lerp(1, float3(.965, 1, 1.045), p); const float mx = max(g.r, max(g.g, g.b)) + 1e-5, ma = smoothstep(.02, .22, (min(g.r, g.g) - g.b) / mx) * smoothstep(.80, .97, g.g / (g.r + 1e-5));
		g = lerp(g, g * float3(.80, .90, 1.04), ma); g = lerp(g, lum(g), .10 * ma); const float y = max(lum(g), 1e-5); float z = y * pow(y / .19, .16 * lerp(.25, 1, p)); z = y > .19 ? lerp(z, y, smoothstep(.19, .95, y)) : z; c = lerp(c, saturate(g * z / y), tom.x); }
	float2 u = q.t - .5; c *= 1 - .22 * dot(u, u); float3 s = lerp(c * 12.92, 1.055 * pow(max(c, 1e-6), 1 / 2.4) - .055, step(.0031308, c)); return float4(s + (h21(q.pos.xy) - .5) / 255, 1);
}
