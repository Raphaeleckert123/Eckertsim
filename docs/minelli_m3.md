# Minelli M3 (Fórmula 1.6 gaúcha)

Pedido do Raphael em 30/12/2026: aproveitar o corpo que o Tripo gerou e ir ajustando. Bico, asas, rodas, suspensão e cockpit são feitos por medida. Ramo `carros/minelli-m3`; quem junta é o Claude Code.

## Situação

- Pronto: ficha (`native/src/carros/minelli_m3.h`), som (`SOM_MINELLI`), cockpit, registro e id do online (`minelli_m3`).
- Pronto: peças por medida em `tools/tripo/carros/minelli_m3_pecas.py` (rodas, suspensão, câmbio, asa traseira, santantônio, volante e piloto), conferidas por cima da foto 3/4 traseira pela câmera calculada (`minelli_m3_camera.npy`). Rodas, placas da asa e pontas dos braços de trás batem com a foto; suspensão da frente, perfil das asas, câmbio e posição do piloto são (E).
- Falta: corpo, bico e asa dianteira. Até ele existir, o carro **não aparece no menu** (`glb` nulo no registro); falta então a linha em `CARROS` (`menu.cpp`, spec 11) com a câmera do piloto.
- O corpo do Tripo depende do GLB que o Raphael vai anexar. O bico dele saiu comprido (completado sem foto da ponta): cortar. As duas chapas no lugar das rodas e a asa traseira solta saem.

## Medidas

Câmera da foto 3/4 traseira resolvida pelos três aros visíveis (`tools/blender/minelli_cam.py`, erro médio de 0,9 px). Escala: lábio do aro 13 com 179 mm de raio (E).
f: à frente do eixo traseiro. z: a partir do chão.

| Item | Valor | Origem |
|---|---|---|
| Entre-eixos | 2.490 mm (±80) | foto |
| Bitola traseira | 1.470 mm (±15) | foto |
| Bitola dianteira | 1.470 mm (±115) | foto, só um aro da frente visível |
| Pneu dianteiro | 495 mm de diâmetro, 178 de largura | regulamento: 19,5x7x13 |
| Pneu traseiro | 533 mm de diâmetro, 203 de largura | regulamento: 21x8x13 |
| Asa traseira, largura | cerca de 910 mm entre placas | foto |
| Asa traseira, placa | 200 a 240 mm de comprimento, topo a 81 cm, base a 40 cm | foto |
| Asa traseira, posição | borda de trás 640 a 690 mm atrás do eixo | foto |
| Santantônio, topo | f 0,97, z 0,95 m | foto, supondo o ponto no meio do carro |
| Tampa do motor, pico | f 0,52, z 0,89 m | idem |
| Boca do cockpit | de f 1,26 a 1,53, z 0,56 a 0,67 m | idem |
| Assoalho, meia largura | cerca de 630 mm (690 na ponta da frente) | foto, supondo 5 cm do chão |
| Bico | na foto ainda segue 0,8 m à frente do eixo dianteiro, onde a imagem corta | foto; a ponta não aparece |
| Asa dianteira | sem medida | falta foto de frente |

## Ficha

| Item | Valor | Origem |
|---|---|---|
| Peso com piloto | 580 kg | regra de 2013/14; em 2017 eram 570 kg |
| Motor | VW AP 1.6, 1.596 cm³, 110 kW (150 cv) | potência publicada por site especializado; torque de 172 Nm e corte a 7.000 rpm (E) |
| Câmbio | Del Rey em H, 2ª 2,05, 3ª 1,33, 4ª 0,97, 5ª 0,86 | regulamento FGA 2017; anda sem a 1ª, por isso 4 marchas no jogo |
| Diferencial | 4,125, aberto | regulamento (3,875 também vale; autoblocante proibido) |
| Tanque | 28 L | Minelli Racing, 2012 |
| Aderência, asa, arrasto, molas, inércias, freio | (E) | sem volta de referência |

Volta do piloto automático em Tarumã no `carros_novos_test`: 75,40 s, contra 70,48 s do MC40 no mesmo teste; 181 km/h, nenhuma raspada de câmbio.
Rodar só ele: `carros_novos_test game/pistas/taruma/taruma.trk minelli`.

Fontes: amigosvelozes.blogspot.com (31/03/2012), regulamento da Fórmula 1.6 em fgars.org (2017), nobresdogrid.com.br (2013/14).
