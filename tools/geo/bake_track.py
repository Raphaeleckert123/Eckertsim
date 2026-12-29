"""Gera game/pistas/ims/ims.trk e data/ims_medidas.json a partir das medidas do laser (medidas2.npz, pontos.npz). Roda no Python do venv, sem Blender.
Formato (little endian): 'TRK2', int32 n, m; f32 ds, off0, doff; f64 origem x,y,z; 8 f32 (espessura do muro da reta, -, -, -, kit, mapa de pavimento, recuo da zebra, ranhura);
n x (x, y, muro, linha branca) f32; n x m alturas f32; n x 12 colunas f32; n x m pavimento u1. Afastamento + = lado interno (esquerda)."""
import json, os, struct
import numpy as np
from PIL import Image
from scipy import ndimage as nd
from fetch import RAW, ROOT
from pista_laser import DO, OFF, O0, altura_plano, mediana, suave, trechos
from pista_medidas import alturas, carrega
ORG = np.array((565527.11, 4405285.89, 218.33))                   # UTM 16N / NAD83, NAVD88
SAFER = ((284, 734), (1036, 1356), (2434, 2772), (3048, 3386))    # degrau da face do muro; a barreira avanca 0,71 m sobre o concreto
KERBS = ((410, 610), (1134, 1226), (2454, 2660), (3063, 3285)); KERB0, KERB_W, KERB_H, KERB_RIB = .90, .914, .008, .004   # recuo e largura: laser (3 pes); ressalto e ranhura: estimados (o laser nao ve degrau > 1 cm)
PITLANE = (3645, 272); PITWALL = ((3650, 4072), (0, 114), (122, 268)); PIT_E = 28.85; PIT_T = .42; BOX_E = 25.4


RETAS = ((1430, 320, 2300, 290), (3475, 320, 245, 290)); AFASTA = 3.4   # saida da curva, metros para se afastar, entrada da outra curva, metros para voltar; afastamento extra do muro no meio da reta (E)


def afasta(S, L):
    """Nas retas a borracha e quase uniforme e nao mostra a linha: o carro sai da curva junto ao muro, se afasta dele (menos arrasto, ar limpo) e volta antes da entrada."""
    sm = lambda x: (lambda u: u*u*(3-2*u))(np.clip(x, 0, 1)); o = np.zeros(len(S))
    for a, da, b, db in RETAS: x = (S-a) % L; T = (b-a) % L; o += np.where(x < T, sm(x/da)*sm((T-x)/db), 0)
    return AFASTA*o


def span(s, t): return np.any([(s >= a) & (s <= b) if a <= b else (s >= a) | (s <= b) for a, b in t], 0)


