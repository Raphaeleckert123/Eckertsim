"""Gera native/src/som/motores/k20.h: nivel de cada ordem e de cada faixa de ruido, por giro e carga, a partir das medidas de data/som (tools/som/mede_onboard.js).
Medido: marcha lenta (MC50CA) e 5.200 a 8.000 rpm (MC40 em Santa Cruz e Taruma, MC50 em Taruma). Entre 1.730 e 5.200 rpm nao ha gravacao: estimado pela
forca de cada ordem + a ressonancia do carro (fixa em Hz), separadas pelas medidas. O volume por giro tambem e estimado: celular nivela sozinho."""
import json, os, numpy as np
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); O = np.arange(1, 41)/2; FB = np.array([60, 85, 120, 170, 240, 340, 480, 680, 960, 1360, 1920, 2720, 3840, 5430, 7680, 10860.]); lin = lambda d: 10**(np.asarray(d)/10); db = lambda p: 10*np.log10(np.maximum(p, 1e-12))
le = lambda n: json.load(open(f"{R}/data/som/{n}.json"))
def limpa(c, n):
    """Tira do valor de cada ordem o ruido que cai na mesma janela (16 ciclos); devolve ordens e ruido em relacao ao volume total."""
    f = O*n/60; chao = lin(np.interp(np.log(f), np.log(FB), c["den"]))*1.73/(16*120/n); p = np.maximum(lin(c["od"])-chao, .03*lin(c["od"])); return db(p)-c["rms"], np.array(c["den"])-c["rms"]
GR = [1700, 1900, 2150, 2450, 2800, 3200, 3600, 4000, 4400, 4800, 5200, 5600, 6000, 6400, 6800, 7200, 7600, 8000]; NM = GR[10:]; Y = np.full((2, len(NM), 40), np.nan); Z = np.full((2, len(NM), 16), np.nan)
T = [le(n) for n in ("mc50_taruma", "mc40_santacruz", "mc40_taruma")]
for k, e in enumerate("cs"):
    for i, n in enumerate(NM):
        q = [(limpa(t[f"{e}{n}"], n), min(t[f"{e}{n}"]["n"], 40)**.5) for t in T if f"{e}{n}" in t]
        if q: w = np.array([b for _, b in q]); Y[k, i] = sum(a[0]*b for a, b in q)/w.sum(); Z[k, i] = sum(a[1]*b for a, b in q)/w.sum()
# Y = volume da linha + forca da ordem S (com e sem carga) + ressonancia H(f), por minimos quadrados com H suave
NH = 26; HF = np.geomspace(40, 2800, NH); ln = [(k, i, o) for k in range(2) for i in range(len(NM)) if not np.isnan(Y[k, i, 0]) for o in range(40)]; A = np.zeros((len(ln)+NH-2+2*40+NH, 80+NH)); b = np.zeros(len(A))
def hw(f): x = np.interp(np.log(f), np.log(HF), np.arange(NH)); a = min(int(x), NH-2); return a, x-a
for m, (k, i, o) in enumerate(ln): a, u = hw(O[o]*NM[i]/60); A[m, k*40+o] = 1; A[m, 80+a] += 1-u; A[m, 81+a] += u; b[m] = Y[k, i, o]
m = len(ln)
for j in range(NH-2): A[m, 80+j:83+j] = np.array([1, -2, 1])*4; m += 1
for j in range(80): A[m, j] = .05; b[m] = -1.5; m += 1
for j in range(NH): A[m, 80+j] = .3; m += 1
X = np.linalg.lstsq(A, b, rcond=None)[0]; S, H = X[:80].reshape(2, 40), X[80:]; res = A[:len(ln)]@X-b[:len(ln)]; print("erro do modelo ordem + ressonancia: %.1f dB em %d medidas" % (np.sqrt((res**2).mean()), len(ln)))
hh = lambda f: np.interp(np.log(f), np.log(HF), H); mod = lambda k, n: S[k]+hh(O*n/60)
L = le("mc50ca_lenta"); n0, c0 = max(((int(k[1:]), v) for k, v in L.items()), key=lambda q: q[1]["n"]); yi, zi = limpa(c0, n0); yi, zi = yi, zi; print("marcha lenta", n0, c0["n"], np.round(yi[:12], 1))
od, no = np.zeros((2, len(GR), 40)), np.zeros((2, len(GR), 16))
for k in range(2):
    ok = [i for i in range(len(NM)) if not np.isnan(Y[k, i, 0])]
    for g, n in enumerate(GR):
        r = np.array([np.interp(n, [NM[i] for i in ok], [Y[k, i, o]-mod(k, NM[i])[o] for i in ok]) for o in range(40)]); alto = mod(k, n)+r*np.interp(n, [3600, 5200], [.25, 1]); za = np.array([np.interp(n, [NM[i] for i in ok], [Z[k, i, b] for i in ok]) for b in range(16)])
        u = np.clip(np.log(n/1730)/np.log(3600/1730), 0, 1); u = u*u*(3-2*u); y = u*alto+(1-u)*(yi+(hh(O*n/60)-hh(O*n0/60))*.5); z = u*za+(1-u)*zi; z[:3] = np.minimum(z[:3], z[3]-np.array([9, 6, 3]))        # abaixo de 150 Hz o que o celular pegou e vento
        p, d = lin(y), lin(z); tot = p.sum()+(d*FB*.35).sum(); od[k, g], no[k, g] = db(p/tot), db(d/tot)
# Volume estimado: cresce sempre ate o corte; sem carga 5 dB abaixo
niv = np.array([np.interp(GR, [1700, 3000, 5200, 8000], [-12.5, -9.5, -4.5, 0]), np.interp(GR, [1700, 3000, 5200, 8000], [-12.5, -11, -8.5, -5.5])])
# Ruido: densidade -> ganho de cada passa-banda (Q 2, meia oitava), descontando a sobra das vizinhas
def bq(f, f0, q=2.): x = f/f0-f0/f; return 1/(1+(q*x)**2)
M = np.array([[bq(f, g) for g in FB] for f in FB]); ga = np.zeros_like(no)
for k in range(2):
    for g in range(len(GR)):
        a = lin(no[k, g]); v = a.copy()
        for _ in range(400): v *= (M.T@(a/np.maximum(M@v, 1e-15)))/M.sum(0)
        ga[k, g] = db(v*72000)        # ruido uniforme de -1 a 1: densidade 1/72000 por Hz
f = lambda a: "{"+",".join("%.4g" % x if np.ndim(x) == 0 else f(x) for x in a)+"}"
open(f"{R}/native/src/som/motores/k20.h", "w", newline="\n").write("// Gerado por tools/som/make_motor.py (nao editar). K20 turbo por giro e carga: 1.700 e de 5.200 a 8.000 rpm medidos; o meio e estimado. Em dB sobre o som inteiro daquele giro.\n#pragma once\nnamespace k20 {\n"
    f"static const int R = {len(GR)}, NO = 40, NB = 16;\nstatic const float RPM[R] = {f(GR)}, FB[NB] = {f(FB)};\nstatic const float NIV[2][R] = {f(niv)};\nstatic const float ORD[2][R][NO] = {f(od)};\nstatic const float RUI[2][R][NB] = {f(ga)};\n}}\n")
for g in range(0, len(GR), 2): print(GR[g], "ordens 2 4 6 8 10 | 1,5:", np.round(od[0, g][[3, 7, 11, 15, 19, 2]], 1), "ruido total %.1f" % db((lin(no[0, g])*FB*.35).sum()))
