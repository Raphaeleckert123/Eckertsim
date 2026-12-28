"""Erro que sobra entre o Sigma pronto e as fotos, pelo mesmo metodo do mrx_compara.py: contorno de cima do carro na foto (GrabCut) contra a mancha do modelo.
As fotos nao ficam no repositorio (enderecos em docs/sigma_medidas.md). Uso: python sigma_fotos.py --mascara && python sigma_compara.py pasta_das_fotos [saida]; as fotos se chamam l1.jpg, l2.jpg, l3.jpg, sen.jpg, cov.jpg, fre.jpg. A de tras (rea) fica fora: a asa sai do quadro e o fundo tem o mesmo tom do carro."""
import os, sys
import cv2, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sigma_cam as K
from mrx_compara import contorno, D
FORA = 26; DENTRO = 20


def main(P, S):
    T = []
    for n in ("l1", "l2", "l3", "sen", "cov", "fre"):
        im = cv2.imread(os.path.join(P, n+".jpg")); m = cv2.imread(os.path.join(D, f"sigma_{n}_mascara.png"), -1)[..., 3] > 127; e = lambda r: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2*r+1,)*2)
        g = np.where(cv2.dilate(m.astype("u1"), e(FORA)) == 0, cv2.GC_BGD, np.where(cv2.erode(m.astype("u1"), e(DENTRO)) > 0, cv2.GC_FGD, np.where(m, cv2.GC_PR_FGD, cv2.GC_PR_BGD))).astype("u1"); cv2.setRNGSeed(1); cv2.grabCut(im, g, None, np.zeros((1, 65)), np.zeros((1, 65)), 6, cv2.GC_INIT_WITH_MASK); f = cv2.morphologyEx(((g == 1) | (g == 3)).astype("u1"), cv2.MORPH_OPEN, e(2)) > 0
        a, b = contorno(m, n), contorno(f, n); d = np.sqrt(((a[:, None]-b[None])**2).sum(-1)).min(1); o, M, fo, _ = K.camera(n); mm = np.linalg.norm(o-[-1300, 0, 500])/fo; T.append(d*mm)
        print(f"{n:5s} 1 px = {mm:.2f} mm   erro mediano {np.median(d)*mm:5.1f} mm   90% abaixo de {np.percentile(d, 90)*mm:5.1f} mm   ({len(d)} pontos)")
        if S:
            v = im.copy(); [cv2.circle(v, tuple(int(k) for k in p), 1, (0, 255, 255), -1) for p in a]; [cv2.circle(v, tuple(int(k) for k in p), 0, (255, 0, 255), -1) for p in b]; cv2.imwrite(os.path.join(S, f"contorno_{n}.png"), v)
    T = np.concatenate(T); print(f"todas   mediano {np.median(T):.1f} mm, 90% abaixo de {np.percentile(T, 90):.1f} mm")


if __name__ == "__main__": main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
