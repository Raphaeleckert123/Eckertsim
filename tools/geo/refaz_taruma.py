"""Refaz Taruma inteira, na unica ordem certa (cada passo mexe no que o anterior escreveu). Uso: python tools/geo/refaz_taruma.py [--resto: so o que vem depois da malha pronta do bake e do Blender]
A foto aerea so para medir vem de build/tmp/foto_taruma.png (tools/geo/foto_taruma.py)."""
import os, subprocess, sys
G = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(os.path.dirname(G)); BL = os.environ.get('BLENDER', r'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe')
def roda(*a, **k):
    r = subprocess.run(a, cwd=k.get('cwd', R), stdin=subprocess.DEVNULL, capture_output=True, text=True, errors='replace'); t = (r.stdout + r.stderr).strip().split('\n'); print('>', os.path.basename(a[1]) if len(a) > 1 else a[0], '|', t[-1][:200], flush=True)
    if r.returncode or 'Traceback' in r.stdout + r.stderr: raise SystemExit('\n'.join(t[-12:]))
py = lambda n, *a: roda(sys.executable, os.path.join(G, n), *a)
if not os.path.exists(os.path.join(R, 'build/tmp/foto_taruma.png')): raise SystemExit('falta build/tmp/foto_taruma.png')
if '--resto' not in sys.argv: py('bake_taruma.py')
py('solo_taruma.py'); py('fundo_taruma.py'); roda(sys.executable, '-c', 'import texturas_taruma as t; t.brita()', cwd=G)
if '--resto' not in sys.argv: roda(BL, '-b', '--factory-startup', '-P', os.path.join(R, 'tools/blender/taruma.py'))
py('ajusta_curva1_taruma.py'); py('zebras_taruma.py'); py('drenagem.py'); py('anticorte.py', 'taruma')
