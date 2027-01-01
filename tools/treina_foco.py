"""Treino longo com foco: disputa, defesa e largada, cada uma com aula, candidato e duelo proprios. Uso: treina_foco.py <HH:MM de parar>. Parar antes: criar build/tmp/ia/PARA.
O duelo poe metade do grid com o cerebro novo e metade com o campeao NA MESMA corrida, e depois troca os lados: so entra quem ganha lugares do outro sem bater mais. Diario: build/tmp/ia/foco.log; estado: build/tmp/ia/foco.json"""
import json, random, sys, time, traceback
ALVO = sys.argv[1]; sys.argv = ["x", "1", "--exe", "build/tmp/ia/largada_f.exe", "--paralelo", "14"]
import re as _re
_s = open("tools/treina_sozinho.py", encoding="utf-8").read(); exec(open("tools/ensina_disputa.py", encoding="utf-8").read().replace("\ntransito() if TR else main()\n", "\n"))
i_ = _s.index("SO = {"); j_ = _s.index("def nota_t("); exec(_s[i_:j_]); IA = Path("build/tmp/ia").resolve(); rnd = random.Random(time.time()); D = IA / "aulas_foco"; D.mkdir(exist_ok=True); (IA / "cand").mkdir(exist_ok=True)
h, m = map(int, ALVO.split(":")); q = time.localtime(); FIM = time.mktime((q.tm_year, q.tm_mon, q.tm_mday, h, m, 0, 0, 0, -1)); PROVA = 16 * 60
# cada parte: numeros que ela pode mexer, rede dela, dose da rede e quanto dura a corrida
N_ = {k: v for k, v in ANTES_.items() if k not in ("k", "kd")}
PARTE = {"largada": (("trava_m", "trava_t", "manda_t", "cede_t", "vira", "segura", "antes"), 3, "kl", 35), "disputa": (("ganho", "ganho_g", "custo", "folga", "cauda", "empurra_t", "alcance"), 0, "k", 75), "defesa": ((), 1, "kd", 90)}
REDE = {0: "rede", 1: "reded", 3: "redel"}
def corre(z):
    p, s, dur, x = z
    try:
        r = subprocess.run([EXE, f"game/pistas/{p}/{p}.trk", "mc40", "20", str(dur), str(s), *x], capture_output=True, text=True, timeout=400).stdout; q = dict(re.findall(r"(\w+) (-?[\d.]+)", r)); return {k: float(v) for k, v in q.items()} if "ganha" in q else None
    except Exception as e: print("corrida perdida:", str(e)[-120:], flush=True); return None
def args(c, b=""):
    a = [f"{b}{k}={v:.4g}" for k, v in c["n"].items()]
    for r in (0, 1, 3):
        if c["r"].get(str(r)): a += [f"{b}{REDE[r]}={c['r'][str(r)]}"]
    return a + [f"{b}{k}={v:.3g}" for k, v in c["k"].items()]
def diz(*a): print(time.strftime("%H:%M"), *a, flush=True)
def espera():
    while "EckertSim.exe" in subprocess.run(["tasklist", "/FI", "IMAGENAME eq EckertSim.exe"], capture_output=True, text=True, errors="ignore").stdout and time.time() < FIM: time.sleep(60)
def roda(ex, z): espera(); return list(ex.map(corre, z))
med = lambda v: sum(v) / max(1, len(v)); copia = lambda c: json.loads(json.dumps(c))
def erro(v): a = med(v); return (sum((x - a) ** 2 for x in v) / max(1, len(v) - 1)) ** .5 / max(1, len(v)) ** .5
def frente(ex, c, cs, sem, dur):      # cada candidato contra o campeao na mesma corrida, dos dois lados do grid; devolve por candidato: lugares ganhos (media do par), batidas dele e do campeao
    z = [(p, s, dur, args(c) + args(k, "B.") + [f"dois={l}"]) for k in cs for s in sem for p in PISTAS for l in (0, 1)]; r = roda(ex, z); n = len(sem) * 8; sai = []
    for i in range(len(cs)):
        q = r[i * n:(i + 1) * n]; par = [(q[j]["ganha"] + q[j + 1]["ganha"]) / 2 for j in range(0, n, 2) if q[j] and q[j + 1]]; sai.append((par, sum(x["fortesb"] for x in q if x), sum(x["fortes"] - x["fortesb"] for x in q if x)))
    return sai
def sozinho(ex, cs, sem, dur=75, pistas=None):      # corrida toda com um cerebro so: a nota de 0 a 100 e a defesa
    pp = pistas or PISTAS; z = [(p, s, dur, args(c)) for c in cs for s in sem for p in pp]; r = roda(ex, z); n = len(sem) * len(pp); return [r[i * n:(i + 1) * n] for i in range(len(cs))]
def resumo_(r):
    v = [x for x in r if x]; return " ".join(f"{k} {med([x[k] for x in v]):.3g}" for k in ("ritmo", "vao", "lado", "trocas", "largada", "mudou", "leves", "fortes", "saidas")) + f" segura {100 * sum(x['segurou'] for x in v) / max(1, sum(x['atacado'] for x in v)):.0f}%"
