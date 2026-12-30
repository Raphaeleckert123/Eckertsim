// Cena: chao, carro, arvores. Luz do sol com sombra em 4 faixas, ceu como luz ambiente, GGX e verniz.
#pragma pack_matrix(row_major)
cbuffer Peca : register(b0) { uint inst, mat, faixa, recorte; float alfa; };      // alfa: do desenho, nao do material (compartilhado); 1 = solido, ghost do pit usa menos
cbuffer Quadro : register(b1) { float4x4 vp, luz[4]; float4 olho, sol, corsol, solo, faixas, tela; uint4 tx, tx2, tx3; float4 mapa, relva, ceu_z, ceu_h, amb_c, amb_b, nf; struct { float4 p, d, c; } farois[20]; float4x4 vp0; uint4 refl; float4 frente, vidro, bafo, rastro[6]; uint4 telha[36]; float4 cabine[4]; float4 taa; };      // taa: tremida subponto em NDC, indice do historico acumulado (-1 desligado), historico anterior vale      // telha: que lampadas alcancam cada um dos 16 x 9 pedacos da tela      // vidro: agua, quanto ja correu (m), velocidade, forca do vento. bafo: embacado por dentro, vento x e z (m/s). rastro: carros perto (posicao x e z, velocidade x e z)      // frente: para que lado esta a pancada mais forte, quanto escurece e de que largura      // nf: quantas lampadas, forca das luzes acesas, telas, noite
struct Mat { float4 cor; float metal, aspero, verniz, corte; float3 brilho; int tex; int tipo; int normal; float2 sobra; };
struct Lugar { row_major float4x4 m; }; StructuredBuffer<Lugar> mundos : register(t0, space1); StructuredBuffer<Mat> mats : register(t1, space1);
Texture2D T[] : register(t0, space0); Texture2DArray<float> sombras : register(t0, space2);
SamplerState liso : register(s0); SamplerComparisonState comp : register(s1); SamplerState borda : register(s2);
struct Ent { float3 p : POSITION; float3 n : NORMAL; float2 uv : TEXCOORD; uint i : SV_InstanceID; };
struct Sai { float4 pos : SV_Position; float3 w : W; float3 n : N; float2 uv : UV; nointerpolation float2 eixo : EIXO; nointerpolation float troca : TROCA; nointerpolation float3 um : UM; float3 loc : LOC; nointerpolation float disco : DISCO; };      // disco: temperatura do disco de freio / 1000, gravada no m[3][3] da roda (1 = sem dado)      // um: cor ou sorteio de cada peca repetida
// Gente respira e quem torce pula; bandeira ondula presa no mastro
void mexe(inout float3 p, float2 uv, float4x4 m, int tipo) {
	if (tipo == 3 || tipo == 4 || tipo == 5) { float h = smoothstep(1.2, 6.5, p.y); float2 w = bafo.yz; float forca = length(w); float raj = .6 + .4 * sin(tela.w * 1.7 + dot(m[3].xz, float2(.11, .07)) + p.y * .35); p.xz += w * (.010 * h * raj) + float2(sin(tela.w * 2.3 + m[3].x), cos(tela.w * 1.9 + m[3].z)) * (.012 * h * saturate(forca / 6)); }      // copa balanca com o vento da sessao (bafo.yz, m/s); tronco (baixo) quase nao
	else if (tipo == 13) { float3 z = float3(m[0].w, m[1].w, m[2].w); float t = tela.w * (2.2 + 3 * z.x) + z.y * 40, a = smoothstep(.5, 1.8, p.y); p.x += a * (.012 + (z.z > 1.5 ? .07 : 0)) * sin(t * .7); p.z += a * .010 * sin(t * .43); } else if (tipo == 14) { float k = uv.x, f = m[3].x; p.z += k * (.09 * sin(k * 9 - tela.w * 15 + f) + .04 * sin(uv.y * 7 + tela.w * 11 + f)); p.y -= .07 * k * k; } }
// Arvore de longe: uma tabua virada para quem olha (ou para o sol, na sombra), com a vista mais proxima das 8.
void tabua(inout Ent e, float4x4 m, float3 d) { float g = length(m[0].xyz); d.y = 0; d = normalize(d); float3 o = mul((float3x3)m, d) / g; float a = atan2(o.x, o.z) / 6.2831853 * 8, k = fmod(round(a) + 8, 8); e.uv = (float2(fmod(k, 4), floor(k / 4)) + lerp(.004, .996, e.uv)) / float2(4, 2); float3 r = float3(d.z, 0, -d.x); e.p = r * e.p.x * g + float3(0, e.p.y * g, 0) + m[3].xyz; }
// Pneu: achata no chao, estufa o flanco e a parte de baixo fica para tras de lado. m[0].w: quanto afunda (m); m[1].w: desvio lateral (m); m[2].w: raio, negativo para marcar que e roda
void amassa(inout float3 w, float4x4 m) { float R = -m[2].w; if (R < .1) return; float3 d = w - m[3].xyz, ex = normalize(m[0].xyz); float a = dot(d, ex), h = -d.y, c = R - min(m[0].w, .06), e = max(0, h - c); w.y += e; w += ex * (sign(a) * saturate(abs(a) / .12) * (e * .45 + m[0].w * .35 * smoothstep(.62 * R, .85 * R, h) * smoothstep(1.02 * R, .9 * R, h)) + m[1].w * smoothstep(.60 * R, R, h)); }
// Dano visual contido (estilo iRacing, sem soft-body): m[3][3] >= 10 empacota o amassado de
// bico/esquerda/direita/traseira em 4 bits cada (dano_visual.h); o vertice local e empurrado
// para dentro na regiao atingida, com teto pequeno. Roda nao entra (m[3][3] dela e o disco).
float3 dano_visual(float3 p, float4x4 m) { float cod = m[3][3]; if (cod < 10) return p; int c = int(round(cod - 10)); float d[4]; [unroll] for (int i = 0; i < 4; i++) { d[i] = (c % 16) / 15.; c /= 16; }
	p.z += .18 * d[0] * smoothstep(-.8, -1.9, p.z); p.x += .12 * d[1] * smoothstep(-.35, -.85, p.x); p.x -= .12 * d[2] * smoothstep(.35, .85, p.x); p.z -= .15 * d[3] * smoothstep(.8, 1.9, p.z);
	p.y -= .04 * max(max(d[0], d[1]), max(d[2], d[3])) * smoothstep(.55, .95, p.y); return p; }
