# Guapore: estado e decisoes

Fazer do zero na branch `0.6.1.2`. As versoes do Muse e do ChatGPT estao com defeito: nao usar. Nada de outro jogo entra no repositorio.

## Decidido pelo usuario
- Referencia principal: Guapore do AMS2, pela telemetria das voltas (`tools/geo/grava_ams2.py centro|esquerda|direita|box`). Os pacotes `.bff` nao sao abertos.
- Reforma: escapes novas na 1, na 2, no Tunel e no Radiador, de **brita funda e areia**. O tamanho se mede no satelite; nao copiar do AMS2, que pode ser antigo.
- Pitlane, boxes e torre: pelo **projeto da reforma**, nao pelos antigos.

## Medido
- Eixo publico (OSM, ODbL, com credito): 3.077 m. Largura publicada: 14 m, reta 17 m.
- Mod do Assetto: metade da volta passa de 5 m de diferenca do eixo (ate 16 m) e so 4 m de desnivel, contra cerca de 11 m do relevo publico. Nao serve para altura.

## Projeto da reforma (18/12/2026)
- 7.450 m2, concreto pre-moldado, terracos virados para a pista, boxes, torre, ambulatorio, sala de ambulancias, centro de eventos; antigos demolidos; 24 meses a partir da ordem de inicio.
- Sem numero de boxes, medidas nem desenho do pitlane nas materias. Imagem do projeto: https://www.jornaldocomercio.com/_midias/jpg/2026/12/18/760x541/1_gbf_729-12177534.jpg

## Proximo
1. Uma olhada no satelite (escapes, pitlane) e uma na imagem do projeto. Uma so de cada.
2. Voltas no AMS2 -> altura e inclinacao -> modelar.

## Mudancas de rumo (usuario, 30/12/2026)
- Sem voltas no AMS2: altura pelo relevo publico; inclinacao estimada por curva, para o usuario corrigir.
- Zebras na posicao do satelite e na **cor atual**.

## Volta descrita pelo Nobres do Grid (2016 e 2010)
1. Reta: ~600 m da largada a curva 1, ~17 m de largura, grama larga a esquerda.
2. Curva 1: mais de 180 graus, raio longo, inclinacao acima de 10 graus, pneu contra barranco de terra.
3. Curva 2, Caetano Antinolfi: direita, bem inclinada; pneu em guard-rail do meio em diante, muro de concreto ate o fim da zebra de saida.
4. Reta ate o Tunel: concreto do tunel avanca ~70 cm e estreita a lateral.
5. Tunel: mais de 180 graus, freada forte, inclinacao acima de 10 graus.
6. Radiador: rapida, muro de concreto e duas fileiras de pneu; segunda barreira recuada na saida; desnivel de mais de 2 m atras do muro; zebra pequena na saida.
7. Esses: a menor inclinacao da pista, guard-rail e pneus, grama.
8. Vitoria: 180 graus, raio longo, bem inclinada, barranco atras do guard-rail; zebra de saida mais larga que as outras.
9. Box: entrada logo depois da Vitoria com um S suave, saida rapida antes da 1, pista de box estreita, muro sem alambrado. 40 boxes antigos.
Asfalto: recape total em 2010 e nova obra em 2014, com mudancas em varios pontos. Em 2016 nao havia caixa de brita: as da 1, 2, Tunel e Radiador sao posteriores.

## Medido em 30/12/2026
- Relevo: a grade fina da ANA (a mesma de Taruma) cobre Guapore. `tools/geo/guapore_relevo.py` -> `data/guapore/relevo.npz`. Pista entre 461 e 477 m; ruido curto de 0,55 m, alisar antes de usar. Nao serve para inclinacao lateral.
- Foto: `tools/geo/guapore_foto.py` (so em `data/raw`). Ja olhada; data da foto desconhecida.
- Sentido anti-horario. s = 0 no tunel (ponte do OSM). O eixo do OSM sai do centro do asfalto em alguns trechos (visto perto de s 2100-2200): recentrar pela foto antes de assar.

| Curva | s (m) | Lado | Giro | Raio minimo | Altura |
|---|---|---|---|---|---|
| 1 | 2295-2550 | esquerda | 188 | 61 | 468 -> 463 |
| 2, Caetano | 2620-2780 | direita | 123 | 48 | sobe para 469 |
| Tunel | 35-265 | esquerda | 189 | 50 | 468 -> 470 |
| Radiador | 550-690 | direita | 62 | 98 | sobe, topo da volta em 750 (475) |
| Esses | 955-1095 e 1135-1225 | esquerda e direita | 90 e 47 | 67 e 87 | desce para 468 |
| Vitoria | 1265-1500 | esquerda | 156 | 68 | 469 -> 471 |