def borracha(A, lin, S, ds, n):
    """Escurecimento do asfalto pela borracha (brilho do laser / referencia da estacao) e a linha de corrida que ele mostra."""
    e = (np.arange(A.shape[1])+.5)*.1; u = (np.arange(96)+.5)/96; X = u[None]*lin[:, None]; k = (X/.1-.5).clip(0, A.shape[1]-2); i = k.astype(int); w = k-i; R = np.arange(n)[:, None]; G = A[R, i]*(1-w)+A[R, i+1]*w
    G[:, u > .955] = G[:, [int(.95*96)]]                          # a tinta da linha branca fica fora
    ref = np.percentile(nd.gaussian_filter(G, (12, 1), mode=("wrap", "nearest"))[:, 12:80], 80, axis=1); ref = suave(ref, 25)[:, None]; q = np.clip(G/ref, .5, 1.25); q = nd.gaussian_filter(np.clip(nd.median_filter(np.pad(q, ((9, 9), (0, 0)), "wrap"), (9, 3), mode="nearest")[9:-9], .55, 1.1), (7, 1.2), mode=("wrap", "nearest"))
    # vale mais escuro: programacao dinamica com preferencia por ficar perto do muro nas retas
    c = nd.gaussian_filter(q, (6, 5), mode=("wrap", "nearest")); xl = u*np.median(lin); alvo = 2.6; cust = (c-c.min(1, keepdims=True))*9+.012*np.abs(X-alvo)*(1-np.clip((c.max(1)-c.min(1)-.10)/.12, 0, 1))[:, None]; cust[:, X.mean(0) < 2.0] += 3; cust[(lin[:, None]-X) < 1.45] += 3
    C = cust[0].copy(); B = np.zeros((2*n, 96), int)
    for a in range(1, 2*n): o = np.stack([np.r_[9e9, C[:-1]]+.05, C, np.r_[C[1:], 9e9]+.05]); j = o.argmin(0); C = o.min(0)+cust[a % n]; B[a] = np.arange(96)+j-1
    p = np.empty(2*n, int); p[-1] = C.argmin()
    for a in range(2*n-1, 0, -1): p[a-1] = B[a, p[a]]
    p = np.roll(p[n//2:n//2+n], n//2); return q, suave((p+.5)/96*lin, 19)


def limpa(v, meia):
    """Tira o tremor do laser: parabola local robusta (janela de +-meia amostras) em volta fechada. Duas passagens de voo independentes mostram que o balanco curto da linha branca
    nao se repete (concordancia ~0) e que a forma larga do muro nas curvas se repete (0,94): so a segunda fica.
    Janelas escolhidas por validacao cruzada (suaviza uma passagem, compara com a outra): muro +-32 m, linha +-52 m; mais que isso apaga forma real."""
    k = np.arange(-meia, meia+1); u = k/(meia+1); w0 = (1-abs(u)**3)**3; X = np.stack([np.ones(len(u)), u, u*u], 1); I = (np.arange(len(v))[:, None]+k) % len(v); Y = v[I]; r = np.zeros(len(v))
    for _ in range(4): w = w0/(1+(r[I]/.08)**2); M = np.einsum("nk,kp,kq->npq", w, X, X); V = np.einsum("nk,kp,nk->np", w, X, Y); y = np.linalg.solve(M, V[..., None])[:, 0, 0]; r = v-y
    return y


def main():
    d = np.load(os.path.join(RAW, "medidas2.npz")); q, N = carrega(); n = len(q); L = N.L; ds = L/n; S = np.arange(n)*ds; ext, inn, m1, m2, A = d["ext"], d["inn"], d["m1"], d["m2"], d["A"].astype(float); mw = d["mw"]
    rampa = np.convolve(np.pad(span(S, SAFER).astype(float), 6, "wrap"), np.ones(13)/13, "valid"); bruto = ext, inn; ext = limpa(ext-.711*rampa, 16)+.711*rampa; inn = limpa(inn, 26); v = np.interp(S, S[mw], m1[mw], period=L); m1 = np.where(mw, limpa(v, 26), m1); lin = inn-ext      # mesma rampa da barreira em track.py
    for nm, a, b in (("muro", bruto[0], ext), ("linha branca", bruto[1], inn)): print("%s: tremor retirado rms %.1f cm, max %.1f (s %.0f)" % (nm, 100*(a-b).std(), 100*abs(a-b).max(), S[abs(a-b).argmax()]))
    R, lat = alturas(N, d["a"], d["b"], ext, n); e = lat[None]-ext[:, None]; k0 = np.abs(e-.7).argmin(1); borda = R[np.arange(n), k0][:, None]; R = np.where(e < .7, borda, R)            # junto do muro o laser mistura topo e chao
    Z = np.stack([np.interp(OFF, lat, R[i]) for i in range(n)])+d["a"][:, None]+d["b"][:, None]*OFF; g = (N.c == 2) & (N.l > -5) & (N.l < 7); print("residuo na pista (mm): rms %.1f, max %.1f" % tuple(1000*f(np.abs(R[:, (lat > -6) & (lat < 6.5)])) for f in (lambda v: np.sqrt((v**2).mean()), np.max)))
    pave = np.ones((n, len(OFF)), bool); el = OFF[None]-ext[:, None]; k = (el/.1-.5).clip(0, A.shape[1]-2); i = k.astype(int); w = k-i; r = np.arange(n)[:, None]; I = A[r, i]*(1-w)+A[r, i+1]*w; pit = span(S, (PITLANE,)); pave = (I < 15500) | (el < lin[:, None]+.75) | (pit[:, None] & (el < 34)); kb = span(S, KERBS); pave |= kb[:, None] & (el < lin[:, None]+KERB0+KERB_W)
    tex, li = borracha(A, lin, S, ds, n); li = li+afasta(S, L); lr = ext+li; Image.fromarray((np.clip((tex-.5)/.75, 0, 1)*255).astype("u1").T).save(os.path.join(ROOT, "game/pistas/ims/texturas/borracha.png"))
    print("linha de corrida, distancia do muro por 100 m:", " ".join("%d:%.1f/%.1f" % (S[i], li[i], lin[i]) for i in range(0, n, 50)))
    esp = float(np.nanmedian((m2-m1)[mw])); mid = np.where(mw, m1, 0); soft = suave(span(S, SAFER).astype(float), 3); z0 = np.zeros(n); pw = np.where(pit, ext+PIT_E, 28.5)
    with open(os.path.join(ROOT, "game/pistas/ims/ims.trk"), "wb") as f:
        f.write(b"TRK2"+struct.pack("<ii3f3d", n, len(OFF), ds, O0, DO, *ORG)+struct.pack("<8f", esp, 28, .5, 12.7, 0, 1, KERB0, KERB_RIB)); f.write(np.c_[q, ext, inn].astype("<f4").tobytes()); f.write(Z.astype("<f4").tobytes())
        f.write(np.c_[lr, z0, z0-.28, pw-inn-.3, z0+.5, z0+.4, z0, kb*KERB_H, z0+.3, z0+KERB_W, mid, soft].astype("<f4").tobytes()); f.write(pave.astype("u1").tobytes())
    t = trechos(mw, ds, 8)[0]; aux = {k[4:]: d[k].round(3).tolist() for k in d.files if k[:4] == "aux_"}
    json.dump({"fonte": "USGS LPC IN_Central_MarionCo_2016 (dominio publico)", "org": ORG.tolist(), "comprimento_eixo": L, "SAFER": SAFER, "SAFER_T": .711, "KERBS": KERBS, "KERB0": KERB0, "KERB_W": KERB_W, "KERB_H": KERB_H, "KERB_RIB": KERB_RIB, "MAINWALL": t, "WALL_T": esp, "PITLANE": PITLANE, "PITWALL": PITWALL, "PIT_E": PIT_E, "PIT_T": PIT_T, "BOX_E": BOX_E, "SEM_TINTA": [(1405, 1505), (2235, 2272), (3645, 330)], "AUX": aux}, open(os.path.join(ROOT, "data/ims_medidas.json"), "w"), indent=0)
    np.savez(os.path.join(RAW, "pista.npz"), q=q, L=L, ext=ext, inn=inn, Z=Z, pave=pave, I=I, li=li, tex=tex)
    ln = lambda o: np.hypot(*np.diff(np.vstack([q+d_[1]*o[:, None], (q+d_[1]*o[:, None])[:1]]), axis=0).T).sum()
    from pista_laser import direcao; d_ = direcao(q); print(f"eixo {L:.1f} m | linha branca {ln(inn):.1f} m | muro {ln(ext):.1f} m | corrida {ln(lr):.1f} m | oficial 4023.4 m"); th = np.unwrap(np.arctan2(d_[0][:, 1], d_[0][:, 0])); kk = suave(np.gradient(th)/ds, 4); T = kk > 1/300
    m = (OFF > -5.5) & (OFF < 6); bank = -np.degrees(np.arctan(np.polyfit(OFF[m], Z[:, m].T, 1)[0])); print(f"curvas: raio mediano {np.median(1/kk[T]):.1f} m; inclinacao mediana {np.median(bank[T]):.2f}, max {bank.max():.2f} (oficial 9,2); largura retas {np.median(lin[(S>1560)&(S<2200)]):.2f}, curvas {np.median(lin[kb]):.2f}")
    z2 = np.diff(Z[:, m], 2, axis=0)/ds**2; print("curvatura vertical ao longo (1/m): p99 %.5f, max %.5f -> %.2f g a 100 m/s" % (np.percentile(abs(z2), 99), abs(z2).max(), abs(z2).max()*1e4/9.81))


if __name__ == "__main__": main()
