"""Sons de ambiente sintetizados -> game/sons/{publico,mato}.wav (mono, 24 kHz, emenda sem estalo). Nada gravado: murmurio de vozes por ruido com formantes e passaros por varredura de tom."""
import os, wave, numpy as np
from scipy.signal import butter, sosfilt
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SR = 24000; r = np.random.default_rng(5); os.makedirs(os.path.join(R, "game/sons"), exist_ok=True)
bp = lambda x, a, b: sosfilt(butter(2, [a, b], "band", fs=SR, output="sos"), x)
def grava(nome, x, pico):
    f = SR; x = x.copy(); w = np.linspace(0, 1, f); x[:f] = x[:f]*np.sqrt(w)+x[-f:]*np.sqrt(1-w); x = x[:-f]; x = x/np.abs(x).max()*pico
    with wave.open(os.path.join(R, "game/sons", nome), "wb") as g: g.setnchannels(1); g.setsampwidth(2); g.setframerate(SR); g.writeframes((x*32767).astype("<i2").tobytes())
    print(nome, len(x)/SR, "s")
n = SR*17; t = np.arange(n)/SR; mu = np.zeros(n)
for _ in range(46):                                        # cada voz: tom da garganta + formantes, com silabas de 3 a 5 por segundo
    f0 = r.uniform(95, 230)*(1+.10*np.interp(t, np.arange(0, 18, .35), r.normal(0, 1, 52))); g = np.sin(np.cumsum(2*np.pi*f0/SR)); g = np.sign(g)*np.abs(g)**.4+.25*r.normal(0, 1, n); f1, f2 = r.uniform(380, 750), r.uniform(1000, 2100); sil = np.clip(np.interp(t, np.sort(r.uniform(0, 17, 60)), r.uniform(-.6, 1, 60)), 0, 1); mu += (bp(g, f1*.8, f1*1.25)+.45*bp(g, f2*.85, f2*1.18))*sil*r.uniform(.3, 1)
for _ in range(5):                                         # gritos e assobios soltos
    a = int(r.uniform(1, 15)*SR); k = int(r.uniform(.4, .9)*SR); e = np.hanning(k); f = r.uniform(1500, 2300)*(1+.18*np.sin(np.linspace(0, np.pi, k))); mu[a:a+k] += e*np.sin(np.cumsum(2*np.pi*f/SR))*mu.std()*1.1
grava("publico.wav", mu, .8)
v = sosfilt(butter(1, 420, fs=SR, output="sos"), r.normal(0, 1, n))*(.5+.5*np.interp(t, np.arange(0, 18), r.random(18))); v = v/np.abs(v).max()*.16
for _ in range(26):
    a = r.uniform(.5, 15.); f0 = r.uniform(2300, 5200); q = r.integers(2, 7); amp = r.uniform(.05, .30)
    for i in range(q): k = int(r.uniform(.05, .12)*SR); s = int((a+i*r.uniform(.12, .17))*SR); e = np.hanning(k)*amp; f = f0*(1+r.uniform(-.2, .25)*np.linspace(0, 1, k)+.03*np.sin(np.linspace(0, 30, k))); v[s:s+k] += e*np.sin(np.cumsum(2*np.pi*f/SR))
grava("mato.wav", v, .7)