- Na foto: faixa clara larga por fora da 1 (2270-2480), terra clara por fora da 2 (2700-2950), caixa marrom por fora do Radiador (620-800). No Tunel nada aparece: escape nova a estimar.
- Usuario: caprichar no que vem **depois da zebra** (grama, terra, brita, desnivel).

- Zebras: **verde, branco e vermelho**, bandeira da Italia (usuario, 30/12/2026).

## Feito em 30/12/2026: pista da fisica
- `tools/geo/guapore_eixo.py` (eixo e faixa retificada) e `tools/geo/bake_guapore.py` -> `game/pistas/guapore/guapore.trk` e `.box`. Nao aberta no jogo ainda.
- 3.039 m no centro do asfalto da foto (oficial 3.080; o OSM passava por fora nas curvas), desnivel 9,0 m, largura 12,0 a 16,6 m, volta prevista de 61,9 s com o carro generico do script.
- Zebras, brita da 1, da 2 e do Radiador, muros e boxes lidos na faixa. ESTIMADOS: inclinacao (1 e Tunel 10,5 graus; 2, 8; Vitoria 7,5; Radiador 6; Esses 1,5), alturas de zebra, brita do Tunel, pista de box.
- s agora comeca na largada: curva 1 em 590-850, 2 em 920-1080, Tunel 1405-1630, Radiador 1905-2045, Esses 2310-2560, Vitoria 2615-2840.

Falta: malha visual (asfalto, zebra verde-branco-vermelho, brita, muro, pneu, guard-rail, tunel, boxes do projeto, mata), registro no menu e na lista de pistas da rede, abrir uma vez no jogo.

## Referencia (usuario, 30/12/2026)
A malha do Assetto e a **mais proxima da pista real**: altura, inclinacao e largura vem dela, como numeros (`tools/geo/guapore_ref.py`). Isso substitui as estimativas acima (1: 4,5 graus; 2: 3,4; Tunel 5,8; Radiador 1,5; Esses 5,7 e 2,9; Vitoria 5,8; largura 14 m, reta 18). Posicao, zebras e escapes novas continuam do satelite: o tracado dela sai ate 16 m do lugar. Nenhuma malha entra no repositorio.

## 30/12/2026: primeira versao no jogo
- `tools/geo/modela_guapore.py` gera a malha (946 mil triangulos) e a mata (7.500 arvores). Guapore esta no menu e na lista da rede, ate 20 carros.
- Refazer: `guapore_eixo.py` -> `bake_guapore.py` -> `modela_guapore.py`.
- Aberta uma vez no jogo: quatro vistas certas; piloto automatico foi da largada ate s 2145 (passou por 1, 2, Tunel e Radiador). NAO testado: volta completa, corrida, boxes, online.
- ESTIMADO: predio dos boxes (230 x 16 m, dois pisos, 40 vaos), torre, brita do Tunel, serra ao fundo. O tunel so tem as muretas: falta a passagem por baixo. Faltam kartodromo, lagos, casas, publico e arquibancada.
- Nao ha passarela do box: foi demolida (usuario).

## Correcoes do usuario e do onboard (30/12/2026)
- Sem portico na reta. O lado direito da reta e **plano**, com o **camping** ali.
- Inclinacao pela velocidade de um onboard com telemetria (`guapore_onboard.py`), erro tipico de 3 graus: 1 = 8, 2 = 7, Tunel = 8, Radiador = 5, Esses = 5,5 e 2, Vitoria = 7,5. A volta pelo velocimetro (3.009 m) confere com a nossa linha (2.970 m).
- Esses: a malha de referencia esta fora do satelite ali (+7,9 m em s 2300, -7,6 m em 2420), aviso do usuario confirmado. Aqui valem o satelite (posicao, largura 16 m) e a media entre ela e o relevo publico (altura).

