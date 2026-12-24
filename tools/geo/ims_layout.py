"""Elementos de Indianapolis em volta do oval, a partir dos vetores do OpenStreetMap: pit lane, faixas de aquecimento, circuito misto, muros.
O mapa tem desvio lateral de ate ~1,5 m; ele e corrigido em cada ponto pela diferenca entre o eixo do oval no mapa e o meio da pista medido no laser."""
import json, os
import numpy as np
from fetch import RAW, utm16
OVAL = {51308226, 588780332, 588780333, 588780334, 588780335, 588780343, 588780345, 588780347, 588780349, 588780351}
SKIP = OVAL | {588780354, 1213055867, 1195824411, 1195824412, 588780264, 1176980820}
WIDE = {588780271: 12., 1213055864: 12., 1213055865: 12., 1213055866: 12., 588780277: 9., 588780336: 10., 588780370: 11., 588780375: 11., 297115178: 11., 588780290: 11., 588780307: 11., 588780310: 11.}
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); _m = json.load(open(os.path.join(ROOT, "data/ims_medidas.json")))
SAFER, SAFER_T, MAINWALL, WALL_T, PITLANE, PITWALL, PIT_E, PIT_T, BOX_E, KERBS, KERB0, KERB_W, KERB_H, KERB_RIB, SEM_TINTA, AUX = (_m[k] for k in "SAFER SAFER_T MAINWALL WALL_T PITLANE PITWALL PIT_E PIT_T BOX_E KERBS KERB0 KERB_W KERB_H KERB_RIB SEM_TINTA AUX".split())   # medidos no laser por pista_medidas.py / bake_track.py


def span(s, a, b): return (s >= a) & (s <= b) if a <= b else (s >= a) | (s <= b)


class Layout:
    def __init__(self, P, NN, ds, ext, inn, org):
        self.P, self.NN, self.ds, self.n = P, NN, ds, len(P); self.s = np.arange(self.n)*ds; self.inn = inn; self.ext = ext
        E = {e["id"]: e for e in json.load(open(os.path.join(RAW, "osm.json"), encoding="utf-8"))["elements"] if e.get("geometry")}
        g = lambda i: np.array([utm16(p["lat"], p["lon"]) for p in E[i]["geometry"]])-org
        pts = np.vstack([self.dense(g(i), 4.) for i in OVAL]); k, l = self.near(pts); acc = np.bincount(k, l, self.n); cnt = np.bincount(k, minlength=self.n); ok = cnt > 0
        d = np.interp(np.arange(self.n), np.flatnonzero(ok), acc[ok]/cnt[ok], period=self.n); w = np.ones(61)/61; self.corr = np.convolve(np.r_[d[-30:], d, d[:30]], w, "valid")-(ext+inn)/2
        self.ways = {}
        for i, e in E.items():
            if e.get("tags", {}).get("highway") == "raceway" and i not in SKIP: self.ways[i] = (self.fix(self.dense(g(i), 3.)), WIDE.get(i, 7.))

    @staticmethod
    def dense(q, step):
        s = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; u = np.linspace(0, s[-1], max(2, int(s[-1]/step)+1)); return np.c_[np.interp(u, s, q[:, 0]), np.interp(u, s, q[:, 1])]

    def near(self, q):
        k = np.concatenate([((q[a:a+2000, None]-self.P[None])**2).sum(2).argmin(1) for a in range(0, len(q), 2000)]); return k, ((q-self.P[k])*self.NN[k]).sum(1)

    def fix(self, q): k, l = self.near(q); return q-self.NN[k]*(self.corr[k]*np.clip(1-(abs(l)-30)/60, 0, 1))[:, None]
