"""Minelli M3, passo 2: poe o corpo do Tripo no lugar, tira o que nao presta e marca as cores. Uso: minelli_m3_limpa.py <pasta com m.npz de abre.py>
Encaixe (minelli_m3_encaixe.npy: escala f, l, z, desloca f, z, arfagem) achado pelos parafusos, santantonio e bordas da foto 3/4 traseira, pela camera de minelli_cam.py."""
import os, sys, numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import tintas as T


def liso(X, F, voltas=500, teto=22.):
    """Tira ondas e caroços da geracao na lateral do cockpit, no bico, na tampa do motor e em cima das laterais. A foto real e lisa. O peso cai a zero na borda da boca do cockpit, no santantonio e nas entradas; aplicada em dobro (S(2-S)) para nao encolher. X em mm."""
    from scipy.sparse import coo_matrix, diags
    n = len(X); i = np.r_[F[:, 0], F[:, 1], F[:, 2]]; j = np.r_[F[:, 1], F[:, 2], F[:, 0]]; A = coo_matrix((np.ones(2*len(i)), (np.r_[i, j], np.r_[j, i])), (n, n)).tocsr(); A.data[:] = 1; A = diags(1/np.maximum(np.asarray(A.sum(1)).ravel(), 1))@A
    f, l, z = X.T; al = abs(l); d = lambda v, a, b, r: np.clip(np.minimum(v-a, b-v)/r, 0, 1); q = lambda x: x*x*(3-2*x)
    boca = np.hypot(np.maximum(0, np.maximum(-1560-f, f+870)), np.maximum(0, al-215)); boca = np.maximum(boca, np.clip((600-z)*1.2, 0, 60))                      # longe da abertura e do santantonio
    w = np.maximum.reduce([d(f, -900, 420, 50)*d(z, 395, 720, 18), d(f, -2740, -1600, 60)*d(z, 440, 900, 30), .7*d(f, -1900, -930, 60)*d(z, 300, 560, 40)*d(al, 270, 660, 40), d(f, -1700, -850, 40)*d(z, 440, 640, 30)*d(al, 225, 330, 20)])*np.clip((boca-12)/45, 0, 1); w = np.maximum(w, d(f, -1740, -1440, 35)*d(z, 640, 830, 25)*d(al, 165, 330, 20)); w = q(w);      # o ultimo: os pinos do Tripo no ombro
    m = w > 1e-3; W = (w*.6)[:, None]
    def S(Y):
        Y = Y.copy()
        for _ in range(voltas): Y += W*(A@Y-Y)
        return Y
    Y = S(X); Y = Y+S(X-Y)*w[:, None]; e = Y-X; c = np.linalg.norm(e, axis=1); e *= np.minimum(1, teto/np.maximum(c, 1e-9))[:, None]; X += e; print("liso:", m.sum(), "pontos, mudou", np.percentile(c[m], [50, 95]).round(1), "mm")


