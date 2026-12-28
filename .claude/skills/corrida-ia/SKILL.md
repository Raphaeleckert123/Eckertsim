---
name: corrida-ia
description: Como ajustar e testar os pilotos da IA, largada, amarela, safety car, resgate e relargada no IndySim. Use antes de mudar ritmo, ultrapassagem, desvio de acidente ou regra de corrida, e quando o usuário disser que a IA está lenta, batendo ou travada.
---

# Corrida e IA no IndySim

## 1. Onde mexer

- Pista mista e de rua: `native/src/corrida/misto.inc`
- Oval, bandeiras, safety car e resgate: `native/src/corrida/race.h`
- Avisos do spotter: `legado/godot/spotter.gd`

## 2. Alvos

| Carro e pista | Ritmo de prova |
|---|---|
| MC40 em Tarumã | líder em 1:08, pelotão até 1:09,5 |
| MC40 em classificação | 1:05, volta que frita o pneu |

Balançar o carro na reta (serpente) para fugir do vácuo só existe no oval. Esquentar pneu na amarela existe em todas.

## 3. Testar

| Teste | Mostra |
|---|---|
| `ritmo_test <trk> <mc40 ou road> carros voltas nivel semente` | volta do líder, do pelotão e do último; onde foi a primeira batida |
| `rua_test <trk> carros voltas semente` | quem termina, toques, ultrapassagens |
| `amarela_test <trk> <0..3>` | acidente, resgate e relargada |
| `aquece_test <trk>` | temperatura ganha na amarela |
| `race_test <trk>` | prova no oval |

1. Meça a versão atual com pelo menos 5 sementes.
2. Mude uma coisa por vez e compare as variantes em paralelo, com as mesmas sementes.
3. Só aceite se nenhuma semente piorar em batida. Uma corrida boa não prova nada.
4. Rode também a outra pista mista e o IR-18.

## 4. O que já foi aprendido

- A folga atrás de outro carro nas curvas é necessária: sem ela o pelotão bate.
- As batidas por excesso de ritmo aconteceram na curva 1 da primeira volta. Por isso o ritmo só é solto depois dela.
- O piloto precisa olhar o grupo inteiro de carros parados, não só o mais próximo.
- Batida na volta 3 pode nascer em outra curva: um carro raspa no muro, anda devagar e a fila bate nele depois. Rastreie o primeiro toque, não o acidente.
- Pneu gasto faz a frente abrir mais a cada volta. O piloto reduz o ritmo (`cede`) em vez de tirar o pé no meio da curva, que causa batida atrás.
- No meio de um S o carro da frente parece estar ao lado. Compare o afastamento a partir da linha, não da pista.

- Três ajustes por carro em `car.h`: `cautela` (ritmo da primeira volta), `aperta` (ritmo extra com pneu quente) e `teme` (desconto na curva
  por andar no ar sujo). `quente()` só libera o ritmo entre 30 e 70 s depois da verde. Com `teme` baixo Tarumã bate; com `aperta` de 2% St. Pete perde roda.

## 5. Falhas conhecidas

- Relargada: um dos quatro casos em Tarumã e os casos 0 e 1 em St. Pete.
- `race_test` em Indianápolis: sementes 2 e 5.

## Limite do carro

O ritmo da IA não prova o carro: ela usa só parte da aderência (`uso`, `freia`, `traciona`) e o jogador usa o resto. Ao mudar aderência,
asa, arrasto ou potência, rode também `limite_test <trk> <mc40|road>` e compare a volta prevista em 90% com a classificação real.

## Oval: o que segura a disputa

- `acao_test <trk> 150 <semente>` mede distancia, trocas e batidos. Use 12 sementes: uma so engana.
- O lider no ar limpo nao pode contornar mais rapido que o pelotao, senao foge do vacuo e ninguem passa (`vcurva`, `perda`, `poupa`, `caca`).
- Lado a lado precisa de `sep_oval` 3,2 m entre centros; com 2,65 os carros se encostam na curva e engavetam.
