"""Posicao (s) de cada curva de St. Petersburg, gravada por bake_stpete.py."""
import json, os


def marcas(D): return json.load(open(os.path.join(D, "curvas.json")))["curvas"]
