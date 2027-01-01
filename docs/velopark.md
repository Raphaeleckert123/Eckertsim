# Velopark: estado e decisoes

Feito do zero em 30/12/2026. Nada do mod VHE (conversao da pista da Reiza) foi usado, nem numeros. Do pacote do Grok so entrou o eixo do OSM, como ponto de partida.

## Refazer
`tools/geo/velopark_foto.py` (foto em data/raw) -> `velopark_piso.py` -> `velopark_fino.py` -> `velopark_muros.py` -> `bake_velopark.py` -> `modela_velopark.py`. Os pontos lidos na foto ficam em `velopark_tracado.py`: bordas, zebras, box, marcas pintadas e trilhas. `velopark_muros.py` tem os muros (as listas MURO_E/MURO_D antigas so servem de base para ele): a fisica e a malha usam a mesma linha. `fino.npz` = bordas ajustadas na linha branca; `piso.npz` = asfalto e terra separados por cor.

## Decidido pelo usuario
- Box: o atual, no infield. Sai pela esquerda na reta leste, passa na frente dos galpoes, cruza para a faixa da arrancada e volta por dentro do grampo sul. **Dentro da arrancada nao ha marca de box**: a pintura termina na entrada e reaparece na saida. **O limitador tambem acaba ali** (`lim1`) e nao volta na saida.
- **Robos so depois, com autorizacao dele.** Nada foi treinado (falta a pasta `ia`) nem testado com robo. O carro de seguranca e os fiscais ainda supoem box a direita (`race.h`, `misto.inc`).

- **So existe muro e barreira de pneu no autodromo, nenhum guard-rail** (corrigido por ele em 30/12).
- **As retas sao retas**: `RETAS` em `velopark_tracado.py`, medidas na linha pintada (residuo de 2 a 10 cm). Nao deixar a leitura automatica curvar nada ali.
- Ha barranco por fora da reta oposta e no fim dela. O relevo da ANA so mostra a subida no trecho norte; altura (2,2 a 2,8 m acima do pe do muro) e forma sao ESTIMADAS ate ele confirmar lado e altura. No trecho norte (freada da curva da vitoria) o barranco passa do alto da tela: 3,2 a 4,7 m, visto em foto.

## Motor
- `via_esq 1` no `.box`: o box separado sai e volta pelo lado esquerdo (`car.cpp`).
- Modo drone (`engine/src/jogo/drone.cpp`), tecla F em qualquer pista. As marcas ficam em `config/correcoes_<pista>.csv`: tipo, s, lateral, x, y, altura. **Para corrigir uma pista, ler esse arquivo primeiro.**
- `car.cpp`, `track.h` e `sala.h` mudaram: a assinatura da fisica muda, entao quem joga online precisa da mesma versao.

## Testado
`velopark_test` (superficie, muros, emenda com o box, troca de superficie nos dois sentidos). O motor compila e liga para Windows com GCC. **Nao foi aberto no jogo**: ver `docs/velopark-abrir.md`.

## Atencao
- O infield fica cerca de 4 m acima da reta principal: e o que o relevo da ANA da, e o box ja segue isso.
- No miolo do grampo sul e nas pontas dos muros, a fisica do motor ainda para o carro no meio do caminho entre dois trechos de pista (limite `far` do bake), antes do muro visivel.

## Falta
Zebras do canto norte (arvores tapam), inclinacao real das curvas, placas de frenagem, postos, publico, luzes, camera de TV, boxes abertos na frente dos galpoes.

## Comparar com onboard
`tools/geo/nuvem_onboard.py video.mp4 pasta` monta a nuvem de pontos quadro a quadro (COLMAP), encaixa na pista e compara as alturas. Testado em 30/12 com uma volta renderizada: achou o trecho com 3 m de erro. Falta rodar no onboard real da Daytona 675R (youtu.be/RUkL5clEMp8): o YouTube nao tocou na nuvem, precisa do arquivo.

## Fotos de chao
Nobres do Grid, "O Retorno ao Velopark em 2016" (nobresdogrid.com.br, artigo 1821): vistoria com foto de cada curva. **So consulta; nenhuma foto entra no repositorio.** De la vieram: viaduto de aco laranja com cerca, linhas amarelas do box, muro de concreto com tela e pneus aparafusados nas escapes, barranco norte, zebra da chicane em blocos compridos, faixa verde atras da zebra do canto nordeste. As fotos sao de 2016: conferir com o Raphael o que mudou depois da compra pela FuelTech.
Ainda nao feito: borrachao na frente dos pneus, topo da tela inclinado para a pista, placas de distancia (150, 100, 50), postes de luz, caixa de brita na saida do tunel, posto de fiscal na escape do tunel.

## Arvores
So dentro de `BOSQUE` (areas marcadas a mao) e `SOLTAS`, em `modela_velopark.py`. A busca por cor sozinha plantava em cima de muro, vala, cerca e na escape de dentro da chicane norte. **Nunca plantar entre a pista e os muros.**

## Falta para ficar no nivel de Taruma e Guapore no motor
Asfalto, grama, arvores, luz, sombra e chuva ja usam o do jogo. Faltam os arquivos `ambiente_vel.bin`, `publico_vel.bin`, `postos_vel.json`, `luzes_vel.bin` e `tv.txt`, e texturas proprias para telhado, parede e concreto.

