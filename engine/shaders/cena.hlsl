// Cena: chao, carro, arvores. Luz do sol com sombra em 4 faixas, ceu como luz ambiente, GGX e verniz.
#pragma pack_matrix(row_major)
cbuffer Peca : register(b0) { uint inst, mat, faixa, recorte; };
cbuffer Quadro : register(b1) { float4x4 vp, luz[4]; float4 olho, sol, corsol, solo, faixas, tela; uint4 tx, tx2; };
struct Mat { float4 cor; float metal, aspero, verniz, corte; float3 brilho; int tex; int tipo; int normal; float2 sobra; };
struct Lugar { row_major float4x4 m; }; StructuredBuffer<Lugar> mundos : register(t0, space1); StructuredBuffer<Mat> mats : register(t1, space1);
Texture2D T[] : register(t0, space0); Texture2DArray<float> sombras : register(t0, space2);
SamplerState liso : register(s0); SamplerComparisonState comp : register(s1); SamplerState borda : register(s2);
struct Ent { float3 p : POSITION; float3 n : NORMAL; float2 uv : TEXCOORD; uint i : SV_InstanceID; };
struct Sai { float4 pos : SV_Position; float3 w : W; float3 n : N; float2 uv : UV; nointerpolation float2 eixo : EIXO; };
// Arvore de longe: uma tabua virada para quem olha (ou para o sol, na sombra), com a vista mais proxima das 8.
void tabua(inout Ent e, float4x4 m, float3 d) { float g = length(m[0].xyz); d.y = 0; d = normalize(d); float3 o = mul((float3x3)m, d) / g; float a = atan2(o.x, o.z) / 6.2831853 * 8, k = fmod(round(a) + 8, 8); e.uv = (float2(fmod(k, 4), floor(k / 4)) + lerp(.004, .996, e.uv)) / float2(4, 2); float3 r = float3(d.z, 0, -d.x); e.p = r * e.p.x * g + float3(0, e.p.y * g, 0) + m[3].xyz; }
Sai vs(Ent e) { Sai s; float4x4 m = mundos[inst + e.i].m; s.eixo = normalize(m[0].xz); if (mats[mat].tipo == 4) { tabua(e, m, olho.xyz - m[3].xyz); s.w = e.p; } else s.w = mul(float4(e.p, 1), m).xyz; s.n = mul(e.n, (float3x3)m); s.uv = e.uv; s.pos = mul(float4(s.w, 1), vp); return s; }
struct SSai { float4 pos : SV_Position; float2 uv : UV; };
SSai vs_sombra(Ent e) { SSai s; float4x4 m = mundos[inst + e.i].m; float3 w; if (mats[mat].tipo == 4) { tabua(e, m, sol.xyz); w = e.p; } else w = mul(float4(e.p, 1), m).xyz; s.pos = mul(float4(w, 1), luz[faixa]); s.uv = e.uv; return s; }
void ps_sombra(SSai s) { Mat m = mats[mat]; if (m.tex >= 0 && T[m.tex].Sample(liso, s.uv).a < .4) discard; }
float h21(float2 p) { uint2 q = asuint(int2(floor(p))); uint h = q.x * 1597334677u ^ q.y * 3812015801u; h = (h ^ (h >> 15)) * 2246822519u; h ^= h >> 13; return h * 2.3283064e-10; }
float ruido(float2 p) { float2 i = floor(p), f = frac(p); f = f * f * (3 - 2 * f); return lerp(lerp(h21(i), h21(i + float2(1, 0)), f.x), lerp(h21(i + float2(0, 1)), h21(i + 1), f.x), f.y); }
float fbm(float2 p) { float s = 0, a = .5; for (int k = 0; k < 5; k++) { s += a * ruido(p); p = p * 2.03 + 17.1; a *= .5; } return s; }
float3 ceu(float3 d, float aspero, bool nuvem) {
	float h = saturate(d.y); float3 c = lerp(float3(.62, .74, .88), float3(.10, .235, .56), pow(h, .5)) * 1.25; float s = saturate(dot(d, sol.xyz));
	c += corsol.rgb * (.05 * pow(s, 8) + .10 * pow(s, 90)) * (1 - aspero);
	if (nuvem && d.y > .015) { float2 q = d.xz / (d.y + .12) * 1.15; float n = fbm(q), v = smoothstep(.50, .74, n), e = smoothstep(.52, .86, fbm(q + sol.xz * .16)); c = lerp(c, lerp(float3(1.55, 1.5, 1.42), float3(.72, .77, .85), e), v * .88 * smoothstep(.015, .16, d.y)); }
	return lerp(float3(.20, .195, .15), c, smoothstep(-.04 - aspero * .5, .02 + aspero * .5, d.y));
}
float sombra(float3 w, float3 n, float prof) {
	int f = prof < faixas.x ? 0 : prof < faixas.y ? 1 : prof < faixas.z ? 2 : 3; if (prof > faixas.w) return 1;
	float4 q = mul(float4(w + n * (.012 + .05 * f * f), 1), luz[f]); float2 u = q.xy * float2(.5, -.5) + .5; float r = 0; const float t = 1. / 2048;
	float g = 6.2831853 * h21(w.xz * 400); float2 cs = float2(cos(g), sin(g));
	for (int k = 0; k < 8; k++) { float a = k * 2.399963, d = sqrt((k + .5) / 8) * 1.7; float2 o = float2(cos(a), sin(a)) * d; r += sombras.SampleCmpLevelZero(comp, float3(u + float2(o.x * cs.x - o.y * cs.y, o.x * cs.y + o.y * cs.x) * t, f), q.z + .0004); }
	return lerp(r / 8, 1, smoothstep(.85, 1, prof / faixas.w));
}
float3 normal_mapa(float3 n, float3 w, float2 uv, float3 t, float forca) {      // base pela variacao na tela
	float3 a = ddx(w), b = ddy(w); float2 c = ddx(uv), d = ddy(uv); float3 p = cross(b, n), q = cross(n, a), X = p * c.x + q * d.x, Y = p * c.y + q * d.y; float m = max(dot(X, X), dot(Y, Y)); if (m < 1e-20) return n;
	t.xy = (t.xy * 2 - 1) * forca; t.z = sqrt(saturate(1 - dot(t.xy, t.xy))); float i = rsqrt(m); return normalize(X * i * t.x - Y * i * t.y + n * t.z);
}
float ggx(float3 n, float3 v, float3 l, float r) { float a = r * r, a2 = a * a; float3 h = normalize(v + l); float nh = saturate(dot(n, h)), nl = saturate(dot(n, l)), nv = saturate(dot(n, v)) + 1e-4, d = nh * nh * (a2 - 1) + 1; return a2 / (3.14159 * d * d) * .5 / (nl * sqrt(nv * nv * (1 - a2) + a2) + nv * sqrt(nl * nl * (1 - a2) + a2) + 1e-5); }
float4 cor(Sai s, bool frente, bool mistura) {
	Mat m = mats[mat]; float3 n = normalize(s.n), v = olho.xyz - s.w; float dist = length(v); v /= dist; if (dot(n, v) < 0 && !(m.tipo == 1 || m.tipo == 2)) n = -n;
	float4 a = m.cor; float r = m.aspero, spec = .04, folha = 0; if (m.tex >= 0) { float4 t = T[m.tex].Sample(liso, s.uv); a *= t; } const float perto = 1 - smoothstep(20, 70, dist);
	if (m.tipo == 1) {                                    // asfalto: metros ao longo e para o lado
		float2 q = float2(s.uv.x, 1 - s.uv.y) * 12, w = q / 2.6; float3 x = T[tx.x].Sample(liso, w).rgb, y = T[tx.x].SampleBias(liso, w.yx * .31 + .27, 3.5).rgb; float g = T[tx.x].SampleBias(liso, q * float2(.008, .021), 3).g;
		float3 c = lerp(.137, x, .35 + .35 * perto) * (.9 + .75 * y.g) * (.86 + g) * .92, e = T[tx.w].Sample(liso, q / 16).rgb; c *= 1 + (e.g - .5) * .55; c = lerp(c, .045, e.r * .55); c *= 1 - .34 * smoothstep(.35, 1, e.b); r = lerp(.9, .62, e.r * .6);
		if (m.corte > 0) { float3 p = T[tx.z].Sample(liso, float2(q.x / solo.w, clamp((q.y + 9) / 18, .003, .997))).rgb; c *= 1 - clamp(p.r * .46, 0, .55); c = lerp(c, .022, p.g * .6); c = lerp(c, float3(.27, .155, .095) * (.6 + 2.8 * x.g), p.b * .4); r = lerp(r, .74, saturate(p.r)); }
		a = float4(c, 1); spec = .026; n = normal_mapa(n, s.w, w, T[tx.y].Sample(liso, w).rgb, .75 * perto);
	} else if (m.tipo == 2) {                             // grama e terra pelas classes medidas na foto aerea
		float2 u = (s.w.xz - solo.xy) / float2(1120, 980); float4 k = all(u > 0) && all(u < 1) ? T[tx2.z].Sample(borda, u) : 0; float b1 = fbm(s.w.xz * .045), b2 = fbm(s.w.xz * .4), lg = fbm(s.w.xz * .012 + 9);
		float3 gr = T[tx2.x].Sample(liso, s.w.xz * .37).rgb, gg = T[tx2.x].Sample(liso, s.w.zx * .113 + .3).rgb, md = T[tx2.x].SampleLevel(liso, .5, 12).rgb; float3 c = lerp(float3(.115, .125, .042), float3(.185, .165, .070), smoothstep(.3, .7, lg)) * lerp(1, clamp(lerp(gr, gg, .35) / md, .25, 2.6), .7);
		float3 pe = T[tx2.w].Sample(liso, s.w.xz * .42).rgb / T[tx2.w].SampleLevel(liso, .5, 12).rgb; float3 e = lerp(float3(.165, .066, .034), float3(.25, .135, .085), saturate(b1 * .6 + b2 * .6)) * (.4 + .6 * pe);
		float t = smoothstep(.36, .86, k.g * 1.05 + (b1 - .5) * .75 + (b2 - .5) * .45), i = smoothstep(.80, .45, n.y) * .85; t = max(t, m.corte * i); c = lerp(c, e, t); c = lerp(c, float3(.17, .155, .14) * (.8 + .4 * b2), smoothstep(.35, .6, k.r));
		a = float4(c, 1); r = .92; spec = .015; n = normal_mapa(n, s.w, s.w.xz * .37, T[tx2.y].Sample(liso, s.w.xz * .37).rgb, .7 * perto);
	} else if (m.tipo >= 4) {                             // folha escaneada: normal da propria copa, guardada na textura
		float3 t = normalize(T[m.normal].Sample(liso, s.uv).rgb * 2 - 1); n = normalize(float3(t.x * s.eixo.x - t.z * s.eixo.y, t.y, t.x * s.eixo.y + t.z * s.eixo.x)); folha = 1; spec = .012; r = .85; a.rgb *= float3(.80, .86, .66);
	} else if (m.tipo == 3) { folha = 1; a.rgb *= lerp(.75, 1.15, saturate(s.uv.y)); n = normalize(n + float3(0, .5, 0)); spec = .02; r = .75; }
	if (recorte) { float w = max(fwidth(a.a), m.tipo >= 4 ? .25 : 1e-3); a.a = saturate((a.a - .4) / w + .5); if (a.a < .02) discard; }
	float3 l = sol.xyz; float nl = saturate(dot(n, l)), sm = sombra(s.w, n, dist), nv = saturate(dot(n, v)); float3 f0 = lerp(spec, a.rgb, m.metal), dif = a.rgb * (1 - m.metal);
	float3 F = f0 + (1 - f0) * pow(1 - saturate(dot(normalize(v + l), v)), 5), luzsol = corsol.rgb * sm; float3 c = (dif / 3.14159 * (folha > 0 ? saturate((dot(n, l) + .45) / 1.45) : nl) + F * ggx(n, v, l, max(r, .05)) * nl) * luzsol * 3.14159;
	if (folha > 0) c += dif * float3(1.1, 1.25, .5) * saturate(-dot(v, l) * .7 + .1) * luzsol * .5;
	float3 amb = lerp(float3(.20, .19, .14), float3(.50, .60, .78), n.y * .5 + .5) * .62; float3 d = reflect(-v, n); float3 Fr = f0 + (max(1 - r, f0) - f0) * pow(1 - nv, 5);
	if (folha > 0) { Fr *= .15; amb *= .8; } c += dif * amb + ceu(d, r, false) * Fr * lerp(1, .45, r) * lerp(.35, 1, sm); if (m.verniz > 0) { float f = (.04 + .96 * pow(1 - nv, 5)) * m.verniz; c = c * (1 - f) + ceu(d, .02, true) * f * lerp(.45, 1, sm) + ggx(n, v, l, .08) * f * nl * luzsol * 3; }
	c += m.brilho; if (mistura) a.a = saturate(a.a + .5 * pow(1 - nv, 4));
	c = lerp(c, float3(.72, .80, .90), 1 - exp(-dist * .00026)); return float4(c, a.a);
}
float4 ps(Sai s, bool f : SV_IsFrontFace) : SV_Target { return cor(s, f, false); }
float4 ps_vidro(Sai s, bool f : SV_IsFrontFace) : SV_Target { return cor(s, f, true); }
