"""Nota de drenagem de cada pista (0 a 100) no .box. Rodar depois dos bake_*.py, que reescrevem o arquivo. Criterio e fontes: docs/agua-matematica.md"""
import os
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
NOTAS = {'guapore': 25, 'velopark': 30, 'taruma': 35, 'santacruz': 45, 'stpete': 55, 'longbeach': 60, 'ims': 85}
for p, n in NOTAS.items():
    f = os.path.join(R, 'game/pistas', p, p + '.box'); l = [x for x in open(f, encoding='utf-8').read().split('\n') if x and not x.startswith('drenagem ')]
    open(f, 'w', newline='\n', encoding='utf-8').write('\n'.join(l + [f'drenagem {n}']) + '\n'); print(p, n, round(78 * n / 100), 'mm/h')
