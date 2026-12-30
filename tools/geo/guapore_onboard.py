"""Inclinacao de Guapore pela velocidade de um onboard com telemetria (Sandero RS, 1:27,64, video publico de 2022: so a velocidade foi lida). Integra a velocidade para achar o lugar e tira a forca lateral pela linha da nossa pista."""
import os, numpy as np
from bake_taruma import frame, periodic
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); d = np.load(os.path.join(R, 'data/guapore/pista.npz')); ds = float(d['ds']); N = len(d['q']); L = N * ds
V = [123,125,130,134,138,142,146,151,154,158,161,165,167,169,171,173,171,150,123,113,102,100,92,92,93,102,104,105,113,115,110,107,92,92,96,102,104,105,111,118,129,133,134,137,139,128,124,99,89,86,85,95,96,100,106,117,120,121,127,133,140,143,143,146,147,145,150,151,154,155,154,150,123,108,108,114,122,122,123,126,131,129,114,100,94,101,105,106,113,120,125,126,131,136,143,147]
t = np.arange(1, 97.); tt = np.arange(5.5, 93.14, .05); v = np.interp(tt, t, V) / 3.6; x = np.r_[0, np.cumsum((v[1:] + v[:-1]) / 2 * .05)]; q = d['q'] + d['n'] * d['line'][:, None]; Ll = np.hypot(*(np.roll(q, -1, 0) - q).T); sl = np.r_[0, np.cumsum(Ll)]; print('distancia pelo velocimetro %.0f m, nossa linha %.0f m' % (x[-1], sl[-1]))
k = periodic(frame(q)[2], 45, ds); ss = np.arange(N) * ds; best = None
for desl in np.arange(-150, 151, 5.):      # onde o cronometro dispara em relacao ao nosso s = 0: a freada tem de casar com as curvas
    s = (np.interp((x * sl[-1] / x[-1]) , sl, np.r_[ss, L]) + desl) % L; ay = v ** 2 * np.abs(np.interp(s, ss, k, period=L)) / 9.81; c = np.percentile(ay, 99) + .5 * np.std(ay[ay > .6]) if (ay > .6).any() else 9
    if best is None or c < best[0]: best = (c, desl, s, ay)
c, desl, s, ay = best; print('deslocamento da linha de chegada', desl, 'm')
for n, a, b in (('1', 590, 850), ('2', 920, 1080), ('Tunel', 1405, 1630), ('Radiador', 1905, 2045), ('Esse 1', 2310, 2435), ('Esse 2', 2475, 2580), ('Vitoria', 2615, 2840)):
    f = L / 3029.; m = (s > a * f) & (s < b * f); w = ay[m]; print('%-9s v min %3.0f km/h  raio min da linha %3.0f m  forca lateral: mediana do meio %.2f g, 80%% %.2f, 95%% %.2f' % (n, v[m].min() * 3.6, 1 / np.abs(k[(ss > a * f) & (ss < b * f)]).max(), np.median(np.sort(w)[len(w) // 2:]), np.percentile(w, 80), np.percentile(w, 95)))
