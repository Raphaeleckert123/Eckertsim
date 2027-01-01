# MCR nº 71 (VW 1.8 turbo)

Modelo do Raphael feito no Tripo, limpo peça por peça no Blender (`tools/blender/mcr/`), sem o limpador automático. O bruto (156 MB) fica fora do repositório.

## Publicado
Matéria "Em Tarumã, Ian Ely retorna ao Gaúcho de Endurance com o MCR #71 da Overboost" (curvados.com.br, 2026): VW 1.8 de 8 válvulas turbo, mais de 400 cv, cerca de 700 kg, Hewland sequencial com borboletas, slick, aro 13, controle de tração, campeão da P2 em 2023.

## Estimado
| Item | Valor | De onde vem |
|---|---|---|
| Entre-eixos | 2.333 mm | escala do modelo pela altura do pneu em duas fotos do nº 71 |
| Comprimento, largura, altura | 4.020, 1.925 e 1.147 mm | mesma escala; altura do modelo aumentada em 9% para bater com as fotos |
| Pneus | raio 285 e 300 mm | fotos |
| Bitolas | 1.640 e 1.590 mm | pneu rente à carroceria |
| Torque, relações, carga, arrasto, aderência, inércias | `native/src/carros/mcr.h` | palpite, perto do MRX e do MR18 |

Traseira, lanternas e interior: só existem no modelo gerado; nenhuma foto achada.

## Mudanças na malha
- Espelho do para-lama direito tirado (não aparece nas fotos); lâmina inferior da frente feita à mão.
- Asa 40 mm mais baixa e menos inclinada, pelas fotos.
- Faróis e lanternas com nicho, refletor, lâmpada e lente.
- Cor do Tripo apagada: cada cor é um material (`livery`, `branco`, `vermelho`, `dourado`, `marrom`, `preto`). Sem número e sem logotipo; o lugar da placa está em `engine/src/desenho/placas.h`.

## Som
Próprio (`SOM_MCR`), por simulação de gases: VW AP 1.8 8V turbo, 81 x 86,4 mm. O motor é publicado; coletor, escape, comando e pressão são estimados, porque nenhuma onboard foi medida. Medido no jogo a 88% do giro, pé embaixo: -1, -7, -14, -24, -35 e -45 dB de 80 Hz a 14 kHz.

## Conferido no jogo (01/01/2027)
Câmera de dentro, de dia e à noite; faróis e lanternas acesos à noite. Bordas do preto em volta do cockpit refeitas (`mcr4.py`).

## Piloto automático
Treinado em Tarumã, Guaporé, St. Pete e Long Beach (três faixas, uns 2 minutos cada). Com ele o carro ficou rápido demais, e a ficha foi acertada (mu 1,50, cla 2,75, estimados): 60,82 s em Tarumã no `carros_novos_test`. Mudou a ficha, treine de novo.

## Falta
- Ouvido de quem conhece o carro, para aprovar o som.
- Corrida com oponentes e os testes gerais: ficaram para o PC do dono.
- Testar na placa de vídeo de verdade.

## Refazer
`abre.py` (solda) → `p0.py <pasta> 4.1 1.09 900000` → `mcr2.py` (espelho, lâmina, luzes) → `mcr3.py` (asa e pintura) → `mcr4.py` (cockpit) → `carro_mcr.py p4.blend saida.glb saida.blend`. Precisa de `bpy`, numpy e scipy; os caminhos de trabalho estão no começo de cada script.
