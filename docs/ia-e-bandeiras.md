# IA de corrida natural/disputada e bandeiras Brasil/Europa vs EUA

Pedidos do Raphael (29/12/2026): pesquisar o que cada jogo faz bem/mal na IA
(simuladores atuais, série F1 e série Grand Prix do Geoff Crammond), como tornar
natural e disputado; regras de bandeira azul em Sprint vs Endurance; padrão de
bandeiras Brasil/Europa (FIA/CBA), diferente do padrão EUA.

## O que os de referência ensinam (conceito público)

- Grand Prix (Crammond): IA erra sozinha (freia tarde, vai pra grama), acidentes
  acontecem longe do jogador, ultrapassa quando há oportunidade clara e defende
  a posição; o erro vem da decisão, não de dado no volante. Ponto fraco histórico:
  linha muito eficiente/repetida e pouca variação de estilo entre pilotos.
- F1 (Codemasters/EA): níveis de dificuldade e agressividade configuráveis são o
  acerto; o erro clássico é tremzinho, defesa fraca ou mergulho sem sobreposição
  dependendo do ano/nível, e ritmo que parece amarrado ao jogador.
- Simuladores atuais (iRacing bots/ACC/rF2/LMU/AMS): tráfego multiclasse e
  previsibilidade são o forte quando a IA mantém linha e cede com critério; o
  fraco é ignorar o jogador na linha, não defender, ou frear em fila (tremzinho).
- Princípio geral: personalidade por piloto (habilidade, consistência,
  agressividade, defesa, erro como eixos separados), erro raro/pequeno/recuperável
  vindo da decisão, ataque só com sobreposição real, defesa de uma mudança de
  linha com compromisso, sem rubber banding escondido — ritmo varia por piloto,
  não pela distância até o jogador.

## O que entrou

- `native/src/corrida/ia.h`: `Personalidade` determinística por piloto
  (agressividade/consistência/defesa/erro), deslize raro, compromisso de ataque
  (sem divebomb de longe), defesa única por reta, e regras de bandeira abaixo.
- `race.h`: cada piloto da IA nasce com personalidade; `headway`, `bias` e `fome`
  derivam dela (quem é agressivo anda mais perto e ataca mais; quem defende
  escolhe linha mais marcada). Sem mudar a física nem o ritmo base calibrado.
- Teste `native/tests/ia_test.cpp` (`IA_OK`).

## Bandeiras: Brasil/Europa (padrão do jogo) vs EUA

- Azul Sprint/F1 (FIA): ordem de ceder; ignorar após os sinais rende penalidade.
- Azul Endurance multiclasse: aviso; o mais lento mantém linha previsível e quem
  passa é o mais rápido (responsabilidade de quem ultrapassa). Vale também no
  padrão EUA (IMSA/iRacing: azul é informativa, não ordem de sair da frente).
- Branca: FIA/CBA = carro lento à frente; EUA = última volta.
- Neutralização: FIA sprint = VSC/safety car; endurance europeu = FCY/slow zone;
  EUA = full course yellow com safety car e volta da sorte conforme a categoria.
- Implementado como regra consultável em `ia.h` (`bandeira_azul`,
  `bandeira_branca`, `neutralizacao`, padrões `BrasilEuropa`/`EUA`, formatos
  `Sprint`/`Endurance`). Ligar a azul ao comportamento completo da IA/direção de
  prova (ceder linha em sprint, manter em endurance, penalidade) é o próximo
  passo do Claude com teste de corrida; não foi forçado aqui para não quebrar a
  direção de prova atual.

## Dano visual estilo iRacing (correção do Raphael: não BeamNG)

- Deformação contida e legível por região, sem soft-body: `amassado[4]` da física
  (bico, esquerda, direita, traseira) vai para a tela e o shader empurra os
  vértices para dentro na região atingida, com teto pequeno (bico 18 cm, lateral
  12 cm, traseira 15 cm). Peça torta/solta já vem do dano físico (asa, toe, roda).
- Arquivos: `native/src/carro/dano_visual.h`, `CarroTela::dano`, `Modelo::dano`,
  empacotamento no `m[3][3]` em `desenho.cpp`, deformação em `cena.hlsl`
  (vértice e sombra). Teste `dano_visual_test.cpp` (`DANO_VISUAL_OK`).
