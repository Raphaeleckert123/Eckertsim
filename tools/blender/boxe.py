"""Box como outra superficie (pistas de rua): piso, muretas, vagas e equipamento. Dados de tools/geo/bake_<pista>_box.py."""
from rua import *


BX = np.load(os.path.join(R, "data", PISTA, "box.npz")); AB = d["aberto"]; PB, NB, ZB, OB = (BX[k] for k in ("P", "NN", "Z", "off")); INF = dict((a, float(b)) for a, b in (l.split() for l in open(os.path.join(R, "game/pistas", PISTA, PISTA+".box")))); MB = len(PB); SB = np.arange(MB, dtype=float)
def zb(i, l): f = np.clip(np.asarray(l, float)-OB[0], 0, len(OB)-1.001); j = f.astype(int); f = f-j; return ZB[i, j]*(1-f)+ZB[i, j+1]*f
def tb(l): l = np.broadcast_to(l, MB); return PB+NB*l[:, None]
def fita_box(nome, lats, dz, m, mask=None, uv=12):
    idx = np.arange(MB) if mask is None else np.flatnonzero(mask); lats = [np.broadcast_to(l, MB)[idx] for l in lats]; k = len(lats); V = np.stack([np.c_[PB[idx]+NB[idx]*l[:, None], zb(idx, l)+dz] for l in lats], 1).reshape(-1, 3); mesh(nome, V, faces(len(idx), k), m, np.stack([np.c_[SB[idx]/uv, l/uv] for l in lats], 1).reshape(-1, 2), True)
def muro_box(nome, l, z0, z1, m, uv, mask):
    idx = np.flatnonzero(mask); l = np.broadcast_to(l, MB)[idx]; xy = PB[idx]+NB[idx]*l[:, None]; g = zb(idx, l); V = np.stack([np.c_[xy, g+z0], np.c_[xy, g+z1]], 1).reshape(-1, 3); f = faces(len(idx), 2); mesh(nome, V, np.vstack([f, f[:, ::-1]]), m, np.stack([np.c_[SB[idx]/uv[0], idx*0.], np.c_[SB[idx]/uv[0], idx*0+(z1-z0)/uv[1]]], 1).reshape(-1, 2))


def boxes(M):
    hr, hl, g0, g1, l0, l1 = BX["hr"], BX["hl"], INF["p_bico0"], INF["p_bico1"], INF["lim0"], INF["lim1"]; dentro = (SB > g0) & (SB < g1); area = (SB > l0+16) & (SB < l1-12); fr = np.linspace(-1, 1, 9)
    fita_box("box_piso_via", [np.clip(np.where(f < 0, hr, hl)*f+(BX["wr"]*-1*(f <= -1))+(.7*(f >= 1)), -hr-BX["wr"], np.maximum(-hr-BX["wr"], -BX["ml"]+.05)) for f in fr], .03, M["apron"])      # so ate a borda da pista: por cima dela faria emenda
    fita_box("box_faixa_v", [-4.08, -3.95], .045, M["line"], dentro); fita_box("box_faixa_e", [3.6, 3.73], .045, M["line"], dentro)
    for i, x in enumerate((l0, l1)): fita_box(f"box_lim{i}", [-3.9, 3.6], .046, M["line"], (SB >= x) & (SB <= x+1))
    fita_box("box_patio", [-17.2, -14.5, -hr-BX["wr"]-.02], .03, M["apron"], dentro)      # atras do muro, onde ficam equipe e equipamento
    muro_box("box_muro_e", hl+.8, -.3, 1.02, M["muro"], (7.2, 1.32), dentro); muro_box("box_muro_e2", hl+1.2, -.3, 1.02, M["muro"], (7.2, 1.32), dentro); fita_box("box_muro_t", [hl+.8, hl+1.2], 1.02, M["muro"], dentro); muro_box("box_muro_d", -hr-BX["wr"], -.3, .95, M["muro"], (7.2, 1.32), dentro)
    V, F = [], []
    for k in range(int(INF["vagas"])):                               # vaga pintada
        a = int(round(INF["vaga0"]+INF["passo"]*k)); ax, nn = BX["T"][a], NB[a]; z = float(zb(a, -8.)); P0 = lambda u, l: PB[a]+ax*u+nn*l
        for u0, u1, a0, a1 in ((-3.3, 3.3, -8.35, -8.25), (-3.3, 3.3, -5.4, -5.3), (3.2, 3.32, -8.35, -5.3), (-6.8, -6.7, -9.8, -4.0)): o = len(V); V += [(*P0(u, l), z+.047) for u, l in ((u0, a0), (u1, a0), (u1, a1), (u0, a1))]; F.append((o, o+1, o+2, o+3))
    mesh("vagas", V, F, M["line"]); return area      # gente e equipamento: legado/godot/vida_box.gd
