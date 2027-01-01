# DTR-01 (Ian/Yan Ely): notas para o carro

Modelo bruto do Tripo: `racing car 3d model.glb` (154 MB, no Drive do usuario). Fica fora do repositorio. O polimento segue `docs/carros_tripo.md`.

## Publicado (nivelandoaengenharia.com.br, artigos de 03/07/2021 e da 1a etapa do Gaucho de Endurance 2025)
- Projeto Gear Up Racing: chassi tubular, carroceria de fibra de vidro e carbono. Aproveita motor, direcao e parte da suspensao do MR18 de Ventre/Dieter.
- Motor Honda K20 turbo (OverBoost). Cambio Hewland TMT. Pushrod nas quatro rodas, freios de carbono.
- Aero: bico elevado, dois dive planes com hastes ate o splitter, barbatana, asa traseira de dois elementos em dois suportes pescoco de cisne, difusor grande com dois tuneis, saidas de ar nas caixas de roda.
- 2025: entradas de freio traseiras redondas e aletas novas sobre as entradas laterais.
- Taruma 2025: pole 1:00,045 (alvo do balanco de desempenho da P1) e voltas em 59 s. Serve de alvo de ritmo.

## Nao publicado nessas fontes (vai ser estimativa ate o usuario informar)
Entre-eixos, comprimento, largura, bitolas, peso, potencia, torque, relacoes, pneus e rodas, carga e arrasto.

## No jogo (01/01/2027)
Modelo feito no Tripo e limpo peça por peça no Blender, sem o limpador automático (`tools/blender/dtr01/`). Ficha 104, `native/src/carros/dtr01.h`.
- Forma: encaixa em duas fotos do nº 110 sem esticar. Antenas e limpador tirados; traseira fechada com o painel preto entre as placas; capas dos faróis e 12 leds por lanterna em 3D; vidros separados; forro preto na cabine.
- Pintura: cada cor é um material (`livery` prata, `preto`, `vermelho`, `escuro`). Sem número e sem logotipo.
- Estimado: entre-eixos 2.515 mm e 1,99 m de largura (escala pelas fotos), pneus, massa 900 kg, 290 kW, 420 Nm, mu 1,58, cla 2,70, relações, carga e arrasto.
- Teste `carros_novos_test` em Tarumã: 60,00 s, 224 km/h, sem raspada, com o robô treinado (a pole de 2025 foi 1:00,045). Robô treinado em Tarumã, Guaporé, St. Pete e Long Beach; mudou a ficha, treine de novo.
- Visto no jogo: por fora, de dia e à noite, e a câmera de dentro de dia.
- Interior (`dtr4.py`): casca lisa, borracha nas janelas, painel e gaiola.
- Som próprio (`SOM_DTR01`), por simulação, do K20 turbo; montagem do escape e pressão estimadas, nenhuma onboard medida.
- Falta: corrida com oponentes, os testes gerais e a placa de vídeo de verdade (ficaram para o PC do dono), e o ouvido de quem conhece o carro.

## Refazer
`abre.py` → `p0.py <pasta> 1 1 900000` → `dtr0.py` (metros) → `dtr1.py` (luzes, vidros) → `dtr3.py` (traseira e pintura) → `dtr4.py` (interior) → `carro_dtr.py p4.blend saida.glb saida.blend`. Precisa de `bpy`, numpy e scipy; os caminhos de trabalho estão no começo de cada script.