def regua(X, F):
    """Passa a regua onde a foto mostra chapa lisa: parede de fora do cockpit e topo das laterais (o Tripo derreteu os espelhos ali). X em mm."""
    N = np.zeros_like(X); a = np.cross(X[F[:, 1]]-X[F[:, 0]], X[F[:, 2]]-X[F[:, 0]]); [np.add.at(N, F[:, k], a) for k in range(3)]; N /= np.maximum(np.linalg.norm(N, axis=1), 1e-9)[:, None]
    f, al, z = X[:, 0]/1000, abs(X[:, 1])/1000, X[:, 2]/1000; nl = N[:, 1]*np.sign(X[:, 1]); d = lambda v, a, b, r: np.clip(np.minimum(v-a, b-v)/r, 0, 1); q = lambda x: x*x*(3-2*x)
    from scipy.interpolate import PchipInterpolator as P; C = lambda x, *y: P(-np.array(x), np.array(y).T)(np.clip(-f, -x[0], -x[-1]))
    pa = C([-.70, -.85, -1.0, -1.2, -1.40, -1.46, -1.52, -1.58, -1.63], [.234, .258, .277, .288, .298, .306, .318, .329, .336])[:, 0]; pi, pe = C([-.80, -.90, -1.0, -1.15, -1.3, -1.45, -1.6, -1.75], [.50, .490, .478, .447, .412, .378, .345, .322], [.462, .452, .437, .410, .372, .335, .300, .275]).T      # parede, topo da lateral junto da parede e a 58 cm do centro: medidos em cortes do proprio corpo, fora dos caroços
    w = q(d(f, -1.64, -.68, .03))*q(np.clip((z-pi+.07)/.04, 0, 1))*((al > .20) & (al < .42)); rim = C([-.70, -.80, -.90, -1.0, -1.15, -1.3, -1.45, -1.6], [.656, .650, .642, .635, .627, .627, .66, .70])[:, 0]
    e = np.minimum(pa-.008-al, 0)*np.clip((np.where(f < -1.46, .61, .70)-z)/.04, 0, 1); al = al+w*e; k = (f > -1.36) & (f < -.92) & (al > .19) & (al < .33); z = np.where(k, np.minimum(z, rim-.006), z)      # some atras do painel liso de minelli_m3.py
    t = pi+(pe-pi)*(al-.30)/.28-.05*(np.maximum(al-.58, 0)/.09)**2; w = q(d(f, -1.74, -.80, .06))*q(np.clip((al-pa-.005)/.03, 0, 1))*(z > .30)*(z < .62)*(al < .75); g = np.where(z > t, t-z, (t-z)*(N[:, 2] > .8)*(t-z < .04)*(al < .60)); z = z+w*g; print("regua: parede", (abs(e).max()*1000).round(), "lateral", (abs(w*g).max()*1000).round(), "mm")
    X[:, 1] = np.sign(X[:, 1])*al*1000; X[:, 2] = z*1000


D = sys.argv[1].rstrip("/")+"/"; z = np.load(D+"m.npz"); X = z["V"].astype(float); W = z["W"]; F = W[z["F"]]; n = W.max()+1; P = np.zeros((n, 3)); P[W] = X; c = z["c"]
q = np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), "minelli_m3_encaixe.npy")); a = q[5]; f, l, h = -P[:, 1], P[:, 0], P[:, 2]
V = np.stack([(f*np.cos(a)-h*np.sin(a))*q[0]+q[3]-2.49, l*q[1], (f*np.sin(a)+h*np.cos(a))*q[2]+q[4]+.2665], 1)
s = np.clip((-1.9-V[:, 0])/.85, 0, 1); V[:, 2] += .065*s*s*(3-2*s)*np.clip((V[:, 2]-.25)/.12, 0, 1)      # a ponta da tampa fica mais alta na foto
k = V[:, 2] < .25; V[k, 2] = .045+(V[k, 2]+.037)*(.205/.287)                                       # assoalho a 45 mm do chao (E)
k = (V[:, 0] > -.50) & (V[:, 0] < -.12) & (abs(V[:, 1]) > .212) & (V[:, 2] > .45); V[k, 1] = np.sign(V[k, 1])*.208      # pino torto ao lado do bico, so de um lado
f, l, h = V.T; al = abs(l); BICO = -.70      # a frente dai e por medida, pelas fotos do carro azul no 2 (a sobra de 30 cm e para o alisamento nao puxar a borda do corte)
chapa = (f > -.93) & (f < -.14) & (h < .455) & (al > .165) & (al < .26) & (h > .13)                                  # as duas chapas das manchas da imagem
fundo = (f > -1.60) & (f < -.86) & (al < .165) & (h < .50) & (h > .17)                                   # piso raso do cockpit: atravessava o piloto
fora = (c != np.bincount(c).argmax()) | (f > BICO+.30) | chapa | fundo; F = F[~fora[F].any(1)]
hoop = (f > -1.66) & (f < -1.40) & (al < .150) & (h > .73); dentro = (f > -1.50) & (f < -.87) & (al < .235) & (h < .60)
esc = hoop | dentro | (h < .16) | ((f < -1.30) & (h < .28) & (al > .36)) | ((f < -2.02) & (h < .43)); cls = np.where(esc, 0, 1)
u = np.unique(F); r = np.full(n, -1); r[u] = np.arange(len(u)); Q = V[u]*1000; G = r[F]; regua(Q, G); liso(Q, G); V, F, cls = T.plano(Q, G, BICO*1000-Q[:, 0], cls[u][:, None].astype(float)); cls = cls[:, 0]; np.savez(D+"g.npz", V=V, F=F, cls=np.round(cls).astype(int)); print("faces", len(F), "de", len(z["F"]), "caixa", V.min(0).round(), V.max(0).round())
