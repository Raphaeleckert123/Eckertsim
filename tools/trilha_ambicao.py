"""Trilha original de velocidade e ambicao (synth, guitarra e bateria a 150 bpm), toda sintetizada aqui, sem amostra nem musica de terceiros. Uso: trilha_ambicao.py saida.wav
112 compassos de 1,6 s: 0-12 abertura, 12-20 subida, 20-36 refrao, 36-40 ponte, 40-52 refrao, 52-64 respiro com a melodia, 64-84 tensao, 84-108 refrao final um tom acima, 108-112 acorde que fica."""
import sys, numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
from scipy.io import wavfile
R = 48000; B = .4; C = 1.6; NC = 112; N = int(NC * C * R); g = np.random.default_rng(21); M = {k: np.zeros((N + 6 * R, 2)) for k in ("pad", "baixo", "arp", "guit", "lead", "bat", "fx")}
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
def filt(x, f, tipo="low", o=2): return sosfilt(butter(o, np.minimum(f, 21000), tipo, fs=R, output="sos"), x, axis=0)
def serra(f, n, p0=0.):                                   # dente de serra sem serrilhado (polyBLEP)
    d = f / R; p = (p0 + np.arange(n) * d) % 1; s = 2 * p - 1; a = p < d; b = p > 1 - d; x = p[a] / d; s[a] -= 2 * x - x * x - 1; x = (p[b] - 1) / d; s[b] -= x * x + 2 * x + 1; return s
def super_(m, n, v=7, abre=.12):
    o = np.zeros((n, 2))
    for k in range(v): q = (k / (v - 1) * 2 - 1); s = serra(hz(m) * 2 ** (q * abre / 12), n, g.random()); a = .5 + .42 * q; o[:, 0] += s * np.sqrt(1 - a); o[:, 1] += s * np.sqrt(a)
    return o / np.sqrt(v)
def env(n, a, r): t = np.arange(n) / R; return (np.minimum(1, t / a) * np.clip((n / R - t) / r, 0, 1))[:, None]
def poe(k, t, s, v=1.): i = int(round(t * R)); b = M[k]; e = min(len(b), i + len(s)); b[i:e] += s[:e - i] * v
def st(x): return np.repeat(x[:, None], 2, 1)
# bateria
t = np.arange(int(.38 * R)) / R; BUMBO = st(np.tanh(2.2 * np.sin(2 * np.pi * (47 * t + 6.2 * (1 - np.exp(-t * 32)))) * np.exp(-t * 9)) + .25 * filt(g.normal(0, 1, len(t)), 3000, "high") * np.exp(-t * 260))
t = np.arange(int(.42 * R)) / R; r = g.normal(0, 1, (len(t), 2)); CAIXA = .75 * filt(r, 1700, "high") * np.exp(-t * 15)[:, None] + st(.9 * np.sin(2 * np.pi * (185 * t + 1.1 * (1 - np.exp(-t * 60)))) * np.exp(-t * 20)) ; CAIXA = np.tanh(1.3 * CAIXA)
t = np.arange(int(.07 * R)) / R; CHIM = filt(g.normal(0, 1, (len(t), 2)), 8500, "high") * np.exp(-t * 75)[:, None]
t = np.arange(int(.26 * R)) / R; ABERTO = filt(g.normal(0, 1, (len(t), 2)), 7500, "high") * np.exp(-t * 14)[:, None]
t = np.arange(int(2.6 * R)) / R; PRATO = filt(g.normal(0, 1, (len(t), 2)), 4200, "high") * np.exp(-t * 2.3)[:, None]
t = np.arange(int(1.6 * R)) / R; GOLPE = st(np.tanh(2 * np.sin(2 * np.pi * (36 * t + 5 * (1 - np.exp(-t * 12)))) * np.exp(-t * 2.6)))
def tom(f): t = np.arange(int(.3 * R)) / R; return st(np.sin(2 * np.pi * (f * t + 1.6 * (1 - np.exp(-t * 25)))) * np.exp(-t * 11))
# si menor: VI VII i III, a cadencia que sobe; melodia propria
P = [(43, (59, 62, 67)), (45, (61, 64, 69)), (47, (62, 66, 71)), (50, (62, 66, 69)), (43, (59, 62, 67)), (45, (61, 64, 69)), (47, (62, 66, 71)), (45, (61, 64, 69))]
MEL = [[(0, 74, 1.5), (1.5, 78, .5), (2, 79, 2)], [(0, 81, 1.5), (1.5, 79, .5), (2, 76, 2)], [(0, 78, 1), (1, 83, 2), (3, 81, 1)], [(0, 81, 1.5), (1.5, 78, .5), (2, 74, 2)], [(0, 74, 1.5), (1.5, 78, .5), (2, 79, 2)], [(0, 81, 1), (1, 83, 1), (2, 85, 2)], [(0, 86, 2.5), (2.5, 85, .5), (3, 83, 1)], [(0, 81, 3), (3, 85, 1)]]
def guitarra(m, n):                                       # quinta distorcida com caixa de alto-falante
    s = sum(serra(hz(m + i) * 2 ** (d / 1200), n, g.random()) * v for i, v in ((0, 1), (7, .8), (12, .5)) for d in (-5, 6)); s = filt(s, 110, "high"); s = np.tanh(3.2 * s); s = filt(filt(s, 4300, o=4), 130, "high"); return s
