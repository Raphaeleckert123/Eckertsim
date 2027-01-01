"""Refaz Guapore, Velopark ou Santa Cruz inteira, na unica ordem certa. Uso: python tools/geo/refaz_rs.py guapore|velopark|santacruz [--malha: sem refazer o .trk]. Taruma: refaz_taruma.py.
Rodar os passos soltos ja fez Guapore perder os fardos anticorte e a marca de drenagem."""
import os, subprocess, sys
G = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(os.path.dirname(G)); p = sys.argv[1]
def py(n, *a):
    r = subprocess.run([sys.executable, os.path.join(G, n), *a], cwd=R, stdin=subprocess.DEVNULL, capture_output=True, text=True, errors='replace'); t = (r.stdout + r.stderr).strip().split('\n'); print('>', n, '|', t[-1][:200], flush=True)
    if r.returncode or 'Traceback' in r.stderr: raise SystemExit('\n'.join(t[-12:]))
if '--malha' not in sys.argv:
    py(f'bake_{p}.py')
    if p == 'santacruz': py('brita_da_malha.py')
py(f'modela_{p}.py'); py('patrocinios.py', p); py('vida.py', p); p in ('velopark', 'santacruz') and py('postos.py', p); py('drenagem.py'); py('anticorte.py', p)