## Ondulacao lateral corrigida (31/12/2026, a pedido do Raphael)
- `velopark_fino.py` usa agora `borda_suave.py` (o mesmo ajuste de Santa Cruz): rigido em reta e arco, solto na transicao e no apice fechado. Trocas de curvatura: esquerda 26 -> 16, direita 25 -> 11 (sao 13 curvas).
- Eram leitura errada da foto: um S na borda esquerda na entrada da reta principal (cruzamento da arrancada, sem pintura; agora reta paralela a direita) e 0,56 m para dentro logo depois da largada (agora paralela ao muro, 0,47 m).
- Muros com mais de 150 m: so desvio de grau baixo, sem seguir o ruido da foto.
- Borda direita da reta principal, trecho norte (y 165 a 312): sem pintura, abertura suave ESTIMADA. Canto norte sob as arvores continua incerto.

## Viaduto, oposta e linhas do box (31/12/2026, apontados pelo Raphael)
- **Viaduto sem puxada para a direita**: do grampo sul ate depois da ponte o eixo e uma reta (`VIADUTO`). A linha pintada da esquerda que abre ali e a beira da arrancada, nao a borda da pista: ela continua pintada (`BOCA`), mas a pista segue reta. A borda direita foi suavizada ate ~1,5 m fora da linha da foto debaixo da ponte: conferir com ele.
- **Oposta**: borda esquerda e eixo sao uma reta so ate a freada; a barriga antiga era a boca do box. A borda direita tambem e reta ate a curva (Raphael, 31/12/2026); no satelite a zebra dali abre ate ~2,6 m para fora, e a daqui acompanha a reta.
- **Entrada e saida do box**: todas as linhas lidas na foto ampliada (`BOCA`, `ENTRADA_E`): faixa atravessada na oposta (y 164), linha grossa que separa a entrada, faixa onde comeca o limitador (y 280, `lim0`), faixa atravessada na saida, linha de saida comprida.

## Vistoria curva a curva (31/12/2026, pedida pelo Raphael)
- Comparado com a vistoria de 2016 do Nobres do Grid e o satelite de 08/2025. Bordas e zebras batem.
- Corrigido: emendas abertas no muro (viaduto, entrada da reta s 1894, portao s 61 a 80 e outras), na fisica (`tapa`) e na tela (`emenda`); encontro do viaduto, que a malha do chao atravessava; degrau de 1 cm no asfalto em s 61, que dava 0,35 g.
- Brita: em 2016 havia caixa na saida do tunel; no satelite de 2025 so aparece grama. Ficou grama.
- A confirmar com ele: se ainda ha algo errado na forma da curva da vitoria (s 1800 a 1840; a borda de fora fica sob arvore na foto).

## Curvas finais e passarela (31/12/2026, apontados pelo Raphael)
- Pilares da passarela em cima dos muros, como na foto (x 80,85 e 99,7). O da esquerda ficava 20 cm dentro da pista em s 2095.
- Direita antes da reta principal: asfalto da zebra ate o muro. O tufo de grama (s 1877 a 1888) era a sombra do muro lida como mato.

## Trackwalk da ultima curva, pneus, patrocinios e placas (01/01/2027, pedidos do Raphael)
- **A referencia e o trackwalk do Nobres do Grid (artigo 1821); a foto aerea so da posicao.** Sombra de arvore na foto lia como grama e estreitava a pista de 14 para 11 m na ultima curva. Agora 12 m no ponto mais estreito.
- Zebra nao vem sozinha: linha branca larga na frente, guia amarela atras (curva da vitoria e chicane), faixa verde no canto nordeste.
- Pneus na FRENTE do muro: no .trk, onde ha pneus, a medida vai ate a frente deles e o muro fica 0,95 m atras. Pretos.
- A escape da ultima e a do canto nordeste nao tem muro extra: era o remendo automatico (`tapa`), bloqueado nas duas.
- Direita da ultima: pneus ate antes da placa de 50, depois muro branco com tela. Os limites exatos dos pneus sao estimados.
- Placas: 150/100/50 em pe em cima do muro da esquerda antes do primeiro S; 100/50 em pe na grade da ultima; no resto, placa deitada no chao (`placas.json`), que cai quando atropelada. Distancias contadas do comeco da curva.
- Patrocinios inventados nas quatro pistas do RS: `tools/geo/patrocinios.py` -> `faixas.glb`. Rodar depois de qualquer mudanca de muro ou malha.

## Publico, convivencia e arrancada (usuario, 01/01/2027)
- `tools/geo/vida.py velopark` depois de `modela_velopark.py`: gente em todos os degraus (le `data/velopark/degraus.json`), tendas, trailers, mesas e banheiros atras dos dois lados. Lugar pela foto, quantidade ESTIMADA. So visual.
- Arquibancadas agora acompanham o terreno sem dente entre blocos.
- Piso da arrancada: `tools/geo/arrancada_velopark.py`, medido na foto (trilhas de borracha ate pouco depois da passarela, V da largada, junta central, linha final). Juntas a cada 6 m ESTIMADAS.
- **Reta (usuario, 01/01/2027):** muro unico dos dois lados; entre a pista e a arrancada, grade padrao de pitlane (paineis rigidos, malha quadrada, ponta dobrada para a pista, vao entre paineis); na direita, alambrado de poste e cabo. Passarela **sem pilar entre a pista e a arrancada**. Comeco e fim da grade e medidas dos paineis ESTIMADOS pela foto '04 reta' do trackwalk.

## 01/01/2027
- Borda direita da reta principal reta da ponta da zebra (s 1897) a largada; linha central comeca em s 1898; arquibancada oeste comeca em s 1886 (estava em 1907) e o buraco atras dela foi tampado.
