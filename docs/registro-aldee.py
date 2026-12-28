"""Registra o Aldee no menu/fisica/sala para a demo de Taruma (CI, antes de compilar).

O Aldee ja tem ficha (native/src/carros/aldee.h), som (SOM_ALDEE) e cockpit
(conteudo/carros/aldee/cockpit.h); faltava entrar no menu e na selecao de spec.
Modelo 3D ainda nao existe: usa o .glb do MC40 como placeholder declarado.
Idempotente: rodar duas vezes nao duplica. Falha alto se o padrao nao bater,
para o CI nao compilar uma demo sem Aldee em silencio.
Uso: python docs/registro-aldee.py   (na raiz do repo)
"""
import pathlib, sys

R = pathlib.Path(__file__).resolve().parent.parent

def troca(arquivo, velho, novo, marca):
    p = R / arquivo
    s = p.read_text(encoding="utf-8", errors="replace")
    if marca in s:
        print(f"{arquivo}: ja registrado")
        return
    if velho not in s:
        sys.exit(f"FALHOU: padrao nao encontrado em {arquivo}: {velho[:80]}...")
    p.write_text(s.replace(velho, novo, 1), encoding="utf-8")
    print(f"{arquivo}: registrado")

# 1) Taruma aceita o Aldee na lista de carros da pista
troca("engine/src/menu.cpp",
      '{"taruma", "Tarumã", "Viamão, RS, 3.014 m, 9 curvas", "taruma", 40, {"mc40", "mc40_2022", "ir18_road"}}',
      '{"taruma", "Tarumã", "Viamão, RS, 3.014 m, 9 curvas", "taruma", 40, {"aldee", "mc40", "mc40_2022", "ir18_road"}}',
      '{"aldee", "mc40"')

# 2) Aldee na lista de carros (spec=4; glb do MC40 como placeholder; ritmo (E))
troca("engine/src/menu.cpp",
      'const std::vector<CarroInfo> CARROS = {{"mc40"',
      'const std::vector<CarroInfo> CARROS = {{"aldee", "Aldee K20 (demo, modelo MC40)", "mc40", 4, {0, .84f, 1.33f}, {0, 1.30f, .90f}, -4, true, .90}, {"mc40"',
      '"aldee", "Aldee K20')

# 3) Fisica: spec 4 = aldee_spec()
troca("engine/src/sim.cpp",
      "carro_.c = m == 1 ? mc40_spec() : m == 2 ? short_spec() : m == 3 ? road_spec() : CarSpec();",
      "carro_.c = m == 1 ? mc40_spec() : m == 2 ? short_spec() : m == 3 ? road_spec() : m == 4 ? aldee_spec() : CarSpec();",
      "m == 4 ? aldee_spec()")

# 4) Sala/servidor conhece o modelo (online e teste do servidor)
troca("native/src/sala.h",
      '{"mc40", mc40_spec}, {"mc40_2022", mc40_spec}',
      '{"mc40", mc40_spec}, {"mc40_2022", mc40_spec}, {"aldee", aldee_spec}',
      '{"aldee", aldee_spec}')

print("registro do Aldee ok")
