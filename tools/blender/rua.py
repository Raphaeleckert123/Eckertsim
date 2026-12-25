"""Pecas comuns das pistas de rua: palmeiras, fachadas e arquibancadas. A variavel CENARIO diz qual pista carregar."""
from taruma import *


def palmeiras(q, M):
    V, F, U, O, TV, TF = [], [], [], [], [], []; z = surf(q); n = 0
    for (x, y), h0 in zip(q, z):
        H = rng.uniform(8, 14); inc = rng.uniform(-.05, .05, 2)*H; t = len(TV)
        for i in range(4): f = i/3; w = .24-.08*f; TV += [(x+inc[0]*f*f+w*np.cos(b), y+inc[1]*f*f+w*np.sin(b), h0-.3+(H+.3)*f) for b in np.arange(6)*np.pi/3]
        for i in range(3): TF += [(t+6*i+j, t+6*i+(j+1) % 6, t+6*i+6+(j+1) % 6, t+6*i+6+j) for j in range(6)]
        c = np.array([x+inc[0], y+inc[1], h0+H])
        for k in range(15):                                          # folha arqueada em tres pedacos
            a = k*2.4+rng.uniform(-.2, .2); el = rng.uniform(-.25, .95); L_ = rng.uniform(2.3, 3.1); dr = np.array([np.cos(a), np.sin(a), 0]); sd = np.array([-np.sin(a), np.cos(a), 0]); p = c.copy(); pts = [p.copy()]
            for j in range(3): e = el-.75*j; p = p+(dr*np.cos(e)+np.array([0, 0, np.sin(e)]))*L_/3; pts.append(p.copy())
            for j, w in enumerate((.18, .62, .55, .08)): V += [tuple(pts[j]-sd*w-[0, 0, .18*w]), tuple(pts[j]+sd*w-[0, 0, .18*w])]; U += [(0, j/3), (1, j/3)]; O += [(dr[0]*.4, dr[1]*.4, .9)]*2
            F += [(n+2*j, n+2*j+1, n+2*j+3, n+2*j+2) for j in range(3)]; n += 8
    mesh("palmas", V, F, M["palma"], U, nrm=np.array(O)/np.linalg.norm(O, axis=1)[:, None]); mesh("palmas_tronco", TV, TF, M["trunk"], smooth=True)


def fachada(par, vid, x0, x1, y0, y1, varanda, div):               # modulo de 4,2 x 3,4 m em 128 pontos; quatro por quatro para nao repetir igual
    f = np.ones((512, 512, 3))*par; f *= (1-.10*np.clip(B.smooth2(rng.standard_normal((512, 512)), 9.)*9, 0, 1))[..., None]; g_ = np.linspace(0, 1, 128)[:, None, None]
    for a in range(4):
        for b in range(4):
            m = f[a*128:a*128+128, b*128:b*128+128]; v = np.array(vid)*(.55+.9*g_)*rng.uniform(.75, 1.3); v = np.broadcast_to(v, (128, 128, 3)).copy(); ct = rng.random()
            if ct < .45: v[int(y1-(y1-y0)*rng.uniform(.25, .9)):y1] = np.array((.62, .58, .50))*rng.uniform(.45, .9)
            m[y0:y1, x0:x1] = v[y0:y1, x0:x1]
            for d_ in range(1, div): x_ = x0+(x1-x0)*d_//div; m[y0:y1, x_-2:x_+2] = np.array(par)*.55
            m[y0-5:y0, x0-3:x1+3] *= 1.12; m[y1:y1+4, x0-2:x1+2] *= .55; m[:5] *= .72
            if varanda: m[4:16] = np.array(par)*.92; m[16:44, 4:124] = m[16:44, 4:124]*.55+np.array((.35, .42, .45))*.45; m[y1-10:y1] *= .55
    return np.clip(f, 0, 1)


