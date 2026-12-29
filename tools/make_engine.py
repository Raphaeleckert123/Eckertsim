"""Bancos de motor por faixa de giro (abaixo da amostra de alta). Cada explosao e um pulso; as ressonancias do escape ficam fixas em Hz,
por isso o timbre muda com o giro como no carro. Loops circulares exatos. Rodar com o Python do Blender (numpy)."""
import os, wave, numpy as np
D = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "legado/godot/audio"); SR = 44100; rng = np.random.default_rng(5)


def rms_of(n):
    w = wave.open(os.path.join(D, n)); a = np.frombuffer(w.readframes(w.getnframes()), "<i2")/32768; return np.sqrt((a**2).mean())


def bank(rpm, cyl, uneven, on, forms, roll, ref, name):
    cyc = 2*60/rpm; nc = max(8, round(2.6/cyc)); n = round(nc*cyc*SR); x = np.zeros(n); tilt = 1+rng.uniform(-.10, .10, cyl)*(1 if on else 2)
    for c in range(nc):
        for k in range(cyl):
            t = ((c+(k+(uneven if k % 2 else 0))/cyl)*n/nc+rng.normal(0, .004 if on else .012)*n/nc/cyl) % n; a = tilt[k]*(1+rng.normal(0, .05 if on else .22)); w = max(6, SR*(.0011 if on else .0016)); m = int(5*w); i = (int(t)+np.arange(m)) % n; u = (np.arange(m)-(t % 1))/w; u = np.maximum(u, 0); x[i] += a*u*np.exp(1-u)*(1-.38*u)   # sobe rapido, com succao depois
    noise = rng.standard_normal(n); env = np.abs(np.fft.irfft(np.fft.rfft(np.abs(x))*np.exp(-(np.fft.rfftfreq(n, 1/SR)/180)**2), n)); x = x+noise*env*(.16 if on else .28)
    f = np.fft.rfftfreq(n, 1/SR); H = .30/(1+(f/roll)**1.6)
    for fc, q, g in forms: H = H+g/np.sqrt((1-(f/fc)**2)**2+(f/fc/q)**2)*(f/fc)/(1+(f/fc)**2)
    H *= (f/45)**2/(1+(f/45)**2); y = np.fft.irfft(np.fft.rfft(x)*H, n); y /= np.sqrt((y**2).mean()); y = np.tanh(y*(1.0 if on else .7)); y *= ref/np.sqrt((y**2).mean()); y = np.clip(y, -.98, .98)
    w = wave.open(os.path.join(D, name), "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((y*32000).astype("<i2").tobytes()); w.close()


V6 = [(118, 2.2, .9), (260, 2.6, .8), (610, 3., .55), (1350, 3., .32), (2700, 3., .16)]; K20 = [(95, 2.2, 1.), (215, 2.6, .9), (480, 3., .7), (1050, 3., .45), (2300, 3., .22)]
for pre, cyl, un, forms, rpms in (("engine", 6, .14, V6, (2600, 4000, 6000)), ("k20", 4, 0., K20, (1900, 3000, 4500))):
    for on in (1, 0):
        ref = rms_of(f"{pre}_{'on' if on else 'off'}.wav")
        for j, r in enumerate(rpms): bank(r, cyl, un, on, forms, 2600 if on else 1300, ref*(.80+.07*j), f"{pre}_{'on' if on else 'off'}_{r}.wav")
print("ok")
