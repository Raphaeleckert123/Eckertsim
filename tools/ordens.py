"""Mede um som de motor por ordem do virabrequim: acha o giro quadro a quadro e diz quanto cada ordem pesa. Uso: ordens.py wav cil giro_min giro_max [t0 t1]"""
import sys, wave, numpy as np
w = wave.open(sys.argv[1]); sr = w.getframerate(); x = np.frombuffer(w.readframes(w.getnframes()), "<i2").reshape(-1, w.getnchannels()).mean(1)/32768
cil = int(sys.argv[2]); lo, hi = float(sys.argv[3]), float(sys.argv[4])
if len(sys.argv) > 6: x = x[int(float(sys.argv[5])*sr):int(float(sys.argv[6])*sr)]
F = 4096; H = int(.05*sr); f = np.fft.rfftfreq(F*2, 1/sr); W = np.hanning(F); R = np.exp(np.linspace(np.log(lo), np.log(hi), 260)); O = np.arange(1, 25)*.5; pes = np.array([1. if o % (cil/2) == 0 else .5 if o % (cil/4) == 0 else 0 for o in O]); neg = (pes == 0)*.35
S = [np.abs(np.fft.rfft(x[i:i+F]*W, F*2)) for i in range(0, len(x)-F, H)]; L = [np.log(s/np.median(s)+1) for s in S]
C = np.array([[(np.interp(O*r/60, f, l)*(pes-neg)).sum() for r in R] for l in L]); D = C.copy(); B = np.zeros(C.shape, int); K = 14           # caminho de giro continuo
for t in range(1, len(C)):
    P = np.array([np.roll(D[t-1], k)-.12*abs(k) for k in range(-K, K+1)]); B[t] = P.argmax(0)-K; D[t] = C[t]+P.max(0)
j = D[-1].argmax(); path = []
for t in range(len(C)-1, -1, -1): path.append(j); j = np.clip(j-B[t][j], 0, len(R)-1)
g = R[np.array(path[::-1])]; e = np.array([[s[np.abs(f-o*r/60) < 9].max() for o in O] for s, r in zip(S, g)]); rms = np.array([np.sqrt((x[i:i+F]**2).mean()) for i in range(0, len(x)-F, H)])
print("giro a cada 0,5 s:", " ".join("%.0f" % v for v in g[::10])); print("rms dB a cada 0,5 s:", " ".join("%.0f" % (20*np.log10(v+1e-6)) for v in rms[::10]))
up = np.gradient(np.convolve(g, np.ones(7)/7, "same"))
for nm, m in (("subindo", up > 8), ("caindo", up < -20)):
    if m.sum() < 5: continue
    v = 20*np.log10(np.sqrt((e[m]**2).mean(0))+1e-9); v -= v.max(); P = np.mean([s**2 for s, k in zip(S, m) if k], 0); b = [P[(f >= a) & (f < 2*a)].sum() for a in (60, 120, 240, 480, 960, 1920, 3840, 7680)]; harm = (e[m]**2).sum()*2.2/np.sum([(s[f < 2500]**2).sum() for s, k in zip(S, m) if k])
    print(nm, "quadros", m.sum(), "ordens:", " ".join("%g:%.0f" % (o, q) for o, q in zip(O, v)), "| oitavas 60..7680:", " ".join("%.0f" % (10*np.log10(q/max(b)+1e-9)) for q in b), "| parte tonal %.2f" % harm, "| rms %.1f dB" % (20*np.log10(rms[m].mean())))
