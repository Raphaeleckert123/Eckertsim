"""Separa na foto de Santa Cruz a terra exposta e as copas de arvore, por cor e textura, para o modelo seguir o terreno real. Saida: data/santacruz/chao.npz (mascaras de 0,5 m, sem nenhum pixel da foto).
Asfalto e brita continuam nos poligonos de santacruz_tracado.py: a cor deles se confunde com a da sombra."""
import os, sys, numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter as gf, label, binary_opening, binary_closing, binary_dilation
import santacruz_tracado as V
def limpa(m, a, furo):
    m = binary_opening(binary_closing(m, iterations=2), iterations=2); l, n = label(m); c = np.bincount(l.ravel()); c[0] = 0; m = (c >= a * 4)[l]; l, n = label(~m); c = np.bincount(l.ravel()); return m | ((c < furo * 4)[l] & ~m)
def centra(I, W, larg, alc=7.):
    """Leva o eixo de uma via escura para o meio da faixa escura da foto."""
    from scipy.ndimage import map_coordinates as mc, gaussian_filter1d as g1
    P = V.reamostra(np.asarray(W, float), 2., False)
    for a_ in (alc, 3.):
        k = len(P); t = np.gradient(g1(P, 2, axis=0, mode='nearest'), axis=0); t /= np.hypot(*t.T)[:, None]; n = np.c_[-t[:, 1], t[:, 0]]; l = np.arange(-a_ - larg, a_ + larg + .01, .25); X = P[:, None] + n[:, None] * l[None, :, None]; B = g1(mc(I, [(850 - X[..., 1]) * 2 - .5, (X[..., 0] + 650) * 2 - .5], order=1, mode='nearest'), 2., axis=0, mode='nearest')
        C = np.cumsum(np.c_[np.zeros(k), B], 1); m_ = lambda j, w: (C[:, np.clip(j + w, 0, len(l))] - C[:, np.clip(j, 0, len(l))]) / w; w = int(larg / .25); q = np.arange(len(l)); s = np.stack([(m_(j - w // 2 - 10, 8) + m_(j + w // 2 + 2, 8)) / 2 - m_(j - w // 2, w) for j in q], 1); s = s - .6 * (l / a_) ** 2 * 6; ok = abs(l) <= a_; s, x = np.clip(s[:, ok], -20, 40), l[ok]; D_ = s[0].copy(); T = []
        for i in range(1, k): Z = np.stack([np.roll(D_, r) - 2.5 * r * r - 1e6 * ((np.arange(len(x)) < r) if r > 0 else (np.arange(len(x)) >= len(x) + r)) for r in (-3, -2, -1, 0, 1, 2, 3)]); b = Z.argmax(0); D_ = Z.max(0) + s[i]; T.append(np.arange(len(x)) - (b - 3))
        j = [int(D_.argmax())]
        for u in T[::-1]: j.append(int(np.clip(u[j[-1]], 0, len(x) - 1)))
        o = g1(x[np.array(j[::-1])], 5., mode='nearest'); P = V.reamostra(g1(P + n * o[:, None], 4., axis=0, mode='nearest'), 2., False)
    return P, o
def main():
    import json
    F = np.asarray(Image.open(os.path.join(V.R, 'data/raw/santacruz/foto.png')).resize((2200, 2700), Image.BOX)).astype(float); r, g, b = (gf(F[..., k], 1.4) for k in range(3)); lu = (r + g + b) / 3
    cin = F.mean(-1); vias = {}
    for nome, W, larg, esc_ in V.VIAS:
        if esc_: X_, o_ = centra(cin, W, larg); vias[nome] = X_.round(2).tolist()
    json.dump(vias, open(os.path.join(V.D, 'vias.json'), 'w')); import importlib; importlib.reload(V)
    y, x = np.mgrid[:2700, :2200]; q = np.c_[-650 + (x.ravel() + .5) * .5, 850 - (y.ravel() + .5) * .5]; pav = (V.piso(q) | V.piso(q, 'brita') | V.piso(q, 'cascalho')).reshape(lu.shape)
    vdm = g - (r + b) / 2; esc_ = np.sqrt(gf((F.mean(-1) - gf(F.mean(-1), 2)) ** 2, 3)); asf = (vdm < -1.2) & (lu > 50) & (lu < 101) & (r - b < 17) & (r - g < 17) & (esc_ < 9); asf = limpa(asf, 70, 12)
    cinza = (r - b < 34) & (r - g < 15) & (g - r < 2) & (lu > 99) & (lu < 165) & (esc_ < 6); cinza = limpa(cinza & ~asf, 160, 25) & ~asf
    terra = (r - g > 24) & (r - b > 40) & (lu > 88); terra = limpa(terra & ~binary_dilation(pav, iterations=1), 45, 20) & ~pav
    esc = gf(F.mean(-1), 3); tex = np.sqrt(gf((F.mean(-1) - esc) ** 2, 4)); vd = g - r; copa = (esc < 66) & (vd > 1.5) & (tex > 5); copa = limpa(copa & ~pav, 14, 30)
    np.savez_compressed(os.path.join(V.D, 'chao.npz'), terra=np.packbits(terra), asf=np.packbits(asf), cinza=np.packbits(cinza), copa=np.packbits(copa), forma=np.array(terra.shape)); print('terra exposta %.0f m2, asfalto %.0f, cinza %.0f, copa %.0f m2' % (terra.sum() / 4, asf.sum() / 4, cinza.sum() / 4, copa.sum() / 4))
    t = gf(terra.astype(float), 1.5); t *= ~binary_dilation(pav, iterations=1); xx, yy = np.meshgrid(((np.arange(2240) + .5) * .5 - 560 + 650) * 2, (850 - (690 - (np.arange(1960) + .5) * .5)) * 2); S_ = np.zeros((1960, 2240, 4), 'u1'); S_[..., 1] = np.clip(t[np.clip(yy.astype(int), 0, 2699), np.clip(xx.astype(int), 0, 2199)] * 235, 0, 255); S_[..., 3] = 255; Image.fromarray(S_, 'RGBA').save(os.path.join(V.R, 'game/pistas/santacruz/solo_santacruz.png'), optimize=True)      # mapa de solo do motor: G = terra
    if len(sys.argv) > 1:
        o = F * .8; pv, br = V.piso(q).reshape(lu.shape), V.piso(q, 'brita').reshape(lu.shape)
        for m, c in ((pv, (0, 60, 160)), (br, (150, 0, 150)), (terra, (190, 60, 0)), (copa, (0, 150, 0))): o[m] = o[m] * .6 + np.array(c) * .5
        Image.fromarray(np.clip(o, 0, 255).astype('u1')).save(sys.argv[1])
if __name__ == '__main__': main()
