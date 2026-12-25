"""Trilha original de drama e aventura para os videos, toda sintetizada aqui (sem amostra nem musica de terceiros). Uso: trilha.py saida.wav segundos"""
import sys, numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
from scipy.io import wavfile
R = 48000; D = float(sys.argv[2]); N = int(D * R); g = np.random.default_rng(7); B = 60 / 132; C = 4 * B; mix = {k: np.zeros((N + R * 8, 2)) for k in ("cordas", "metais", "coro", "bumbo", "prato")}
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
lp = lambda x, f, o=2: sosfilt(butter(o, min(f, 20000), fs=R, output="sos"), x, axis=0); hp = lambda x, f: sosfilt(butter(2, f, "high", fs=R, output="sos"), x, axis=0)
def serra(m, n, vozes, abre):
    t = np.arange(n) / R; o = np.zeros((n, 2))
    for v in range(vozes):
        f = hz(m) * 2 ** (g.normal(0, 7) / 1200); vib = 1 + .003 * np.sin(2 * np.pi * (5 + g.random()) * t + 6 * g.random()) * np.minimum(1, t / .5); p = np.cumsum(f * vib) / R + g.random(); s = np.zeros(n)
        for h in range(1, int(min(26, 9000 / f)) + 1): s += np.sin(2 * np.pi * h * p) / h
        a = .5 + .5 * (g.random() * 2 - 1) * abre; o[:, 0] += s * np.sqrt(1 - a); o[:, 1] += s * np.sqrt(a)
    return o / vozes ** .7
def env(n, a, r): t = np.arange(n) / R; return (np.minimum(1, t / a) * np.minimum(1, np.maximum(0, (n / R - t) / r)))[:, None]
def poe(k, t, s, v): i = int(t * R); b = mix[k]; e = min(len(b), i + len(s)); b[i:e] += s[:e - i] * v
memo = {}
def curta(m):
    if m not in memo: n = int(.30 * R); memo[m] = lp(serra(m, n, 5, .8), 2600) * np.exp(-np.arange(n) / R * 11)[:, None] * env(n, .008, .05)
    return memo[m]
def tambor(f, d):
    n = int(d * R); t = np.arange(n) / R; s = np.sin(2 * np.pi * (f * t + f * .05 * (1 - np.exp(-t * 28)) * 2)) * np.exp(-t * 4.2) + .35 * lp(g.normal(0, 1, n), 900) * np.exp(-t * 30); return np.repeat(np.tanh(1.6 * s)[:, None], 2, 1)
T1, T2 = tambor(52, 1.4), tambor(88, .7)
# re menor: i VI III VII, depois i iv VI V
P = [(38, (62, 65, 69)), (34, (62, 65, 70)), (41, (60, 65, 69)), (36, (60, 64, 67)), (38, (62, 65, 69)), (43, (62, 67, 70)), (34, (62, 65, 70)), (33, (61, 64, 69))]
MEL = [[(0, 74, 3), (3, 77, 1)], [(0, 76, 2), (2, 74, 2)], [(0, 72, 3), (3, 69, 1)], [(0, 72, 2), (2, 76, 2)], [(0, 77, 3), (3, 81, 1)], [(0, 79, 2), (2, 77, 2)], [(0, 74, 3), (3, 77, 1)], [(0, 76, 4)]]
nc = int(D / C); fim = nc - 1; q1, q2 = (20, 30) if nc > 36 else (16, 20)      # q1 a q2: o respiro antes do final (no filme longo, a madrugada e o amanhecer)
for c in range(nc):
    t0 = c * C; x = c / max(1, fim); forca = .35 if c < 8 else .75 if c < q1 else .5 if c < q2 else 1.0; bx, ac = P[c % 8]
    if c == fim: ac = (62, 65, 69); bx = 38
    n = int((C if c < fim else 5) * R) + R // 3; poe("coro", t0, lp(sum(serra(m + 12, n, 4, 1) for m in ac), 750 + 700 * forca) * env(n, .5, .5), .05 + .06 * forca); poe("cordas", t0, lp(serra(bx, n, 5, .6) + .6 * serra(bx + 12, n, 5, .8), 500 + 900 * forca) * env(n, .06, .35), .16 * forca + .06)
    if c == fim: poe("bumbo", t0, T1, 1.0); break
    if c >= 2:
        for k in range(8): m = (ac[0], ac[2], ac[1], ac[2], ac[0] + 12, ac[2], ac[1], ac[2])[k]; poe("cordas", t0 + k * B / 2, curta(m) + .7 * curta(m - 12), (.22 if k % 4 == 0 else .14) * (.6 + .6 * forca))
    if c >= 8:
        if not q1 <= c < q2:
            for q, m, d in MEL[c % 8]: n = int(d * B * R) + R // 6; s = serra(m - 12, n, 6, .5) + .6 * serra(m - 24, n, 4, .4); poe("metais", t0 + q * B, lp(s, 1100 + 1300 * forca) * env(n, .07, .16), .15 * forca)
        for q, k, v in ((0, T1, 1), (1.5, T2, .6), (2, T1, .8), (3, T2, .6), (3.5, T2, .75)): poe("bumbo", t0 + q * B, k, v * .55 * forca)
    elif c % 2 == 0: poe("bumbo", t0, T1, .38)
    if c + 1 in (8, q1, q2, fim): n = int(C * R); t = np.arange(n) / R; poe("prato", t0, hp(g.normal(0, 1, (n, 2)), 3500) * ((t / C) ** 3)[:, None], .10); [poe("bumbo", t0 + k * B / 4 + 2 * B, T2, .15 + .05 * k) for k in range(8)]
    if c in (8, q2): n = 3 * R; poe("prato", t0, hp(g.normal(0, 1, (n, 2)), 3000) * np.exp(-np.arange(n) / R * 1.8)[:, None], .13)
seco = mix["cordas"] + mix["metais"] + mix["coro"] + mix["bumbo"] * .9 + mix["prato"]; env_s = mix["cordas"] * .5 + mix["metais"] * .7 + mix["coro"] * .9 + mix["bumbo"] * .30 + mix["prato"] * .4
n = int(2.8 * R); ir = lp(g.normal(0, 1, (n, 2)), 4200) * np.exp(-np.arange(n) / R * 2.4)[:, None]; ir /= np.sqrt((ir ** 2).sum(0)); w = np.stack([fftconvolve(env_s[:, k], ir[:, k])[:len(seco)] for k in (0, 1)], 1)
o = hp(seco + .55 * w, 30)[:N]; o *= .85 / np.percentile(np.abs(o), 99.9); o = np.tanh(o); f = int(1.5 * R); o[-f:] *= np.linspace(1, 0, f)[:, None]; wavfile.write(sys.argv[1], R, (o * 30000).astype(np.int16)); r = [round(float(np.sqrt((o[int(a * R):int((a + 5) * R)] ** 2).mean())), 3) for a in np.arange(0, D - 5, 10)]; print("rms a cada 10 s", r)
