// Luz volumetrica: o ar espalha a luz do sol (com a sombra dele) e a dos farois. Marcha em meia resolucao do olho ate o que cada ponto ve.
// A neblina de distancia (ar(), em cena.hlsl) continua fazendo a media; aqui entra so o que passa dela: raios de sol, fachos e a neblina rasa do chao.
#include "tela.hlsl"
// Henyey-Greenstein: g perto de 1 joga a luz para a frente. Vapor e poeira ~.7 (E)
float fase(float c, float g) { const float k = 1 + g * g - 2 * g * c; return (1 - g * g) / (12.566371 * k * sqrt(k)); }
float raio_sol(float3 w, float t) {      // uma leitura so da sombra: o alisamento junta dezesseis vizinhos
	const int f = t < faixas.x ? 0 : t < faixas.y ? 1 : t < faixas.z ? 2 : 3; if (t > faixas.w) return 1;
	const float4 q = mul(float4(w, 1), luz[f]); return sombras.SampleCmpLevelZero(comp, float3(q.xy * float2(.5, -.5) + .5, f), q.z + FOLGA[f]);
}
float4 ps_volume(Q q) : SV_Target {
	const int2 p = int2(q.pos.xy) * 2; const float z = fundo(p); const float2 n = (float2(p) + .5) / tela.xy * 2 - 1; float3 d = rx.xyz * n.x - ry.xyz * n.y - rz.xyz; const float L = length(d); d /= L;
	const int N = (int)otica.w; const float fim = min(z * L, 420), base = max(amb_b.w, .0001), cs = dot(d, sol.xyz); static const float B[16] = {0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5}; const float j = (B[(int(q.pos.y) & 3) * 4 + (int(q.pos.x) & 3)] + .5) / 16;
	const float3 E = corsol.rgb * 3.14159 * (.75 * fase(cs, .72) + .25 * fase(cs, .1)); const float po = lerp(5, 1.6, smoothstep(.12, .75, sol.y)); const bool dia = max(corsol.r, corsol.b) > .06; const float3 ve = veu();
	const uint2 te = min(uint2((float2(p) + .5) / tela.xy * float2(16, 9)), uint2(15, 8)); const uint it = te.y * 16 + te.x, filas = nf.x > 0 ? telha[it >> 2][it & 3] : 0;
	float3 s = 0; float T0 = 1, ta = 0;
	[loop] for (int i = 0; i < N; i++) {
		const float a = (i + 1.) / N, b = (i + j) / N, t1 = fim * a * a, t = fim * b * b, dt = t1 - ta; ta = t1; const float3 w = olho.xyz + d * t;      // passos curtos perto, longos longe
		float rasa = 0; if (vol.y > 1e-5) { rasa = vol.y * exp(-max(0, w.y - vol.z) / vol.w); if (rasa > 1e-5) rasa *= .35 + 1.3 * fbm(w.xz * .035 + bafo.yz * tela.w * .02); }      // manchas que o vento leva
		const float Td = exp(-base * t); float3 luz_ = 0; if (dia) luz_ = E * raio_sol(w, t) * (rasa > base ? 1 : po);      /* sol baixo atravessa mais poeira e umidade: os raios aparecem (E) */
		uint fila = filas; [loop] while (fila) { const uint k = firstbitlow(fila); fila &= fila - 1; float3 l = farois[k].p.xyz - w; const float d2 = dot(l, l), R = farois[k].p.w; if (d2 > R * R) continue; l /= max(sqrt(d2), .05);
			float c = 1; if (farois[k].d.w > -1) c = smoothstep(farois[k].d.w, 1, -dot(l, farois[k].d.xyz)); if (c <= 0) continue; const float u = 1 - d2 / (R * R); luz_ += farois[k].c.rgb * (c * c * u * u / (1 + d2 / 49) * 3 * (.55 * fase(dot(l, d), .65) + .45 * .0796)); }
		const float some = 1 - exp(-rasa * dt); s += T0 * Td * (luz_ * (base * dt + some) + ve * some * .92); T0 *= 1 - some;
	}
	return float4(min(s * vol.x, 40), 1 - T0);
}
// Quatro por quatro casa com o desenho dos passos: o chuvisco some inteiro. Nao atravessa a borda do que esta na frente
float4 ps_volume_alisa(Q q) : SV_Target {
	const int2 p = int2(q.pos.xy), m = int2(tela.xy) / 2 - 1; const float z = min(fundo(p * 2), 2000); float4 s = 0; float w = 0;
	for (int j = -2; j < 2; j++) for (int i = -2; i < 2; i++) { const int2 o = clamp(p + int2(i, j), 0, m); const float v = min(fundo(o * 2), 2000), k = exp(-abs(v - z) / (.08 * z + .1)); s += T[inst].Load(int3(o, 0)) * k; w += k; }
	return s / max(w, 1e-5);
}
float4 ps_volume_comp(Q q) : SV_Target {      // sobe para a resolucao da cena pelos vizinhos que estao na mesma distancia
	const int2 px = int2(q.pos.xy), m = int2(tela.xy) / 2 - 1; const float z = min(fundo(px), 2000); const float2 u = (float2(px) + .5) / 2 - .5; const int2 b = int2(floor(u)); const float2 f = u - b; float4 s = 0; float w = 0;
	for (int k = 0; k < 4; k++) { const int2 o = int2(k & 1, k >> 1), c = clamp(b + o, 0, m); const float2 g = lerp(1 - f, f, float2(o)); const float v = min(fundo(c * 2), 2000), x = (g.x * g.y + .002) * (exp(-abs(v - z) / (.06 * z + .05)) + 1e-4); s += T[inst].Load(int3(c, 0)) * x; w += x; }
	return s / w;
}