Sai vs(Ent e) { Sai s; s.loc = e.p; float4x4 m = mundos[inst + e.i].m; s.disco = m[3][3]; s.um = float3(m[0].w, m[1].w, m[2].w); int tipo = mats[mat].tipo; if (tipo == 3 || tipo == 4 || tipo == 5 || (tipo == 0 && mats[mat].sobra.y != 0)) { uint h = uint(int(floor(m[3].x * 2 + .5))) * 1597334677u ^ uint(int(floor(m[3].z * 2 + .5))) * 3812015801u; h = (h ^ (h >> 15)) * 2246822519u; h ^= h >> 13; float u1 = (h & 1023) / 1023., u2 = ((h >> 10) & 1023) / 1023.; s.um = tipo == 0 ? float3(.90, .88, .85) * (.88 + .24 * u1) : lerp(float3(1.06, .99, .90), float3(.90, 1.04, .98), u2) * (.88 + .24 * u1); }      /* cada arvore com o seu tom: umas mais secas e amareladas, outras mais verdes e escuras, sem custo por quadro */ mexe(e.p, e.uv, m, mats[mat].tipo); e.p = dano_visual(e.p, m); s.eixo = normalize(m[0].xz); s.troca = mats[mat].sobra.y != 0 && mats[mat].tipo != 6 ? smoothstep(.5, 1, distance(m[3].xyz, olho.xyz) / mats[mat].sobra.x) : -1; if (mats[mat].tipo == 4) { tabua(e, m, olho.xyz - m[3].xyz); s.w = e.p; } else { s.w = mul(float4(e.p, 1), m).xyz; amassa(s.w, m); } s.n = mul(e.n, (float3x3)m); s.uv = mats[mat].tipo == 7 ? e.p.xy : e.uv; s.pos = mul(float4(s.w, 1), vp); return s; }
struct SSai { float4 pos : SV_Position; float2 uv : UV; };
SSai vs_sombra(Ent e) { SSai s; float4x4 m = mundos[inst + e.i].m; mexe(e.p, e.uv, m, mats[mat].tipo); e.p = dano_visual(e.p, m); float3 w; if (mats[mat].tipo == 4) { tabua(e, m, sol.xyz); w = e.p; } else { w = mul(float4(e.p, 1), m).xyz; amassa(w, m); } s.pos = mul(float4(w, 1), luz[faixa]); s.uv = e.uv; return s; }
void ps_sombra(SSai s) { Mat m = mats[mat]; if (m.tex >= 0 && T[m.tex].Sample(liso, s.uv).a < .4) discard; }
float h21(float2 p) { uint2 q = asuint(int2(floor(p))); uint h = q.x * 1597334677u ^ q.y * 3812015801u; h = (h ^ (h >> 15)) * 2246822519u; h ^= h >> 13; return h * 2.3283064e-10; }
float ruido(float2 p) { float2 i = floor(p), f = frac(p); f = f * f * (3 - 2 * f); return lerp(lerp(h21(i), h21(i + float2(1, 0)), f.x), lerp(h21(i + float2(0, 1)), h21(i + 1), f.x), f.y); }
// Inclinacao de um relevo de ruido, exata e com uma leitura so (a diferenca de duas somas custava o dobro)
float2 rampa(float2 p) { float2 i = floor(p), f = frac(p), u = f * f * (3 - 2 * f), du = 6 * f * (1 - f); float a = h21(i), b = h21(i + float2(1, 0)), c = h21(i + float2(0, 1)), d = h21(i + 1); return du * (float2(b - a, c - a) + (a - b - c + d) * u.yx); }
static float g_lod = 0;      // longe, le o ruido ja reduzido: a leitura inteira dali custava caro e so dava chuvisco
float fbm(float2 p) { return T[refl.w].SampleLevel(liso, p / 64, g_lod).r; }      // soma de cinco ruidos, pronta numa textura que se repete a cada 64: calcular aqui custava 20 sorteios por ponto
static float2 g_px = 0;      // lugar na tela (0 a 1), para achar as lampadas
// Formacao de chuva vindo: base escura e rasgada em cima, veu de chuva caindo embaixo, mais claro e com riscos inclinados. a: quanto cobre
float4 cortina(float3 d, bool fino) {
	float2 e = normalize(d.xz + 1e-5); float lado = e.x * frente.y - e.y * frente.x, n = fino ? fbm(float2(lado * 5 + 3, d.y * 7)) : .5, k = smoothstep(frente.w, frente.w + .45, dot(e, frente.xy) + (n - .5) * .22);
	float teto = .34 + .16 * (fino ? fbm(float2(lado * 3.1 + 40, 2)) - .5 : 0) + .10 * (n - .5), base = .105 + .05 * (fino ? fbm(float2(lado * 6 + 11, 5)) - .5 : 0); float r = fino ? fbm(float2((lado + d.y * .22) * 26, d.y * 1.6)) : .5;
	float3 nu = ceu_h.rgb * float3(.27, .31, .37) * (.72 + .56 * n), ch = ceu_h.rgb * float3(.42, .47, .53) * (.70 + .60 * r); return float4(lerp(ch, nu, smoothstep(base - .035, base + .035, d.y)), k * frente.z * smoothstep(teto + .10, teto - .08, d.y) * .94);
}
float3 ceu(float3 d, float aspero, bool nuvem) {
	float h = saturate(d.y); float3 c = lerp(ceu_h.rgb, ceu_z.rgb, pow(h, .5)); float s = saturate(dot(d, sol.xyz));
	c += corsol.rgb * (.05 * pow(s, 8) + .10 * pow(s, 90)) * (1 - aspero);
	if (nuvem && d.y > .015) { float2 q = d.xz / (d.y + .12) * 1.15 + float2(.8, .5) * tela.w * .003; float lo = .56 - .46 * ceu_z.w, n = fbm(q), v = smoothstep(lo, lo + .24, n) * (1 - .75 * aspero), e = smoothstep(.52, .86, fbm(q + sol.xz * .16)); c = lerp(c, lerp(corsol.rgb * .46 + ceu_h.rgb * .5, ceu_h.rgb * float3(.93, .83, .77), e), v * .88 * smoothstep(.015, .16, d.y)); }
	if (frente.z > .01) { float4 q = cortina(d, nuvem); c = lerp(c, q.rgb, q.a); }
	return lerp(amb_b.rgb * 1.65, c, smoothstep(-.04 - aspero * .5, .02 + aspero * .5, d.y));
}
static const float FOLGA[4] = {.00002, .00005, .00016, .0004};      // 3 cm perto, 64 cm so na faixa mais longe
float sombra_faixa(float3 w, float3 n, int f) {
	float4 q = mul(float4(w + n * (.012 + .05 * f * f), 1), luz[f]); float2 u = q.xy * float2(.5, -.5) + .5; float r = 0; float3 dm; sombras.GetDimensions(dm.x, dm.y, dm.z); const float t = 1 / dm.x;
	float g = 6.2831853 * h21(floor(w.xz * 8) / 8); float2 cs = float2(cos(g), sin(g));      // rotacao do PCF presa a grade do mundo: nao gira andando com o carro
	for (int k = 0; k < 8; k++) { float a = k * 2.399963, d = sqrt((k + .5) / 8) * 1.7; float2 o = float2(cos(a), sin(a)) * d; r += sombras.SampleCmpLevelZero(comp, float3(u + float2(o.x * cs.x - o.y * cs.y, o.x * cs.y + o.y * cs.x) * t, f), q.z + FOLGA[f]); }
	return r / 8;
}
float sombra(float3 w, float3 n, float prof) {
	if (prof > faixas.w) return 1;
	int f = prof < faixas.x ? 0 : prof < faixas.y ? 1 : prof < faixas.z ? 2 : 3;
	float r = sombra_faixa(w, n, f);
	if (f < 3) { float fim = f == 0 ? faixas.x : f == 1 ? faixas.y : faixas.z; float mistura = smoothstep(fim * .82, fim, prof); if (mistura > 0) r = lerp(r, sombra_faixa(w, n, f + 1), mistura); }      // fronteira da cascata dissolve em vez de andar como um anel junto do carro
	return lerp(r, 1, smoothstep(.85, 1, prof / faixas.w));
}
float3 normal_mapa(float3 n, float3 w, float2 uv, float3 t, float forca) {      // base pela variacao na tela
	float3 a = ddx(w), b = ddy(w); float2 c = ddx(uv), d = ddy(uv); float3 p = cross(b, n), q = cross(n, a), X = p * c.x + q * d.x, Y = p * c.y + q * d.y; float m = max(dot(X, X), dot(Y, Y)); if (m < 1e-20) return n;
	t.xy = (t.xy * 2 - 1) * forca; t.z = sqrt(saturate(1 - dot(t.xy, t.xy))); float i = rsqrt(m); return normalize(X * i * t.x - Y * i * t.y + n * t.z);
}
float ggx(float3 n, float3 v, float3 l, float r) { float a = r * r, a2 = a * a; float3 h = normalize(v + l); float nh = saturate(dot(n, h)), nl = saturate(dot(n, l)), nv = saturate(dot(n, v)) + 1e-4, d = nh * nh * (a2 - 1) + 1; return a2 / (3.14159 * d * d) * .5 / (nl * sqrt(nv * nv * (1 - a2) + a2) + nv * sqrt(nl * nl * (1 - a2) + a2) + 1e-5); }
// Cor da grama sem o detalhe da textura; a lamina usa a mesma, para as duas nao se separarem. relva.y: 0 seca, 1 regada
float3 grama_cor(float2 p) {
	float a = fbm(p * .012 + 9), b = fbm(p * .055 + 3.7), c = ruido(p * .35 + 31); float3 sec = lerp(float3(.108, .120, .040), float3(.190, .165, .072), smoothstep(.32, .68, a * .6 + b * .4)), ver = lerp(float3(.050, .090, .022), float3(.082, .118, .034), smoothstep(.3, .7, b));
	return lerp(sec, ver, relva.y) * (.82 + .36 * c);
}
// Quanto e grama (0 a 1) em cada tipo de chao. t: terra, d: piso duro
float grama_quanto(Mat m, float3 w, float3 n, float2 uv, out float t, out float d) {
	t = 0; d = 0; if (m.tipo == 2) { float2 u = (w.xz - solo.xy) / float2(1120, 980); float4 k = all(u > 0) && all(u < 1) ? T[tx2.z].SampleLevel(borda, u, 0) : 0; float b1 = fbm(w.xz * .045), b2 = fbm(w.xz * .4); t = max(smoothstep(.36, .86, k.g * 1.05 + (b1 - .5) * .75 + (b2 - .5) * .45), m.corte * smoothstep(.80, .45, n.y) * .85); d = smoothstep(.35, .6, k.r); return (1 - t) * (1 - d); }
	float r = ruido(w.xz * 1.4) - .5; if (m.tipo == 8) { float3 k = T[m.normal].SampleLevel(borda, uv, 0).rgb; d = max(smoothstep(.42, .58, k.r + r * .15), max(smoothstep(.45, .55, k.g), smoothstep(.42, .58, k.b))); return 1 - d; }
	if (m.tipo == 9) { float g = smoothstep(.44, .56, T[m.normal].SampleLevel(liso, float2(uv.x, clamp(uv.y, .005, .995)), 0).g + r * .18); d = 1 - g; return g; } return 0;
}
float3 grama_chao(float2 p) { float3 a = T[tx2.x].Sample(liso, p * .37).rgb, b = T[tx2.x].Sample(liso, float2(p.x * .809 - p.y * .588, p.x * .588 + p.y * .809) * .113 + .3).rgb, md = T[tx2.x].SampleLevel(liso, .5, 12).rgb; return grama_cor(p) * lerp(1, clamp(lerp(a, b, smoothstep(.35, .65, ruido(p * .21))) / md, .25, 2.4), .7); }
// Farois e lampadas: sem sombra propria. O piso recebe a luz rasante um pouco reforcada, senao o asfalto some.
float3 lampadas(float3 w, float3 n, float3 v, float3 dif, float3 f0, float r, float volta, float agua) {      // agua: 0 seco, 1 poca; a risca do farol no molhado e o que a camera interna ve a noite
	const float3 cb = float3(dot(w, cabine[0].xyz) + cabine[0].w, dot(w, cabine[1].xyz) + cabine[1].w, dot(w, cabine[2].xyz) + cabine[2].w); const bool dentro = abs(cb.x) < cabine[3].x && cb.y < cabine[3].w && cb.z > cabine[3].y && cb.z < cabine[3].z;      // no nosso carro, a traseira dele tapa o farol de quem vem atras
	float3 s = 0; const uint2 te = min(uint2(g_px * float2(16, 9)), uint2(15, 8)); const uint it = te.y * 16 + te.x; uint fila = telha[it >> 2][it & 3]; [loop] while (fila) { const uint i = firstbitlow(fila); fila &= fila - 1;
		float3 l = farois[i].p.xyz - w; float d2 = dot(l, l), R = farois[i].p.w; if (d2 > R * R) continue; if (dentro && dot(farois[i].p.xyz, cabine[2].xyz) + cabine[2].w > cabine[3].z) continue; float d = sqrt(d2); l /= d; float k = 1; if (farois[i].d.w > -1) k = smoothstep(farois[i].d.w, 1, -dot(l, farois[i].d.xyz)); if (k <= 0) continue; float q = 1 - d2 / (R * R);
		float nl = saturate((dot(n, l) + volta) / (1 + volta)); float3 F = f0 + min(1 - f0, .25) * pow(1 - saturate(dot(v, normalize(v + l))), 5); float2 lh = normalize(l.xz + 1e-5), vh = normalize(v.xz + 1e-5); float risca = agua * pow(saturate(dot(lh, vh)), 18) * saturate(nl * 10) * pow(1 - saturate(dot(n, v)), 1.5);      // reflexo alongado do farol na lamina, de raspao
		s += farois[i].c.rgb * (k * k * q * q / (1 + d2 / 49)) * (dif * sqrt(nl) * .7 + F * min(ggx(n, v, l, max(r, .12)), 40) * nl * 3 + risca * 1.6); }
	return s;
}
float hs(float x) { return frac(sin(x * 91.17) * 4373.13); }
static const float3 ROUPA[8] = {float3(.80, .80, .78), float3(.02, .02, .025), float3(.45, .03, .03), float3(.03, .08, .30), float3(.06, .22, .10), float3(.70, .45, .05), float3(.25, .26, .28), float3(.10, .30, .55)};
float3 gente(float k, float3 z, float eq) { if (eq > 1.5 && k >= .12) return k < .87 ? z : .03;      // equipe do box: macacao da cor do carro
	if (eq > 0 && k >= .12) return k < .62 ? lerp(float3(.75, .75, .72), float3(.80, .22, .03), step(.5, z.x)) : k < .87 ? float3(.78, .22, .03) : .03; z.z = frac(z.z); float3 pele = lerp(float3(.62, .38, .26), float3(.16, .08, .05), hs(z.x * 7) * hs(z.y * 3)); if (k < .12) return pele; if (k < .37) return ROUPA[(int)(z.z * 7.99)]; if (k < .62) return hs(z.z * 5) > .6 ? float3(.32, .27, .20) : float3(.03, .05, .12); if (k < .87) return hs(z.x * 13) > .55 ? ROUPA[(int)(hs(z.y * 17) * 7.99)] : lerp(float3(.015, .01, .008), float3(.20, .12, .05), hs(z.z * 19)); return .45; }
