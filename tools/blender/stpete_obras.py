"""Obras de St. Petersburg que faltavam -> game/pistas/stpete/stpete_obras.glb e game/pistas/stpete/fiscais_stp.bin.
Medido (OSM): contorno do teatro Mahaffey, do estadio Al Lang e da torre do aeroporto. Estimado (E): postos, placas, passarelas, faixas, torres de TV, postes de luz, caminhoes.
Uso: blender -b --factory-startup -P tools/blender/stpete_obras.py"""
import json, os, sys
os.environ["CENARIO"] = "stpete"; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rua import *
from fetch_stpete import utm17, B as E
CT = json.load(open(os.path.join(R, "data/stpete/curvas.json")))["curvas"]; SM = d["aberto"] | d["so_box"]; BX = np.load(os.path.join(R, "data/stpete/box.npz")); rp = np.random.default_rng(77)
OSM = [(np.array([np.subtract(utm17(p["lat"], p["lon"]), E[:2]) for p in w["geometry"]])-ORG[:2], w.get("tags", {})) for w in json.load(open(os.path.join(R, "data/raw/stpete/osm.json"), encoding="utf-8"))["elements"] if w["type"] == "way" and "geometry" in w]


class Lote:                                                          # junta tudo de um material numa malha so
    def __init__(s, nome): s.n, s.V, s.F, s.U = nome, [], [], []
    def caixa(s, c, ax, sx, sy, z0, z1): box(s.V, s.F, np.asarray(c, float), np.asarray(ax, float), sx, sy, z0, z1); s.U += [(0, 0)]*8
    def quad(s, a, b, z0, z1, uv=(0, 0, 1, 1)): o = len(s.V); s.V += [(*a, z0), (*b, z0), (*b, z1), (*a, z1)]; s.F.append((o, o+1, o+2, o+3)); s.U += [(uv[0], uv[1]), (uv[2], uv[1]), (uv[2], uv[3]), (uv[0], uv[3])]
    def poli(s, p, z): o = len(s.V); s.V += [(*q, z) for q in p]; s.F.append(tuple(range(o, o+len(p)))); s.U += [(0, 0)]*len(p)
    def anel(s, c, r0, r1, z0, z1, n=12):
        o = len(s.V); a = np.arange(n)*2*np.pi/n
        for r, z in ((r0, z0), (r1, z1)): s.V += [(c[0]+r*np.cos(t), c[1]+r*np.sin(t), z) for t in a]
        s.F += [(o+i, o+(i+1) % n, o+n+(i+1) % n, o+n+i) for i in range(n)]+[tuple(range(o+n, o+2*n))]; s.U += [(0, 0)]*(2*n)
    def fecha(s, m):
        from mathutils.geometry import tessellate_polygon
        G = []
        for f in s.F:                                                # tudo em triangulos: contorno de predio nao e convexo
            if len(f) == 4: G += [(f[0], f[1], f[2]), (f[0], f[2], f[3])]
            elif len(f) == 3: G.append(tuple(f))
            else: G += [tuple(f[i] for i in t) for t in tessellate_polygon([[tuple(map(float, s.V[i])) for i in f]])]
        if s.V: mesh(s.n, s.V, G, m, s.U)


