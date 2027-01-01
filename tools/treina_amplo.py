"""Busca ampla: 28 pilotos bem diferentes por geracao, e a proxima nasce da mistura dos melhores. Uso: treina_amplo.py <HH:MM de parar>. Parar antes: criar build/tmp/ia/PARA.
Mexe em quando atacar, como a manobra e feita e quanto cada rede pesa. De 5 em 5 geracoes o centro duela com o campeao em sorteios novos. Diario: build/tmp/ia/amplo.log; estado: build/tmp/ia/amplo.json"""
import math, sys
HORA = sys.argv[1]; _f = open("tools/treina_foco.py", encoding="utf-8").read(); exec(_f[:_f.index("def treina():")].replace("largada_f.exe", "largada_a.exe"))
N_.update({"freia": (.77, .62, .95), "cola": (.025, .005, .06), "cola_frio": (.05, 0, .12), "passa": (.010, 0, .045), "vacuo": (.012, 0, .04), "teto": (1.025, 1.0, 1.055), "lado_r": (1.7, 1.1, 3.4), "lado_c": (2.8, 1.8, 5), "fora": (.02, .004, .035), "respiro": (.25, .05, .45), "dono": (.33, .05, .7)})
DOSE = {"k": (0, 0, 14), "kd": (0, 0, 12), "kl": (0, 0, 9)}; EIXO = {**N_, **DOSE}; NOM = list(EIXO); R_ = {str(r): str(max((IA / "cand").glob(f"f{r}_[0-9]*.bin"))) for r in (0, 1, 3)}
def faz(u): v = {k: EIXO[k][1] + min(1, max(0, x)) * (EIXO[k][2] - EIXO[k][1]) for k, x in zip(NOM, u)}; return {"n": {k: v[k] for k in N_}, "r": R_, "k": {k: v[k] for k in DOSE}}
def treina():
    E = IA / "amplo.json"; hoje = [(a - b) / (c - b) for a, b, c in EIXO.values()]; U = json.loads(E.read_text())["u"] if E.exists() else hoje; c = list(U); sg = [.28] * len(NOM); g = 0; trocas = 0; P, Q = 28, 7; W = [math.log(Q + .5) - math.log(i + 1) for i in range(Q)]; W = [w / sum(W) for w in W]
    with ThreadPoolExecutor(PAR) as ex:
        while time.time() < FIM - PROVA - 11 * 60 and not (IA / "PARA").exists():
            try:
                pop = [c, U] + [[min(1, max(0, rnd.random() if rnd.random() < .06 else x + rnd.gauss(0, s))) if rnd.random() < .6 else x for x, s in zip(c, sg)] for _ in range(P - 2)]; s0 = rnd.randrange(100000, 900000); r = sozinho(ex, [faz(u) for u in pop], range(s0, s0 + 1)); nt = [n100(x) for x in r]; o = sorted(range(P), key=lambda i: -nt[i])[:Q]
                novo = [sum(w * pop[i][d] for w, i in zip(W, o)) for d in range(len(NOM))]; sg = [min(.35, max(.07, .8 * s + .2 * 1.35 * (sum(w * (pop[i][d] - c[d]) ** 2 for w, i in zip(W, o)) ** .5))) for d, s in enumerate(sg)]; c = [.3 * a + .7 * b for a, b in zip(c, novo)]; diz(f"geracao {g}: centro {nt[0]:.1f}, campeao {nt[1]:.1f}, media {med(nt):.1f}, melhor {max(nt):.1f} | {resumo_(r[o[0]])}"); g += 1
                if g % 5 == 0:
                    s0 = rnd.randrange(100000, 900000); ra, rb = sozinho(ex, [faz(U), faz(c)], range(s0, s0 + 12)); d = [nota100(PISTAS[i % 4], y) - nota100(PISTAS[i % 4], x) for i, (x, y) in enumerate(zip(ra, rb))]; fo = lambda r: sum(x["fortes"] if x else 1 for x in r); (gg, fb, fa), = frente(ex, faz(U), [faz(c)], range(s0 + 20, s0 + 24), 75)
                    ok = med(d) > 1.5 * erro(d) and fo(rb) <= fo(ra) + 1 and med(gg) > -2 * erro(gg) - .05; trocas += ok; diz(f"  duelo: nota {n100(ra):.1f} -> {n100(rb):.1f} ({med(d):+.1f}, erro {erro(d):.1f}), fortes {fo(ra):.0f} -> {fo(rb):.0f}, frente a frente {med(gg):+.2f} lugar: {'TROCA' if ok else 'fica'}")
                    if ok: U = list(c); E.write_text(json.dumps({"u": U, "campeao": faz(U)}, indent=1))
            except Exception: traceback.print_exc(); sys.stderr.flush(); time.sleep(20)
        H = faz(hoje); C = faz(U); diz("PROVA FINAL, sorteios nunca vistos. Trocas:", trocas); ra, rb = sozinho(ex, [H, C], range(7001, 7013)); diz(f"HOJE {n100(ra):.1f} | {resumo_(ra)}"); diz(f"CAMPEAO {n100(rb):.1f} | {resumo_(rb)}")
        (gg, fb, fa), = frente(ex, H, [C], range(7101, 7109), 75); diz(f"FRENTE A FRENTE campeao x hoje: {med(gg):+.2f} lugar por carro (erro {erro(gg):.2f}), batidas {fb:.0f} x {fa:.0f}"); ra, rb = sozinho(ex, [H, C], range(7001, 7008), 75, ["stpete"]); diz("St. Pete HOJE |", resumo_(ra)); diz("St. Pete CAMPEAO |", resumo_(rb)); diz("campeao:", json.dumps(C["n"]), json.dumps(C["k"])); diz("FIM")
if __name__ == "__main__":
    import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.c_void_p(-1), 0x4000); treina()
