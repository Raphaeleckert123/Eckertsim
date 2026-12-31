"""Nuvem de pontos a partir de um onboard, quadro a quadro, comparada com a pista do jogo. So mede: o video e os quadros nunca entram no repositorio.
uso: python tools/geo/nuvem_onboard.py video.mp4 pasta_saida [--pista velopark] [--de 60] [--ate 130] [--fps 10] [--mascara x0,y0,x1,y1 ...]   (fracoes da imagem a ignorar: painel, moto, logotipo)
1. quadros com ffmpeg; 2. pontos e poses com COLMAP (pip install pycolmap, sem placa de video); 3. o caminho da camera encaixa na linha da pista e da a escala; 4. sai nuvem.ply (metros do mapa), compara.csv (por s e lado: altura vista e altura do jogo) e compara.png.
A camera anda para a frente: a direcao fica boa, a distancia de cada ponto nem tanto. Serve para achar barranco, muro e desnivel, nao para medir em centimetros."""
import os, sys, glob, argparse, subprocess, numpy as np
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
def similar(A, B):      # escala, rotacao e translacao que levam A em B (Umeyama)
    a, b = A.mean(0), B.mean(0); U, S, Vt = np.linalg.svd((B - b).T @ (A - a) / len(A)); D = np.eye(3); D[2, 2] = np.sign(np.linalg.det(U @ Vt)); Q = U @ D @ Vt; c = np.trace(np.diag(S) @ D) / ((A - a) ** 2).sum(1).mean(); return c, Q, b - c * Q @ a
def encaixa(C, P, L, cima):
    """Procura onde na volta (s0) e em que comprimento o caminho da camera casa com o eixo da pista."""
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; u = s / s[-1]; S = np.arange(len(P)) * L / len(P); f = lambda x: np.stack([np.interp(x % L, np.r_[S, L], np.r_[P[:, k], P[0, k]]) for k in range(3)], 1); m = None; k = np.linspace(0, len(C) - 1, min(60, len(C))).astype(int); ap = np.array([0, 0, 1.])
    def nota(s0, l): c, Q, t = similar(C[k], f(s0 + u[k] * l) + [0, 0, 1.1]); e = c * C[k] @ Q.T + t - f(s0 + u[k] * l) - [0, 0, 1.1]; return np.sqrt((e ** 2).sum(1).mean()) / l * 100 + (0 if (Q @ cima) @ ap > .8 else 50), c, Q, t
    for l in np.geomspace(60, L * 1.02, 45):
        for s0 in np.arange(0, L, 12.): e = nota(s0, l); m = (e[0], s0, l) if m is None or e[0] < m[0] else m
    for d, g in ((6, .03), (2, .01), (.5, .003)):
        _, s0, l = m
        for a in np.arange(-4, 5): 
            for b in np.arange(-4, 5): e = nota(s0 + a * d, l * (1 + b * g)); m = (e[0], s0 + a * d, l * (1 + b * g)) if e[0] < m[0] else m
    return (*nota(m[1], m[2]), m[1] % L, m[2])
