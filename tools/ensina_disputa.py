"""Ensina as redes da disputa (cerebro.h) por tentativa e erro: corre com manobras sorteadas, ve o premio de cada decisao 7 s depois, ajusta a rede e repete com ela ja decidindo.
Uso: ensina_disputa.py <rodadas; 0: so refaz as redes com as corridas ja gravadas> [--sementes 18] [--paralelo 9] [--base arquivo] [--exe caminho] [--modo transito].
--modo transito: grade de Endurance invertida (os rapidos atras), os lentos seguram a linha; ensina so a rede 2. Sai em build/tmp/ia/rede0.bin e rede1.bin, com prova em sorteios novos."""
import glob, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np
sys.path.insert(0, "tools")
a = sys.argv[1:]; op = lambda n, d: a[a.index(n) + 1] if n in a else d
ROD, SEM, PAR = int(a[0]), int(op("--sementes", "18")), int(op("--paralelo", "9")); TR = op("--modo", "") == "transito"; D = Path("build/tmp/ia/aulas_transito" if TR else "build/tmp/ia/aulas").resolve(); D.mkdir(parents=True, exist_ok=True)
EXE = str(Path(op("--exe", "build/tmp/ia/largada_ml.exe")).resolve()); PISTAS = ["taruma", "guapore", "velopark", "santacruz"]; NX, H1, H2 = 36, 32, 16
b = Path(op("--base", "build/tmp/ia/disputa_melhor.txt")); NUM = b.read_text().split() if b.exists() else []
SOLTO = [x for x in NUM if x.split("=")[0] not in ("trava_m", "trava_t", "antes")] + ["trava_m=0", "trava_t=0", "antes=900"]
def corre(z):
    p, s, x = z
    r = subprocess.run([EXE, f"game/pistas/{p}/{p}.trk", op("--carro", "mc40"), *(("18", "80") if TR else ("20", "75")), str(s), *x], capture_output=True, text=True, timeout=600).stdout
    q = dict(re.findall(r"(\w+) (-?[\d.]+)", r)); return {k: float(v) for k, v in q.items()} if "ritmo" in q else None
def nota(m):
    if not m: return -200
    if TR: return .4 * m["passou"] - .05 * m["preso"] - 4 * m["leves"] - 20 * m["fortes"] - 12 * m["saidas"] - 6 * m["toquecl"]
    return 400 * (m["ritmo"] - .65) + 20 * max(0, .5 - abs(m["vao"] - .2)) + .10 * min(m["lado"], 120) + .10 * min(m["trocas"], 90) + .15 * min(m["largada"], 45) + 2 * min(m["mudou"], 3.5) - 4 * m["leves"] - 20 * m["fortes"] - 12 * m["saidas"]
