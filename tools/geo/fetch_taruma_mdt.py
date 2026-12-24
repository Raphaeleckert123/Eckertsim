"""Terreno de 2,5 m do autodromo (MDT da base cartografica 1:25.000 da Regiao Funcional 1 do RS, publicado pela ANA, acesso livre). Le so o recorte.
Confere com as curvas de nivel (10 m) e pontos cotados da mesma base (IEDE-RS). Saida: data/taruma/mdt25.npy, malha local de 2,5 m."""
import json, os, sys, numpy as np
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tif_remoto import Tif
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); D = os.path.join(R, "data/taruma"); RAW = os.path.join(R, "data/raw/taruma")
LAT0, LON0 = -30.0486, -51.0190; KY = 110850.; KX = 111320*np.cos(np.radians(LAT0)); A, F = 6378160., 1/298.25; E2 = 2*F-F*F
rd = np.radians


def geo2sad(la, lo):
    """SIRGAS2000/WGS84 -> SAD69 (parametros do IBGE)."""
    a, e2 = 6378137., 0.00669438; la, lo = rd(np.asarray(la, float)), rd(np.asarray(lo, float)); n = a/np.sqrt(1-e2*np.sin(la)**2); X, Y, Z = n*np.cos(la)*np.cos(lo)+67.35, n*np.cos(la)*np.sin(lo)-3.88, n*(1-e2)*np.sin(la)+38.22
    p = np.hypot(X, Y); f = np.arctan2(Z, p*(1-E2))
    for _ in range(6): n = A/np.sqrt(1-E2*np.sin(f)**2); f = np.arctan2(Z+E2*n*np.sin(f), p)
    return np.degrees(f), np.degrees(np.arctan2(Y, X))


def albers(la, lo, p1=-5., p2=-42., l0=-60., f0=-32.):
    e = np.sqrt(E2); s = lambda f: np.sin(rd(f)); qf = lambda f: (1-E2)*(s(f)/(1-E2*s(f)**2)-np.log((1-e*s(f))/(1+e*s(f)))/(2*e)); m = lambda f: np.cos(rd(f))/np.sqrt(1-E2*s(f)**2)
    n = (m(p1)**2-m(p2)**2)/(qf(p2)-qf(p1)); C = m(p1)**2+n*qf(p1); r = lambda f: A*np.sqrt(C-n*qf(f))/n; th = n*rd(np.asarray(lo)-l0); return r(la)*np.sin(th), r(f0)-r(la)*np.cos(th)


def main():
    t = Tif("https://metadados.snirh.gov.br/files/c83db2c2-bc0c-4a52-ac63-5cebe91e856f/dem_me_02m.tif"); s = t.g(33550)[0]; ox, oy = t.g(33922)[3:5]; f = os.path.join(RAW, "mdt_recorte.npz"); xs = np.arange(-1100, 1101, 2.5); ys = np.arange(-1000, 1001, 2.5); X, Y = np.meshgrid(xs, ys); la, lo = Y/KY+LAT0, X/KX+LON0
    ax, ay = albers(*geo2sad(la, lo)); c, r = (ax-ox)/s-.5, (oy-ay)/s-.5; c0, c1, r0, r1 = int(c.min())-3, int(c.max())+4, int(r.min())-3, int(r.max())+4; print("recorte: colunas", c0, c1, "linhas", r0, r1)
    if not os.path.exists(f):
        of = t.g(273, r0, r1-r0).astype(np.int64)
        def lin(o): return np.frombuffer(t.r(int(o)+c0*4, (c1-c0)*4), "<f4")
        with ThreadPoolExecutor(8) as ex: Z = np.array(list(ex.map(lin, of)))
        np.savez_compressed(f, Z=Z, c0=c0, r0=r0)
    d = np.load(f); Z = d["Z"].astype(float); c, r = c-d["c0"], r-d["r0"]; i, j = c.astype(int), r.astype(int); u, v = c-i, r-j; G = Z[j, i]*(1-u)*(1-v)+Z[j, i+1]*u*(1-v)+Z[j+1, i]*(1-u)*v+Z[j+1, i+1]*u*v
    np.save(os.path.join(D, "mdt25.npy"), G.astype("f4")); print("altura", G.min().round(1), G.max().round(1), G.shape)
    def z(x, y): c, r = (np.asarray(x)+1100)/2.5, (np.asarray(y)+1000)/2.5; ok = (c > 1) & (r > 1) & (c < G.shape[1]-2) & (r < G.shape[0]-2); c, r = np.clip(c, 0, G.shape[1]-2), np.clip(r, 0, G.shape[0]-2); i, j = c.astype(int), r.astype(int); u, v = c-i, r-j; return np.where(ok, G[j, i]*(1-u)*(1-v)+G[j, i+1]*u*(1-v)+G[j+1, i]*(1-u)*v+G[j+1, i+1]*u*v, np.nan)
    g_ = lambda q: (q["x"], q["y"]) if "x" in q else q["points"][0][:2]; P = [(*g_(f_["geometry"]), f_["attributes"]["cota"]) for f_ in json.load(open(os.path.join(RAW, "REL_Ponto_Cotado_Altimetrico_P_RF1.json"), encoding="utf-8"))["features"]]
    CN = [(np.array(p)[:, :2], f_["attributes"]["cota"]) for f_ in json.load(open(os.path.join(RAW, "REL_Curva_Nivel_L_RF1.json"), encoding="utf-8"))["features"] for p in f_["geometry"]["paths"]]
    cx = np.vstack([np.c_[(p[:, 0]-LON0)*KX, (p[:, 1]-LAT0)*KY, np.full(len(p), h)] for p, h in CN]); best = []
    for dx in range(-60, 61, 10):
        for dy in range(-60, 61, 10): e = z(cx[:, 0]+dx, cx[:, 1]+dy)-cx[:, 2]; best.append((np.nanstd(e), dx, dy, np.nanmean(e)))
    best.sort(); print("curvas de nivel: melhor encaixe", [tuple(np.round(b, 2)) for b in best[:4]], "sem deslocar", [tuple(np.round(b, 2)) for b in best if b[1] == b[2] == 0])
    e = np.array([z((x-LON0)*KX, (y-LAT0)*KY)-h for x, y, h in P]); print("pontos cotados: diferenca media %.2f, desvio %.2f m (cota arredondada a 1 m), n %d" % (np.nanmean(e), np.nanstd(e), np.isfinite(e).sum()))


if __name__ == "__main__": main()
