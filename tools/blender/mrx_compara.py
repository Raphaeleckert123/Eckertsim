"""Erro que sobra entre o modelo pronto e as fotos: contorno de cima do carro na foto (recorte por GrabCut, que decide sozinho onde o carro acaba dentro de uma margem) contra a mancha do modelo.
As fotos nao ficam no repositorio (enderecos em docs/mrx_medidas.md). Uso: python mrx_fotos.py --mascara && python mrx_compara.py pasta_das_fotos [saida]; nomes em mrx_cam.FOTO."""
import os, sys
import cv2, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mrx_cam as K
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../build/shots"); FORA = 30; DENTRO = 22


def contorno(m, n):
    """Pontos do contorno voltados para cima, fora das bordas da foto; a sombra e o assoalho preto de baixo nao entram."""
    c = max(cv2.findContours(m.astype("u1"), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0], key=len)[:, 0].astype(float); k = 7; t = np.roll(c, -k, 0)-np.roll(c, k, 0); t /= np.linalg.norm(t, axis=1, keepdims=True)+1e-9; q = np.stack([-t[:, 1], t[:, 0]], 1); p = np.round(c+q*5).astype(int); H, W = m.shape; d = m[p[:, 1].clip(0, H-1), p[:, 0].clip(0, W-1)]; q[d] *= -1; ok = (c[:, 1] > 8) & (c[:, 1] < H-8) & (c[:, 0] > 8) & (c[:, 0] < W-8) & (q[:, 1] < -.25); return c[ok]


def main(P, S):
    T = []
    for n in K.TAM:
        im = cv2.imread(os.path.join(P, K.FOTO[n])); m = cv2.imread(os.path.join(D, f"mrx_{n}_mascara.png"), -1)[..., 3] > 127; preta = cv2.erode((im.max(2) > 14).any(0).astype("u1")[None].repeat(im.shape[0], 0), np.ones((3, 9))) > 0; m &= preta
        e = lambda r: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2*r+1,)*2); g = np.where(cv2.dilate(m.astype("u1"), e(FORA)) == 0, cv2.GC_BGD, np.where(cv2.erode(m.astype("u1"), e(DENTRO)) > 0, cv2.GC_FGD, np.where(m, cv2.GC_PR_FGD, cv2.GC_PR_BGD))).astype("u1"); cv2.setRNGSeed(1); cv2.grabCut(im, g, None, np.zeros((1, 65)), np.zeros((1, 65)), 6, cv2.GC_INIT_WITH_MASK); f = ((g == 1) | (g == 3)) & preta
        f = cv2.morphologyEx(f.astype("u1"), cv2.MORPH_OPEN, e(2)) > 0; a, b = contorno(m, n), contorno(f, n); x = np.where(preta[0])[0]; a, b = [q[(q[:, 0] > x[0]+12) & (q[:, 0] < x[-1]-12)] for q in (a, b)]; d = np.sqrt(((a[:, None]-b[None])**2).sum(-1)).min(1); o, M, fo, _ = K.camera(n); mm = np.linalg.norm(o-[-1300, 0, 500])/fo; T.append(d*mm)
        print(f"{n:7s} 1 px = {mm:.2f} mm   erro mediano {np.median(d)*mm:5.1f} mm   90% abaixo de {np.percentile(d, 90)*mm:5.1f} mm   ({len(d)} pontos)")
        if S:
            v = im.copy(); [cv2.circle(v, tuple(int(k) for k in p), 1, (0, 255, 255), -1) for p in a]; [cv2.circle(v, tuple(int(k) for k in p), 0, (255, 0, 255), -1) for p in b]; cv2.imwrite(os.path.join(S, f"contorno_{n}.png"), v)
    T = np.concatenate(T); print(f"todas   mediano {np.median(T):.1f} mm, 90% abaixo de {np.percentile(T, 90):.1f} mm")


if __name__ == "__main__": main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
