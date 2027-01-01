"""Monta o pacote pronto para jogar: build/pacote/EckertSim-<versao>-windows.zip. Uso: pacote.py <versao>"""
import os, shutil, sys, zipfile
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); V = sys.argv[1]; out = os.path.join(R, "build", "pacote"); os.makedirs(out, exist_ok=True)
LEIA = """ECKERT SIM {v} - Windows 64 bits

1. Extraia o zip inteiro em uma pasta (nao abra de dentro do zip).
2. De dois cliques em JOGAR.bat.
3. O Windows pode avisar que o programa nao e conhecido, porque ele nao tem assinatura digital.

Volante: ligue antes de abrir. No menu, abra Volante e FFB, mapeie e faca o teste de direcao.
Teclas, controle e multiplayer: LEIA_INSTALAR.md
Projeto: https://github.com/Raphaeleckert123/Eckertsim
""".format(v=V).replace("\n", "\r\n")
PASTAS = ("engine/shaders", "game/carros", "game/pistas", "game/vegetacao", "game/pessoas", "game/sons", "game/marca")
# Programa, shaders e os arquivos originais do jogo
N = "EckertSim-" + V; Z = os.path.join(out, N + "-windows.zip"); n = 0
with zipfile.ZipFile(Z, "w", zipfile.ZIP_DEFLATED, compresslevel=3) as z:
    for a in ("LICENSE", "TERCEIROS.md"): z.write(os.path.join(R, a), N + "/" + a)
    z.writestr(N + "/JOGAR.bat", '@echo off\r\ncd /d "%~dp0"\r\nstart "" EckertSim.exe game\r\n'); z.writestr(N + "/LEIA-ME.txt", LEIA); z.write(os.path.join(R, "game/bin/EckertSim.exe"), N + "/EckertSim.exe"); z.write(os.path.join(R, "game/bin/EckertServidor.exe"), N + "/EckertServidor.exe"); z.write(os.path.join(R, "docs/INSTALAR.md"), N + "/LEIA_INSTALAR.md")
    for base in PASTAS:
        for d, _, fs in os.walk(os.path.join(R, base)):
            for f in fs:
                if not f.endswith((".import", ".uid", ".bc1", ".bc3", ".bc5", ".malha", ".gdignore")): p = os.path.join(d, f); z.write(p, N + "/" + os.path.relpath(p, R).replace("\\", "/")); n += 1
# O que o instalador apaga: na atualizacao, os arquivos das pastas antigas (ate a 0.6.1); ao desinstalar, so as copias que o jogo prepara
P = {os.path.relpath(d, R) for b in PASTAS for d, _, fs in os.walk(os.path.join(R, b)) if fs}; w = lambda p: "{app}\\" + p.replace("/", "\\"); COPIA = ("bc1", "bc3", "bc5", "malha")
A = open(os.path.join(R, "tools/instalador/pastas_antigas.txt"), encoding="utf-8").read().split(); DA = sorted({os.path.dirname(a) for a in A} | {"game/models", "game/textures"}, key=len, reverse=True)
with open(os.path.join(out, "limpeza.iss"), "w", encoding="utf-8", newline="\r\n") as f:
    f.write("[InstallDelete]\n" + "".join(f'Type: files; Name: "{w(a)}"\n' for a in A) + "".join(f'Type: files; Name: "{w(d)}\\*.{e}"\n' for d in DA for e in COPIA) + "".join(f'Type: dirifempty; Name: "{w(d)}"\n' for d in DA))
    f.write("[UninstallDelete]\n" + "".join(f'Type: files; Name: "{w(d)}\\*.{e}"\n' for d in sorted(P) for e in COPIA))
print(Z, n, "arquivos", round(os.path.getsize(Z)/1e6), "MB")