float3 veu() { return ceu_h.rgb * lerp(float3(.93, .865, .82), 1, max(nf.w, saturate(ceu_h.w / 20))); }      // cor da neblina: quente de dia, a do horizonte de noite e na chuva
float3 ar(float3 c, float dist, float3 d) { c = lerp(c, veu(), 1 - exp(-dist * max(amb_b.w, .0001))); if (frente.z > .01 && dist > 700) { float4 q = cortina(float3(d.x, 0, d.z) / dist, false); c = lerp(c, q.rgb, q.a * smoothstep(700, 4200, dist)); } return c; }      // o morro la longe some dentro da chuva que vem
float3 ar(float3 c, float dist) { return lerp(c, veu(), 1 - exp(-dist * max(amb_b.w, .0001))); }
float4 cor(Sai s, bool frente, bool mistura, int fam) {
	Mat m = mats[mat]; if (fam >= 0) m.tipo = fam; if (s.troca >= 0) { float g = frac(52.9829189 * frac(dot(floor(s.pos.xy), float2(.06711056, .00583715)))) * .998 + .001; if (m.sobra.y > 0 ? g < s.troca : g >= s.troca) discard; }      // a arvore de perto some pontinho a pontinho enquanto a de longe aparece
	if (m.tipo == 6) { float3 t = T[tx3.x].SampleBias(liso, s.uv, -.6).rgb; return float4(pow(t, 2.2) * m.sobra.x * nf.z, alfa > 0 ? alfa : 1); }      // telas e leds do carro
	if (m.tipo == 7) { bool e = s.uv.x < 0; float u = saturate((e ? s.uv.x + m.cor.y : s.uv.x - m.cor.x) / (m.cor.y - m.cor.x)), x = e ? lerp(0, .62, u) : lerp(.38, 1, u); return float4(T[tx3.y].SampleLevel(borda, float2(1 - x, 1 - saturate((s.uv.y - m.cor.z) / (m.cor.w - m.cor.z))), 0).rgb * .85, alfa > 0 ? alfa : 1); }      // retrovisor
	g_px = s.pos.xy / tela.xy; float3 n = normalize(s.n), v = olho.xyz - s.w; float dist = length(v); g_lod = max(0, log2(max(dist, 1) * .014)); v /= dist; if (dot(n, v) < 0 && !(m.tipo == 1 || m.tipo == 2 || (m.tipo >= 8 && m.tipo < 12) || m.tipo == 15)) n = -n;
	float4 a = m.cor; float r = m.aspero, spec = .04, folha = 0, fosco = 1, poca = 0, molha = 0; float2 onda = 0; if (m.tex >= 0) { float4 t = T[m.tex].Sample(liso, s.uv); a *= t; } const float perto = 1 - smoothstep(20, 70, dist);
	if (m.tipo == 1 || m.tipo == 9 || m.tipo == 10) {                      // asfalto: metros ao longo e para o lado; 9 e 10: Indianapolis, medido no laser
		float2 q = m.tipo == 1 ? float2(s.uv.x, 1 - s.uv.y) * 12 : s.uv * float2(4023.36, m.tipo == 9 ? 26 : 16), w = q / 2.6; float3 x = T[tx.x].Sample(liso, w).rgb, y = T[tx.x].SampleBias(liso, w.yx * .31 + .27, 3.5).rgb; float g = T[tx.x].SampleBias(liso, q * float2(.008, .021), 3).g;
		float3 c = lerp(.137, x, .35 + .35 * perto) * (.9 + .75 * y.g) * (.86 + g) * .92, e = T[tx.w].Sample(liso, q / 16).rgb; if (m.tipo == 1 && m.sobra.x > 0) { const float jt = abs(frac(q.y / 3.6 + .5 + .02 * sin(q.x * .05)) - .5) * 3.6; e.r = 0; e.b *= .45; e.g = lerp(.5, e.g, .3); c *= float3(1.16, 1.10, 1.02) * (.84 + .32 * fbm(float2(q.x * .011, floor(q.y / 3.6 + .5) * 7.3))) * (1 - .20 * (1 - smoothstep(.02, .07, jt)) * smoothstep(.35, .6, fbm(q * float2(.09, .3)))); }      /* Guapore: faixas da pavimentadora com tom proprio e emenda gasta */ c *= 1 + (e.g - .5) * .55; c = lerp(c, .045, e.r * .55); c *= 1 - .34 * smoothstep(.35, 1, e.b); r = lerp(.9, .62, e.r * .6);
		if (m.corte > 0) { float3 p = T[tx.z].Sample(liso, float2(q.x / solo.w, clamp((q.y + 9) / 18, .003, .997))).rgb; c *= 1 - clamp(p.r * .46, 0, .55); c = lerp(c, .022, p.g * .6); c = lerp(c, float3(.27, .155, .095) * (.6 + 2.8 * x.g), p.b * .4); r = lerp(r, .74, saturate(p.r)); }
		if (m.tipo == 1) {                                // piso vivo: borracha que os pneus deixaram e bolinhas fora do tracado
			float4 k = T[tx3.w].SampleLevel(liso, float2(q.x / relva.w, (q.y + 16) / 32), 0); float ris = .70 + .6 * fbm(float2(q.x * .05, q.y * 5.5)); c *= 1 - .58 * saturate(k.r * ris) * smoothstep(0, .25, k.r); r = lerp(r, .56, k.r * .75);      // emborrachado escuro e com brilho proprio: da pra ler o tracado
			if (k.g > .01) { float2 ce = floor(q * 26), f = frac(q * 26) - .5; float h = frac(sin(dot(ce, float2(12.98, 78.23))) * 43758.5), h2 = frac(h * 91.7), pto = step(1 - k.g * .30, h) * smoothstep(.42, .20, length(f * float2(1, 1.5 + h2)) + .12 * h2) * (1 - smoothstep(6, 22, dist)); c = lerp(c, .018, saturate(pto + k.g * .16 * (.5 + fbm(q * 2.2)))); } }
		float gr = 0; if (m.tipo == 10) { float k = clamp(1 + (T[m.normal].Sample(liso, float2(s.uv.x, clamp(s.uv.y, .006, .994))).r * .75 - .5) * 2.4, .35, 1.12); c *= .30 + .62 * k; r = lerp(r, .7, saturate(1 - k)); }
		if (m.tipo == 9) { float t, d; gr = grama_quanto(m, s.w, n, s.uv, t, d); c *= lerp(.62, 1.9, smoothstep(6500, 13500, T[m.normal].Sample(liso, float2(s.uv.x, clamp(s.uv.y, .005, .995))).r * 18000 + 4000)); c = lerp(c, grama_chao(s.w.xz), gr); r = lerp(r, .92, gr); }
		if (m.tipo == 1 && amb_c.w > .001) {      // molhado: escurece e ganha um brilho moderado. A agua que passa do grao do asfalto vira espelho: pocas nos baixos, veios onde ela corre
			float2 dq = (float2(fbm(q * .9), fbm(q.yx * .9 + 7)) - .5) * float2(2.2, .7); float4 k = T[tx3.w].SampleLevel(liso, float2((q.x + dq.x) / relva.w, (q.y + dq.y + 16) / 32), 0); float f = k.b * 3; float2 vala = 0; [branch] if (dist < 60 && f > .05) [loop] for (int c6 = 0; c6 < 6; c6++) {      // pneu abre a agua: sulco que fecha em menos de um segundo e onda em V saindo dele
				float4 z = rastro[c6]; float ve = length(z.zw); if (ve < 4) continue; float2 di = z.zw / ve, e = s.w.xz - z.xy; float at = -dot(e, di), la = dot(e, float2(-di.y, di.x)); if (at < -2 || at > ve * .55 || abs(la) > 4) continue; float id = max(0, at) / ve, ab = abs(la) - .80, sai = exp(-id * 6), nu = abs(ab) - .16 - id * 1.3; f *= 1 - .85 * saturate(.25 + ve / 45) * sai * smoothstep(.20, .10, abs(ab)); vala += float2(-di.y, di.x) * sign(la * ab) * cos(nu * 42) * exp(-nu * nu * 60) * sai * .30 * saturate(ve / 50); }
			f = max(f, amb_c.w * .85); float mo = smoothstep(.01, .30, f + (x.g - .13) * .5 * step(.01, f));      // lamina base do molhado geral: pitlane e apron tambem molham, nao so onde o mapa do piso alcanca
			float2 ba = normalize(s.n.xz + float2(1e-5, 0)), p2 = float2(dot(s.w.xz, float2(-ba.y, ba.x)), dot(s.w.xz, ba)); float corre = saturate(k.a * 1.5), fio = fbm(p2 * float2(3.6, .16)), veio = corre * smoothstep(.58, .73, fio + (f - .6) * .22);      // veios finos escorrendo, nao lamina uniforme      // fios compridos no sentido da descida
			poca = max(smoothstep(lerp(1.45, .85, nf.w), lerp(2.5, 1.8, nf.w), f + (fbm(q * .8) - .5) * .55 - x.g * .9), veio * .95);      // poca so onde junta de verdade; o resto e veio fino      // a noite a poca aparece com menos lamina: contraste, sem clarear a cena
			poca = max(poca, smoothstep(.70, .87, fbm(s.w.xz * .07 + 13)) * smoothstep(.30, .65, amb_c.w) * .5);      // baixos sorteados pelo mundo: pitlane, apron e canto fora do mapa do piso
			molha = mo * (1 - poca); c *= lerp(1, .44, mo); r = lerp(lerp(r, .40, mo), .07 + .10 * saturate(ceu_h.w / 40), poca); r *= 1 + molha * (fbm(q * 1.7 + 3) - .5) * .55; fosco = lerp(lerp(1, .40, mo), 1, poca);
			float bor = saturate(k.r * 1.9) * mo * (1 - poca); [branch] if (bor > .02) {      // borracha acumulada fecha o grao: a agua nao entra, fica em pelicula quebrada em riscas no sentido da pista, mais lisa e com brilho gorduroso; o asfalto em volta segue fosco
				float ri2 = smoothstep(.38, .66, ruido(float2(q.x * .55, q.y * 7)) * .6 + ruido(float2(q.x * 9, q.y * 22)) * .4); r = lerp(r, lerp(.22, .10, ri2), bor); fosco = lerp(fosco, .70 + .30 * ri2, bor); c *= 1 - .30 * bor + .22 * bor * (ri2 - .35);      // tracado molhado: pelicula escura e espelhada, le-se o sabao antes de pisar
		}
			float pt = 1 - smoothstep(12, 45, dist); if (poca > .02 && pt > 0) {
				float2 lado = float2(-ba.y, ba.x); float vz = .25 + 1.1 * corre, fa = tela.w * .55; float a0 = frac(fa), a1 = frac(fa + .5), p0 = 1 - abs(2 * a0 - 1);      // a textura anda com a agua em duas fases que se revezam: corre sem esticar
				float2 u0 = p2 * float2(11, 4), g0 = rampa(u0 - float2(0, a0 * vz * 7)) * p0 + rampa(u0 + 5.3 - float2(0, a1 * vz * 7)) * (1 - p0); onda = (lado * g0.x + ba * g0.y) * .075 * saturate(corre * 1.6) * pt;
				float fr = p2.y * 2.1 - tela.w * vz * 2.4 + (ruido(p2 * float2(.55, .30)) - .5) * 5 + (ruido(p2 * float2(2.3, .8)) - .5) * 1.4, de = frac(fr); onda += ba * (smoothstep(0, .10, de) * smoothstep(.34, .10, de) - .28 * smoothstep(.1, .9, de)) * .075 * smoothstep(.35, .7, ruido(p2 * float2(.8, .5) - float2(0, tela.w * .4))) * smoothstep(.25, .8, corre) * smoothstep(.5, 1.2, f) * pt;      // lamina fina em descida nao escoa lisa: desce em frentes, ingreme na frente e mansa atras
				float2 ve2 = bafo.yz; float vf = length(ve2); if (vf > .5) { float2 dw = ve2 / vf, pw = float2(dot(s.w.xz, dw), dot(s.w.xz, float2(-dw.y, dw.x))); float2 gw = rampa(float2(pw.x * 16 - tela.w * (2 + vf * .5), pw.y * 6)); onda += dw * gw.x * .022 * min(vf / 4, 1.6) * pt * (1 - .6 * corre); }      // o vento arrepia a poca parada
				onda += vala * pt;
				[loop] for (int g = 0; g < 2; g++) { float2 u = s.w.xz * (g ? 7.1 : 4.3) + g * 3.7, ce = floor(u); float h = h21(ce), t = frac(tela.w * 1.7 + h * 9), n2 = h21(ce + floor(tela.w * 1.7 + h * 9)); float2 o = frac(u) - .5 - (float2(n2, frac(n2 * 57)) - .5) * .4; float l = length(o), an = sin((l - t * .55) * 34) * smoothstep(.13, 0, abs(l - t * .5)) * (1 - t); onda += o / max(l, .02) * an * step(n2, saturate(ceu_h.w * .05)) * .10 * pt; } } }      // aneis das gotas
		a = float4(c, 1); spec = lerp(.026, .015, gr); n = normal_mapa(n, s.w, w, T[tx.y].Sample(liso, w).rgb, .75 * perto * (1 - gr) * saturate(1 - .97 * poca - .45 * molha)); if (poca > 0) n = normalize(lerp(n, normalize(s.n), poca * .9) + float3(onda.x, 0, onda.y) * poca); if (gr > 0) n = normal_mapa(n, s.w, s.w.xz * .37, T[tx2.y].Sample(liso, s.w.xz * .37).rgb, .7 * perto * gr);
	} else if (m.tipo == 12 || m.tipo == 14) { a.rgb *= s.um; if (m.tipo == 14) spec = .015;
	} else if (m.tipo == 13) { a = float4(gente(s.uv.x, s.um, m.verniz), 1); m.verniz = 0; spec = .02;
	} else if (m.tipo == 15) {                            // chao das cidades: a foto aerea da a cor; o grao de perto e nosso (grama onde e verde, piso no resto)
		float3 c = a.rgb; float lu = dot(c, float3(.3, .6, .1)), vd = (c.g - max(c.r, c.b)) / (lu + .02), g = smoothstep(.015, .11, vd + (ruido(s.w.xz * 1.3) - .5) * .05) * (1 - smoothstep(.30, .42, lu)), pt = 1 - smoothstep(60, 260, dist); float2 q = s.w.xz;
		float3 x = T[tx.x].Sample(liso, q / 2.6).rgb, md = T[tx.x].SampleLevel(liso, .5, 12).rgb; float3 piso = lerp(c, dot(c, .333), .35) * lerp(1, clamp(x / md, .4, 1.9), .55 * pt) * (.90 + .20 * fbm(q * .35)), gr = grama_chao(q) * clamp(lu / .10, .55, 1.6);
		float2 jt = abs(frac(q / 3.6) - .5) * 3.6; float ju = (1 - smoothstep(.010, .030, 1.8 - max(jt.x, jt.y))) * smoothstep(.16, .26, lu) * (1 - smoothstep(12, 40, dist)); piso *= 1 - .35 * ju;
		float3 fg = normalize(cross(ddx(s.w), ddy(s.w))); float cais = smoothstep(.998, .975, abs(fg.y)) * (1 - smoothstep(.05, .13, lu)); piso = lerp(piso, float3(.33, .315, .285) * (.55 + .6 * fbm(q * .8)) * clamp(x / md, .5, 1.6), cais); g *= 1 - cais;      // beira do mar: a foto so tem sombra ali, e o paredao e de concreto
		a = float4(lerp(piso, lerp(c * .8, gr, lerp(.55, .92, pt)), g), 1); r = .92; spec = .018; n = normal_mapa(n, s.w, q / 2.6, T[tx.y].Sample(liso, q / 2.6).rgb, .5 * perto * (1 - g));
	} else if (m.tipo == 16) {                            // agua: ondas em tres tamanhos andando com o vento, cor propria e reflexo so de raspao
		float2 q = s.w.xz, g = 0; float t = tela.w; [unroll] for (int k = 0; k < 3; k++) { float e = k == 0 ? .35 : k == 1 ? 1.1 : 3.4, h = e * .35; float2 o = q / e + float2(.9, .45) * t * (k == 0 ? 1.3 : k == 1 ? .75 : .35), o2 = q.yx / (e * 1.27) - float2(.5, .8) * t * (k == 0 ? 1.1 : .5); float2 dx = float2(.35, 0), dy = float2(0, .35);
			float2 z = float2(fbm(o + dx) - fbm(o - dx), fbm(o + dy) - fbm(o - dy)) + float2(fbm(o2 + dy) - fbm(o2 - dy), fbm(o2 + dx) - fbm(o2 - dx)); g += z * (k == 0 ? .16 : k == 1 ? .24 : .20) * saturate(1.4 - dist * (k == 0 ? .022 : k == 1 ? .007 : .0022)); }
		float raja = fbm(q * .011 + t * .012), longe = smoothstep(15, 350, dist); n = normalize(float3(-g.x, 1, -g.y) * float3(.7 + .6 * raja, 1, .7 + .6 * raja) + float3(v.x, 0, v.z) * .20 * longe);
		a = float4(lerp(float3(.012, .050, .052), float3(.022, .072, .062), raja) * (1 + 2.2 * saturate(g.x + g.y)), 1); r = lerp(.13, .34, longe); spec = .02; m.metal = 0; m.verniz = 0;
	} else if (m.tipo == 11) {                            // zebra pintada: cor = gasto no comeco, no meio e no fim; aspero = parte branca; metal = terra; brilho = numero de pares
		float pares = max(1, m.brilho.x * 200), u = s.uv.x, tr = saturate(1 - s.uv.y), k = saturate(u / pares), g = k < .5 ? lerp(m.cor.x, m.cor.y, k * 2) : lerp(m.cor.y, m.cor.z, k * 2 - 1); float2 q = s.w.xz; float b0 = ruido(q * .9), b1 = fbm(q * 3.1), b2 = fbm(q * 17), fw = max(fwidth(u), .004); float3 x = T[tx.x].Sample(liso, q / 1.7).rgb;
		float bl = floor(u), jit = (frac(sin(bl * 91.7) * 437.5) - .5) * .05, f = frac(u + (b1 - .5) * .02), br = saturate((m.aspero + jit - f) / fw + .5) * saturate(f / fw + .5), tom = .84 + .3 * frac(sin((bl + br * .5) * 47.3) * 917.3);      // cada bloco com o seu tom
		float3 ver = lerp(float3(.40, .030, .022), float3(.44, .15, .11), saturate(g * 1.1)) * tom, bra = lerp(float3(.66, .64, .60), float3(.47, .44, .38), saturate(g)) * tom, con = float3(.30, .285, .255) * (.55 + 1.5 * x.g);
		float cas = smoothstep(-.06, .06, g * 1.05 + (b0 - .5) * .35 - .32 - lerp(b1, b2, .45)) * saturate(g * 6), junta = 1 - smoothstep(fw, fw + .02, min(f, 1 - f)); float3 c = lerp(lerp(ver, bra, br), con, saturate(cas)); c *= 1 - .35 * junta * perto;
		c = lerp(c, .035, saturate((1 - smoothstep(.05, .55, tr)) * (.30 + .45 * b1) * (.35 + g)));                      // borracha do lado da pista
		c = lerp(c, float3(.20, .095, .055) * (.6 + .9 * b2), saturate((smoothstep(.45, 1, tr) * .9 + .22) * m.metal * (.5 + 1.3 * b1)));      // terra do lado de fora
		a = float4(c, 1); r = lerp(.62, .92, saturate(cas + m.metal * .4)); spec = .03; m.metal = 0; m.brilho = 0; n = normal_mapa(n, s.w, q / 1.7, T[tx.y].Sample(liso, q / 1.7).rgb, .5 * perto);
	} else if (m.tipo == 8) {                             // fora da pista de Indianapolis: foto no piso duro, grama no resto
		float t, d, g = grama_quanto(m, s.w, n, s.uv, t, d); float3 x = T[tx.x].Sample(liso, s.w.xz / 3).rgb, k = T[m.normal].Sample(borda, s.uv).rgb; float3 c = pow(a.rgb, 1.25) * (.35 + 4.2 * x.g) * .9; c = lerp(c, float3(.36, .31, .23) * (.5 + 3 * x.g), smoothstep(.42, .58, k.b)); float ag = smoothstep(.45, .55, k.g); c = lerp(c, float3(.02, .035, .035), ag);
		a = float4(lerp(c, grama_chao(s.w.xz), g), 1); r = lerp(.92, .08, ag); spec = lerp(.015, .03, ag); n = normal_mapa(n, s.w, s.w.xz * .37, T[tx2.y].Sample(liso, s.w.xz * .37).rgb, .7 * perto * g);
	} else if (m.tipo == 2) {                             // grama e terra pelas classes medidas na foto aerea
		float t, d; grama_quanto(m, s.w, n, s.uv, t, d); float b1 = fbm(s.w.xz * .045), b2 = fbm(s.w.xz * .4); float3 pe = T[tx2.w].Sample(liso, s.w.xz * .42).rgb / T[tx2.w].SampleLevel(liso, .5, 12).rgb; float3 e = lerp(float3(.165, .066, .034), float3(.25, .135, .085), saturate(b1 * .6 + b2 * .6)) * (.4 + .6 * pe);
		float3 c = lerp(lerp(grama_chao(s.w.xz), e, t), float3(.17, .155, .14) * (.8 + .4 * b2), d);
		a = float4(c, 1); r = .92; spec = .015; n = normal_mapa(n, s.w, s.w.xz * .37, T[tx2.y].Sample(liso, s.w.xz * .37).rgb, .7 * perto);
	} else if (m.tipo == 4 || m.tipo == 5) {                             // folha escaneada: normal da propria copa, guardada na textura
		float3 t = normalize(T[m.normal].Sample(liso, s.uv).rgb * 2 - 1); n = normalize(float3(t.x * s.eixo.x - t.z * s.eixo.y, t.y, t.x * s.eixo.y + t.z * s.eixo.x)); folha = 1; spec = .012; r = .85; a.rgb *= s.um * float3(.80, .86, .66) * (.72 + .28 * saturate(s.loc.y / 7));      // fundo da copa mais escuro (AO barato da arvore escaneada)
	} else if (m.tipo == 3) { folha = 1; a.rgb *= s.um * lerp(.75, 1.15, saturate(s.uv.y)); n = normalize(n + float3(0, .5, 0)); spec = .02; r = .75; }
	if (m.tipo == 0 && m.sobra.y != 0) a.rgb *= s.um;      // tronco da arvore real acompanha o tom da copa
	if (amb_c.w > .001 && (m.tipo == 2 || m.tipo == 15 || m.tipo == 11 || m.tipo == 8)) {      // acumulo fora da pista: grama, terra, brita e zebra seguram poca nos baixos
		float mo = smoothstep(.01, .35, amb_c.w); float baixo = smoothstep(.56, .78, fbm(s.w.xz * .07 + 13)) * smoothstep(.22, .60, amb_c.w);
		poca = max(baixo * (m.tipo == 11 ? .9 : m.tipo == 2 ? .75 : .85), m.tipo == 11 ? smoothstep(.15, .55, amb_c.w) * .55 : 0);      // tinta da zebra molhada espelha mesmo sem poca
		molha = mo * (1 - poca);
		a.rgb *= lerp(1, .55, mo); a.rgb = lerp(a.rgb, a.rgb * .45, poca); r = lerp(lerp(r, .55, mo * .7), .10, poca); spec = lerp(spec, .045, poca); fosco = 1;
		n = normalize(lerp(n, float3(0, 1, 0), poca * .85)); }
	if (recorte) { float w = max(fwidth(a.a), m.tipo == 4 || m.tipo == 5 ? .25 : 1e-3); a.a = saturate((a.a - .4) / w + .5); if (a.a < .02) discard; }
	float3 l = sol.xyz; float nl = saturate(dot(n, l)), sm = sombra(s.w, n, dist), nv = saturate(dot(n, v)); float3 f0 = lerp(spec, a.rgb, m.metal), dif = a.rgb * (1 - m.metal);
	float3 F = f0 + (1 - f0) * pow(1 - saturate(dot(normalize(v + l), v)), 5), luzsol = corsol.rgb * sm; float3 c = (dif / 3.14159 * (folha > 0 ? saturate((dot(n, l) + .45) / 1.45) : nl) + F * ggx(n, v, l, max(r, .05)) * nl * fosco) * luzsol * 3.14159;
	if (folha > 0) c += dif * float3(1.1, 1.25, .5) * saturate(-dot(v, l) * .7 + .1) * luzsol * .5;
	float3 amb = lerp(amb_b.rgb, amb_c.rgb, n.y * .5 + .5); float3 d = reflect(-v, n); float3 Fr = f0 + (max(1 - r, f0) - f0) * pow(1 - nv, 5);
	Fr *= fosco; if (folha > 0) { Fr *= .15; amb *= .8; } float3 rf = ceu(d, r, poca > .3 || r < .18); if (poca > .02 && refl.z && dist < 160 && d.y > 0) {      // o que a poca espelha: procura no quadro anterior
		float g = frac(52.9829189 * frac(dot(floor(s.pos.xy), float2(.06711056, .00583715)))), t = .15 * (1 + g * .3), ta = 0; [loop] for (int k = 0; k < 30; k++) { float4 h = mul(float4(s.w + d * t, 1), vp0); if (h.w < .1) break; float2 u = h.xy / h.w * float2(.5, -.5) + .5; if (any(u < 0) || any(u > 1)) break; float z = T[refl.y].SampleLevel(borda, u, 0).y;
			if (h.w > z + .02 && h.w < z + .25 + (t - ta) * 1.6) { float2 b = smoothstep(0, .06, u) * smoothstep(1, .94, u); rf = lerp(rf, min(T[refl.x].SampleLevel(borda, u, 0).rgb, 20), b.x * b.y * saturate(poca * 1.6)); break; } ta = t; t = t * 1.24 + .04; } }
	c += dif * amb + rf * Fr * lerp(1, .45, r) * lerp(lerp(.35, 1, sm), 1, poca); if (m.verniz > 0) { float f = (.04 + .96 * pow(1 - nv, 5)) * m.verniz; c = c * (1 - f) + ceu(d, .02, true) * f * lerp(.45, 1, sm) + ggx(n, v, l, .08) * f * nl * luzsol * 3; }
	c += m.brilho * nf.y; if (nf.x > 0) c += lampadas(s.w, n, v, mistura ? dif * .04 : dif, f0, r, folha > 0 ? .4 : 0, saturate(poca + molha * .55)); if (mistura) a.a = saturate(a.a + .5 * pow(1 - nv, 4));
	float chv = max(ceu_h.w, vidro.x * 14); if (mistura && chv > .01 && dist < 25) {      // gotas no vidro
		float go = 0, br = 0, novo = 1; if (mapa.w > 0) { float3 pv = s.loc - float3(-.10, .765, -1.027); float2 lp = float2(pv.x, dot(pv, float3(0, .441, .898))); lp.y = pv.y * .441 - pv.z * -.898; float ro = length(lp), an = atan2(lp.x, lp.y) + 0; float t = frac(mapa.w), P = floor(mapa.w) * .01, xx = an / 1.22;
			if (ro < .45 && abs(xx) < 1 && s.loc.z < -.4) { float t1 = acos(-xx) / 6.2831853, ds = min(frac(t - t1 + 1), frac(t - (1 - t1) + 1)) * P; novo = saturate(ds * (.10 + chv * .022)); } } for (int k = 0; k < 2; k++) { float tm = k ? .006 : .013; float2 q = float2(s.loc.x, s.loc.z * .8 + s.loc.y) / tm + k * 7.3, ce = floor(q); float h = h21(ce), h2 = h21(ce + 31.7), vv = frac(h2 + tela.w * (.10 + .25 * h)); float2 o = frac(q) - .5 - (float2(h, h2) - .5) * .4; float ra = (.14 + .24 * h) * smoothstep(0, .1, vv) * smoothstep(1, .7, vv); float x = step(h2, saturate(.10 + chv * .022)) * smoothstep(ra, ra * .7, length(o)); x *= step(h2 * 1.7 % 1, novo); go = max(go, x); br += x * (o.y / max(ra, .01)); }
		c = lerp(c, amb_c.rgb * (.55 + .5 * br), go); a.a = max(a.a, go * .42);
		if (vidro.x > .02 && dist < 2.6 && refl.z) {      // agua que corre: o vento leva para cima e para os lados, devagar a gravidade puxa. A imagem de tras entorta (quadro anterior)
			float su = s.loc.y * .441 + s.loc.z * .898, ag = vidro.x * novo, sg = vidro.z < 0 ? -1 : 1; float2 en = 0; float co = 0;
			[loop] for (int j = 0; j < 2; j++) { float la = j ? .016 : .030, px = (s.loc.x / (1 + .30 * vidro.w * saturate((su + 1.3) / 1.2)) + j * .37) / la, cx = floor(px), hc = h21(float2(cx, 3 + j)), hv = h21(float2(cx, 9 + j)), y = (su - vidro.y * (.75 + .25 * floor(hv * 4))) / .30 + hc * 17, cy = floor(y), hd = h21(float2(cx, cy - 64 * floor(cy / 64)));
				float tem = step(hd, saturate(ag * (j ? .55 : .75))), fy = (frac(y) - .5) * sg, me = (sin(su * 31 + hc * 40) * .5 + sin(su * 73 + hv * 50) * .25) * lerp(.40, .12, vidro.w), ox = frac(px) - .5 - me; float raio = lerp(.13, .24, hd) * (.7 + .5 * saturate(ag)); float2 o = float2(ox, (fy - .33) * .30 / la * .55); float ca = smoothstep(1, .55, length(o) / raio);
				float at = saturate((.33 - fy) / lerp(.22, .83, vidro.w)), ra = raio * (.62 - .42 * at) * lerp(1.15, .80, vidro.w), ri = fy < .33 ? smoothstep(1, .45, abs(ox) / ra) * (1 - at) * smoothstep(-.1, .35, saturate(ag) + .3 * sin(su * 240 + hc * 9)) : 0; float q = max(ca, ri) * tem; if (q > co) { co = q; en = ca > ri ? o / raio : float2(ox / ra, 0); } }
			float fi = smoothstep(.45, 1.3, ag); if (fi > .01) { float2 u = float2(s.loc.x * 38, (su - vidro.y) * 9); float n0 = fbm(u), nx = fbm(u + float2(.35, 0)), ny = fbm(u + float2(0, .35)); en += float2(nx - n0, ny - n0) * 5 * fi; co = max(co, fi * .45); }      // muita agua: lamina inteira ondulando
			if (co > .01) { float2 uv = s.pos.xy / tela.xy, d2 = float2(en.x, en.y * sg) * float2(.020, .034); float3 at = min(T[refl.x].SampleLevel(borda, clamp(uv - d2, .002, .998), 0).rgb, 20); float br2 = saturate(dot(en, float2(.3, -.6 * sg))); float3 cw = at * .93 + amb_c.rgb * (.03 + .16 * br2 * br2); float k = saturate(co * .88); float af = saturate(k + a.a * (1 - k)); c = lerp(c * a.a, cw, k) / max(af, .001); a.a = af; } } }
	if (m.tipo == 17 && s.disco < .95) {      // disco de freio: brilho termico pela temperatura da fisica (420 C comeca, 700 C laranja forte), contido de dia
		float t = s.disco * 1000, g = smoothstep(420, 700, t); float3 cor_disco = lerp(float3(.45, .04, .005), float3(2.6, .55, .06), smoothstep(520, 780, t));
		c += cor_disco * g * g * (.25 + .75 * nf.w) * (.85 + .3 * fbm(s.w.xz * 30)); }
	if (mistura && bafo.x > .01 && dist < 2.6) {      // embacado: comeca nas bordas e em cima; o ar do desembacador segura o meio embaixo
		float2 e = float2(abs(s.loc.x) / .62, saturate((s.loc.y - .72) / .42)); float b = saturate(e.x * e.x * .75 + e.y * .45 + (fbm(s.loc.xy * 9) - .5) * .5), m2 = smoothstep(1.05 - bafo.x * 1.25, 1.45 - bafo.x * .9, b + .25) * .72; float3 bc = amb_c.rgb * .62; float af = m2 + a.a * (1 - m2); return float4((bc * m2 + ar(c, dist, s.w - olho.xyz) * a.a * (1 - m2)) / max(af, .001), af * (alfa > 0 ? alfa : 1)); }
	return float4(ar(c, dist, s.w - olho.xyz), a.a * (alfa > 0 ? alfa : 1));      // ghost do pit: o alfa do desenho multiplica o do material
}
float4 ps(Sai s, bool f : SV_IsFrontFace) : SV_Target { return cor(s, f, false, -1); }
float4 ps_vidro(Sai s, bool f : SV_IsFrontFace) : SV_Target { return cor(s, f, true, -1); }
// Uma versao por familia de material: o compilador corta tudo que nao e dela. Na versao geral, o vidro pagava a conta do asfalto, da grama e da agua
#define FAMILIA(n) float4 ps##n(Sai s, bool f : SV_IsFrontFace) : SV_Target { return cor(s, f, false, n); }
FAMILIA(0) FAMILIA(1) FAMILIA(2) FAMILIA(4) FAMILIA(9) FAMILIA(12) FAMILIA(15)
float4 ps_vidro0(Sai s, bool f : SV_IsFrontFace) : SV_Target { return cor(s, f, true, 0); }
