"""Guarda em data/som as tabelas que mede_onboard.js devolveu, lidas do registro da sessao (argumento 1). So numeros."""
import json, sys
NOMES = {'"tab": "': "mc50_taruma", '"tabA": "': "mc40_santacruz", '"tabB": "': "mc40_taruma", '"tabI": "': "mc50ca_lenta"}
def anda(o):
    if isinstance(o, str):
        for ch, nome in NOMES.items():
            i = o.find(ch)
            if i >= 0 and '\\"n\\":' in o[i:i+90]: json.dump(json.loads(json.JSONDecoder().raw_decode(o[i+len(ch)-1:])[0]), open(f"data/som/{nome}.json", "w")); print(nome)
    elif isinstance(o, (dict, list)): [anda(v) for v in (o.values() if isinstance(o, dict) else o)]
for l in open(sys.argv[1], encoding="utf-8").readlines()[-40:]: anda(json.loads(l))