## Segunda versao (30/12/2026)
- Reta dos boxes agora e reta de verdade: a borda lida da foto ondulava 2 m. A linha dos robos tambem segue reto nela.
- Escape do Radiador acompanha a caixa de brita; barrancos rasteiros (0,5 m); saida do box so com guard-rail a esquerda e linha branca; entrada com chicane, linha comprida desde a curva 8 (foto) e travessa na boca.
- Miolo so com as arvores soltas da foto. Zebra alargada na saida da 2 e na Vitoria. Clube da AGA, lagos, kartodromo, vias e agulhas pela foto e pelo OSM.
- Predio novo: 24 boxes de 10 x 10 m (projeto de 7.450 m2 noticiado); torre com medidas ESTIMADAS pela imagem do projeto.
- Placas de frenagem 150/100/50 em pe na lateral. Postos em s 572, 835, 1012, 1946 e 2933 vistos na foto; os outros ESTIMADOS. Painel eletronico em cada posto: amarela e SC alternando, verde por 10 s, quadriculada e azul (vale para a pista toda, ainda nao por setor).
- Robos no box: `entrada_box_test <trk> <mc40|road> 5 <litros>`; os quatro param e voltam. Antes batiam num resgate estacionado dentro do box (a escolha do lugar ignorava o pit).
- FALTA: passagem do tunel por baixo, colisao dos veiculos de servico, corrida completa e online.

## Terceira rodada (usuario, 30/12/2026)
- Largura lida na foto esticada ao longo da pista: 11 m na reta, 12 a 16 m no resto (antes 14 a 18, da malha de referencia).
- Zebras: largas so na saida da 2 e na ultima curva; as outras tem 45 cm de largura e 7 cm de altura (altura ESTIMADA).
- Linhas do box pela foto: a de entrada sai da borda em s 2813 e volta em 2898; a saida e uma faixa entre duas linhas continuas, que entra na pista entre s 394 e 515. O chao da faixa e plano com a pista (acabou o desnivel).
- Reta, lado direito: arbustos e panos no muro, camping colado nele. Mata ate a borda da foto (15,5 mil arvores).
- Jardim (usuario): hortensias, agapantos, touceiras, vasos e flores do gramado, feitos no gerador, no clube, predio, casas, lagos, camping e pe dos muros. Posicoes ESTIMADAS. Barranco do Radiador sobe devagar atras do muro.
- Entrada do box refeita pela foto ampliada: uma linha so, do traco atravessado (s 2812) ate 2896, com 3 a 5 m de asfalto por fora; sem pintura na borda ate o canteiro.
- Boxes (usuario): muro colado na pista com linha rente, sem folga; pitlane estreito (muro 9,3 m, faixa rapida ate 13,75, vagas de 10 m riscadas ate 19,4, garagens em 20); equipamento dentro das garagens (chave garagem no .box, vagas.h). Robo olha 27 m de vagas ocupadas quando o passo e menor que 11 m.
- Video multiclasse: --misto --carros 18 --vista 3 (camera de TV troca de carro a cada 8 s; sem o IR-18).
- Reta (usuario): linha esquerda a 9,02 m junto do muro, sem quebra na chegada (s 2912 a 3012); no meio da reta ESTREITA de 9 para 5,5 m entre s 206 e 236, com canteiro: existe no real, nao tirar. Pista alarga so depois de s 580. Inclinacao pela metade (max 4 graus).
- Escape (usuario): segue o plano da pista ate o muro; so atras dele desce para o terreno. Brita afunda e sobe em 5 m. Conferir com `escape_test`.
- Resgate (usuario): safety car, duas caminhonetes e ambulancia ficam no fim do box, atras do muro (`resg_s` no .box). Conferir com `resgate_test`.

## 31/12/2026: ajuste pela foto de 12/09/2025
Eixo do Tunel, muros, brita da 1 e zebra antes da 2 corrigidos no `bake_guapore.py`; ver `docs/pistas-rs-conhecimento.md`. `escape_test` passou (154 saidas, pior 0,09 m). `carros_novos_test`: so o spyder falha, e ja falhava com a pista antiga. Inclinacao e altura de zebra seguem estimadas.

## Reta e saida do box (01/01/2027, pedido do Raphael)
- A reta vai de s 2860 a 570 e e UMA linha, ancorada em 9 pontos da borda direita da foto (erro ate 0,3 m). Nao alinhar mais pelo eixo lido, que ondula.
- Linhas de saida do box lidas na foto esticada: quase retas ate s 314, encostam na pista em 405 a 440, a de dentro acaba em 517.
- Conferir sempre: `confere_retas.py` (medida) e `confere_tira.py` (foto esticada com as bordas por cima). Refazer: `refaz_rs.py guapore` (os passos soltos perdem fardos e drenagem).

## 01/01/2027: direita da reta e escape da 2

- Muro da direita da reta relido na foto a partir do eixo reto (s 2828 a 640), com o degrau em 2943. Camping, arbustos e publico seguem o muro.
- Zebra da saida da ultima curva encostada na borda da foto (largura da pista de 2790 a 2930).
- Escape da 2: brita, muro e aterro comecam em s 1010. Antes disso e gramado aberto (foto e Raphael).
