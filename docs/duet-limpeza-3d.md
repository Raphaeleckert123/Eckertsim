# Tarefa para o Duet: limpar (sanitizar) os carros do Tripo

Repositorio https://github.com/Raphaeleckert123/Eckertsim, branch `0.6.1.2` . Esta tarefa e so do DTR-01, que ainda nao comecou.
O GLB original vem do usuario e **nao entra no repositorio**. Nao gerar nada novo no Tripo nem gastar credito dele.

## Em andamento (usuario, 30/12/2026)
Acabamento do Aldee Spyder, Vettore, Aldee 118, Sigma e MRX (para-brisas, pecas soltas, traseira do Sigma, cockpit) no ramo `carros/polimento-0612`, que o usuario autorizou. O Duet nao junta nada na `0.6.1.2`. Enquanto isso, ninguem mais mexe em `game/carros/` e `tools/tripo/carros/` desses cinco.

## Ler so isto
`docs/carros_tripo.md` (passos e ferramentas em `tools/tripo/`) e `docs/dtr01.md`.

## Fazer
1. Abrir o GLB, soldar pontos, tirar faces duplicadas, ilhas soltas e pecas de dentro que nao aparecem; normais para fora.
2. Nivelar pelos quatro centros de roda, conferir a simetria e tapar buracos.
3. Separar carroceria, quatro rodas, piloto, volante, vidros, asa e luzes. Pivo de cada roda no centro dela.
4. Descartar a textura do Tripo: cada cor vira um material. Sem logotipo de marca.
5. Reduzir para cerca de 150 mil triangulos na carroceria e 10 mil por roda, sem perder a silhueta.
6. Entre-eixos e estimado enquanto o usuario nao informar: marcar como estimado em `docs/dtr01.md`.

## Entregar
Scripts em `tools/tripo/carros/dtr01*.py` e o GLB limpo em `game/carros/dtr01/`, com um commit so. Rodar `tools/tripo/confere.py` uma vez e dizer o que passou e o que falhou. Sem prints em serie, sem mexer em fisica, menu ou outros carros.

Depois o Claude confere as medidas, ajusta o que faltar e coloca o carro no jogo.