NOMES = ("metal", "branco", "concreto", "vidro_predio", "preto", "faixas", "tela", "amarelo", "pintado", "teto", "laranja", "luz_poste"); X = {n: Lote("obra_"+n) for n in NOMES}; FISCAL = []
sinal = lambda s, sg: (int(s/DS) % N, 1 if sg > 0 else -1)
def ponto(s, sg, alem): i = int(s/DS) % N; W = (WL if sg > 0 else WR)[i]; q = P[i]+NN[i]*sg*(W+alem); return i, q, float(h_at(np.array([i]), np.array([sg*min(W+alem, OM-.2)]))[0])
def livre(q, folga): k, l, r = near(np.asarray(q)[None]); return r[0] > (WL if l[0] > 0 else WR)[k[0]]+folga
UV = lambda k: ((k % 2)*.5, 1-(k//2+1)*.25, (k % 2)*.5+.5, 1-(k//2)*.25)


def postos():                                                        # palanque, abrigo, painel de luz e bandeira em cada curva, por fora do alambrado
    fora = {"T1": 1, "T2": -1, "T3": 1, "T4": 1, "T5": -1, "T7": 1, "T8": 1, "T9": 1, "T10": -1, "T11": 1, "T12": -1, "T13": 1, "T14": 1}; n = 0
    for s, sg in [(CT[c]-30, g) for c, g in fora.items()]+[(700, 1), (1420, 1), (1640, 1), (2760, 1)]:
        i, q, z = ponto(s, sg, 1.9)
        if (sg < 0 and SM[i]) or not livre(q, 1.5): continue
        t, nn = T[i], NN[i]*sg; X["metal"].caixa(q, t, 2.6, 1.7, z+1.0, z+1.1); [X["metal"].caixa(q+t*a+nn*b, t, .07, .07, z-.3, z+3.3) for a in (-1.25, 1.25) for b in (-.8, .8)]; X["laranja"].caixa(q, t, 2.9, 2.0, z+3.3, z+3.38); X["branco"].caixa(q+nn*.82, t, 2.6, .04, z+1.1, z+2.2)
        a = q-nn*1.25; X["preto"].caixa(a+t*1.9, t, .9, .10, z+3.1, z+4.0); e = -t*.42; c = a+t*1.9-nn*.06; X["tela"].quad(c-e, c+e, z+3.14, z+3.96, (.376, .002, .498, .248)); X["metal"].caixa(a+t*1.9, t, .08, .08, z, z+3.1)
        for b in (-.5, .6): p = q+t*b; FISCAL.append((p[0], z+1.1, -p[1], float(np.arctan2(nn[0], -nn[1])), 0, rp.random()))
        n += 1
    print("postos", n)


def placas():                                                        # 300, 200 e 100 pes antes das freadas fortes
    for c, sg in (("T1", 1), ("T4", 1), ("T8", 1), ("T10", 1), ("T14", 1)):
        for k, m in enumerate((91.4, 61., 30.5)):
            i, q, z = ponto(CT[c]-22-m, sg, .18); t = T[i]; e = NN[i]*sg*.0+t*0; v = -NN[i]*.5*(-1); a, b = q+NN[i]*sg*.1-v, q+NN[i]*sg*.1+v; X["faixas"].quad(a, b, z+1.35, z+2.35, (k*.125+.002, .002, k*.125+.123, .248)); X["metal"].caixa(q+NN[i]*sg*.1+t*.05, t, .06, .06, z+.9, z+2.35)


def face(s, sg, W): f = s/DS; i = int(f) % N; k = (i+1) % N; f -= int(f); q = lambda x: P[x]+NN[x]*sg*(W[x]-.05); return q(i)*(1-f)+q(k)*f      # ponto da face do muro, entre duas medidas


def faixas():                                                        # lona presa na face do muro, em grupos
    n = 0
    for sg, W in ((1, WL), (-1, WR)):
        s = 8.
        while s < L-20:
            i = int(s/DS) % N; reto = abs(K[(i+np.arange(0, 16)) % N]).max() < .006
            if (sg < 0 and SM[[i, (i+16) % N]].any()) or not reto or np.sin(s*.013+sg)+.5*np.sin(s*.031) < -.25: s += 4; continue
            k = int(s/60+(sg > 0)*2) % 6; u0, v0, u1, v1 = UV(k); m = 4
            for j in range(m):
                qa, qb = (face(s+3.4*x/m, sg, W) for x in (j, j+1)); a = int((s+3.4*j/m)/DS) % N; z = float(h_at(np.array([a]), np.array([sg*W[a]]))[0]); f0, f1 = j/m, (j+1)/m
                if sg > 0: f0, f1 = f0, f1
                else: f0, f1 = 1-f0, 1-f1
                X["faixas"].quad(qa, qb, z+.10, z+.95, (u0+(u1-u0)*f0, v0+.002, u0+(u1-u0)*f1, v1-.002))
            n += 1; s += 3.9
    print("faixas", n)


def passarela(s):                                                    # andaime com escada dos dois lados, vao livre de 6 m
    i = int(s/DS) % N; t, nn = T[i], NN[i]; a, b = WR[i]+3.2, WL[i]+3.2; z = float(h_at(np.array([i]), np.array([0.]))[0]); c = P[i]+nn*(b-a)/2; vao = a+b
    X["metal"].caixa(c, t, 2.6, vao, z+6.2, z+6.45); [X["faixas"].quad(P[i]+nn*x0+t*g*1.32, P[i]+nn*x1+t*g*1.32, z+6.35, z+7.6, UV(k) if (g < 0) else UV(k)) for g in (-1, 1) for k, (x0, x1) in enumerate([(b-vao*j/4, b-vao*(j+1)/4) if g < 0 else (-a+vao*j/4, -a+vao*(j+1)/4) for j in range(4)])]
    for sg, l in ((1, b), (-1, a)):
        p = P[i]+nn*sg*l; zz = float(surf(p[None])[0]); [X["metal"].caixa(p+t*x+nn*sg*y, t, .10, .10, zz-.3, z+8.6) for x in (-1.25, 1.25) for y in (0, 2.4)]; X["branco"].caixa(p+nn*sg*1.2, t, 3.2, 3.2, z+8.6, z+8.7)
        for j in range(24): f = (j+.5)/24; X["metal"].caixa(p+nn*sg*1.2+t*(1.4+f*9), t, .36, 1.8, zz+(z+6.45-zz)*(1-f)-.05, zz+(z+6.45-zz)*(1-f))
        for y in (.3, 2.1): X["metal"].caixa(p+nn*sg*y+t*10.4, t, .06, .06, zz, zz+1.1)


def tv():                                                            # torre de camera e telao
    for s, sg in ((CT["T1"]+20, 1), (CT["T4"]+18, 1), (CT["T9"]+16, 1), (CT["T10"]-14, 1), (CT["T13"], 1), (150, 1)):
        i, q, z = ponto(s, sg, 5.5)
        if not livre(q, 3.5): continue
        t = T[i]; [X["metal"].caixa(q+t*a+NN[i]*b, t, .08, .08, z-.3, z+8.2) for a in (-1, 1) for b in (-1, 1)]; [X["metal"].caixa(q, t, 2.1, 2.1, z+h, z+h+.07) for h in (2.4, 4.8, 7.2)]; X["preto"].caixa(q, t, .55, .32, z+8.3, z+8.65); X["branco"].caixa(q+NN[i]*sg*1.02, t, 2.1, .04, z+7.2, z+8.2)
    for s, sg in ((60, -1), (620, -1), (1700, 1), (2560, 1)):
        i, q, z = ponto(s, sg, 9.)
        if (sg < 0 and SM[i]) or not livre(q, 6): print("telao sem lugar", s); continue
        nn = NN[i]*sg; t = T[i]*sg; X["preto"].caixa(q, T[i], 8.4, .5, z+3.0, z+7.6); X["preto"].caixa(q, T[i], 6, 2.2, z-.2, z+1.); [X["metal"].caixa(q+T[i]*a, T[i], .3, .3, z+1, z+3) for a in (-2, 2)]; c = q-nn*.27; a, b = c-t*4, c+t*4; X["tela"].quad(a, b, z+3.2, z+7.4, (.502, .002, .998, .248))


def luzes():                                                         # poste de rua a cada 36 m no trecho da cidade; semaforo nos cruzamentos
    for s in np.arange(CT["T2"]+10, CT["T10"]+40, 36.):
        for sg in (1, -1):
            i, q, z = ponto(s+(18 if sg > 0 else 0), sg, 3.4)
            if not livre(q, 2.4): continue
            nn = NN[i]*sg; X["metal"].anel(q, .11, .06, z-.2, z+9., 8); X["metal"].caixa(q-nn*1.2, nn, 2.4, .07, z+8.9, z+8.97); X["luz_poste"].caixa(q-nn*2.4, nn, .7, .28, z+8.82, z+8.93)
    for c in ("T3", "T4", "T5", "T8", "T9", "T10"):
        for sg in (1, -1):
            i, q, z = ponto(CT[c]+(16 if sg > 0 else -16), sg, 2.6)
            if not livre(q, 2.0): continue
            t = T[i]; X["metal"].anel(q, .14, .10, z-.2, z+6.6, 8); X["metal"].caixa(q+t*2.6*sg, t, 5.2, .10, z+6.3, z+6.42)      # braco virado para fora da pista durante a corrida
            for a in (3.2, 4.8): X["amarelo"].caixa(q+t*a*sg, t, .34, .30, z+5.3, z+6.3)


def teatro():
    g = next(g for g, t in OSM if t.get("name") == "Mahaffey Theater")[:-1]; z = float(surf(g).mean()); m = len(g)
    for i in range(m):
        a, b = g[i], g[(i+1) % m]; e = b-a; l = np.hypot(*e)
        if l < .3: continue
        e = e/l; nn = np.array([e[1], -e[0]]); c = (a+b)/2; k = near(c[None]); perto = k[2][0] < 95
        if perto:
            X["vidro_predio"].quad(a, b, z+1, z+13); [X["branco"].caixa(c, e, l+.2, .35, z+h, z+h+.45) for h in (0, 4.4, 8.8, 13)]; [X["branco"].caixa(a+e*u, e, .16, .3, z, z+13.4) for u in np.arange(0, l, 2.4)]
        else: X["concreto"].quad(a, b, z-1, z+14)
    X["teto"].poli(g, z+13.9); c = g.mean(0); q = c+(g-c)*.48
    for i in range(m): X["concreto"].quad(q[i], q[(i+1) % m], z+13.8, z+27)      # caixa do palco
    X["teto"].poli(q, z+27)


def estadio():
    for g, t in OSM:
        if t.get("building") not in ("stadium", "grandstand") or np.hypot(*(g.mean(0)-[-210, 130])) > 90: continue
        g = g[:-1]; z = float(surf(g).mean()); m = len(g); alto = 13. if t["building"] == "stadium" else 7.; c = g.mean(0)
        for i in range(m): X["concreto"].quad(g[i], g[(i+1) % m], z-.5, z+alto*.62); a, b = g[i], g[(i+1) % m]; l = np.hypot(*(b-a)); [X["branco"].caixa(a+(b-a)*u/l, (b-a)/max(l, .1), .4, .4, z, z+alto) for u in np.arange(0, l, 7.) if l > 7]
        X["azul"].poli(g, z+alto*.62) if "azul" in X else X["teto"].poli(g, z+alto*.62); q = c+(g-c)*.97; X["branco"].poli(q, z+alto)
    for x, y in ((-268, 215), (-140, 215), (-268, 98), (-150, 92)):
        q = np.array([x, y], float)
        if not livre(q, 4): continue
        z = float(surf(q[None])[0]); X["metal"].anel(q, .45, .25, z-.3, z+30, 10); X["preto"].caixa(q, (1, 0), 6, .5, z+29, z+32.5); [X["luz_poste"].caixa(q+[a, -.3], (1, 0), .8, .1, z+h, z+h+.7) for a in (-2.2, -1.1, 0, 1.1, 2.2) for h in (29.4, 31.2)]


def torre():                                                         # torre do aeroporto Albert Whitted
    g = next(g for g, t in OSM if t.get("man_made") == "tower" and np.hypot(*(g.mean(0)-[464, 30])) < 8)[:-1]; c = g.mean(0); z = float(surf(c[None])[0]); r = 3.6
    X["concreto"].anel(c, r, r, z-.5, z+19, 8); X["branco"].anel(c, r+.1, r+2.0, z+19, z+20.2, 8); X["vidro_predio"].anel(c, r+1.4, r+2.2, z+20.2, z+23.4, 8); X["branco"].anel(c, r+2.7, r+2.5, z+23.4, z+24.1, 8); X["metal"].anel(c, .1, .04, z+24, z+31, 6); X["concreto"].caixa(c+np.array([7, 0]), (1, 0), 9, 9, z-.5, z+5)
    [X["pintado"].anel(c, r+.03, r+.03, z+h, z+h+.5, 8) for h in (6, 12)]


def caminhoes():                                                     # carretas das equipes atras dos boxes, com toldo
    PB, NB, TB = (BX[k] for k in ("P", "NN", "T")); SB = np.arange(len(PB), dtype=float); g0, g1 = (float(l.split()[1]) for l in open(os.path.join(R, "game/pistas/stpete/stpete.box")) if l.split()[0] in ("vaga0", "lim1")); n = 0
    g0, g1 = min(g0, g1), max(g0, g1); FORA = float(os.environ.get("CARRETA", 38))
    for s in np.arange(g0-6, min(g1, SB[-1]-4), 8.6):
        i = int(np.abs(SB-s).argmin()); q = PB[i]-NB[i]*FORA; e = NB[i]; t = TB[i]; canto = np.array([q+e*a+t*b for a in (-11, 0, 11) for b in (-1.4, 4.6)]); k, l, r = near(canto)
        if n == 0: print("  s", round(s), "folga", np.round((r-np.where(l > 0, WL[k], WR[k])).min(), 1), "desnivel", np.round(np.ptp(surf(canto)), 1), "alt", np.round(surf(canto).min(), 1))
        if (r < np.where(l > 0, WL[k], WR[k])+5).any() or np.ptp(surf(canto)) > 1.5 or surf(canto).min() < .6: continue
        z = float(surf(q[None])[0]); lt = X["pintado"] if n % 3 == 0 else X["branco"] if n % 3 == 1 else X["laranja"]; lt.caixa(q-e*1.5, e, 15.5, 2.6, z+1.1, z+4.1); X["preto"].caixa(q-e*1.5, e, 15.2, 2.3, z+.55, z+1.1); [X["preto"].caixa(q+e*a, e, 1., 2.5, z, z+1.) for a in (-8., -6.8, 6.2, 8.8, 10.)]; X["branco"].caixa(q+e*8.6, e, 3.6, 2.5, z+.7, z+3.7); X["vidro_predio"].caixa(q+e*10.2, e, .5, 2.3, z+2.2, z+3.4)
        X["branco"].caixa(q-e*1.5+t*3.2, e, 13, 3.4, z+3.6, z+3.68); [X["metal"].caixa(q+e*a+t*4.8, e, .06, .06, z, z+3.6) for a in (-7.8, -3.2, 1.4, 4.8)]; n += 1
    print("carretas", n)


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True); im = bpy.data.images.load(os.path.join(R, "game/pistas/stpete/texturas/obras_faixas.png")); X["azul"] = Lote("obra_azul")
    postos(); placas(); faixas(); passarela(620); passarela(1455); tv(); luzes(); teatro(); estadio(); torre(); caminhoes()
    M = {"metal": mat("metal", (.42, .43, .45), .45, .7), "branco": mat("branco_obra", (.80, .80, .78), .6), "concreto": mat("cru", (.55, .53, .49), .9), "vidro_predio": mat("vidro_predio", (.05, .10, .13), .06), "preto": mat("preto_obra", (.02, .02, .022), .6), "faixas": mat("faixas", rough=.7, tex=im), "tela": mat("tela", rough=.4, tex=im), "amarelo": mat("amarelo_obra", (.75, .48, .03), .5), "pintado": mat("pintado", (.03, .10, .32), .4), "teto": mat("teto_obra", (.30, .29, .28), .9), "laranja": mat("laranja_obra", (.80, .20, .03), .5), "luz_poste": mat("luz_poste", (.85, .85, .80), .3), "azul": mat("arquib_azul", (.05, .16, .34), .7)}
    [X[k].fecha(M[k]) for k in X]; np.array(FISCAL, "<f4").tofile(os.path.join(R, "game/pistas/stpete/fiscais_stp.bin")); bpy.ops.export_scene.gltf(filepath=os.path.join(R, "game/pistas/stpete/stpete_obras.glb"), export_format="GLB", export_apply=True, export_image_format="AUTO"); print("OBRAS tris", sum(sum(len(p.vertices)-2 for p in o.data.polygons) for o in bpy.data.objects))


main()
