"""Monta o pacote pronto para jogar (sem instalar Godot): build/pacote/IndySim-<versao>-windows.zip
Uso: pacote.py <versao> <Godot_v4.7.1-stable_win64.exe>. Antes: importar o projeto (Godot --headless --path game --import)."""
import os, shutil, sys, zipfile
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); V, GODOT = sys.argv[1:3]; N = "IndySim-" + V; out = os.path.join(R, "build", "pacote"); os.makedirs(out, exist_ok=True); Z = os.path.join(out, N + "-windows.zip")
BAT = '@echo off\r\ncd /d "%~dp0"\r\nstart "" "motor\\IndySim.exe" --path "%~dp0game" --fullscreen -- %*\r\n'
LEIA = """INDYSIM {v} - Windows 64 bits

1. Extraia o zip inteiro em uma pasta (nao abra de dentro do zip).
2. De dois cliques em JOGAR.bat.
3. O Windows pode avisar que o programa nao e conhecido, porque ele nao tem assinatura digital.

Volante: ligue antes de abrir. Na pista, Esc > Controles e FFB, mapeie e faca o teste de direcao.
Teclas, controle e multiplayer: LEIA_INSTALAR.md
Projeto: https://github.com/Raphaeleckert123/Eckertsim
""".format(v=V).replace("\n", "\r\n")
MIT = """motor/IndySim.exe is an unmodified copy of Godot Engine 4.7.1 (https://godotengine.org), renamed.

Copyright (c) 2014-present Godot Engine contributors (see AUTHORS.md in the Godot repository).
Copyright (c) 2007-2014 Juan Linietsky, Ariel Manzur.

Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated documentation files (the "Software"), to deal in the Software without restriction, including without limitation the rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and to permit persons to whom the Software is furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.
"""
n = 0
with zipfile.ZipFile(Z, "w", zipfile.ZIP_DEFLATED, compresslevel=3) as z:
    z.writestr(N + "/JOGAR.bat", BAT); z.writestr(N + "/LEIA-ME.txt", LEIA); z.writestr(N + "/motor/LICENCA_GODOT.txt", MIT); z.write(GODOT, N + "/motor/IndySim.exe"); z.write(os.path.join(R, "docs/INSTALAR.md"), N + "/LEIA_INSTALAR.md")
    for d, ds, fs in os.walk(os.path.join(R, "game")):
        rel = os.path.relpath(d, R).replace("\\", "/"); ds[:] = [x for x in ds if (rel, x) not in {("game/.godot", "editor"), ("game/.godot", "shader_cache"), ("game", "tests")}]
        for f in fs:
            p = os.path.join(d, f)
            if os.path.exists(p + ".import") or f.endswith((".md5", ".bak")): continue      # o original importado nao precisa ir: vai a versao pronta de .godot/imported
            z.write(p, f"{N}/{rel}/{f}"); n += 1
print(Z, n, "arquivos", round(os.path.getsize(Z)/1e6), "MB")