def resumo(r): r = [m for m in r if m]; return " ".join(f"{k} {sum(m[k] for m in r) / len(r):.3g}" for k in ("ritmo", "vao", "lado", "trocas", "largada", "mudou", "leves", "fortes", "saidas") + (("preso", "passou", "toquecl", "mexeu") if TR else ()))
def le(rede):      # cada corrida inteira fica ou no estudo ou na prova: amostra vizinha nao vaza de uma para a outra
    X, Y, T = [], [], []
    for n, f in enumerate(sorted(glob.glob(str(D / "*.bin")))):
        z = np.fromfile(f, np.float32); z = z[:len(z) // (NX + 2) * (NX + 2)].reshape(-1, NX + 2); z = z[z[:, 0] == rede]; X.append(z[:, 2:]); Y.append(z[:, 1]); T.append(np.full(len(z), n % 7 == 3))
    return np.concatenate(X), np.concatenate(Y), np.concatenate(T)
def ensina(rede, epocas):      # primeiro quanto vale a situacao em si; a rede do jogo aprende so o que a manobra acrescenta. Batida pesa em dobro: e rara e sumia na media
    X, Y, T = le(rede); Y = np.where(Y < -3, 2 * Y + 3, Y); Y = np.clip(Y, -14, 6); S = X.copy(); S[:, 16 if rede == 1 else 24:] = 0
    V, _ = ajusta(S, Y, T, rede, max(8, epocas // 3)); P, ganho = ajusta(X, Y - preve_(V, S), T, rede, epocas)
    w = np.concatenate([np.hstack([P[0], P[1][:, None]]).ravel(), np.hstack([P[2], P[3][:, None]]).ravel(), P[4], P[5] * 0]).astype(np.float32); w.tofile(f"build/tmp/ia/rede{rede}.bin")
    print(f"  rede {rede}: {(~T).sum()} situacoes de estudo, {T.sum()} de prova; a escolha da manobra explica {100 * ganho:.2f}% do que nunca viu", flush=True)
def ajusta(X, Y, T, rede, epocas):
    rs = np.random.default_rng(3); Xt, Yt, Xv, Yv = X[~T], Y[~T], X[T], Y[T]; m = Yt.mean(); f = lambda z: z / (1 + np.abs(z)); g = lambda z: 1 / (1 + np.abs(z)) ** 2
    P = [rs.normal(0, 1 / np.sqrt(NX), (H1, NX)), np.zeros(H1), rs.normal(0, 1 / np.sqrt(H1), (H2, H1)), np.zeros(H2), rs.normal(0, .1, H2), np.zeros(1)]; P = [p.astype(np.float32) for p in P]; M = [np.zeros_like(p) for p in P]; V = [np.zeros_like(p) for p in P]; n = 0
    def preve(X): return f(f(X @ P[0].T + P[1]) @ P[2].T + P[3]) @ P[4] + P[5]
    base = float(np.mean((Yv - m) ** 2)); melhor = (1e9, None); ruim = 0; B = 256 if rede == 1 else 1024
    for e in range(epocas):
        o = rs.permutation(len(Xt)); lr = 2e-3 * .5 * (1 + np.cos(np.pi * e / epocas))
        for k in range(0, len(o) - B + 1, B):
            x, y = Xt[o[k:k + B]], Yt[o[k:k + B]]; z1 = x @ P[0].T + P[1]; h1 = f(z1); z2 = h1 @ P[2].T + P[3]; h2 = f(z2); r = h2 @ P[4] + P[5] - y; r = np.clip(r, -6, 6) / B; d2 = np.outer(r, P[4]) * g(z2); d1 = (d2 @ P[2]) * g(z1)
            G = [d1.T @ x, d1.sum(0), d2.T @ h1, d2.sum(0), h2.T @ r, np.array([r.sum()])]; n += 1
            for q in range(6): M[q] = .9 * M[q] + .1 * G[q]; V[q] = .999 * V[q] + .001 * G[q] ** 2; P[q] = (P[q] - lr * (M[q] / (1 - .9 ** n) / (np.sqrt(V[q] / (1 - .999 ** n)) + 1e-8) + (1e-3 * P[q] if q in (0, 2) else 0))).astype(np.float32)
        ev = float(np.mean((Yv - preve(Xv)) ** 2)); ruim = 0 if ev < melhor[0] - 1e-5 else ruim + 1
        if ev < melhor[0]: melhor = (ev, [p.copy() for p in P])
        if ruim >= 8: break
    P = melhor[1]; return P, 1 - melhor[0] / base
def preve_(P, X): f = lambda z: z / (1 + np.abs(z)); return f(f(X @ P[0].T + P[1]) @ P[2].T + P[3]) @ P[4] + P[5]
def transito():
    from time import time
    B = ["trava_m=0", "trava_t=0", "antes=900", "camp=2"]; W = f"redet={Path('build/tmp/ia/rede2.bin').resolve()}"
    with ThreadPoolExecutor(PAR) as ex:
        for g in range(ROD):
            t0 = time(); z = []
            for s in range(SEM):
                for p in PISTAS: sem = 4000 + 100 * g + s; z.append((p, sem, B + ["trafego=3.5", f"grava={D / f'r{g}_{p}_{sem}.bin'}"] + ([f"ruidot={2 + s % 3 * 2}"] if g == 0 else [W, f"kt={4 + s % 3 * 4}", f"ruidot={1 + s % 3}"])))
            r = list(ex.map(corre, z)); print(f"transito {g}: {sum(map(nota, r)) / len(r):.1f} | {resumo(r)} | {time() - t0:.0f} s", flush=True); ensina(2, 40)
        C = {"sem rede": B, "sem rede, olha 3.5": B + ["trafego=3.5"]}; C.update({f"rede kt={k}": B + ["trafego=3.5", W, f"kt={k}"] for k in (4, 8, 14)}); z = [(p, s, x) for x in C.values() for s in range(801, 805) for p in PISTAS]; r = list(ex.map(corre, z))
    for i, nome in enumerate(C): q = r[i * 16:(i + 1) * 16]; print(f"PROVA {nome}: {sum(map(nota, q)) / 16:.1f} | {resumo(q)}", flush=True)
def main():
    from time import time
    R = [f"rede={Path('build/tmp/ia/rede0.bin').resolve()}", f"reded={Path('build/tmp/ia/rede1.bin').resolve()}"]
    with ThreadPoolExecutor(PAR) as ex:
        for g in range(ROD):
            t0 = time(); z = []
            for s in range(SEM):
                for p in PISTAS:
                    sem = 2000 + 100 * g + s; x = SOLTO + [f"grava={D / f'r{g}_{p}_{sem}.bin'}"] + ([f"ruido={2 + s % 3 * 2}", "ruidod=1"] if g == 0 else R + [f"k={4 + s % 3 * 4}", f"kd={3 + s % 2 * 3}", f"ruido={1 + s % 3}", "ruidod=.6"]); z.append((p, sem, x))
            r = list(ex.map(corre, z)); print(f"rodada {g}: {sum(map(nota, r)) / len(r):.1f} | {resumo(r)} | {time() - t0:.0f} s", flush=True); ensina(0, 40); ensina(1, 60)
        if not ROD: ensina(0, 30); ensina(1, 40)
        W = lambda k, kd: R + [f"k={k}", f"kd={kd}"]; C = {"HOJE": [], "solto": SOLTO, "hoje + ataque 2": W(2, 0), "hoje + ataque 5": W(5, 0), "hoje + defesa 5": W(0, 5), "solto + ataque 5": SOLTO + W(5, 0)}
        z = [(p, s, x) for x in C.values() for s in range(501, 509) for p in PISTAS]; r = list(ex.map(corre, z))
    for i, nome in enumerate(C): q = r[i * 32:(i + 1) * 32]; print(f"PROVA {nome}: {sum(map(nota, q)) / 32:.1f} | {resumo(q)}", flush=True)
transito() if TR else main()
