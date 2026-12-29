"""Mede a irregularidade da pista assada: o que um carro a 100 m/s sentiria e o que o olho ve."""
import os, struct, sys
import numpy as np
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
b = open(os.path.join(R, "game/pistas/ims/ims.trk"), "rb").read(); N, M = struct.unpack("<ii", b[4:12]); ds, o0, do = struct.unpack("<3f", b[12:24])
C = np.frombuffer(b, "<f4", N*4, 48).reshape(N, 4).astype(float); Z = np.frombuffer(b, "<f4", N*M, 48+N*16).reshape(N, M).astype(float); off = o0+do*np.arange(M)
f = np.fft.rfftfreq(N, ds)
band = lambda a, lo, hi: np.fft.irfft(np.fft.rfft(a, axis=0)*(((f > 1/hi) & (f <= 1/lo)).reshape(-1, *[1]*(a.ndim-1))), N, axis=0)
d = (np.roll(C[:, :2], -1, 0)-np.roll(C[:, :2], 1, 0))/(2*ds); dd = (np.roll(C[:, :2], -1, 0)-2*C[:, :2]+np.roll(C[:, :2], 1, 0))/ds**2
k = (d[:, 0]*dd[:, 1]-d[:, 1]*dd[:, 0])/np.hypot(*d.T)**3
m = abs(off) <= 6; P = np.polyfit(off[m], Z[:, m].T, 1); bank = -np.degrees(np.arctan(P[0])); mid = P[1]
print("rms por faixa de comprimento de onda     10-30 m   30-80 m  80-200 m")
row = lambda n, a, s, u: print(f"{n:38s}", *[f"{band(a, *w).std()*s:8.2f}" for w in ((10, 30), (30, 80), (80, 200))], u)
row("curvatura (acel. lateral a 100 m/s)", k, 1e4/9.81, "g"); row("altura do eixo", mid, 1000, "mm")
zdd = (np.roll(mid, -1)-2*mid+np.roll(mid, 1))/ds**2; row("altura (acel. vertical a 100 m/s)", zdd, 1e4/9.81, "g"); row("inclinacao", bank, 1, "graus")
row("borda externa", C[:, 2], 100, "cm"); row("borda interna", C[:, 3], 100, "cm")
res = Z[:, m]-(P[0][:, None]*off[m]+P[1][:, None]); print(f"concavidade/ondulacao transversal rms {res.std()*1000:.0f} mm")
print("s     raio  inclin  altura  ext    int   largura")
for i in range(0, N, 40): print(f"{i*ds:5.0f} {1/k[i] if abs(k[i])>5e-4 else 0:6.0f} {bank[i]:6.2f} {mid[i]:6.2f} {C[i,2]:6.2f} {C[i,3]:6.2f} {C[i,3]-C[i,2]:6.2f}")
