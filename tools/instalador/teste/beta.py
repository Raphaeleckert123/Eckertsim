"""Monta o instalador completo da beta. Uso: beta.py <versao> <EckertSim.exe> <EckertServidor.exe> <pasta de saida>"""
import os, shutil, subprocess, sys
A = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(os.path.dirname(os.path.dirname(A))); V, EXE, SRV, OUT = sys.argv[1:5]; OUT = os.path.abspath(OUT); T = os.path.join(OUT, "conteudo")
DIRS = ("engine/shaders/", "game/carros/", "game/pistas/", "game/vegetacao/", "game/pessoas/", "game/sons/", "game/marca/"); FORA = (".import", ".uid", ".bc1", ".bc3", ".bc5", ".malha", ".gdignore")      # as mesmas do pacote.py
git = lambda *a: subprocess.run(["git", "-C", R, *a], capture_output=True, text=True, check=True).stdout
if git("status", "--porcelain", "--", *DIRS).strip(): sys.exit("ha dados sem commit: o instalador sai do que esta no git")
shutil.rmtree(T, ignore_errors=True); n = 0
for p in git("ls-files", "-z", *DIRS).split("\0"):
    if p and not p.endswith(FORA): d = os.path.join(T, p); os.makedirs(os.path.dirname(d), exist_ok=True); shutil.copyfile(os.path.join(R, p), d); n += 1
for o, d in ((EXE, "EckertSim.exe"), (SRV, "EckertServidor.exe"), (os.path.join(R, "LICENSE"), "LICENSE"), (os.path.join(R, "TERCEIROS.md"), "TERCEIROS.md")): shutil.copyfile(o, os.path.join(T, d))
open(os.path.join(T, "LEIA-ME.txt"), "w", encoding="utf-8", newline="\r\n").write(open(os.path.join(A, "LEIA-ME-beta.txt"), encoding="utf-8").read())
S = os.path.join(OUT, f"EckertSim-{V}-instalador-completo.exe"); r = subprocess.run(["makensis", "-V2", "-INPUTCHARSET", "UTF8", f"-DVERSAO={V}", f"-DORIGEM={T}", f"-DSAIDA={S}", os.path.join(A, "beta.nsi")]); r.returncode and sys.exit(1)
print(S, n, "arquivos do jogo", round(os.path.getsize(S) / 1e6, 1), "MB")