n100 = lambda r: med([nota100(PISTAS[i % 4], x) for i, x in enumerate(r)])
def aula(ex, c, parte, ciclo):
    nomes, rede, dose, dur = PARTE[parte]; x = []
    for s in range(24 if parte == "largada" else 14):
        for p in PISTAS:
            b = copia(c); [b["n"].__setitem__(k, min(N_[k][2], max(N_[k][1], b["n"][k] + rnd.gauss(0, .12) * (N_[k][2] - N_[k][1])))) for k in nomes]
            if parte == "largada": b["n"].update(trava_m=0, trava_t=0, antes=rnd.choice([400, 650, 900]))
            x.append((p, 30000 + ciclo * 100 + s, dur, args(b) + [{"largada": f"ruidol={1.5 + s % 3}", "disputa": f"ruido={1 + s % 3}", "defesa": f"ruidod={.6 + .5 * (s % 3)}"}[parte], f"grava={D / f'{parte}{ciclo:03d}_{p}_{s}.bin'}"]))
    roda(ex, x); fs = sorted(D.glob("*.bin"), key=lambda f: f.stat().st_mtime); [f.unlink() for f in fs[:max(0, len(fs) - 1100)]]; ensina(rede, 50 if rede == 1 else 18); a = IA / f"cand/f{rede}_{ciclo:03d}.bin"; a.write_bytes((IA / f"rede{rede}.bin").read_bytes()); return str(a)
def treina():
    E = IA / "foco.json"; (IA / "rede3.bin").exists()
    if E.exists(): C = json.loads(E.read_text())
    else:
        C = {"n": {k: v[0] for k, v in N_.items()}, "r": {}, "k": {"k": 0, "kd": 0, "kl": 0}}
        for r in (0, 1): a = IA / f"cand/f{r}_ini.bin"; a.write_bytes((IA / f"cand/rede{r}_ini.bin").read_bytes()); C["r"][str(r)] = str(a)
        C["k"]["k"] = 5
    H = {"n": {k: v[0] for k, v in N_.items()}, "r": {}, "k": {"k": 0, "kd": 0, "kl": 0}}; ciclo = 0; ganhos = {p: 0 for p in PARTE}
    with ThreadPoolExecutor(PAR) as ex:
        while time.time() < FIM - PROVA - 12 * 60 and not (IA / "PARA").exists():
            try:
                parte = ("largada", "defesa", "disputa")[ciclo % 3]; nomes, rede, dose, dur = PARTE[parte]; a = aula(ex, C, parte, ciclo); cs = []
                for i, kk in enumerate({"largada": (2, 4, 7, 4, 7, 2), "disputa": (4, 7, 4, 7, 2, 0), "defesa": (1.5, 3, 5, 8, 12)}[parte]):
                    b = copia(C); b["k"][dose] = kk
                    if kk: b["r"][str(rede)] = a
                    else: b["k"][dose] = C["k"][dose]
                    if parte == "largada" and i < 5: b["n"].update(trava_m=rnd.choice([0, 0, 300]), trava_t=rnd.choice([0, 0, 15]), antes=rnd.choice([400, 650, 900]), vira=rnd.uniform(.8, 2.2))
                    if i > 1:
                        for k in nomes:
                            if rnd.random() < .5: b["n"][k] = min(N_[k][2], max(N_[k][1], b["n"][k] + rnd.gauss(0, .12) * (N_[k][2] - N_[k][1])))
                    cs.append(b)
                s0 = rnd.randrange(100000, 900000); r = frente(ex, C, cs, range(s0, s0 + 3), dur); nt = [med(g) - 1.5 * max(0, fb - fa) / len(g) for g, fb, fa in r]; o = max(range(len(cs)), key=lambda i: nt[i]); diz(f"ciclo {ciclo} {parte}: melhor candidato ganha {med(r[o][0]):+.2f} lugar por carro, batidas {r[o][1]:.0f} x {r[o][2]:.0f} | dose {cs[o]['k'][dose]}")
                if nt[o] > 0:
                    s0 = rnd.randrange(100000, 900000); (g, fb, fa), = frente(ex, C, [cs[o]], range(s0, s0 + 9), dur); ra, rb = sozinho(ex, [C, cs[o]], range(s0 + 50, s0 + 57)); na, nb = n100(ra), n100(rb); fo = lambda r: sum(x["fortes"] for x in r if x)
                    ok = med(g) > 1.5 * erro(g) and fb <= fa + 1 and fo(rb) <= fo(ra) + 1 and nb > na - 1.0; ganhos[parte] += ok; diz(f"  duelo {parte}: {med(g):+.2f} lugar (erro {erro(g):.2f}), batidas {fb:.0f} x {fa:.0f}; nota {na:.1f} -> {nb:.1f}: {'TROCA' if ok else 'fica'}")
                    if ok: C = cs[o]; E.write_text(json.dumps(C, indent=1))
            except Exception: traceback.print_exc(); sys.stderr.flush(); time.sleep(20)
            ciclo += 1
        diz("PROVA FINAL, sorteios nunca vistos. Trocas:", ganhos); ra, rb = sozinho(ex, [H, C], range(7001, 7013)); diz(f"HOJE {n100(ra):.1f} | {resumo_(ra)}"); diz(f"CAMPEAO {n100(rb):.1f} | {resumo_(rb)}")
        (g, fb, fa), = frente(ex, H, [C], range(7101, 7109), 75); diz(f"FRENTE A FRENTE campeao x hoje: {med(g):+.2f} lugar por carro (erro {erro(g):.2f}), batidas {fb:.0f} x {fa:.0f}"); ra, rb = sozinho(ex, [H, C], range(7001, 7008), 75, ["stpete"]); diz("St. Pete HOJE |", resumo_(ra)); diz("St. Pete CAMPEAO |", resumo_(rb)); diz("FIM")
if __name__ == "__main__":
    import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.c_void_p(-1), 0x4000); treina()
