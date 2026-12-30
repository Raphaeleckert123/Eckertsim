# Minelli M3 (Fórmula 1.6 gaúcha)

Pedido do Raphael em 30/12/2026: aproveitar o corpo que o Tripo gerou e ir ajustando. Bico, asas, rodas, suspensão e cockpit são feitos por medida. Ramo `carros/minelli-m3`; quem junta é o Claude Code.

## Refeito à mão (30/12/2026)

O Raphael achou ruim o corpo do Tripo e pediu para refazer sem ele. `tools/blender/minelli_m3.py <saida.glb> [azul]` monta o carro; as seções da carroceria estão em `minelli_m3_corpo.py`. As câmeras das três fotos azuis foram resolvidas juntas (`minelli_fotos/feixe.py`, erro típico de 1 a 2 px; pior ponto perto de 10 px) e a vermelha pelos aros.
O bico anterior estava baixo: o topo passa a 47 cm em f 0,33 e a 57 cm em f 0,09. Azul e vermelho não coincidem no comprimento por cerca de 10 cm no santantônio; o modelo segue o azul na frente e fica no meio atrás.
**Falta:** aprovação da forma em cinza, pintura e troca dos GLB em `game/carros/minelli_m3/`, que ainda são os do Tripo. O texto abaixo descreve a versão antiga.

## Situação

- Pronto: ficha, som (`SOM_MINELLI`), cockpit, online, menu (spec 12), oponente customizado e modelo em `game/carros/minelli_m3/`. Duas pinturas no menu: vermelha (`minelli_m3`) e azul nº 2 (`minelli_m3_azul`, mesma ficha e mesmo corpo).
- Corpo: do Tripo da frente do cockpit para trás, posto no lugar pela câmera da foto 3/4 traseira e alisado (`regua` e `liso`, em `minelli_m3_limpa.py`). Saíram a asa solta, as duas chapas (eram manchas da imagem), os espelhos derretidos, o piso raso do cockpit e o bico. Cores por material, sem logotipo.
- Por medida: bico, asa dianteira e o bloco que a prende, parede do cockpit, suspensão da frente, rodas, câmbio, asa traseira, casulo, assoalho, volante e piloto.
- Bico, asa e suspensão da frente: três fotos do carro azul nº 2 mandadas pelo Raphael, câmera da foto de frente resolvida pelos quatro pneus (`tools/blender/minelli_azul_cam.py`, erro de até 3,8 px). Que o azul é o mesmo modelo do vermelho é leitura nossa: carenagem do santantônio, corte da tampa e laterais batem.
- **Estimado (E):** altura do fundo do bico, perfil das asas, câmbio, casulo, altura do assoalho e posição do piloto.
- Fora dos campeonatos CGST e Endurance. Sem farol: não corre à noite.
- Conferido: jogo compilado (zig) e aberto no Wine com desenho por software, em Tarumã, por fora e pela vista do piloto.
- Não conferido: Windows com placa de vídeo, som de ouvido e online entre duas máquinas.
- O sumiço das rodas em algumas fotos vinha do jogo e foi corrigido em `carros/polimento-0612`, já junto neste ramo com `carros/sigma-v8`.

Refazer: `descomprime.mjs` e `abre.py` (docs/carros_tripo.md), depois `tools/tripo/carros/minelli_m3_limpa.py <pasta>` e `minelli_m3.py <pasta> <saida.glb>` (mais `azul` no fim para a pintura nº 2). O GLB do Tripo fica fora do repositório.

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
| Bico | 24 a 25 cm de largura na frente, 28 cm no eixo; topo a 21 cm do chão na ponta, 47 cm no eixo; ponta 75 cm à frente do eixo | foto azul de frente |
| Asa dianteira | cerca de 1.130 mm entre placas, borda da frente 75 cm à frente do eixo | foto azul de frente |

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
