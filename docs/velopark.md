# Velopark: estado e decisoes

Feito do zero em 30/12/2026. Nada do mod VHE (conversao da pista da Reiza) foi usado, nem numeros. Do pacote do Grok so entrou o eixo do OSM, como ponto de partida.

## Refazer
`tools/geo/velopark_foto.py` (foto em data/raw) -> `velopark_piso.py` -> `velopark_fino.py` -> `velopark_muros.py` -> `bake_velopark.py` -> `modela_velopark.py`. Os pontos lidos na foto ficam em `velopark_tracado.py`: bordas, zebras, box, marcas pintadas e trilhas. `velopark_muros.py` tem os muros (as listas MURO_E/MURO_D antigas so servem de base para ele): a fisica e a malha usam a mesma linha. `fino.npz` = bordas ajustadas na linha branca; `piso.npz` = asfalto e terra separados por cor.

## Decidido pelo usuario
- Box: o atual, no infield. Sai pela esquerda na reta leste, passa na frente dos galpoes, cruza para a faixa da arrancada e volta por dentro do grampo sul. **Dentro da arrancada nao ha marca de box**: a pintura termina na entrada e reaparece na saida. **O limitador tambem acaba ali** (`lim1`) e nao volta na saida.
- **Robos so depois, com autorizacao dele.** Nada foi treinado (falta a pasta `ia`) nem testado com robo. O carro de seguranca e os fiscais ainda supoem box a direita (`race.h`, `misto.inc`).

## Motor
- `via_esq 1` no `.box`: o box separado sai e volta pelo lado esquerdo (`car.cpp`).
- Modo drone (`engine/src/jogo/drone.cpp`), tecla F em qualquer pista. As marcas ficam em `config/correcoes_<pista>.csv`: tipo, s, lateral, x, y, altura. **Para corrigir uma pista, ler esse arquivo primeiro.**
- `car.cpp`, `track.h` e `sala.h` mudaram: a assinatura da fisica muda, entao quem joga online precisa da mesma versao.

## Testado
`velopark_test` (superficie, muros, emenda com o box, troca de superficie nos dois sentidos). O motor compila e liga para Windows com GCC. **Nao foi aberto no jogo**: ver `docs/velopark-abrir.md`.

## Atencao
- O infield fica cerca de 4 m acima da reta principal: e o que o relevo da ANA da, e o box ja segue isso.
- No miolo do grampo sul e nas pontas dos muros, a fisica do motor ainda para o carro no meio do caminho entre dois trechos de pista (limite `far` do bake), antes do muro visivel.

## Falta
Zebras do canto norte (arvores tapam), inclinacao real das curvas, placas de frenagem, postos, publico, luzes, camera de TV, boxes abertos na frente dos galpoes.
