"""Minelli M3, passo 2: poe o corpo do Tripo no lugar, tira o que nao presta e marca as cores. Uso: minelli_m3_limpa.py <pasta com m.npz de abre.py>
Encaixe (minelli_m3_encaixe.npy: escala f, l, z, desloca f, z, arfagem) achado pelos parafusos, santantonio e bordas da foto 3/4 traseira, pela camera de minelli_cam.py."""
import os, sys, numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import tintas as T
D = sys.argv[1].rstrip("/")+"/"; z = np.load(D+"m.npz"); X = z["V"].astype(float); W = z["W"]; F = W[z["F"]]; n = W.max()+1; P = np.zeros((n, 3)); P[W] = X; c = z["c"]
q = np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), "minelli_m3_encaixe.npy")); a = q[5]; f, l, h = -P[:, 1], P[:, 0], P[:, 2]
V = np.stack([(f*np.cos(a)-h*np.sin(a))*q[0]+q[3]-2.49, l*q[1], (f*np.sin(a)+h*np.cos(a))*q[2]+q[4]+.2665], 1)
s = np.clip((-1.9-V[:, 0])/.85, 0, 1); V[:, 2] += .065*s*s*(3-2*s)*np.clip((V[:, 2]-.25)/.12, 0, 1)      # a ponta da tampa fica mais alta na foto
k = V[:, 2] < .25; V[k, 2] = .045+(V[k, 2]+.037)*(.205/.287)                                       # assoalho a 45 mm do chao (E)
k = (V[:, 0] > -.50) & (V[:, 0] < -.12) & (abs(V[:, 1]) > .212) & (V[:, 2] > .45); V[k, 1] = np.sign(V[k, 1])*.208      # pino torto ao lado do bico, so de um lado
f, l, h = V.T; al = abs(l); BICO = .40
chapa = (f > -.93) & (f < -.14) & (h < .455) & (al > .165) & (al < .26) & (h > .13)                                  # as duas chapas das manchas da imagem
fundo = (f > -1.60) & (f < -.86) & (al < .165) & (h < .50) & (h > .17)                                   # piso raso do cockpit: atravessava o piloto
fora = (c != np.bincount(c).argmax()) | (f > BICO+.02) | chapa | fundo; F = F[~fora[F].any(1)]
hoop = (f > -1.66) & (f < -1.40) & (al < .150) & (h > .73); dentro = (f > -1.50) & (f < -.87) & (al < .235) & (h < .60)
esc = hoop | dentro | (h < .16) | ((f < -1.30) & (h < .28) & (al > .36)) | ((f < -2.02) & (h < .43)); cls = np.where(esc, 0, 1)
u = np.unique(F); r = np.full(n, -1); r[u] = np.arange(len(u)); V, F, cls = T.plano(V[u]*1000, r[F], (BICO-V[u][:, 0])*1000, cls[u][:, None].astype(float)); cls = cls[:, 0]; np.savez(D+"g.npz", V=V, F=F, cls=np.round(cls).astype(int)); print("faces", len(F), "de", len(z["F"]), "caixa", V.min(0).round(), V.max(0).round())
