"""Medida do carro pelas fotos: resolve juntos os pontos do carro (simetricos) e a camera de cada foto, e dobra a casca do Tripo para esses pontos. Fotos de angulos diferentes, de qualquer distancia; escala pelo entre-eixos."""
import numpy as np; from scipy.optimize import least_squares; from scipy.spatial.transform import Rotation as Rt; from scipy.interpolate import RBFInterpolator


def camera(yaw, pit, dist, f, alvo):
    """Chute de camera. yaw: de que lado se ve (0 de frente, + pela esquerda); dist em m; f em milhares de pixels."""
    y, t = np.radians(yaw), np.radians(pit); u = np.array([np.cos(t)*np.cos(y), np.cos(t)*np.sin(y), np.sin(t)]); d = -u; r = np.cross(d, [0, 0, 1]); r /= np.linalg.norm(r); R = np.array([r, np.cross(d, r), d]); return np.r_[Rt.from_matrix(R).as_rotvec(), -R@(np.array(alvo)/1000+u*dist)/np.array([1, 1, 10]), f]


def resolve(obs, ini, cams, centro, preso={}):
    """obs: por foto, [(ponto, lado 1/-1/0, x, y)]. ini: ponto -> (f, l, z) mm no bruto (serve de chute e de freio fraco). preso: ponto -> (eixo, valor, mm), ou lista deles. Devolve nomes, pontos, cameras, erros em pixels, custo."""
    nm = list(ini); ix = {k: i for i, k in enumerate(nm)}; X0 = np.array([ini[k] for k in nm], float); nc = len(cams); centro = np.broadcast_to(centro, (nc, 2))
    def r(p, solto=False):
        C, X = p[:7*nc].reshape(nc, 7), p[7*nc:].reshape(-1, 3)*1000; E = []
        for c, o, pp in zip(C, obs, centro): P = np.array([X[ix[k]]*[1, s, 1] for k, s, _, _ in o]); Q = Rt.from_rotvec(c[:3]).apply(P/1000)+c[3:6]*[1, 1, 10]; E.append(Q[:, :2]/Q[:, 2:]*c[6]*1000+pp-np.array([(a, b) for *_, a, b in o]))
        return E if solto else np.r_[np.concatenate(E).ravel(), (X-X0).ravel()/250, [(X[ix[k]][a]-v)/w for k, q in preso.items() for a, v, w in (q if isinstance(q, list) else [q])]]
    o = least_squares(r, np.r_[np.array(cams).ravel(), X0.ravel()/1000], loss='soft_l1', f_scale=3, max_nfev=2000, x_scale='jac'); return nm, o.x[7*nc:].reshape(-1, 3)*1000, o.x[:7*nc].reshape(nc, 7), r(o.x, True), o.cost


class Foto:
    """Camera resolvida (ba.npz: C, pp). Leva pixel para raio, para um plano ou para a lataria."""
    def __init__(s, arq, i): g = np.load(arq); c = g['C'][i]; s.R = Rt.from_rotvec(c[:3]).as_matrix(); s.o = -s.R.T@(c[3:6]*[1, 1, 10])*1000; s.f = c[6]*1000; s.pp = g['pp'][i] if 'pp' in g.files else np.array([697, 432.])
    def d(s, x, y): v = s.R.T@np.array([(x-s.pp[0])/s.f, (y-s.pp[1])/s.f, 1]); return v/np.linalg.norm(v)
    def plano(s, x, y, eixo, v): d = s.d(x, y); return s.o+d*(v-s.o[eixo])/d[eixo]
    def acerta(s, R, x, y): q = R.intersects_location([s.o], [s.d(x, y)], multiple_hits=False)[0]; return q[0] if len(q) else np.full(3, np.nan)


def dobra(V, de, para):
    """Placa fina 3D que leva os pontos de -> para (mm, um lado so; o outro e espelho). Mantem quina e detalhe: so estica."""
    a, b = np.array(de, float), np.array(para, float); M = np.array([1, -1, 1]); z = abs(a[:, 1]) >= 1; a, b = np.r_[a, (a*M)[z]], np.r_[b, (b*M)[z]]; r = RBFInterpolator(a/1000, b-a, kernel='thin_plate_spline', smoothing=.02, degree=1); W = lambda P: P+r(P/1000); return (W(V)+W(V*M)*M)/2
