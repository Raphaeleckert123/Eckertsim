"""Procura desniveis estranhos: compara a pista assada com um plano inclinado, faixa por faixa."""
import os, struct
import numpy as np
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); b = open(os.path.join(R, "game/pistas/ims/ims.trk"), "rb").read(); N, M = struct.unpack("<ii", b[4:12]); ds, o0, do = struct.unpack("<3f", b[12:24])
C = np.frombuffer(b, "<f4", N*4, 48).reshape(N, 4).astype(float); Z = np.frombuffer(b, "<f4", N*M, 48+N*16).reshape(N, M).astype(float); off = o0+do*np.arange(M)
m = abs(off) <= 5; P = np.polyfit(off[m], Z[:, m].T, 1); D = (Z-(P[0][:, None]*off+P[1][:, None]))*100
cols = [-10, -9, -8, -7, -6, -4, 0, 4, 6, 7, 8, 10, 14, 20, 26]; print("desvio do plano da pista, em cm (negativo = afunda). bordas em 'ext'/'int'")
print("   s   ext  int |", " ".join(f"{c:5d}" for c in cols))
for i in range(0, N, 60): print(f"{i*ds:5.0f} {C[i,2]:5.1f} {C[i,3]:4.1f} |", " ".join(f"{D[i, int(c-o0)]:5.0f}" for c in cols))
e = np.array([np.interp([C[i, 2]+.3, C[i, 3]-.3], off, D[i]) for i in range(N)]); print("na borda externa: pior", e[:, 0].min().round(), e[:, 0].max().round(), "cm; interna:", e[:, 1].min().round(), e[:, 1].max().round())
sl = np.degrees(np.arctan(np.diff(Z, axis=1)/do)); on = (off[:-1] >= C[:, 2:3]) & (off[1:] <= C[:, 3:4]); j = np.where(on[:, 1:] & on[:, :-1], abs(np.diff(sl, axis=1)), 0); i = np.unravel_index(j.argmax(), j.shape); print(f"maior quebra transversal dentro da pista: {j.max():.1f} graus em s={i[0]*ds:.0f} lat={off[i[1]+1]:.0f}; p99 {np.percentile(j[on[:, 1:]], 99):.1f}")
