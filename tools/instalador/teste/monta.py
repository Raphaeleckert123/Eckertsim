"""Monta o instalador de teste, que completa os dados com os do jogo ja instalado. Uso: monta.py <versao> <EckertSim.exe> <EckertServidor.exe> <preparar.exe> <pasta de saida>
Vai dentro do instalador o que mudou desde a etiqueta BASE; o resto e copiado do jogo instalado e conferido."""
import os, shutil, subprocess, sys
BASE = "v0.2"; A = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(os.path.dirname(os.path.dirname(A))); V, EXE, SRV, PREP, OUT = sys.argv[1:6]; OUT = os.path.abspath(OUT); T = os.path.join(OUT, "conteudo")
DIRS = ("engine/shaders/", "game/carros/", "game/pistas/", "game/vegetacao/", "game/pessoas/", "game/sons/", "game/marca/"); FORA = (".import", ".uid", ".bc1", ".bc3", ".bc5", ".malha", ".gdignore")
git = lambda *a: subprocess.run(["git", "-C", R, *a], capture_output=True, text=True, check=True).stdout
def lista(ref): return {l.split("\t")[1]: l.split()[2] for l in git("ls-tree", "-r", "-z", ref).split("\0") if l and l.split("\t")[1].startswith(DIRS) and not l.endswith(FORA)}
if git("status", "--porcelain", "--", *DIRS).strip(): sys.exit("ha dados sem commit: o instalador sai do que esta no git")
novo, velho = lista("HEAD"), lista(BASE); shutil.rmtree(T, ignore_errors=True); os.makedirs(T); dentro = 0
for p, h in sorted(novo.items()):
    if velho.get(p) != h: d = os.path.join(T, p); os.makedirs(os.path.dirname(d), exist_ok=True); shutil.copyfile(os.path.join(R, p), d); dentro += 1
for o, d in ((EXE, "EckertSim.exe"), (SRV, "EckertServidor.exe"), (os.path.join(R, "LICENSE"), "LICENSE"), (os.path.join(R, "TERCEIROS.md"), "TERCEIROS.md")): shutil.copyfile(o, os.path.join(T, d))
t = open(os.path.join(A, "LEIA-ME.txt"), encoding="utf-8").read().replace("0.6-teste3", V); open(os.path.join(T, "LEIA-ME.txt"), "w", encoding="utf-8", newline="\r\n").write(t)
# soma FNV pelo proprio C: em Python puro levaria minutos
c = os.path.join(OUT, "soma"); s = "#include <cstdio>\n#include <cstdint>\n#include <cstring>\nint main(){char l[4096];static unsigned char b[1<<20];while(fgets(l,4096,stdin)){l[strcspn(l,\"\\n\")]=0;FILE*f=fopen(l,\"rb\");uint64_t h=14695981039346656037ull,n=0;size_t k;while((k=fread(b,1,sizeof b,f))>0){for(size_t i=0;i<k;i++)h=(h^b[i])*1099511628211ull;n+=k;}fclose(f);printf(\"%llu\\t%llx\\t%s\\n\",(unsigned long long)n,(unsigned long long)h,l);}}"
open(c + ".cpp", "w").write(s); subprocess.run(["g++", "-O2", "-o", c, c + ".cpp"], check=True); L = os.path.join(OUT, "lista.txt"); open(L, "w", encoding="utf-8", newline="\n").write(subprocess.run([c], cwd=R, input="\n".join(sorted(novo)) + "\n", capture_output=True, text=True, check=True).stdout)
S = os.path.join(OUT, f"EckertSim-{V}-instalador.exe"); r = subprocess.run(["makensis", "-V2", "-INPUTCHARSET", "UTF8", f"-DVERSAO={V}", f"-DORIGEM={T}", f"-DLISTA={L}", f"-DPREPARAR={os.path.abspath(PREP)}", f"-DSAIDA={S}", os.path.join(A, "teste.nsi")]); r.returncode and sys.exit(1)
print(S, dentro, "arquivos dentro de", len(novo), round(os.path.getsize(S) / 1e6, 1), "MB")