refrao = lambda c: 20 <= c < 36 or 40 <= c < 52 or 84 <= c < 108; respiro = lambda c: 52 <= c < 64
for c in range(NC):
    t0 = c * C; tom_ = 2 if c >= 84 else 0; bx, ac = P[c % 8]; bx += tom_; ac = [m + tom_ for m in ac]; fim = c >= 108; sobe = (c - 12) / 8 if 12 <= c < 20 else (c - 36) / 4 if 36 <= c < 40 else (c - 64) / 20 if 64 <= c < 84 else 0
    if fim:
        if c == 108: n = int(4 * C * R); [poe("pad", t0, filt(super_(m + 12 * k, n), 3800 - 900 * k) * env(n, .01, 3.6), .15) for m in (49, 56, 61, 64, 68) for k in (0, 1)]; poe("bat", t0, GOLPE, 1.3); poe("bat", t0, PRATO, .5); n2 = int(2.2 * R); poe("guit", t0, np.stack([guitarra(37, n2), guitarra(37, n2)], 1) * env(n2, .004, 1.9), .20)
        continue
    n = int(C * R) + R // 5; ab = 500 + 75 * c if c < 12 else 1400 + 3200 * sobe if sobe or c in (12, 36, 64) else 5200 if refrao(c) else 1700
    poe("pad", t0, filt(sum(super_(m, n) for m in ac) + .7 * super_(ac[0] + 12, n), ab) * env(n, .03 if c >= 20 else .5, .2), .085 if refrao(c) else .11)
    # arpejo de semicolcheias com eco
    for k in range(16):
        if c < 2: break
        m = (ac + [ac[0] + 12, ac[1] + 12])[(0, 2, 3, 1, 4, 2, 3, 2)[k % 8]] + 12; nn = int(.13 * R); s = filt(serra(hz(m), nn, g.random()) + .5 * serra(hz(m) * 1.004, nn), 1200 + 2600 * (refrao(c) or sobe) + 900 * (k % 4 == 0)) * np.exp(-np.arange(nn) / R * 20); a = .5 + .35 * np.sin(k * 1.9 + c); v = .15 if respiro(c) else .12 + .05 * (sobe > 0)
        for e, q in ((0, 1), (.3, .38), (.6, .16)): poe("arp", t0 + k * .1 + e, np.stack([s * np.sqrt(1 - a), s * np.sqrt(a)], 1) * q, v); a = 1 - a
    if c >= 6:                                            # baixo em colcheias
        for k in range(8): nn = int(.19 * R); m = bx - 12 + (12 if k in (3, 7) and refrao(c) else 0); tt = np.arange(nn) / R; s = filt(np.tanh(1.5 * (serra(hz(m), nn) + .6 * np.sign(np.sin(2 * np.pi * hz(m) * tt)))), 380 + 900 * (refrao(c)) + 900 * sobe) * np.exp(-tt * 4) + .9 * np.sin(2 * np.pi * hz(m) * tt); poe("baixo", t0 + k * .2, st(s) * env(nn, .004, .03), .0 if 52 <= c < 56 else .24)
    if refrao(c) or 74 <= c < 84:                         # guitarra: palhetada abafada e acorde aberto na virada
        for k in range(16):
            forte = k in (0, 3, 6, 10, 12); nn = int((.17 if forte else .085) * R); ab2 = .20 if refrao(c) else .13; poe("guit", t0 + k * .1, np.stack([guitarra(bx - 7 + 7, nn), guitarra(bx, nn)], 1) * env(nn, .003, .03) * (1 if forte else .55), ab2 * .55)
    if refrao(c) or respiro(c):                         # melodia: cantada no respiro, aberta em oitavas no refrao
        for q, m, d in MEL[c % 8]:
            nn = int(d * B * R) + R // 9; m += tom_; vib = 1; s = super_(m, nn, 5, .09) + (.7 * super_(m - 12, nn, 5, .1) if refrao(c) else 0) + (.45 * super_(m + 12, nn, 3, .08) if c >= 84 else 0); s = filt(s, 6500 if refrao(c) else 2600) * env(nn, .012, .1)
            for e, q2 in ((0, 1), (.3, .28), (.6, .13)): poe("lead", t0 + q * B + e, s[:, ::-1] if e == .3 else s, q2 * (.125 if refrao(c) else .13))
    # bateria
    if c in (0, 12, 36, 52, 64): poe("bat", t0, GOLPE, .9); poe("bat", t0, PRATO, .28)
    if refrao(c):
        for k in ((0, 1, 2, 3)): poe("bat", t0 + k * B, BUMBO, .85)
        poe("bat", t0 + 3.5 * B if c % 2 else t0 + 1.5 * B, BUMBO, .6); [poe("bat", t0 + k * B, CAIXA, .62) for k in (1, 3)]; [poe("bat", t0 + k * .1, CHIM, (.20, .09, .0, .09)[k % 4]) for k in range(16)]; [poe("bat", t0 + (k + .5) * B, ABERTO, .17) for k in range(4)]
        if c in (20, 28, 40, 48, 84, 92, 100): poe("bat", t0, PRATO, .45); poe("bat", t0, GOLPE, .8)
        if c % 4 == 3: [poe("bat", t0 + 2 * B + k * .1, tom(190 - 16 * k), .5) for k in range(8)]
    elif 6 <= c < 20 or 36 <= c < 40 or 56 <= c < 84:
        [poe("bat", t0 + k * B, BUMBO, .55 + .25 * sobe) for k in range(4)]; [poe("bat", t0 + k * .1, CHIM, .07 + .08 * sobe) for k in range(0, 16, 1 if sobe else 2)]
        if 66 <= c < 84 or 36 <= c < 40: [poe("bat", t0 + k * B, CAIXA, .38) for k in (1, 3)]
    if c in (18, 19, 38, 39, 82, 83): q = 8 if c % 2 == 0 else 16; [poe("bat", t0 + k * C / q, CAIXA, .12 + .30 * (c % 2 + k / q) / 2) for k in range(q)]
    if c in (10, 18, 38, 50, 62, 82, 98): nn = int(2 * C * R); tt = np.arange(nn) / nn; r = g.normal(0, 1, (nn, 2)); poe("fx", t0, (filt(r, 2500, "high") * (tt ** 3)[:, None]) + st(.18 * np.sin(2 * np.pi * np.cumsum(180 * 2 ** (3 * tt)) / R) * tt ** 2), .17)
