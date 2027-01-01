"""Escola dos pilotos da IA: treina cada carro em cada pista (fora do jogo) e grava game/pistas/<pista>/ia/<carro>.txt.
uso: python tools/escola.py [segundos por par] [pista ...] [--carros a,b] [--paralelo 14]   (compile antes: build.exe('escola'))"""
import os, sys, subprocess, concurrent.futures as cf
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); a = sys.argv[1:]
def op(n, p): return (a.pop(a.index(n)+1), a.remove(n))[0] if n in a else p
CARROS = op("--carros", "ir18_road,mc40,mrx,mrx_p3,sigma,sigma_v8,aldee_spyder,aldee118,vettore,vettore_hayabusa,mr18,mcr,dtr01,ajr,gt40_p2,tubarao9,minelli_m3,techspeed").split(","); K = int(op("--paralelo", "14")); FX = [int(x) for x in op("--faixas", "0,1,-1").split(",")]; S = float(a[0]) if a else 240; P = a[1:] or ["taruma", "guapore", "stpete", "longbeach"]
SUF = {0: "", 1: ".e", -1: ".d"}      # linha ideal, metade esquerda, metade direita
def treina(pc):
    p, c, f = pc; d = f"{R}/game/pistas/{p}/ia"; os.makedirs(d, exist_ok=True); r = subprocess.run([f"{R}/build/escola.exe", f"{R}/game/pistas/{p}/{p}.trk", c, str(S), f"{d}/{c}{SUF[f]}.txt", str(f)], capture_output=True, text=True, creationflags=0x4000 if os.name == "nt" else 0); return f"{p:10s} {SUF[f] or '.i'} {(r.stdout.strip().splitlines() or ['falhou'])[-1]}"
with cf.ThreadPoolExecutor(K) as e:
    for f in cf.as_completed([e.submit(treina, (p, c, f)) for f in FX for p in P for c in CARROS]): print(f.result(), flush=True)
