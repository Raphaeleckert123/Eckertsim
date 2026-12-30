# Sigma P1 G5: medidas do modelo

Carro modelado: **Sigma P1 G5 em especificação P2, nº 12 de Jindra Kraucher (Tech Force), azul, Tarumã 2023**. Eixos: `f` à frente do eixo dianteiro, `l` para a esquerda, `z` do chão para cima, em mm.
Origem: **M** medido nas fotos com a câmera calculada, **P** publicado, **E** estimado.

## Qual carro

| Quando | Versão | O que se sabe |
|---|---|---|
| 2017 | Sigma P1 | chassi que virou o nº 12 [1] |
| ago/2023 | nº 12, P2 com a carroceria G5 | estreia em Tarumã, pole em 1:00,854; motor Audi 1.9 turbo preparado pela Overboost, câmbio Ricardo de 6 marchas, rodas de alumínio do mesmo tamanho nas quatro pontas, asa de dois elementos sem DRS [1][2]. **É o modelado** |
| nov/2023 | nº 12 | vence em Tarumã [3] |
| jan/2024 | nº 121 | mesma carroceria e mesma pintura nas Mil Milhas [1] |
| jan/2025 | G5 Evo de fábrica | outro carro por dentro: Chevrolet V8 6.2, câmbio Sadev, 980 a 1.000 kg, 5,20 m x 1,10 m [4][5][6] |
| jul/2026 | nº 12 branco, verde e amarelo | poucas fotos [7] |

**Motor:** o Raphael escolheu o Audi 1.9 turbo (27/12/2026). Fica em `motor_audi19`, em `native/src/carro/car.h`; para trocar de motor, troque essa chamada em `sigma_spec`.

## Medidas

| Item | Valor | Origem |
|---|---|---|
| Entre-eixos | 2880 | M, na escala abaixo; nenhuma fonte publica |
| Comprimento, largura, altura do modelo | 5018 x 2002 x 1102 (1130 com a antena) | M |
| Bitola dianteira, traseira | 1670, 1686 | M na face do aro, E na largura do pneu |
| Pneu | raio 302 na frente e 303 atrás, aro 18 | M |
| Lâmina dianteira | f 1034, z 57 a 156 | M |
| Ponta do bico | f 1003, z 303 | M |
| Crista do para-lama dianteiro | f -71, z 661 | M (quatro fotos) |
| Teto, boca da tomada de ar | z 1014, z 1102 | M |
| Crista do para-lama traseiro | f -2880, l ± 754, z 714 | M |
| Fim da cauda | f -3505 | M |
| Asa | envergadura 1968, bordo de trás a z 832 no centro e 876 na ponta | M nas fotos de corrida |
| Faróis | projetor em l ± 742, z 325, filete de leds por dentro | M |
| Lanternas | redondas, raio 55, l ± 841, z 432 | M |
| Miolo das lanternas, luz menor ao lado, luz de chuva, grade, câmbio, estrutura de impacto, extrator, engate | função `traseira` em `tools/blender/sigma.py` | E |
| Rodas | cinco pares de raios, lábio largo polido | forma M, espessura E |
| Suspensão, câmbio, motor sob os rasgos, assoalho | | E |
| Cabine e volante | duas empunhaduras, sem aro em cima nem embaixo, mostrador central e duas telas | forma lida na cabine do Evo de 2026 [8]; tamanho E |

**O interior do nº 12 de 2023 não aparece em nenhuma foto achada.**

**Escala:** o aro 18 (flange de 492) e a altura publicada do Evo (1,10 m) dão o mesmo fator, com diferença de 0,1%. O comprimento publicado do Evo (5,20 m) pediria um carro 4 a 8% maior e não foi usado.

## Erro

Câmeras: resíduo médio de 1,7 a 3,0 px nos pontos marcados. A foto de cima é mais fraca (± 30 mm).

Contorno do modelo contra o da foto (`tools/blender/sigma_compara.py`):

| Foto | Mediana | 90% abaixo de |
|---|---|---|
| lado, nº 12, Tarumã (l1) | 11,9 mm | 36 mm |
| três quartos, nº 12, Tarumã (l2) | 7,5 mm | 30 mm |
| lado, nº 12 (l3) | 17,2 mm | 126 mm |
| três quartos, nº 121 (sen) | 19,4 mm | 168 mm |
| frente, nº 121 (cov) | 21,1 mm | 47 mm |
| frente parado, nº 121 (fre) | 25,9 mm | 55 mm |
| todas | 16,7 mm | 66 mm |

Os 10% piores são a asa e os retrovisores. **A asa muda de posição entre as fotos:** nas três de corrida o bordo de trás está uns 45 mm mais baixo do que nas paradas, e o modelo segue as de corrida. A foto de trás ficou fora da conta, porque a asa sai do quadro.

## Física

Publicado: motor e câmbio. **Estimado:** peso (960 kg com piloto), potência (385 cv), torque (400 Nm), giro, molas, carga e arrasto.
Calibrado pelos tempos de Tarumã: em prova de 12 carros o jogo faz 1:05,8 na melhor volta e 1:06,3 no pelotão. O carro real fez 1:00,854 na pole e de 1:03 a 1:06 em prova [1][2], então o ritmo está do lado lento.
Sem ABS nem controle de tração (E). O som é o do quatro cilindros turbo que o jogo já tem.

## Luzes

Farol, lanterna, luz de chuva e claridade da cabine ficam em `LuzCarro` (`engine/src/interface/menu.h`), um conjunto por carro. O Sigma corre à noite, como o MC40. Com um carro logo atrás, o farol dele clareia a cabine inteira por dentro, porque os faróis do jogo não fazem sombra.

## Pintura

Azul, faixa branca, filetes, número e bandeira lidos nas fotos. Sem logotipo de marca; o nome no flanco e no teto é o do piloto, em letra comum.

## Em aberto

- entre-eixos medido com trena
- foto da cabine e do volante do nº 12
- foto do cofre do motor
- potência e peso reais

## Como refazer

`python tools/blender/sigma_pintura.py`, depois `python tools/blender/sigma.py`. Precisa de `bpy` e `shapely`. Conferência: `sigma_fotos.py --mascara` e `sigma_compara.py pasta_das_fotos`. As fotos não ficam no repositório.

## Fontes

1. nivelandoaengenharia.com.br/?p=5199 e /en/blog/2023/09/08/tech-analysis-sigma-p1-g5-2/
2. minamotographics.blogspot.com/2023/08/better-than-expected-debut-for-p2-spec.html
3. minamotographics.blogspot.com/2023/11/tech-force-wins-taruma-finale-of-gaucho.html
4. nivelandoaengenharia.com.br/en/blog/2025/01/31/tech-analysis-sigma-p1-g5-evo-2/
5. sadev-tm.com, notícia 325
6. lexicarbrasil.com.br/sigma-p1/
7. expansao.co, julho de 2026
8. dailysportscar.com, 28/08/2026 e 03/09/2026