def main():
    a = argparse.ArgumentParser(); a.add_argument('video'); a.add_argument('saida'); a.add_argument('--pista', default='velopark'); a.add_argument('--de', type=float, default=0); a.add_argument('--ate', type=float, default=1e9); a.add_argument('--fps', type=float, default=10); a.add_argument('--mascara', nargs='*', default=[]); a = a.parse_args(); import pycolmap; from PIL import Image
    q, ms, db, md = (os.path.join(a.saida, x) for x in ('quadros', 'mascaras', 'c.db', 'modelo')); [os.makedirs(x, exist_ok=True) for x in (q, ms, md)]
    if os.path.exists(db): os.remove(db)
    if os.path.isdir(a.video): q = a.video
    elif not glob.glob(q + '/*.jpg'): subprocess.run(['ffmpeg', '-loglevel', 'error', '-ss', str(a.de), '-i', a.video, '-t', str(a.ate - a.de), '-vf', f'fps={a.fps},scale=1280:-2', '-q:v', '2', q + '/%05d.jpg'], check=True)
    N = sorted(os.path.basename(x) for x in glob.glob(q + '/*.jpg')); w, h = Image.open(os.path.join(q, N[0])).size; M = np.full((h, w), 255, 'u1')
    for m in a.mascara: x0, y0, x1, y1 = (float(v) for v in m.split(',')); M[int(y0 * h):int(y1 * h), int(x0 * w):int(x1 * w)] = 0
    for n in N: Image.fromarray(M).save(os.path.join(ms, n + '.png'))
    ro = pycolmap.ImageReaderOptions(); ro.camera_model = 'SIMPLE_RADIAL'; ro.mask_path = ms; ex = pycolmap.FeatureExtractionOptions(); ex.sift.max_num_features = 3000; ex.sift.peak_threshold = .003; ex.use_gpu = False; mo = pycolmap.FeatureMatchingOptions(); mo.use_gpu = False; pr = pycolmap.SequentialPairingOptions(); pr.overlap = 8; pr.quadratic_overlap = False
    pycolmap.extract_features(db, q, camera_mode=pycolmap.CameraMode.SINGLE, reader_options=ro, extraction_options=ex, device=pycolmap.Device.cpu); pycolmap.match_sequential(db, matching_options=mo, pairing_options=pr, device=pycolmap.Device.cpu); op = pycolmap.IncrementalPipelineOptions(); op.min_num_matches = 12; op.mapper.init_min_tri_angle = 2.; op.mapper.init_max_forward_motion = 1.; mp = pycolmap.incremental_mapping(db, q, md, options=op)
    if not mp: sys.exit('COLMAP nao montou nenhum trecho')
    d = np.load(os.path.join(R, 'data', a.pista, 'pista.npz')); off, Z = d['off'], d['Z']; ln = d['line']; n_ = d['n']; P = np.c_[d['q'] + n_ * ln[:, None], [np.interp(ln[i], off, Z[i]) for i in range(len(ln))]]; L = len(P) * float(d['ds']); T = []; from scipy.spatial import cKDTree; t = cKDTree(d['q'])
    for r in sorted(mp.values(), key=lambda r: -r.num_reg_images()):
        if r.num_reg_images() < 20: continue
        im = sorted((i for i in r.images.values() if i.has_pose), key=lambda i: i.name); C = np.array([i.projection_center() for i in im]); up = -np.mean([i.cam_from_world().rotation.matrix()[1] for i in im], 0); up /= np.linalg.norm(up); e, c, Q, tr, s0, l = encaixa(C, P, L, up); X = np.array([p.xyz for p in r.points3D.values() if p.track.length() >= 3 and p.error < 2]); co = np.array([p.color for p in r.points3D.values() if p.track.length() >= 3 and p.error < 2]); X = c * X @ Q.T + tr; cam = c * C @ Q.T + tr; dist = cKDTree(cam).query(X)[0]; ok = dist < 70; X, co = X[ok], co[ok]
        print('trecho: %d quadros, %.0f m a partir de s %.0f, encaixe %.2f%% do comprimento (%.1f m), %d pontos' % (len(C), l, s0, e, e * l / 100, len(X))); T.append((X, co, cam))
    if not T: sys.exit('trechos curtos demais para encaixar')
    X, co = np.vstack([x[0] for x in T]), np.vstack([x[1] for x in T]); O = d['org'][:2]
    with open(os.path.join(a.saida, 'nuvem.ply'), 'wb') as f: f.write(f'ply\nformat binary_little_endian 1.0\nelement vertex {len(X)}\nproperty float x\nproperty float y\nproperty float z\nproperty uchar red\nproperty uchar green\nproperty uchar blue\nend_header\n'.encode()); b = np.zeros(len(X), [('p', '<f4', 3), ('c', 'u1', 3)]); b['p'] = X + [*O, 0]; b['c'] = co; f.write(b.tobytes())
    r_, i = t.query(X[:, :2]); lat = ((X[:, :2] - d['q'][i]) * n_[i]).sum(1); jogo = np.array([np.interp(np.clip(y, -43, 43), off, Z[k]) for y, k in zip(lat, i)]); lin = ['s;lado;faixa_m;pontos;altura_vista_m;altura_jogo_m;diferenca_m']
    for s in range(0, len(P), 25):
        for lo, hi in ((-40, -28), (-28, -18), (-18, -10), (-10, 10), (10, 18), (18, 28), (28, 40)):
            m = (i >= s) & (i < s + 25) & (lat >= lo) & (lat < hi)
            if m.sum() >= 8: v, j = np.percentile(X[m, 2], 25), np.median(jogo[m]); lin.append(f"{s};{'esq' if lo > 0 else 'dir' if hi < 0 else 'pista'};{lo}..{hi};{m.sum()};{v:.2f};{j:.2f};{v - j:+.2f}")
    open(os.path.join(a.saida, 'compara.csv'), 'w').write('\n'.join(lin)); import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; fg, (x1, x2) = plt.subplots(1, 2, figsize=(15, 8)); q_ = d['q'] + O
    x1.scatter(X[:, 0] + O[0], X[:, 1] + O[1], s=1, c=np.clip(X[:, 2] - jogo, -3, 3), cmap='coolwarm'); [x1.plot(*(q_ + sg * n_ * d[k][:, None]).T, c, lw=.7) for sg, k, c in ((1, 'hl', 'k'), (-1, 'hr', 'k'), (1, 'wl', 'g'), (-1, 'wr', 'g'))]; x1.set_aspect('equal'); x1.set_title('vermelho: visto mais alto que no jogo'); x2.scatter(lat, X[:, 2] - jogo, s=1, alpha=.4); x2.set(xlim=(-45, 45), ylim=(-3, 9), xlabel='m do eixo (+ esquerda)', ylabel='m acima do chao do jogo'); fg.savefig(os.path.join(a.saida, 'compara.png'), dpi=110)
if __name__ == '__main__': main()
