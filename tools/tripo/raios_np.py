"""Primeiro toque de raios paralelos (vista de lado, de cima, de frente) por mapa de profundidade, so com numpy: dispensa trimesh/embree. Serve para malha fina (aresta de ate uns 6 mm); erro da ordem de uma casa do mapa."""
import sys, types, numpy as np
CASA = 5.
class Raios:
    def __init__(s, V, F): a, b, c = (V[F[:, k]] for k in range(3)); s.P = np.concatenate([V, (a+b+c)/3, (a+b)/2, (b+c)/2, (c+a)/2]); s.m = {}
    def intersects_location(s, O, D, multiple_hits=False):
        O, D = np.asarray(O, float), np.asarray(D, float)
        if not len(O): return np.zeros((0, 3)), np.zeros(0, int), None
        d = D[0]/np.linalg.norm(D[0]); k = tuple(d.round(6)); u = np.cross(d, [0, 0, 1.]) if abs(d[2]) < .9 else np.array([1., 0, 0]); u /= np.linalg.norm(u); v = np.cross(d, u)
        if k not in s.m: x, y, t = s.P@u, s.P@v, s.P@d; lo = np.array([x.min(), y.min()]); i, j = ((x-lo[0])/CASA).astype(int), ((y-lo[1])/CASA).astype(int); Z = np.full((i.max()+1, j.max()+1), np.inf); np.minimum.at(Z, (i, j), t); s.m[k] = lo, Z
        lo, Z = s.m[k]; i, j = np.floor((O@u-lo[0])/CASA).astype(int), np.floor((O@v-lo[1])/CASA).astype(int); ok = (i >= 0) & (j >= 0) & (i < Z.shape[0]) & (j < Z.shape[1]); t = np.full(len(O), np.inf); t[ok] = Z[i[ok], j[ok]]; r = np.where(np.isfinite(t))[0]; return O[r]+d*(t[r]-O[r]@d)[:, None], r, None
if 'trimesh' not in sys.modules:
    try: import trimesh, embreex
    except ImportError:
        t = types.ModuleType('trimesh'); t.Trimesh = lambda V, F, process=False: (V, F); t.ray = types.SimpleNamespace(ray_pyembree=types.SimpleNamespace(RayMeshIntersector=lambda m: Raios(*m))); sys.modules['trimesh'] = t
try: import mathutils
except ImportError:
    def _cdt(pts, seg, faces, modo, eps, *_):
        """Delaunay comum no lugar do delaunay_2d_cdt do Blender: vale quando a borda tem pontos mais juntos que o miolo. Avisa se alguma aresta da borda ficou de fora."""
        from scipy.spatial import Delaunay
        P = np.array([tuple(p)[:2] for p in pts], float); T = Delaunay(P-P.mean(0), qhull_options='Qbb Qc Qz Q12').simplices; a, b, c = (P[T[:, k]] for k in range(3)); s = (b[:, 0]-a[:, 0])*(c[:, 1]-a[:, 1])-(b[:, 1]-a[:, 1])*(c[:, 0]-a[:, 0]); T = np.where((s < 0)[:, None], T[:, ::-1], T)[abs(s) > 1e-9]
        E = {tuple(sorted(e)) for t in T.tolist() for e in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0]))}; f = sum(tuple(sorted((int(i), int(j)))) not in E for i, j in seg if i != j); print('   borda fora da malha:', f, 'de', len(seg)); return P, [], T, [], [], []
    m = types.ModuleType('mathutils'); m.geometry = types.ModuleType('mathutils.geometry'); m.geometry.delaunay_2d_cdt = _cdt; sys.modules['mathutils'] = m; sys.modules['mathutils.geometry'] = m.geometry
