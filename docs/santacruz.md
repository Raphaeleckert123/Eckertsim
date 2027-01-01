# Santa Cruz do Sul: estado e decisoes

Feita do zero em 30/12/2026, com o box atual. Nada de outro jogo. **Ainda nao aberta no jogo.** Metodo: skill `pista-por-satelite`.

## Refazer
`tools/geo/santacruz_foto.py` (foto em data/raw) -> `santacruz_fino.py` -> `santacruz_zebras.py` -> `santacruz_chao.py` -> `bake_santacruz.py` -> `modela_santacruz.py`. Pontos lidos: `santacruz_tracado.py` (zebras, box, ruas, britas) e `santacruz_muros.py`. O relevo ja combinado esta em `data/santacruz/mdt5.npy`.

## Fontes
- Planta: Esri/Vantor de 10/09/2025, 0,34 m por pixel, ja com o asfalto novo (reinauguracao de 2025). Eixo inicial: OSM (ODbL).
- Altura: ANA 1:25.000 e Copernicus GLO-30. Os dois batem em ~0,5 m na maior parte do eixo; em cima do tunel a ANA mostra a estrada de baixo, ali vale o Copernicus.
- Muros, pneus, cerca, torre, boxes: vistoria do Nobres do Grid de 2016 (artigo 1927), so consulta. Muro verde: foto da Stock Car de agosto de 2026.

## Conferido
- 14 curvas, 7 para cada lado, como no projeto. Menor raio na curva 9: 31 m (projeto 29,93). Curva 12: 103 m (projeto 120).
- Volta de 3.454 m no centro do asfalto contra 3.531 m publicados (-2,3%). O OSM tambem da 3.456. Nao foi esticada.
- Desnivel 24,5 m: desce da curva 1 ate a ferradura, sobe, desce outra vez e sobe ate a reta por cima do tunel.
- `velopark_test` com o arquivo de Santa Cruz: tudo certo.

## Estimado, conferir com o Raphael
Inclinacao das curvas (ate 4,5%; o projeto fala em 1,5 a 8%), altura das zebras e dos barrancos, linhas de velocidade do box, vagas (21 de 8 m), vao do tunel, posicao dos postes. O "bump" antes da entrada do box, citado em 2016, nao foi feito: a pista foi recapeada depois.

## Falta
Publico, ambiente, luzes acesas, postos, cameras de TV, placas de distancia, guaritas dos fiscais, texturas dos predios. Robos liberados em 01/01/2027.

## Correcao fina de 31/12/2026
- **Ondulacao lateral**: a leitura ponto a ponto dava 33 trocas de sinal de curvatura por volta. `santacruz_fino.py` agora ajusta a borda com rigidez alta em reta e arco e solta nas transicoes: 13 a 20 trocas, com 9 a 11 cm em media ate a linha branca medida (p95 0,33 m). Rigidez igual na volta toda achata as curvas 2 e 3: nao usar.
- **Curvas 2 e 3 (S em descida)**: as zebras largas e brancas enganavam a busca e a borda ficava ate 1 m fora. Agora a borda e a face de dentro da zebra. A foto mostra o mesmo eixo antes e depois da reforma; o que mudou foi a zebra (2 m, com blocos escuros do lado da pista). Altura dela: ESTIMADA em 7 cm.
- **Zebras**: 20, cada uma com inicio, fim, largura e blocos medidos (`zebras.json`). Bloco branco de ~2,4 m a cada 6,2 m.
- **Chao** (`santacruz_chao.py`): copas de arvore e terra exposta pela cor da foto, vias centradas na faixa escura (pista dupla leste, anel, ramos, rodovia). Arvore so nasce onde ha copa.
- **Motor**: Santa Cruz usa o mapa de solo do jogo (`solo_santacruz.png`, G = terra, 1120 x 980 m a partir de x -560, y 690), como Taruma; grama um pouco mais seca (`relva[1]` .45).

