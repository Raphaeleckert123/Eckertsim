"""Nota de drenagem de cada pista (0 a 100) no .box. Rodar depois dos bake_*.py, que reescrevem o arquivo. Criterio e fontes: docs/agua-matematica.md"""
import os
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
# Notas do Raphael (31/12/2026) nas quatro do RS; as outras tres sao estimativa.
NOTAS = {'taruma': 20, 'guapore': 40, 'santacruz': 45, 'velopark': 60, 'stpete': 55, 'longbeach': 60, 'ims': 85}
# Reta principal do Velopark: a rede prioriza a arrancada, ao lado, e a agua dela satura a reta. vem_m: largura da arrancada (medida na foto); vem_parte: fracao que transborda (E)
TRECHO = {'velopark': {'dren_nota': 20, 'dren_a': 1900, 'dren_b': 270, 'vem_m': 19, 'vem_parte': .12}}
for p, n in NOTAS.items():
    f = os.path.join(R, 'game/pistas', p, p + '.box'); l = [x for x in open(f, encoding='utf-8').read().split('\n') if x and x.split()[0] not in ('drenagem', 'dren_nota', 'dren_a', 'dren_b', 'vem_m', 'vem_parte')]
    open(f, 'w', newline='\n', encoding='utf-8').write('\n'.join(l + [f'drenagem {n}'] + [f'{a} {b}' for a, b in TRECHO.get(p, {}).items()]) + '\n'); print(p, n, round(78 * n / 100), 'mm/h', TRECHO.get(p, ''))
