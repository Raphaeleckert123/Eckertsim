---
name: desempenho
description: Como medir e corrigir travadas, engasgos e quadros baixos no IndySim. Use quando o jogo estiver lento ou instável, e depois de acrescentar árvores, público, carros, espelhos, sombras ou texturas pesadas.
---

# Desempenho no IndySim

Meça antes de mexer. A máquina de referência é um Ryzen 7 5700X com RTX 4060, em 2560x1440.

## 1. Medir

1. Confirme que o jogo do usuário está fechado: dois jogos na placa estragam a medida. Nunca feche o dele.
2. `tests/peso.gd` com `--graficos` mede os quatro níveis em corrida cheia.
3. `tests/perfil.gd` mostra quanto cada parte do código gasta.
4. `tests/conta.gd` conta os objetos da cena.

## 2. Ler o resultado

| Sinal | Causa provável |
|---|---|
| Quadro bem maior que o tempo da placa | processador: objetos soltos demais |
| Tempo da placa perto do tempo do quadro | placa: triângulos, sombra, resolução |
| Média boa e "muda entre quadros" alta | trabalho em quadros alternados ou pico isolado |

Olhe sempre o 1% pior e a variação, não só a média: é isso que o piloto sente.

## 3. Referência (Tarumã, 20 carros, 24/12/2026)

| Qualidade | Quadros por segundo | 1% pior |
|---|---|---|
| Baixa | 157 | 8,9 ms |
| Média | 123 | 10,1 ms |
| Alta | 76 | 14,0 ms |
| Ultra | 58 | 18,2 ms |

Antes da correção: 72 quadros, 1% pior de 26,1 ms.

## 4. O que já foi aprendido

- Peça solta custa processador em todo quadro. Modelo repetido passa por `legado/godot/junta.gd`, que mantém separadas só as partes móveis.
- Árvore, público e pneu usam MultiMesh em talhões grandes, com folha e casca na mesma malha.
- Desenhar o retrovisor quadro sim, quadro não economiza na média e dá engasgo. Desenhe sempre, mais leve.
- O som é gerado em fio próprio. Só na gravação de vídeo ele acompanha o quadro.
- Opção pesada nova entra nos níveis de `legado/godot/graficos.gd`.
