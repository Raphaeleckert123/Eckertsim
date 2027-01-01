"""Busca ampla com as regras do Raphael (01/01/2027) dentro da nota: andar na linha ideal, nao frear em ponto de plena aceleracao, e no multiclasse passar o retardatario em plena aceleracao, com ele na linha normal.
Uso: treina_regras.py <HH:MM de parar>. Parar antes: criar build/tmp/ia/PARA. Parte do campeao de amplo.json e grava em regras.json; diario: build/tmp/ia/amplo.log"""
import sys
_a = open("tools/treina_amplo.py", encoding="utf-8").read(); exec(_a[:_a.index("def faz(u)")])
N_["trafego"] = (2.2, 1.5, 5); N_["espera"] = (1.5, 0, 6); DOSE["kt"] = (0, 0, 12); REDE[2] = "redet"; EIXO = {**N_, **DOSE}; NOM = list(EIXO); R_["2"] = str(IA / "rede2.bin")
exec(_a[_a.index("def faz(u)"):_a.index("\ndef treina():")])
def args(c, b=""): return [f"{b}{k}={v:.4g}" for k, v in c["n"].items()] + [f"{b}{REDE[int(r)]}={a}" for r, a in c["r"].items()] + [f"{b}{k}={v:.3g}" for k, v in c["k"].items()]
u_ = lambda z: min(1., max(0., z))      # um carro sozinho freia 0,0 s por minuto em plena aceleracao e anda a 0,3-0,5 m da linha; com 20 carros eram 3,5-4,8 s e 1,0-1,4 m. Marcas escolhidas antes de treinar, como as da nota100: nao mexer nelas para a nota subir
# 01/01 a noite (pedido: buscar a ultrapassagem em vez de frear): frear em plena aceleracao pesa mais; no multiclasse a marca de 6 s zerava em toda corrida e nao ensinava nada, foi para 9. A nota100 continua a mesma
def regra(m): return 30 * u_(1.7 - m["longe"]) + 70 * u_(1 - m["cedo"] / 5) if m else 0
def multi(m): return 40 * u_(1 - (15 * m["fortes"] + 8 * m["saidas"] + 3 * m["leves"] + 4 * m["toquecl"]) / 40) + 15 * u_((m["plena"] / max(1, m["passou"]) - .6) / .35) + 15 * u_(m["passou"] / 150) + 5 * u_((950 - m["preso"]) / 400) + 25 * u_(1 - m["cedo"] / 9) if m else 0
def varias(ex, cs, sem, pistas, dur=100): z = [(p, s, dur, args(c) + ["camp=2"]) for c in cs for s in sem for p in pistas]; r = roda(ex, z); n = len(sem) * len(pistas); return [r[i * n:(i + 1) * n] for i in range(len(cs))]
def notas(r, t): return [.5 * nota100(PISTAS[i % 4], x) + .2 * regra(x) for i, x in enumerate(r)], [.3 * multi(x) for x in t]
def total(r, t): a, b = notas(r, t); return med(a) + med(b)
def conta(r, t): v = [x for x in r if x]; w = [x for x in t if x]; k = lambda l, n: med([x[n] for x in l]); return f"n100 {n100(r):.1f} linha {k(v, 'longe'):.2f} cedo {k(v, 'cedo'):.2f} | multi: plena {100 * k(w, 'plena') / max(1, k(w, 'passou')):.0f}% passou {k(w, 'passou'):.0f} preso {k(w, 'preso'):.0f} mexeu {k(w, 'mexeu'):.1f} fortes {k(w, 'fortes'):.2f} cedo {k(w, 'cedo'):.2f}"
fo = lambda r: sum(x["fortes"] if x else 1 for x in r)
def treina():
    E = IA / "regras.json"; hoje = [(a - b) / (c - b) for a, b, c in EIXO.values()]; A = json.loads((IA / "amplo.json").read_text())["campeao"]; A = [(({**A["n"], **A["k"]}).get(k, EIXO[k][0]) - EIXO[k][1]) / (EIXO[k][2] - EIXO[k][1]) for k in NOM]; U = json.loads(E.read_text())["u"] if E.exists() else A; c = list(U); c[NOM.index("trafego")] = .6; sg = [.25] * len(NOM); g = 0; trocas = 0; P, Q = 18, 6; W = [math.log(Q + .5) - math.log(i + 1) for i in range(Q)]; W = [w / sum(W) for w in W]
    with ThreadPoolExecutor(PAR) as ex:
        while time.time() < FIM - PROVA - 10 * 60 and not (IA / "PARA").exists():
            try:
                pop = [c, U] + [[min(1, max(0, rnd.random() if rnd.random() < .06 else x + rnd.gauss(0, s))) if rnd.random() < .6 else x for x, s in zip(c, sg)] for _ in range(P - 2)]; s0 = rnd.randrange(100000, 900000); K = [faz(u) for u in pop]; r = sozinho(ex, K, range(s0, s0 + 1)); t = varias(ex, K, [s0], PISTAS[g % 2::2]); nt = [total(x, y) for x, y in zip(r, t)]; o = sorted(range(P), key=lambda i: -nt[i])[:Q]
                novo = [sum(w * pop[i][d] for w, i in zip(W, o)) for d in range(len(NOM))]; sg = [min(.35, max(.07, .8 * s + .2 * 1.35 * (sum(w * (pop[i][d] - c[d]) ** 2 for w, i in zip(W, o)) ** .5))) for d, s in enumerate(sg)]; c = [.3 * a + .7 * b for a, b in zip(c, novo)]; diz(f"geracao {g}: centro {nt[0]:.1f}, campeao {nt[1]:.1f}, media {med(nt):.1f}, melhor {max(nt):.1f} | {conta(r[o[0]], t[o[0]])}"); g += 1
                if g % 5 == 0:
                    s0 = rnd.randrange(100000, 900000); K = [faz(U), faz(c)]; ra, rb = sozinho(ex, K, range(s0, s0 + 9)); ta, tb = varias(ex, K, range(s0 + 40, s0 + 45), PISTAS); (a1, a2), (b1, b2) = notas(ra, ta), notas(rb, tb); d1 = [y - x for x, y in zip(a1, b1)]; d2 = [y - x for x, y in zip(a2, b2)]; ga = med(d1) + med(d2); er = (erro(d1) ** 2 + erro(d2) ** 2) ** .5; (gg, fb, fa), = frente(ex, K[0], [K[1]], range(s0 + 20, s0 + 24), 75)
                    fa_, fb_ = fo(ra) + fo(ta), fo(rb) + fo(tb); ok = ga > 1.5 * er and fb_ <= fa_ + 1 and n100(rb) > n100(ra) - 1.5 and med(gg) > -2 * erro(gg) - .05; trocas += ok; diz(f"  duelo: nota {total(ra, ta):.1f} -> {total(rb, tb):.1f} ({ga:+.1f}, erro {er:.1f}), fortes {fa_:.0f} -> {fb_:.0f}, frente a frente {med(gg):+.2f} lugar: {'TROCA' if ok else 'fica'}"); diz("    antes ", conta(ra, ta)); diz("    depois", conta(rb, tb))
                    if ok: U = list(c); E.write_text(json.dumps({"u": U, "campeao": faz(U)}, indent=1))
            except Exception: traceback.print_exc(); sys.stderr.flush(); time.sleep(20)
        K = [faz(hoje), faz(A), faz(U)]; diz("PROVA FINAL, sorteios nunca vistos. Trocas:", trocas); R = sozinho(ex, K, range(7001, 7010)); T = varias(ex, K, range(7001, 7006), PISTAS)
        for nm, r, t in zip(("HOJE", "AMPLO", "CAMPEAO"), R, T): diz(f"{nm} {total(r, t):.1f} | {conta(r, t)} | {resumo_(r)}")
        (gg, fb, fa), = frente(ex, K[0], [K[2]], range(7101, 7107), 75); diz(f"FRENTE A FRENTE campeao x hoje: {med(gg):+.2f} lugar por carro (erro {erro(gg):.2f}), batidas {fb:.0f} x {fa:.0f}"); ra, rb = sozinho(ex, [K[0], K[2]], range(7001, 7006), 75, ["stpete"]); diz("St. Pete HOJE |", resumo_(ra)); diz("St. Pete CAMPEAO |", resumo_(rb)); diz("campeao:", json.dumps(K[2]["n"]), json.dumps(K[2]["k"])); diz("FIM")
if __name__ == "__main__":
    import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.c_void_p(-1), 0x4000); treina()