def arq(nome, s0, s1, sg, M, GP, rp, gap=3., base=None):
    """Arquibancada de aluminio com gente sentada, por fora do muro (sg 1 = esquerda)."""
    idx = np.arange(int(s0/DS), int(s1/DS)) % N; W_ = WL if sg > 0 else WR; V, F, U = [], [], []; nd = 11
    li = (W_[idx].max() if base is None else base)+gap; bom = np.ones(len(idx), bool)      # nenhum degrau a menos de 2 m do muro de qualquer outro trecho
    for l_ in np.linspace(li-.5, li+nd*.85+.5, 8): p_ = P[idx]+NN[idx]*sg*l_; k_, la_, r_ = near(p_); bom &= r_ > np.where(la_ > 0, WL[k_], WR[k_])+2.
    e_ = np.flatnonzero(np.diff(np.r_[0, bom.astype(int), 0])); tr = max(zip(e_[::2], e_[1::2]), key=lambda t_: t_[1]-t_[0], default=(0, 0)); print(nome, "pedida", len(idx), "livre", tr[1]-tr[0])
    if tr[1]-tr[0] < 12: return
    idx = idx[tr[0]:tr[1]]
    for a_ in range(nd):
        w0 = (W_[idx].max() if base is None else base)+gap; l0, l1 = w0+a_*.85, w0+(a_+1)*.85; zb = h_at(idx, np.full(len(idx), sg*min(27., l0)))+1.2+a_*.42; o_ = len(V)
        for i, zz in zip(idx, zb): p0, p1 = P[i]+NN[i]*sg*l0, P[i]+NN[i]*sg*l1; V += [(*p0, zz-.42), (*p0, zz), (*p1, zz)]
        m = len(idx); ss_ = np.arange(m)*DS; U += [v for q_ in ss_ for v in ((q_/12, a_*.09), (q_/12, a_*.09+.05), (q_/12, a_*.09+.09))]
        for i in range(m-1): b = o_+i*3; f = [(b, b+3, b+4, b+1), (b+1, b+4, b+5, b+2)]; F += f if sg < 0 else [t_[::-1] for t_ in f]
    # publico sentado de verdade em cada degrau, blocos mais cheios e mais vazios; estrutura metalica atras (lotacao sorteada)
    for a_ in range(nd):
        l0 = (W_[idx].max() if base is None else base)+gap+a_*.85; gr_ = rp.random(60); u_ = .8
        while u_ < len(idx)*DS-1:
            q_ = int(u_/DS)
            if (u_ % 14) > 1.3 and rp.random() < .22+.62*gr_[int(u_/14)*3 % 60]: sn = rp.random() < .72; p_ = P[idx[q_]]+NN[idx[q_]]*sg*(l0+(.12 if sn else .5)); d_ = P[idx[q_]]-p_; GP.append((*p_[:1], float(V[(a_*len(idx)+q_)*3+1][2])-(.40 if sn else 0), -p_[1], np.arctan2(-d_[0], d_[1])+rp.normal(0, .22), int(rp.choice((3, 4))) if sn else int(rp.choice((0, 1, 2), p=(.45, .2, .35))), rp.random()))
            u_ += rp.uniform(.66, 1.1)
    BV, BF = [], []; lt_ = (W_[idx].max() if base is None else base)+gap+nd*.85
    for i in range(0, len(idx), 3):
        zt_ = V[((nd-1)*len(idx)+i)*3+1][2]; q0 = P[idx[i]]+NN[idx[i]]*sg*(lt_+.05); zg = float(surf(q0[None])[0]); box(BV, BF, q0, T[idx[i]], .10, .10, zg-.5, zt_+1.1)
        for f_ in (.25, .5, .75): q1 = P[idx[i]]+NN[idx[i]]*sg*(lt_-nd*.85*f_); box(BV, BF, q1, T[idx[i]], .08, .08, zg-.5, zt_-.42*nd*f_-.45)
    mesh(nome+"_ferro", BV, BF, M["steel"]); mesh(nome, V, F, M["alum"], U)
