# Minelli M3 (Fórmula 1.6 gaúcha)

Pedido do Raphael em 30/12/2026: aproveitar o corpo que o Tripo gerou e ir ajustando. Bico, asas, rodas, suspensão e cockpit são feitos por medida. Ramo `carros/minelli-m3`; quem junta é o Claude Code.

## Situação

- Pronto: ficha, som (`SOM_MINELLI`), cockpit, online, menu (spec 11), oponente customizado e modelo em `game/carros/minelli_m3/`.
- Corpo: do Tripo, posto no lugar pela câmera da foto 3/4 traseira. Saíram a asa solta, as duas chapas (eram manchas da imagem), o piso raso do cockpit e a ponta do bico. Cores por material, sem logotipo.
- Por medida: rodas, suspensão, câmbio, asas, ponta do bico, casulo, assoalho, volante e piloto.
- **Estimado (E):** ponta do bico, asa dianteira, suspensão da frente, perfil das asas, câmbio, casulo, altura do assoalho e posição do piloto. Bico e asa dianteira seguem um carro da mesma categoria fotografado no grid (nobresdogrid.com.br, 2014), que não está identificado como M3.
- Fora dos campeonatos CGST e Endurance. Sem farol: não corre à noite.
- Conferido: jogo compilado (zig) e aberto no Wine com desenho por software, em Tarumã, por fora e pela vista do piloto.
- Não conferido: Windows com placa de vídeo, som de ouvido e online entre duas máquinas.
- Visto no caminho: nesse teste as quatro rodas sumiram em parte das fotos. O Aldee Spyder perdeu as dele igual, então não é deste carro; olhar no PC.

Refazer: `descomprime.mjs` e `abre.py` (docs/carros_tripo.md), depois `tools/tripo/carros/minelli_m3_limpa.py <pasta>` e `minelli_m3.py <pasta> <saida.glb>`. O GLB do Tripo fica fora do repositório.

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
| Bico | na foto ainda segue 0,8 m à frente do eixo dianteiro, onde a imagem corta | foto; a ponta não aparece; no modelo termina em 80 cm (E) |
| Asa dianteira | 1.284 mm de largura, borda a 80 cm do eixo | (E) |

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