## Mods de outros simuladores (31/12/2026)
- O mod de Santa Cruz mais usado no Assetto (vhe_santacruz) e conversao da pista da Reiza. So consulta visual por fotos publicas; nenhum numero, malha ou textura entrou aqui. Nao usar para altura nem inclinacao sem o Raphael pedir: seria medir a Reiza.
- Boxes e torre: verdes. Confirmado no satelite de 09/2025 (torre); o amarelo era de 2016.
- Zebra: branca, verde e azul, confirmado pelo Raphael em 31/12/2026. Ordem (branco, verde, azul no sentido da volta) lida fraca na foto: conferir.
- Salsicha no S em descida (curvas 2 e 3), apontada pelo Raphael: faixa branca continua na foto, centro a 1,6 m da borda, ~0,7 m de largura. ESTIMADOS: altura (8 cm acima da zebra) e perfil. Fica no `.box` (`salsichas`, `salK_*`), lida por track.cpp; teste `native/tests/salsicha_test.cpp`.
- Raphael, 31/12/2026: salsicha AMARELA (na foto de 09/2025 ela sai branca) e pneus PRETOS, sem pintura.
- Raphael, 31/12/2026: ha asfalto de tolerancia atras das zebras do S. Feito com 2,5 m alem da salsicha e 8 m de sobra na saida, em asfalto no visual e na fisica. MEDIDAS ESTIMADAS (`TOL_S`, `TOL_PONTA`): a foto de 09/2025 nao mostra.
- Conferido em 31/12/2026 atras das 20 zebras no satelite de 09/2025: asfalto alem da zebra so por fora da curva 1 (ja estava no modelo). Nas outras a foto mostra grama, terra ou brita. O Raphael desconfia que haja mais tolerancia de asfalto feita depois: falta ele dizer as curvas ou uma foto de 2026.

## Vistoria curva a curva (31/12/2026, pedida pelo Raphael)
- A brita aparecia na tela e a fisica tratava como grama. `brita_da_malha.py santacruz` passa a brita da malha para o .trk: **rodar sempre depois do bake**. Segura 3 a 4 vezes mais que a grama (`brita_segura_test`).
- Emendas curtas de muro fechadas na fisica (s 995, 2843, 3017, 3237).
- Nao mexido: o relevo, que ele mandou voltar. Lombada mais forte: s 808 a 831, 0,55 g.
- Resolvido (31/12/2026): faixa branca lisa a direita em s 3220 a 3300, como no satelite; asfalto sem trinca nem remendo (novo de 2025); muro da entrada do box na posicao da foto; limite do miolo sem degrau (s 1970).

## Arquibancadas e publico (usuario, 01/01/2027)
- Referencia: passeio do Nobres do Grid (artigo 1927). Duas de concreto em frente a reta, um nivel so, frente sobre pilares acima do barranco, sala embaixo e telhado com mesas atras. Altura lida na foto da reta: primeiro degrau cerca de 4,6 m acima da pista (ESTIMADO).
- `tools/geo/vida.py santacruz` depois de `modela_santacruz.py`: publico, tendas entre as duas, praca ao norte e ao sul, gente na cerca. So visual.

## Sobe e desce refeito (01/01/2027, pedido do Raphael)
- As ondas de 1 a 2 m eram ruido da grade de satelite (30 m) copiado para o asfalto. Agora `perfil()` em `bake_santacruz.py` ajusta rampas continuas a grade, com um sentido so por trecho (tabela `TRECHOS`), lido no texto e nas fotos do chao do passeio do Nobres do Grid (artigo 1927).
- Resultado: 0,55 m de diferenca media para a grade (1,9 m no pior ponto), rampa de -3,7 a 3,5%. ESTIMADOS: os limites de rampa de cada trecho.
- O terreno acompanha a pista (`assenta()`, gravado em `data/santacruz/mdt5_pista.npy`, usado tambem pelo `modela_santacruz.py`).
- Saida do box: a linha de fora vai ate s 174 e o asfalto e corrido entre ela e a pista. A reta principal tem curva de verdade depois de s 150: confere com a foto.
- Refazer: `tools/geo/refaz_rs.py santacruz`.
