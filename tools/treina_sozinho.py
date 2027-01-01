"""Treino longo da disputa, sem ninguem olhando. Uso: treina_sozinho.py <HH:MM de parar>. Para antes: criar build/tmp/ia/PARA.
Cada ciclo: corre experimentando, refaz as redes, testa candidatos contra o campeao e so troca se ganhar um duelo em sorteios novos sem bater mais. De 4 em 4 ciclos, transito multiclasse.
Espera sozinho enquanto o jogo estiver aberto. No fim, prova em sorteios que nada disto viu. Estado: build/tmp/ia/campeao.json; diario: build/tmp/ia/sozinho.log"""
import json, random, shutil, sys, time, traceback
ALVO = sys.argv[1]; sys.argv = ["x", "1", "--exe", "build/tmp/ia/largada_tr.exe", "--paralelo", "14"]
exec(open("tools/ensina_disputa.py", encoding="utf-8").read().replace("\ntransito() if TR else main()\n", "\n"))
corre_ = corre
def corre(z):
    try: return corre_(z)
    except Exception as e: print("corrida perdida:", str(e)[-120:], flush=True); return None
IA = Path("build/tmp/ia").resolve(); DD, DT = IA / "aulas", IA / "aulas_transito"; rnd = random.Random(time.time()); ROTINA = 0x4000
h, m = map(int, ALVO.split(":")); q = time.localtime(); FIM = time.mktime((q.tm_year, q.tm_mon, q.tm_mday, h, m, 0, 0, 0, -1)); PROVA = 17 * 60
SO = {"taruma": .711, "guapore": .734, "velopark": .737, "santacruz": .767}      # ritmo do carro quase sozinho no mesmo teste (01/01/2027)
ANTES_ = {"trava_m": (900, 0, 900), "trava_t": (45, 0, 45), "manda_t": (8, 2, 12), "cede_t": (6, 1, 10), "ganho": (7, 2, 14), "ganho_g": (8, 2, 16), "custo": (1, .4, 2), "folga": (.25, .15, .6), "cauda": (.10, .03, .16), "vira": (.8, .8, 2.6), "empurra_t": (25, 5, 30), "alcance": (6, 3, 14), "segura": (5, 1, 7), "antes": (110, 110, 900), "k": (5, 0, 14), "kd": (0, 0, 10)}
def nota100(p, m):      # 30 limpeza, 25 ritmo, 25 disputa, 20 largada. Marcas escolhidas antes de medir; nao mexer nelas para a nota subir
    if not m: return 0
    u = lambda z: min(1., max(0., z)); return 30 * u(1 - (15 * m["fortes"] + 8 * m["saidas"] + 3 * m["leves"]) / 30) + 25 * u((m["ritmo"] / SO[p] - .80) / .17) + 10 * u(m["lado"] / 120) + 8 * u((m["trocas"] - m["largada"]) / 60) + 7 * u(1 - abs(m["vao"] - .25) / .5) + 12 * u(m["largada"] / 45) + 8 * u(m["mudou"] / 3.5)
def nota_t(p, m):      # transito: 50 limpeza, 50 passar e nao ficar preso
    if not m: return 0
    u = lambda z: min(1., max(0., z)); return 50 * u(1 - (15 * m["fortes"] + 8 * m["saidas"] + 3 * m["leves"] + 4 * m["toquecl"]) / 40) + 30 * u(m["passou"] / 70) + 20 * u((600 - m["preso"]) / 400)
def diz(*a):
    print(time.strftime("%H:%M"), *a, flush=True)
def espera():
    while "EckertSim.exe" in subprocess.run(["tasklist", "/FI", "IMAGENAME eq EckertSim.exe"], capture_output=True, text=True, errors="ignore").stdout and time.time() < FIM: time.sleep(60)
def roda(ex, z, tr):      # z: (pista, semente, argumentos)
    global TR
    espera(); TR = tr; return list(ex.map(corre, z))
def args(c): return [f"{k}={v:.4g}" for k, v in c["n"].items()] + ([f"rede={c['r0']}", f"reded={c['r1']}"] if c.get("r0") else [])
def args_t(c): return ["trava_m=0", "trava_t=0", "antes=900", "camp=2", f"trafego={c['trafego']:.3g}", f"kt={c['kt']:.3g}"] + ([f"redet={c['r2']}"] if c.get("r2") else [])
def compara(ex, cs, sem, tr):
    f, n = (args_t, nota_t) if tr else (args, nota100); z = [(p, s, f(c)) for c in cs for s in sem for p in PISTAS]; r = roda(ex, z, tr); k = len(sem) * 4
    return [([n(z[j][0], r[j]) for j in range(i * k, i * k + k)], r[i * k:i * k + k]) for i in range(len(cs))]
med = lambda v: sum(v) / len(v); fortes = lambda r: sum(m["fortes"] if m else 9 for m in r); conta = lambda r: " ".join(f"{k} {sum(m[k] for m in r if m) / len(r):.3g}" for k in ("ritmo", "vao", "lado", "trocas", "largada", "mudou", "leves", "fortes", "saidas"))
def duelo(ex, a, b, tr):      # a: campeao, b: candidato; 48 corridas pareadas de cada
    s0 = rnd.randrange(100000, 900000); (na, ra), (nb, rb) = compara(ex, [a, b], range(s0, s0 + 12), tr); d = [y - x for x, y in zip(na, nb)]; e = (sum((x - med(d)) ** 2 for x in d) / (len(d) - 1)) ** .5 / len(d) ** .5
    ok = med(d) > 1.3 * e and fortes(rb) <= fortes(ra); diz(f"  duelo: campeao {med(na):.1f}, candidato {med(nb):.1f}, diferenca {med(d):+.1f} (erro {e:.1f}), fortes {fortes(ra):.0f} x {fortes(rb):.0f}: {'TROCA' if ok else 'fica'}"); return ok, med(nb if ok else na)