- Teto: sem nós de deformação nos modelos, é empurrão por região, não amassado
  localizado no ponto exato do impacto nem soft-body. Soft-body de verdade e
  dano por peça com malha própria são bancada do Claude/Tripo.

## Fontes

- GP4, IA que erra e ultrapassa com oportunidade: https://www.gamespot.com/reviews/geoff-crammonds-grand-prix-4-review/1900-2879976/
- GP4, erro/estresse do piloto de IA: https://www.old-games.com/download/6836/grand-prix-4
- Personalidade e erro vindo da decisão: https://locoracer.com/devlog/rivals-that-make-human-mistakes/
- Rubber banding e confiança: https://gamedesign.gg/articles/racing-game-design/
- Arquitetura de IA de corrida (persona/estratégia/tática): https://www.gameaipro.com/GameAIPro/GameAIPro_Chapter38_An_Architecture_Overview_for_AI_in_Racing_Games.pdf
- Forza, sem cheat/rubber banding e erro natural: https://forza.net/news/forza-motorsport-drivatars-tire-physics
- Azul informativa vs ordem (iRacing/F1): https://simracingmanual.com/racecraft/blue-flags-and-traffic/
- Azul F1 (ceder) vs WEC/IMSA (aviso): https://today-motorsport.com/faq

## 01/01/2027: saídas de pista sem toque (Tarumã, curvas 1 e 9)

- Trocar para faixa de fora no meio da curva gasta aderência além da curva: `abre_na_curva` tira ritmo para a manobra caber.
- As faixas da beira não são treinadas (a escola treina o meio de cada metade): ficam com folga no uso da aderência.
- Turbulência pesa pela carga (`pressao`): em curva rápida o carro colado perde mais frente; em curva lenta quase nada.
- `Mao::solta` vai abrindo o volante até a dianteira voltar ao pico. Antes parava no meio e o carro seguia reto mesmo devagar.
- Medir com `SAIU=1 disputa_test`. Cinco sementes depois: nenhuma batida, um carro 1 s fora.
- Curva de pé embaixo (Guaporé s 1980): o teto de velocidade nunca é medido na escola e fica alto; `colado` desconta o ar sujo da velocidade real do trecho. Saídas em três sementes: 17 para 1.
- Seguir outro carro travava a aceleração em 5 m/s² até 110 m atrás (`segue`): todos saíam de curva lenta com meio pé e o pelotão espalhava. Agora só limita quando é preciso frear. Velopark: distância mediana de 1,6 para 0,9 s.
- Faixas paralelas freiam 15% antes: no S do Velopark (s 320) chegavam freando com a frente saturada.
- `perde_test` mostra onde, e por quê, o pelotão perde tempo. Santa Cruz treinada em 01/01/2027.
- Santa Cruz, S dos 700 m: `reta_livre` proibia o freio olhando só a linha ideal (ali de pé embaixo). Agora olha a faixa do carro. Antes engavetava em toda corrida.
- A escola só grava volta válida. No Velopark a linha ideal dos 15 carros nunca valia e o log dizia só "vale 0". Agora ela conserta os trechos onde pisa fora e escreve FALHOU quando não grava. `escola.py --faixas 0` treina só a linha ideal.
- `online_test`: a pasta é `game/pistas` e a perda é fração (`.02`). Com 2 (200%) ninguém conecta: era essa a "falha" anotada antes. Passou em 01/01/2027: normal, queda e trapaça.
- **Amarela longa (01/01/2027).** Três causas: o resgate voltando pela pista impedia marcar a relargada; ele arrancava no meio da fila e os destroços davam outra amarela no instante da verde; o safety car voltava do box atravessando a fila. Agora o resgate espera a fila passar, a pista é limpa ao marcar a relargada e o safety car espera espaço. St. Pete: 725 -> 367 s (casos 0, 2, 3). Santa Cruz: 403 -> 253 s.
- Aberto: St. Pete caso 4 (carro parado no meio da fila) leva 666 s, com batidas lentas ao contornar; Guaporé s 1930-2080 com 20 carros ainda tem saidas; oval semente 3 falha (ja falhava).
- `amarela_test`: `BATE=1` mostra cada batida na amarela e o que estava perto. Em Santa Cruz a primeira amarela sai sozinha aos 28 s; a do teste vem depois, use 800 s ou mais.
