---
name: pista
description: Como medir e corrigir uma pista do IndySim (Tarumã, St. Pete, Indianápolis), da foto aérea ao jogo. Use antes de mexer em traçado, zebra, muro, barranco, cerca, área de escape, brita, terreno, árvores, público ou ambientação de uma pista.
---

# Pista no IndySim

Posição sai de medida na foto aérea ou no laser. Quem conhece a pista (o usuário) corrige o que a foto não mostra: altura, cor, função.

## 1. Antes de mudar

1. Desenhe o que o jogo tem hoje por cima da foto aérea, trecho por trecho, com marcas de distância. O erro aparece na hora.
2. Anote cada diferença em posição na volta (`s`, em metros) e afastamento do eixo (`l`, positivo para a esquerda).
3. Altura que não foi medida é estimativa: marque como estimada no código e avise o usuário.

A foto aérea, a pista do Assetto e as imagens comerciais servem só para medir. Nenhum pixel nem malha delas entra no jogo ou no repositório.

## 2. Onde fica cada coisa em Tarumã

| O quê | Onde |
|---|---|
| Marcações e concreto do asfalto de Long Beach | `tools/blender/pintura.py` |
| Prédio e pátio do box nas pistas de rua | `tools/blender/boxe.py` |
| Gente e equipamento no box, todas as pistas | `legado/godot/vida_box.gd` |
| Zebra, concreto, brita, muros, barrancos, inclinação | tabelas no começo de `tools/geo/bake_taruma.py` |
| Grama, terra e mato (classes lidas da foto) | `tools/geo/solo_taruma.py` |
| Malha, cerca, arquibancada, público, túnel, carros do miolo | `tools/blender/taruma.py` |
| Texturas sintéticas | `tools/geo/texturas_taruma.py` |
| Texturas fotografadas | `tools/geo/texturas_reais.py` (originais em `build/polyhaven`) |
| Árvores | `tools/blender/ramos.py` (folhas) e depois `tools/blender/arvores.py` (plantas) |
| Vegetação, público, ambiente no jogo | `legado/godot/mato.gd`, `legado/godot/publico.gd`, `legado/godot/ambiente.gd` |

## 3. Refazer Tarumã

`tools/cad/venv/Scripts/python.exe tools/geo/refaz_taruma.py` (cerca de 90 segundos). Nunca rode os passos soltos: depois do `bake` e do Blender vêm terra, faixa larga, curva 1 de 2024, zebras de 2025, drenagem e anticorte, e um passo esquecido devolve a pista velha.
O limite do miolo, da curva 2 à 3, segue o pé do barranco desenhado (`ANEL`), não 44 m do eixo.
O morrinho entre a 3 e a entrada do Tala é a tabela `MORRO`: baixo, de grama, cerca de 5 m de largura, com a ponta na estradinha do resgate.

## 4. Fatos de Tarumã dados pelo usuário

- Os pneus de Tala, 8, 9, 3, 2 e 1 ficam encostados em barranco escavado, meio quadrado. A cerca do miolo fica em cima do barranco.
- No Tala a cerca fica no alto do morro, na frente da arquibancada. As duas arquibancadas ficam metros acima da pista.
- Alambrado só na arquibancada da reta até a entrada da 1 e no miolo, onde fica o público.
- Por fora, da curva 2 ao Laço, há um barranco contínuo na borda da mata. As árvores ficam atrás dele, nunca na área de escape.
- O morro que divide a pista na curva 3 não tem cerca: só barranco e pneu dos dois lados.
- Há uma passagem de resgate antes do Tala e um túnel sob a curva 1.
- A zebra do Laço é bem estreita (0,35 m no jogo). A maioria das outras é menos larga do que a foto aérea sugere, e o concreto também.
- Na reta, à direita, um muro de concreto de uns 2 m escora o primeiro barranco. O posto 1 fica em cima dele, e atrás sobe o barranco até o público. A casinha envidraçada da mureta não é mais o posto 1.
- Começo da curva 1, por fora: quatro fileiras de pneus com muro de concreto atrás e alambrado em cima do morro. Onde o morro acaba é um aterro novo, com concreto atrás dos pneus até depois do túnel.
- O muro do box termina na zebra da curva 1, sem linha branca do lado de dentro.
- O muro do box fica encostado na linha branca da pista (0,7 m), do zebrado da entrada até a zebra da 1.
- A entrada do box é toda de asfalto, sem grama no caminho.
- A arquibancada da reta é nivelada e reta, com a cerca no alto, logo na frente dela. Os barrancos não ondulam.
- Zebra mais larga é mais baixa. Cada zebra tem pintura e desgaste próprios (tabela `PINTURA`).
- A entrada do box tem uma pequena chicane: o zebrado branco empurra o carro para a esquerda.
- Não existe arco sobre a reta: só o PSDP, junto à linha de chegada. A largada é com luz verde.
- Nas 12 Horas os carros alinham na diagonal, com os pilotos já dentro. A corrida a pé acabou faz décadas, por segurança.
- Ao lado direito das vagas da largada Le Mans é brita. A pista tem mais grama que barro.

- Referência de qualidade para Tarumã: a pista do Automobilista 2, que segundo o usuário não é escaneada. Serve para comparar em vídeo; nada dela entra no jogo.

## 5. Armadilhas já resolvidas

- Barranco além de 44 m do eixo não cabe na faixa da pista: vira malha própria (veja `ANEL`).
- Filtro de cor sensível demais conta grama seca como terra.
- Tirar árvores expõe a mata distante: confira o horizonte depois.

## 6. Conferência

1. `passareto`, `barreira` e `linha` sem falha (o carro não atravessa nem sobe em nada).
2. Fotos com `tests/vistas.gd` nos pontos alterados, na altura do piloto.
3. Medida de quadros (skill `desempenho`) se entrou objeto novo.

## 7. Pistas de rua (St. Pete, Long Beach)

Ordem: `lidar_pista.py <pista>` (baixa o laser), `confere_laser.py <pista>`, `encaixa.py <pista>` (encosta o traçado no meio-fio), `bake_<pista>.py`, `bake_stpete_box.py` (só St. Pete), `tools/blender/<pista>.py`, importação.

- **Área de escape é a rua que segue reto** depois da curva, na mesma largura, com pneus no fundo e concreto atrás. Nunca alargue a curva inteira. Tabela `RETO` em `bake_stpete.py`; confira na foto quais ruas continuam.
- Onde a copa das árvores esconde o meio-fio, o encaixe pelo laser erra: confira contra a zebra pintada na foto.
- Asfalto: `rugas()` usa os pontos do laser; `FORCA` acima de 0,7 derruba o piloto automático na saída da T10.
- St. Pete: calombo na metade esquerda da segunda reta, 125 m depois da T3; a linha dos carros desvia para a direita.
- A Indy larga sempre em movimento: sem vagas de largada pintadas.
- Arquibancada: `arq()` em `rua.py` recusa degrau a menos de 2 m do muro de qualquer trecho.
