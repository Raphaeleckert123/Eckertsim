# Campeonatos gauchos no jogo
O que o jogo segue dos regulamentos, de que ano, e o que e estimativa nossa (E). O codigo esta em `native/src/corrida/campeonato.h` (tabela), `grade.h` (grid) e `janela.inc` (prova por tempo e paradas).

## Fontes
- Super Turismo RS (CGST), regulamento de 2021 da FGA: https://www.fgars.org/wp-content/uploads/2021/09/SUPER-TURISMO-2021-FINAL.pdf
- Endurance Gaucha, regulamento de 2022 da FGA: https://www.fgars.org/wp-content/uploads/2022/02/Endurance-Ga%C3%BAcha-2022.pdf
- Mudancas de classes em 2024 e 2025 (P1 de volta, GT2): paginas dos campeonatos em nivelandoaengenharia.com.br. Resultados de 2026: noticias das etapas.
- Os regulamentos de 2023 em diante nao foram achados em PDF. Se aparecerem, basta trocar os numeros da tabela.

CGST foi lido como Campeonato Gaucho de Super Turismo; o site Curva do S usa a sigla assim em 2026.

## Regras no jogo
| Regra | Super Turismo RS (2021) | Endurance RS (2022) |
| --- | --- | --- |
| Prova | 2 h (uma etapa de 6 h) | 2 h |
| Largada | lancada, dois a dois; relargada em fila | igual |
| Paradas obrigatorias | 2 em 2 h, janelas de 15 min | 2 em 2 h; a janela sai em cada etapa, usamos 15 min (E) |
| Parada minima, entrada a saida do box | 4 min | 4 min |
| Limite no box | 60 km/h | 60 km/h |
| Nao parou na janela | menos 6 voltas | menos 15 voltas |
| Parada curta | menos 2 voltas, mais o tempo que faltou | menos 1 volta, mais o tempo que faltou |
| Pontos por classe | 100 80 65 55 45 40 35 30 25 20 | 100 80 65 55 50 45 40 35 30 25 |
| Para pontuar | 75% das voltas do vencedor da classe | igual |

Pontos da primeira etapa; em 2021 e 2022 eles sobem a cada etapa. Os totais de 2026 indicam 100 por vitoria em todas (deducao).

Em prova mais curta que 2 h, a parada minima, a janela e as voltas perdidas encolhem na mesma proporcao (E). A janela nunca dura menos que uma volta e meia, e a perda nunca e menor que uma volta.

## Classes
| Carro | Super Turismo RS | Endurance RS |
| --- | --- | --- |
| Sigma P1 G5 | nao aceito: corre como convidado, sem pontos | P1 |
| Sigma P1 G5 V8 | nao aceito: corre como convidado, sem pontos | P1 |
| MC Tubarao MC40 | GT (correu e venceu nela) | P2, proposta nossa: o chassi vem do MR18, que e P2 |
| Metalmoro MRX | Prototipos, proposta nossa | P2 |
| Metalmoro Vettore | Prototipos, proposta nossa | P4 |
| Aldee Spyder | Prototipos (o regulamento cita o chassi) | P4 |
| Aldee 118 | GT | P4 |
| Dallara IR-18 | nenhuma | nenhuma |

Sem carro no jogo: TS, T1, T2, TR e TL no Super Turismo; P3, GT1, GT2 e GT no Endurance.

## Equilibrio
- Peso: o carro recebe lastro ate o minimo da classe, mais 80 kg de piloto (E) e meio tanque. Minimos: Spyder e Vettore 650 kg no Super Turismo e 640 no Endurance; MRX 685 e 740; Aldee 118 730 e 640. MC40 e Sigma ficam com o peso do jogo.
- Potencia no Endurance: MRX com 76% e Aldee 118 com 90% (E). O regulamento de 2022 deixa a organizacao ajustar qualquer carro; o valor e nosso, para a P1 ficar na frente da P2 e a P4 disputar entre si. Em Taruma, robos: P1 perto de 1:06, P2 1:08 a 1:09, P4 1:11 a 1:13.
- Tamanho para batida: medido no modelo de cada carro.

## Ainda nao tem
Troca de piloto, tabela de pontos da temporada e a pontuacao crescente por etapa.

## Carro novo
1. Ponha o carro em `rede::modelo()` (sala.h) e em `CARROS` (menu.cpp), como sempre.
2. Uma linha em `carros_prova()` com o mesmo id: classe em cada campeonato, tamanho do centro de massa ao bico, a traseira e a lateral, peso minimo e potencia.
O grid, o placar, o online e os modelos da cena saem dai.

## Ensaios
- `classes_test <pasta/pista> <1|2> [carros] [min] [semente] [lugar] [paradas]`: prova inteira sem tela, com classes, pontos e batidas.
- `parada_test <pasta/pista> <carro> [carros] [campeonato]`: parada no box de cada modelo.
- `online_test` com `CAMP=2 MIN=3 FIM=1`: servidor e jogadores com carros diferentes ate a bandeirada.
- Servidor dedicado: `--campeonato=endurance --minutos=60 --paradas=1`.

## Estado em 0.6.1
- Taruma: corridas de 12 a 20 min com 20 carros quase sempre sem safety car. Batida provocada: a amarela dura de 4 a 9 min, com quase todos parando no box.
- Pistas de rua (St. Pete e Long Beach): os robos se tocam nas primeiras curvas e a amarela pode tomar a maior parte da prova. Ja era assim com um carro so.
- Noite: MRX, Spyder, Vettore e Aldee 118 so correm a noite com o suporte de farois ligado no menu; cada carro acende as luzes do proprio modelo.
