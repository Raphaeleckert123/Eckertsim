# Santa Cruz do Sul: estado e decisoes

Feita do zero em 30/12/2026, com o box atual. Nada de outro jogo. **Ainda nao aberta no jogo.** Metodo: skill `pista-por-satelite`.

## Refazer
`tools/geo/santacruz_foto.py` (foto em data/raw) -> `santacruz_fino.py` -> `bake_santacruz.py` -> `modela_santacruz.py`. Pontos lidos: `santacruz_tracado.py` (zebras, box, ruas, britas) e `santacruz_muros.py`. O relevo ja combinado esta em `data/santacruz/mdt5.npy`.

## Fontes
- Planta: Esri/Vantor de 10/09/2025, 0,34 m por pixel, ja com o asfalto novo (reinauguracao de 2025). Eixo inicial: OSM (ODbL).
- Altura: ANA 1:25.000 e Copernicus GLO-30. Os dois batem em ~0,5 m na maior parte do eixo; em cima do tunel a ANA mostra a estrada de baixo, ali vale o Copernicus.
- Muros, pneus, cerca, torre, boxes: vistoria do Nobres do Grid de 2016 (artigo 1927), so consulta. Muro verde: foto da Stock Car de agosto de 2026.

## Conferido
- 14 curvas, 7 para cada lado, como no projeto. Menor raio na curva 9: 31 m (projeto 29,93). Curva 12: 103 m (projeto 120).
- Volta de 3.448 m no centro do asfalto contra 3.531 m publicados (-2,3%). O OSM tambem da 3.456. Nao foi esticada.
- Desnivel 24,5 m: desce da curva 1 ate a ferradura, sobe, desce outra vez e sobe ate a reta por cima do tunel.
- `velopark_test` com o arquivo de Santa Cruz: tudo certo.

## Estimado, conferir com o Raphael
Inclinacao das curvas (ate 4,5%; o projeto fala em 1,5 a 8%), altura das zebras e dos barrancos, linhas de velocidade do box, vagas (21 de 8 m), cor atual dos boxes e da torre (amarelo e de 2016), vao do tunel, posicao dos postes. O "bump" antes da entrada do box, citado em 2016, nao foi feito: a pista foi recapeada depois.

## Falta
Publico, ambiente, luzes acesas, postos, cameras de TV, placas de distancia, guaritas dos fiscais, texturas dos predios. Robos so com autorizacao.
