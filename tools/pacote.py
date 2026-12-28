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
# Programa, shaders e os arquivos originais do jogo
N = "EckertSim-" + V; Z = os.path.join(out, N + "-windows.zip"); n = 0
with zipfile.ZipFile(Z, "w", zipfile.ZIP_DEFLATED, compresslevel=3) as z:
    for a in ("LICENSE", "TERCEIROS.md"): z.write(os.path.join(R, a), N + "/" + a)
    z.writestr(N + "/JOGAR.bat", '@echo off\r\ncd /d "%~dp0"\r\nstart "" EckertSim.exe game\r\n'); z.writestr(N + "/LEIA-ME.txt", LEIA); z.write(os.path.join(R, "game/bin/EckertSim.exe"), N + "/EckertSim.exe"); z.write(os.path.join(R, "game/bin/EckertServidor.exe"), N + "/EckertServidor.exe"); z.write(os.path.join(R, "docs/INSTALAR.md"), N + "/LEIA_INSTALAR.md")
    for dll in ("libc++.dll", "libunwind.dll"):
        q = os.path.join(R, "game/bin", dll)
        if os.path.exists(q): z.write(q, N + "/" + dll)
    for base in ("engine/shaders", "game/models", "game/textures", "game/data", "game/sons", "game/audio", "game/arvores"):
        for d, _, fs in os.walk(os.path.join(R, base)):
            for f in fs:
                if not f.endswith((".import", ".uid", ".bc1", ".bc3", ".bc5", ".gdignore")): p = os.path.join(d, f); z.write(p, N + "/" + os.path.relpath(p, R).replace("\\", "/")); n += 1
print(Z, n, "arquivos", round(os.path.getsize(Z)/1e6), "MB")