def aula(ex, c, tr, ciclo):
    global D
    D = DT if tr else DD; x = []
    for s in range(12 if tr else 14):
        for p in PISTAS:
            b = dict(c)
            if not tr: b["n"] = {k: min(hi, max(lo, c["n"][k] + rnd.gauss(0, .12) * (hi - lo))) for k, (_, lo, hi) in ANTES_.items()}
            if not tr and s % 2: b["n"].update(trava_m=0, trava_t=0, antes=900)
            x.append((p, 20000 + ciclo * 100 + s, (args_t(b) + [f"ruidot={1 + s % 3}"] if tr else args(b) + [f"ruido={1 + s % 3}", "ruidod=.6"]) + [f"grava={D / f'z{ciclo:03d}_{p}_{s}.bin'}"]))
    roda(ex, x, tr); fs = sorted(D.glob("*.bin"), key=lambda f: f.stat().st_mtime); [f.unlink() for f in fs[:max(0, len(fs) - 900)]]      # so as aulas mais novas; sao arquivos deste treino
    for r in ((2,) if tr else (0, 1)): ensina(r, 18 if r != 1 else 40); shutil.copy(IA / f"rede{r}.bin", IA / f"cand/rede{r}_{ciclo:03d}.bin")
def treina():
    (IA / "cand").mkdir(exist_ok=True); E = IA / "campeao.json"
    if E.exists(): C, T = json.loads(E.read_text()).values()
    else:
        for r in (0, 1, 2): shutil.copy(IA / f"rede{r}.bin", IA / f"cand/rede{r}_ini.bin")
        C = {"n": {k: v[0] for k, v in ANTES_.items()}, "r0": str(IA / "cand/rede0_ini.bin"), "r1": str(IA / "cand/rede1_ini.bin")}; T = {"kt": 0, "trafego": 2.2}
    ciclo = 0
    with ThreadPoolExecutor(PAR) as ex:
        while time.time() < FIM - PROVA - 14 * 60 and not (IA / "PARA").exists():
            try:
                tr = ciclo % 4 == 3; c = T if tr else C; aula(ex, c, tr, ciclo); cs = [c]
                if tr: r2 = str(IA / f"cand/rede2_{ciclo:03d}.bin"); cs += [{"kt": k, "trafego": min(6, max(1.5, c["trafego"] + rnd.gauss(0, .8))), "r2": r2} for k in (3, 6, 10)] + [dict(c, trafego=min(6, max(1.5, c["trafego"] + rnd.gauss(0, 1.2))))]
                else:
                    nova = {"r0": str(IA / f"cand/rede0_{ciclo:03d}.bin"), "r1": str(IA / f"cand/rede1_{ciclo:03d}.bin")}; cs.append(dict(c, **nova))
                    for i in range(5): cs.append({**(nova if i % 2 else {"r0": c["r0"], "r1": c["r1"]}), "n": {k: min(hi, max(lo, c["n"][k] + rnd.gauss(0, .10 if i < 3 else .25) * (hi - lo))) if rnd.random() < .5 else c["n"][k] for k, (_, lo, hi) in ANTES_.items()}})
                s0 = rnd.randrange(100000, 900000); R_ = compara(ex, cs, range(s0, s0 + 5), tr); o = max(range(len(cs)), key=lambda i: med(R_[i][0])); diz(f"ciclo {ciclo} {'transito' if tr else 'disputa'}: campeao {med(R_[0][0]):.1f}, melhor candidato {med(R_[o][0]):.1f} | {conta(R_[o][1])}")
                if o and duelo(ex, c, cs[o], tr)[0]:
                    if tr: T = cs[o]
                    else: C = cs[o]
                    E.write_text(json.dumps({"disputa": C, "transito": T}, indent=1))
            except Exception: traceback.print_exc(); sys.stderr.flush(); time.sleep(20)      # um ciclo ruim nao derruba a tarde
            ciclo += 1
        H = {"n": {k: (0 if k in ("k", "kd") else v[0]) for k, v in ANTES_.items()}}; diz("PROVA FINAL, sorteios nunca vistos")
        for nome, a, b, tr in (("disputa", H, C, False), ("transito", {"kt": 0, "trafego": 2.2}, T, True)):
            (na, ra), (nb, rb) = compara(ex, [a, b], range(7001, 7013), tr); diz(f"{nome} HOJE {med(na):.1f} | {conta(ra)}"); diz(f"{nome} CAMPEAO {med(nb):.1f} | {conta(rb)}")
        espera(); TR_ = [("stpete", s, args(c)) for c in (H, C) for s in range(7001, 7008)]; r = roda(ex, TR_, False); diz("St. Pete HOJE |", conta(r[:7])); diz("St. Pete CAMPEAO |", conta(r[7:])); diz("numeros:", json.dumps({"disputa": C, "transito": T})); diz("FIM")
if __name__ == "__main__":
    import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.c_void_p(-1), ROTINA); treina()      # prioridade abaixo do normal: o PC continua usavel, e as corridas herdam
