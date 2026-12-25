"""Compara a pista do jogo com o laser. Uso: confere_laser.py <pista>
Escreve data/<pista>/laser_grade.npz (grade de 0,25 m: chao, altura acima do chao, intensidade) e build/shots/las_<pista>.jpg. Imprime meio-fio e altura achados em volta de cada trecho."""
import json, os, sys
import numpy as np
from scipy import ndimage as nd
from PIL import Image, ImageDraw
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); nome = sys.argv[1]; C = .25
a = np.load(os.path.join(R, "data/raw", nome, "laser.npz")); x, y, z, i, c = (a[k] for k in "xyzic"); d = np.load(os.path.join(R, "data", nome, "pista.npz")); E = json.load(open(os.path.join(R, "data/raw", nome, "extent.json")))["bbox"]
W, H = int((E[2]-E[0])/C), int((E[3]-E[1])/C); ok = (c != 7) & (c != 18) & (x > 0) & (y > 0) & (x < W*C) & (y < H*C); x, y, z, i, c = (v[ok] for v in (x, y, z, i, c)); k = (y/C).astype(int)*W+(x/C).astype(int); g = c == 2
n = np.bincount(k[g], minlength=W*H); ch = np.bincount(k[g], z[g], minlength=W*H)/np.maximum(n, 1); it = np.bincount(k[g], i[g], minlength=W*H)/np.maximum(n, 1); idx = nd.distance_transform_edt((n == 0).reshape(H, W), return_distances=True, return_indices=True); dist, (jj, ii) = idx; ch = ch.reshape(H, W)[jj, ii].astype("f4"); it = it.reshape(H, W)[jj, ii].astype("f4"); tp = np.full(W*H, -99., "f4"); np.maximum.at(tp, k, z.astype("f4")); alt = np.maximum(tp.reshape(H, W)-ch, 0)
np.savez_compressed(os.path.join(R, "data", nome, "laser_grade.npz"), chao=ch, alt=alt.astype("f4"), inten=it, dist=(dist*C).astype("f2"), c=C)
q = d["q"]+d["org"][:2]; N = d["n"]; hw = d["hw"]; ds = float(d["ds"]); sombra = np.clip(.5+(np.gradient(ch, axis=1)-np.gradient(ch, axis=0))*4, 0, 1); lim = np.percentile(it[dist*C < .5], (2, 98)); im = np.clip((it-lim[0])/(lim[1]-lim[0]), 0, 1)*.65+sombra*.35; rgb = np.dstack([im, im, im]); m = alt > 1.5; rgb[m] = rgb[m]*.4+np.array([.1, .45, .15])*.6; rgb[dist*C > 1.5] *= .3
I = Image.fromarray((rgb[::-1]*255).astype("u1")); D = ImageDraw.Draw(I); P = lambda p: [(float(u/C), float(H-v/C)) for u, v in p]
for s_, f, cor in ((1, hw, "cyan"), (-1, hw, "red"), (1, d["wl"], "yellow"), (-1, d["wr"], "orange")): p = q+N*(s_*f)[:, None]; D.line(P(np.r_[p, p[:1]]), fill=cor, width=2)
for nm, s in json.load(open(os.path.join(R, "data", nome, "curvas.json")))["curvas"].items(): D.text(P(q[int(s/ds) % len(q)][None])[0], nm, fill="magenta", font_size=44)
I.save(os.path.join(R, "build/shots", f"las_{nome}.png")); u = P(np.r_[q-30, q+30]); u = np.array(u); b = (int(u[:, 0].min()), int(u[:, 1].min()), int(u[:, 0].max()), int(u[:, 1].max())); v = I.crop(b); v.thumbnail((2000, 2000)); v.save(os.path.join(R, "build/shots", f"las_{nome}.jpg"), quality=90); print(nome, "grade", W, H, "recorte", b, "densidade do chao /m2", round(float(np.median((n.reshape(H, W) > 0)[::2, ::2][dist[::2, ::2] < 2])), 2), "pontos", len(x))
# meio-fio e objetos em cima do asfalto
off = np.arange(-24, 24.01, .25); X = q[:, None]+N[:, None]*off[None, :, None]; jx, jy = (X[..., 0]/C).astype(int).clip(0, W-1), (X[..., 1]/C).astype(int).clip(0, H-1); G = ch[jy, jx]; A = alt[jy, jx]; cob = dist[jy, jx]*C < .8; den = abs(off)[None] < hw[:, None]-.3; blo = (A > .6) & (A < 3.5) & den; s = np.arange(len(q))*ds; por = blo.mean(1) > .03
r = np.flatnonzero(np.diff(np.r_[0, por.astype(int), 0])); print("objetos ou chao alto dentro da pista (s):", [(int(s[a_]), int(s[b_-1])) for a_, b_ in zip(r[::2], r[1::2]) if b_-a_ > 3]); st = np.abs(nd.uniform_filter1d(G, 3, axis=1)[:, 4:]-nd.uniform_filter1d(G, 3, axis=1)[:, :-4]); mo = off[2:-2]; res = []
for e in (1, -1):
    f = np.full(len(q), np.nan)
    for t in range(len(q)):
        c_ = np.flatnonzero((mo*e > 1.5) & (mo*e < hw[t]+7) & (st[t] > .09) & cob[t, 2:-2]);
        if len(c_): f[t] = np.abs(mo[c_]).min()-hw[t]
    res.append(f)
for t0 in range(0, len(q), int(60/ds)): w = slice(t0, t0+int(60/ds)); print(f"s {s[t0]:5.0f} hw {hw[w].mean():4.1f} | meio-fio alem da borda  esq {np.nanmedian(res[0][w]) if np.isfinite(res[0][w]).mean() > .3 else np.nan:5.1f} ({np.isfinite(res[0][w]).mean():.0%})  dir {np.nanmedian(res[1][w]) if np.isfinite(res[1][w]).mean() > .3 else np.nan:5.1f} ({np.isfinite(res[1][w]).mean():.0%})")