# o bumbo abre espaco nos outros
duck = np.ones(N + 6 * R); d = 1 - .5 * np.exp(-np.arange(int(.3 * R)) / R * 11)
for c in range(NC):
    if refrao(c) or 64 <= c < 84:
        for k in range(4): i = int((c * C + k * B) * R); duck[i:i + len(d)] *= d
for k in ("pad", "baixo", "arp", "lead"): M[k] *= duck[:, None] ** (1 if k != "lead" else .5)
M["pad"] = filt(M["pad"], 190, "high"); M["bat"] = .8 * filt(M["bat"], 42, "high") + .35 * filt(M["bat"], 1500, "high"); [M.__setitem__(k, M[k] * v) for k, v in (("baixo", .5), ("lead", 2.1), ("guit", 2.2), ("arp", 2.0), ("pad", 1.5))]      # equilibrio: o meio tem de soar tambem no celular
seco = sum(M.values()); manda = M["pad"] * .8 + M["lead"] * .8 + M["arp"] * .5 + M["bat"] * .14 + M["fx"] * .6 + M["guit"] * .18; n = int(2.2 * R); ir = filt(filt(g.normal(0, 1, (n, 2)), 6500), 250, "high") * np.exp(-np.arange(n) / R * 3.1)[:, None]; ir /= np.sqrt((ir ** 2).sum(0)); w = np.stack([fftconvolve(manda[:, j], ir[:, j])[:len(seco)] for j in (0, 1)], 1)
o = filt(seco + .5 * w, 28, "high")[:N]; o /= np.percentile(np.abs(o), 99.5); o = np.tanh(1.15 * o) * .93; f = int(1.2 * R); o[-f:] *= np.linspace(1, 0, f)[:, None]; wavfile.write(sys.argv[1], R, (o * 32000).astype(np.int16))
def faixa(a, b): x = o[int(a * C * R):int(b * C * R)].mean(1); e = np.abs(np.fft.rfft(x)) ** 2; q = np.fft.rfftfreq(len(x), 1 / R); return [float(round(10 * np.log10(e[(q >= l) & (q < h)].sum() / e.sum()), 1)) for l, h in ((25, 120), (120, 500), (500, 2000), (2000, 6000), (6000, 16000))]
for a, b, z in ((0, 12, "abertura"), (12, 20, "subida"), (20, 36, "refrao"), (52, 64, "respiro"), (64, 84, "tensao"), (84, 108, "final")): print(z, "rms %.3f" % np.sqrt((o[int(a * C * R):int(b * C * R)] ** 2).mean()), "graves..agudos dB", faixa(a, b))
