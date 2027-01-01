"""Treina a largada e a disputa: corre provas curtas nas 4 pistas do RS e procura os numeros de manha.h com a melhor nota.
Uso: treina_disputa.py <minutos> [--carro mc40] [--paralelo 9] [--de nome=valor,...]. Grava build/tmp/ia/disputa_melhor.txt; passar para manha.h e decisao de quem le o resultado."""
import random, re, subprocess, sys, time
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
a = sys.argv[1:]; op = lambda n, d: a[a.index(n) + 1] if n in a else d
MIN, CARRO, PAR = float(a[0]), op("--carro", "mc40"), int(op("--paralelo", "9"))
EXE = str(Path("build/tmp/ia/largada_td1.exe").resolve())
PISTAS = ["taruma", "guapore", "velopark", "santacruz"]
# nome: (hoje, menor, maior)
FAIXA = {"trava_m": (900, 0, 900), "trava_t": (45, 0, 45), "manda_t": (8, 2, 12), "cede_t": (6, 1, 10), "ganho": (7, 2, 14), "ganho_g": (8, 2, 16), "custo": (1, .4, 2), "folga": (.25, .15, .6),
         "cauda": (.10, .03, .16), "vira": (.8, .8, 2.6), "empurra_t": (25, 5, 30), "alcance": (6, 3, 14), "segura": (5, 1, 7), "antes": (110, 110, 900)}
def corre(z):
    p, s, x = z
    r = subprocess.run([EXE, f"game/pistas/{p}/{p}.trk", CARRO, "20", "75", str(s), *[f"{k}={v:.4g}" for k, v in x.items()]], capture_output=True, text=True, timeout=300).stdout
    q = dict(re.findall(r"(\w+) (-?[\d.]+)", r)); return {k: float(v) for k, v in q.items()} if "ritmo" in q else None
def nota(m):
    if not m: return -200
    return 400 * (m["ritmo"] - .65) + 20 * max(0, .5 - abs(m["vao"] - .2)) + .10 * min(m["lado"], 120) + .10 * min(m["trocas"], 90) + .15 * min(m["largada"], 45) + 2 * min(m["mudou"], 3.5) - 4 * m["leves"] - 20 * m["fortes"] - 12 * m["saidas"]
def avalia(ex, xs, sem):
    t = [(p, s, x) for x in xs for s in sem for p in PISTAS]; r = list(ex.map(corre, t)); k = len(sem) * 4; return [r[i * k:(i + 1) * k] for i in range(len(xs))]
media = lambda r: sum(map(nota, r)) / len(r)
def resumo(r): r = [m for m in r if m]; return " ".join(f"{k} {sum(m[k] for m in r) / len(r):.3g}" for k in ("ritmo", "vao", "lado", "trocas", "largada", "mudou", "leves", "fortes", "saidas"))
def main():
    rnd = random.Random(7); hoje = {k: v[0] for k, v in FAIXA.items()}; centro = dict(hoje); sig = .30
    for q in filter(None, op("--de", "").split(",")): k, v = q.split("="); centro[k] = float(v)
    fim = time.time() + MIN * 60; melhores = []; g = 0
    with ThreadPoolExecutor(PAR) as ex:
        while time.time() < fim:
            xs = [dict(centro)] + [{k: min(hi, max(lo, centro[k] + rnd.gauss(0, sig) * (hi - lo))) if rnd.random() < .6 else centro[k] for k, (_, lo, hi) in FAIXA.items()} for _ in range(8)]
            rs = avalia(ex, xs, [1000 + 2 * g, 1001 + 2 * g]); o = sorted(range(len(xs)), key=lambda i: -media(rs[i])); melhores.append((xs[o[0]], media(rs[o[0]])))
            elite = [xs[i] for i in o[:3]]; centro = {k: .35 * centro[k] + .65 * (.5 * elite[0][k] + .3 * elite[1][k] + .2 * elite[2][k]) for k in FAIXA}; sig = max(.08, sig * .88); g += 1
            print(f"volta {g}: centro {media(rs[0]):.1f} melhor {media(rs[o[0]]):.1f} | {resumo(rs[o[0]])}", flush=True)
        prova = list(range(501, 506)); xs = [hoje, centro] + [x for x, _ in melhores[-2:]]; rs = avalia(ex, xs, prova)      # sorteios que o treino nunca viu
    for nome, x, r in zip(("HOJE", "centro", "penult", "ultimo"), xs, rs): print(f"PROVA {nome} {media(r):.1f} | {resumo(r)}\n   " + " ".join(f"{k}={v:.3g}" for k, v in x.items()), flush=True)
    i = max(range(len(xs)), key=lambda i: media(rs[i])); open("build/tmp/ia/disputa_melhor.txt", "w").write(" ".join(f"{k}={v:.4g}" for k, v in xs[i].items()))
main()
