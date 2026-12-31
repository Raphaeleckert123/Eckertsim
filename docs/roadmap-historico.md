# Histórico do roadmap (até 31/12/2026)

Texto antigo guardado inteiro, com itens repetidos e da época do Godot. A lista que vale é a de [ROADMAP.md](ROADMAP.md).
Ordem sugerida. [x] pronto, [~] parcial, [ ] a fazer.

## Fila atual do motor novo
Pedidos na ordem de execucao. Pedido novo entra aqui antes de comecar. Atualizado em 25/12/2026. As secoes numeradas abaixo sao o historico do projeto, na maior parte da versao em Godot.

### Agora
Prioridade do usuario em 25/12/2026, nesta ordem:
- [~] Autodromo de Guapore (usuario): construir do zero, sem asset de ninguem. Tracado publico (OSM, com credito) + posicao e altura medidas pela telemetria do AMS2 dirigindo (memoria compartilhada; pacotes do jogo nao sao abertos), mesmo metodo de Taruma. As versoes do Muse e do ChatGPT estao com defeito (usuario): refazer do zero. Reforma: areas de escape da 1, da 2, do Tunel e do Radiador sao novas (usuario), nao copiar de referencia antiga; boxes antigos. Eixo publico: 3077 m. O mod do Assetto difere dele em 5 m no meio da medida (ate 16 m) e so tem 4 m de desnivel contra cerca de 11 m do relevo publico: serve pouco, a altura vem das voltas no AMS2 (tools/geo/grava_ams2.py)
- [x] Embreagem em botao, embreagem automatica, autoblip e autolift para carro de cambio em H (usuario, 30/12/2026). Falta guiar com volante para confirmar o tato
- [ ] Aldee: falta o plexiglass traseiro (usuario, 30/12/2026). Com o Duet, que cuida desse carro
- [ ] Paineis eletronicos de bandeira por setor (hoje a pista toda) e nas outras pistas
- [ ] Taruma: a passarela do box para o PSDP foi demolida na pista real (usuario, 30/12/2026): tirar do modelo, confirmar antes que e a de Taruma
- [ ] DTR-01 do Ian/Yan Ely (usuario): carro novo a partir do Tripo, polimento por medida; notas em docs/dtr01.md. Os tres carros do Tripo que ja estao no jogo (Aldee Spyder, Vettore e Aldee 118), o Sigma e o MRX estao em acabamento com o Duet no ramo carros/polimento-0612: nao mexer neles aqui
- [x] Spray: conferir com pesquisas e medicoes publicadas e corrigir o exagero (usuario)
- [x] Pista enche demais de agua; pocas e veios de agua corrente sorteados nas pistas sem laser (Taruma) (usuario)
- [x] Otimizar a chuva: farois por pedaco da tela, ruido em textura, calculo separado por material. Temporal em Taruma, 20 carros, detalhe maximo: de 42 para 64 q/s (usuario)
- [~] Pesquisar e otimizar o projeto inteiro: carros, pista, texturas, LOD (usuario). Feito: vidro e materiais por familia, rivais IR-18 com malha de 6 mm, sombras com malha leve (nosso carro tambem), solidos do perto para o longe, paisagem distante de Indianapolis em pedacos maiores (14 mil para ~8 mil desenhos por quadro). Medido e descartado: aliviar a malha visivel do nosso carro (menos de 0,4 ms de 5,8 e o desenho perto da camera piora). Nuvens de spray em meia resolucao: feito
- [x] Godot descontinuado: fora do pacote e dos testes de lancamento (usuario)
- [~] Techspeed (Formula 1.6): modelo, oito pinturas e fisica generica na 0.6.6 (tools/blender/techspeed.py). Falta: medidas reais, ajuste fino; volta do piloto automatico 75,4 s contra recorde de 1:07,277 da categoria
- [x] Retrovisores no formato da capa de cada carro: `tools/retrovisor.py`, chamado por `tools/blender/roda.py` ao exportar; nos carros do Tripo, rodar a mao no .glb. O Minelli M3 nao tem espelho no modelo
- CANCELADO pelo usuario (30/12/2026): fisica a 720 Hz. Fica em 2000 Hz; nao trazer o commit 2f435eb do ramo main
- [ ] Volta de classificacao: o piloto aprende o limite por trecho (native/tests/aprende_volta, 1:03,3 no ensaio), mas dentro do jogo ainda roda; falta margem para vento e temperatura diferentes
- [x] Taruma: barranco externo entre as curvas 2, 3 e o Laco, que faltava, com as arvores atras dele (usuario)
- [x] Taruma: entre as curvas 2 e 4 a fisica acaba a 44 m do eixo, antes do barranco (limite invisivel no gramado)
- [ ] Taruma: do lado esquerdo a fisica ainda acaba a 44 m do eixo em tres trechos (s 395 a 866, 1100 a 1406, 2022 a 2085)
- [x] St. Pete: pitlane sem saida: a barreira de pneus da curva 2 fechava a boca do box, e havia tenda e gente dentro da faixa (usuario)
- [x] Indianapolis: pitlane com as vagas (pit stalls) pintadas e montadas (usuario, "precisamos")
- [x] Taruma: placas de frenagem penduradas + as da borda da pista, que caem quando atropeladas e voltam depois de 30 s (usuario); junto, conferir as placas 100 e 50 espelhadas
- [x] Configuracoes graficas no menu: qualidade pronta, resolucao da cena, quadros a manter, sombras, grama, retrovisor, textura do chao
- [x] Requisito minimo no README (medido so na RTX 4060; o minimo e estimado)
- [x] Fim de semana (treino, classificacao, corrida) tambem online, comecando na garagem; 40 garagens em Taruma
- [x] Limite do box com limitador: automatico ou no botao (volante, L ou seta para baixo do controle)
- [x] Demo em video de uma corrida da Indy em Indianapolis, estado atual
- [x] Som externo constante: a gravacao usava o microfone do carro na camera de TV, e o pelotao virava um ronco so. Microfone no pe da cerca e carro da frente em destaque (aprovado pelo usuario)
- [~] Postos fiscais de Taruma nas posicoes reais
  Correcao do usuario: o posto 1 da reta nao fica mais na casinha, e sim no barranco do outro lado, um pouco antes
  Candidatos na foto aerea, com sombra de torre (s, afastamento do eixo): 890 (+29), 1600 (+19), 1875 (-14), 2291 (-19). Na onboard do MC40 (VJF_HBjRKBY) ha uma torre a esquerda aos 17,0 s. Tambem 190 (+16), e talvez 2460 (-14) e 2791 (+15). Na onboard a torre de 890 e uma cabine escura sobre pernas altas, com poste ao lado: refazer o modelo assim. Posto 1 (usuario): a casinha envidracada na ponta da mureta dos boxes, geralmente vazia; nao e o PSDP. No jogo: posto 1 e mais sete torres (890 e 1600 sao a mesma, com luz para os dois lados); 500 e 1235 seguem estimados e 2460 duvidoso, aguardando o usuario conferir no mapa
- [x] Reta de Taruma: muro de concreto de 2 m escorando o primeiro barranco, com o posto 1 em cima, e o segundo barranco ate o publico (falta o usuario conferir)
- [x] Pneus no comeco da curva 1 de Taruma, que era so concreto: quatro fileiras de 126 a 181 m e uma ate 207 m (falta o usuario conferir)
- [x] Curva 1 de Taruma: muro atras dos pneus, alambrado em cima do morro e concreto no aterro ate depois do tunel (falta o usuario conferir)
- [ ] Brita das areas de escape de Taruma: existe na fisica, mas o motor novo nao desenha (aparece grama)
- [x] PSDP de Taruma refeito por fotos publicas: passarela alta sobre o pitlane, placa e semaforo na ponta da pista (falta o usuario conferir)
- [x] Som ecoando do MC40 (pedido): ambiente e escapamento; por fora aprovado
- [x] Som de dentro do MC40 mais perto da onboard do MC50: ruido de cambio, carroceria e asfalto por baixo da nota (usuario: "deu um salto")
- [x] Mesa de som (pedido): nivel de cada som ajustavel no menu, um conjunto por carro, salvar e carregar; o mesmo para o acerto do carro
- [ ] Camera externa: escapamento em primeiro plano, com o ruido dele junto (feito, falta o ouvido do usuario)
- [x] Spray ligado ao pneu, a velocidade e a aerodinamica (pedido): agua na pista, sulco e carga do pneu, velocidade, esteira e extrator do carro
- [x] Spray vira agua corrente no para-brisa (pedido): a nuvem do carro da frente molha o vidro, junta e escorre com o vento e a gravidade; limpador tira; a acao aerodinamica manda nos filetes; embacamento por dentro (chuva, frio e pouca velocidade)
- [x] Agua no chao com hidrodinamica (pedido): corre pelo relevo, junta, ondula com o vento, abre no rastro dos pneus; textura diferente onde ha borracha; sem perder desempenho
- [x] Agua proporcional a velocidade (pedido): filetes no vidro, quanto molha e onda dos pneus no chao
- [ ] Fim de semana de corrida (pedido): treinos, classificacao e corrida em sequencia, sozinho e no multiplayer; treino e classificacao comecam na garagem; grid pela classificacao; garagens alinhadas para 40 carros em Taruma
- [x] Som de raspadas (pedido): assoalho no chao, lateral no muro, carro contra carro
- [x] Som dos pneus (rolagem, escorregando, travando, grama e brita), das zebras e da chuva (no carro, no chao e nos pneus) (pedido): feito em `rodagem.h`, falta o usuario ouvir jogando
- [ ] Endurance: carro batido ou quebrado e rebocado ate o box; lista de reparo de qualquer peca, tempo proporcional ao dano, ate 20 min; depois volta a correr
- [ ] Troca de piloto no box
- [ ] Espectadores e modo de transmissao: controle remoto das cameras e telas proprias de TV

Antes disso:
- [~] Som do MC40 parado: refeito pelos numeros do MC50CA ligado na oficina (falta o ouvido do usuario)
- [~] Som do MC40: simulacao so ate 3.300 rpm; acima volta o som medido nas onboards, girador ate o corte (falta o ouvido do usuario; a 0.4 publicada ainda tem o som errado)
- [~] Por dentro o usuario escolheu o som atual, e nao a fonte nova. Refazer o motor de som inteiro, com medida em todos os giros: [diagnostico e plano](som.md)
- [~] Chiado a bordo do MC40 reduzido: carro fechado abafa ar, vento e turbina (falta o ouvido do usuario)
- [~] Passagem por fora: o som cresce ao chegar e some ao ir embora (falta o ouvido do usuario)
- [ ] De lado, a pedido do usuario: comparar Taruma com a do Automobilista 2
- [ ] Imagem estavel entre quadros e luz indireta (proposto; falta o usuario confirmar)
- [x] Placas de 100 e 50 m de Taruma apareciam espelhadas
- [ ] Nome do jogo: usuario vai escolher
- [x] Sons de menu, com volume proprio em Ajustes, Som
- [x] Versao 0.4: multiplayer no motor novo, menu principal, sons

### A. Pista viva e pneu
- [x] Agua com ondas e cor propria; beira do mar de concreto em St. Pete
- [x] Troca para cima do MC40: o motor nao some e o giro escorrega (falta o ouvido do usuario)
- [~] Borracha no tracado, que cresce com os carros e muda aderencia e cor do asfalto (falta desenhar em Indianapolis)
- [x] Bolinhas de borracha fora do tracado: tiram aderencia e grudam no pneu
- [x] Flat spot: roda travada gasta um ponto, que vibra no carro e no volante
- [x] Pneu que deforma a vista: achata no chao, estufa o flanco, torce de lado

### B. Clima (referencia: nivel do iRacing)
- [x] Sistemas de chuva em metros, levados pelo vento: chove em uma curva e em outra nao; a intensidade oscila
- [x] Radar na tela com previsao de ate 20 minutos
- [x] Da pista umida ate chuva torrencial (75 mm/h); oval sem chuva
- [x] Ar, umidade, vento, nuvens e pressao mudando na sessao; mexem no pneu, motor e asa
- [x] Temperatura do asfalto por trecho: sol, nuvem, vento, agua e passagem dos carros
- [x] Agua que escorre pelo relevo: pocas nos baixos e veios; secagem com trilho pelos pneus e pela temperatura
- [x] Aquaplanagem, pneu de chuva, borracha molhada, zebra e tinta molhadas, grama molhada, sereno de noite
- [x] Imagem: asfalto molhado, poca que reflete, veios, chuva, spray, gotas, limpador, parede de chuva no horizonte
- [~] Linha de chuva dos pilotos: feita e testada em Taruma; nas ruas ainda batem (secao F)
- [~] Som de chuva e de agua nos pneus (falta o ouvido do usuario)
- [ ] Marcas da pista do aeroporto de St. Pete escorregando molhadas (hoje so as linhas de borda e as zebras)
- [ ] Sombra das arvores e predios esfriando o asfalto e atrasando a secagem
- [~] Pilotos trocam de pneu quando a pista seca ou a chuva chega (feito); falta a previsao no menu e no box
- [x] Pneu de chuva cozinha na pista secando; pilotos buscam agua fora do trilho nas retas
- [x] Luz de chuva traseira piscando nos carros, visivel atraves do spray
- [ ] Limpador ajustavel, visor do IR-18 soltando agua, raio e trovao
- [ ] Bandeira vermelha por chuva: adiada a pedido do usuario

- [x] Pilotos em Indianapolis andando pelo centro: linha refeita, mais perto do muro nas retas e da linha branca nas curvas

- [x] Trailer da chuva: cortes de varios angulos, a chuva chegando e chuva forte, sem painel

- [x] Formacoes de chuva mais amplas, em tamanho real (nucleos de varios km dentro de uma area maior de chuva fraca), com radar em escala maior

- [x] Requisitos para 12 Horas de Taruma online com 50 carros, e o que falta: [mapa completo](12h_taruma.md). Os itens abaixo seguem a ordem de la

- [ ] Replay gravado como no iRacing (corrida inteira, voltar, camera lenta, trocar de carro e camera)
- [ ] Voltar para a corrida depois de queda da internet ou do servidor
- [x] Servidor que nao cai: dois servidores sincronizados, o reserva assume (0.6.5; ensaio com 30 jogadores em node_test)
- [x] depois da bandeirada levar o carro ao box; a sessao dura no minimo 3 minutos, salvo se todos derem Esc
- [ ] Tudo pronto tambem para 24 horas
- [ ] Multiplayer: Esc so volta ao box com o carro parado; em movimento fica bloqueado
- [ ] Troca de piloto no box
- [x] Licenca MIT completa no GitHub, com a lista do que e de terceiros
- [x] trailer das 12 Horas de Taruma: carros na diagonal com pilotos ja dentro, luz verde no PSDP a meia-noite, fogos na reta
- [x] Taruma a noite: refletores fortes so na reta do publico, boxes e miolo; pista sem iluminacao; sem arco na reta, so o PSDP
- [x] Servidor valida cada participante: versao do jogo, fisica, aderencia, carro, acerto e pista. Qualquer diferenca tira a pessoa do servidor, com o motivo na tela
- [x] Fogos de artificio na reta, junto da arquibancada, durante a primeira hora de corrida
- [ ] Livro de regras das 12 Horas de Taruma e largada Le Mans
- [ ] Modo transmissao: acesso de broadcaster, cameras de TV e controle remoto pela web ou em outra tela

- [x] Trailer das 12 Horas (pedido): largada Le Mans a meia-noite com luz verde, fogos na largada e na primeira hora, serpente luminosa da madrugada, amanhecer, quebra com safety car, chegada ao meio-dia; mesma musica do trailer da chuva
- [x] Safety car, resgate e ambulancia desenhados no motor novo, com giroflex; motor quebrado solta fumaca; quadriculada tremulando no PSDP
- [x] Fiscal do servidor: versao, fisica, aderencia, acerto, regras e pista iguais as do servidor, senao sai; movimento impossivel tambem
- [x] Acidente no trailer, com a barreira de pneus se desmanchando; pilhas, pneus soltos e pedacos de carro desenhados no motor novo
- [x] Fitas em volta das pilhas de pneu: seguram os pneus juntos e diminuem o quanto espalha
- [x] Taruma: uma ambulancia e uma caminhonete no fim do box, e outra dupla na agulha entre a 3 e o Tala, viradas para o Tala; safety car sai do fim do box
- [x] Postos fiscais com semaforo amarelo piscando, fiscal e placas de frenagem de volta no motor novo
- [ ] Indianapolis: recolher os carros ao box depois da bandeirada (hoje so nas pistas mistas e de rua)
- [ ] Relargada em Taruma: a amarela demora ou se repete com o pelotao cheio (falha antiga)
- [x] Versao 0.3 no GitHub, compilada e com instalador (pedido)
- [~] MC40 soa aspirado: turbo (sopro, assobio, alivio) tem de aparecer no som (pedido)
- [x] Menu principal de verdade, antes de carregar qualquer pista; carregamento com progresso depois da escolha (pedido)
- [~] **Prioridade (pedido): multiplayer no motor novo.** Tudo o que foi pedido sobre ele, em ordem:
  - [x] Entrar por URL temporaria, criar sala, nome do piloto, sala de espera, tudo no menu do motor novo
  - [x] Servidor dedicado sem janela e sem Godot, em IPv6 e IPv4, com endereco de tunel para quem esta atras de CGNAT
  - [x] Quem hospeda: explicar no menu se o computador e alcancavel de fora e o que falta liberar
  - [x] Fiscal completo: versao, fisica, pista, carro, aderencia, acerto e regras; diferente sai do servidor
  - [~] 33 carros estaveis, depois 50; voltas acima de 254 e relogio certo por 24 horas
  - [x] Clima, agua, borracha e hora do dia iguais para todos, vindos do servidor
  - [x] Combustivel, pneu e dano guardados no servidor
  - [x] Esc so devolve ao box com o carro parado; andando, bloqueia
  - [x] Depois da bandeirada: levar o carro ao box, sessao aberta pelo menos 3 minutos, salvo se todos derem Esc
  - [x] Voltar ao proprio carro depois de queda, com voltas, combustivel, pneu e dano
  - [x] Alta estabilidade (pedido): servidor sob lixo, pacotes estragados e gente entrando e caindo sem parar (maus_tratos)
  - [x] Segurança do online: pacotes selados com o convite, versão conferida no primeiro pacote, telemetria recebida validada (docs/seguranca-online.md, ataque_test)
  - [ ] Equipe com senha: hoje basta escrever o nome da equipe para poder assumir o carro dela no box
  - [x] Demo em video dos menus (pedido): --video arquivo --menus
  - [ ] Teste pela internet, com pessoas em casas diferentes
  - [ ] Servidor dedicado para Linux
  - [ ] Dois servidores sincronizados: um cai, o outro assume
  - [~] Largada Le Mans online: meia-noite, pilotos ja nos carros, luz verde no PSDP
  - [ ] Equipes e troca de piloto
  - [ ] Livro de regras das 12h e direcao de prova
  - [ ] Replay da prova inteira
  - [ ] Transmissao: entrada de broadcaster, cameras de TV e controle remoto pela web ou outra tela
  - [~] Ensaios: clientes falsos com atraso e perda, queda provocada, 12h e 24h so com robos
- [x] Marcha lenta do MC40: aprovada a do som simulado (pacote), agora no jogo principal (pedido)
- [~] Cruzar o som simulado com os videos reais do MC40/MC50 e ajustar coletor, escape e turbo (pedido)
- [~] Som por simulacao dos gases: K20 turbo do MC40 no jogo principal; falta o V6 biturbo da Indy, tendo como base o firing-order (MIT), indicado pelo usuario

### C. O que falta trazer do Godot
- [ ] Safety car, resgate, socorristas e fiscais na pista
- [ ] Barreira de pneus que se desmonta, pneus soltos, pedacos de carro e asa quebrada
- [ ] Spotter, linha de corrida e painel de ajustes a bordo configuravel
- [ ] Equipes, parada de box assistida e vida no box em todas as pistas
- [~] Fumaca e poeira (feito); falta o halo translucido
- [ ] Multiplayer com servidor dedicado, IPv4 e IPv6
- [x] Pacote para baixar com o motor novo, ao lado do Godot

### D. Visual
- [ ] Taruma: texturas naturais, bordas de asfalto e terra, barranco da arquibancada, predios
- [ ] St. Pete: palmeiras, fachadas, hangares, pintura de rua, guinchos nas aberturas
- [ ] Sombra dos farois, postes de luz, arvores e leds de Indianapolis
- [ ] Desempenho: detalhe automatico acima do minimo com 16 carros; DLSS e ray tracing como opcao (dependem de aprovar os downloads)

### E. Comparacoes e pistas
- [ ] Long Beach e St. Pete contra referencia externa (so medida); resto da volta de Taruma
- [ ] Proximas pistas: Phoenix, Barber, Texas, Nashville, Indianapolis misto, Kansas, Mid-Ohio, Portland, Milwaukee, Laguna Seca, Detroit

### F. Pilotos da IA (adiado a pedido do usuario)
- [ ] Pancada forte que chega de repente: em 4 de 6 corridas em Taruma alguem ainda bate, quase sempre de pneu liso
- [ ] Chuva em pista de rua: 3 de 6 corridas do IR-18 com batida (St. Pete e Long Beach); Taruma limpo em 6 de 6
- [ ] Usar a pista viva: contar com menos aderencia fora do tracado e fugir das bolinhas na volta de desaceleracao
- [ ] Indianapolis com pista viva: na primeira medida, 3 de 4 largadas com carro na grama ou no muro (1 de 4 sem ela)
- [ ] Relargada em Taruma, St. Pete e Long Beach; IR-18 na largada de Taruma

## 1. Som e pilotos
- [x] V6 com nota-base correta e quatro pontos de captura
- [x] Cinco microfones no carro (capacete, santantonio, escapamento, cambio, asa), estereo, com troca do Xtrac audivel; tecla M e mixer no menu
- [~] Som a bordo da Indy ajustado por onboard real de 2025 (ordens, freio-motor, reducoes, trocas); falta o som de fora e uma onboard do MC40
- [x] Bots mais por dentro. A causa era velocidade de entrada no ar sujo (frente saturada), nao a mira: agora aliviam antes de virar. Mediana ate a linha branca nos apices: 1,3 a 2,6 m
- [~] Toques leves: 2 a 3 por corrida de duas voltas em 12 largadas (antes 6); ainda ha carros na grama na saida da curva 2 na primeira volta

## 1b. Direcao de prova e pista
- [x] Largada na decisao do lider entre as curvas 3 e 4; turbulencia 10 % menor; serpente nas retas
- [x] Safety car com ritmo variavel, box fechado e aberto, fila, relargada, punicao
- [x] Batidas e quebras sorteadas pela frequencia real da Indy 500 (docs/incidentes_indy500.md)
- [x] Caminhonetes de resgate, ambulancias, socorristas e fiscais com bandeira
- [~] Parada de box animada e assistida no treino (tecla B); os outros pilotos param na corrida nas tres pistas, com pneu e combustivel (testado em simulacao, ainda nao conferido na tela); falta ligar o efeito ao carro do jogador e a equipe em Taruma e St. Pete
- [x] Muros internos pelo mapa (visual e colisao), linha do box reta, coberturas, predios, arvores, boxes das equipes, torre de posicoes
- [x] Linhas da faixa de rolagem nas quatro curvas (borda medida no laser), entrada e saida do box, 33 vagas numeradas
- [x] Barras e paineis de led no alambrado seguindo a direcao de prova (posicao e tamanho estimados)
- [x] Destrocos: pedacos de asa e carbono na pista, furam pneu e estragam asa de quem passa; peca grande chama amarela; safety car e fila contornam o resgate
- [ ] Bandeira vermelha
- [ ] Chuva: so nos circuitos mistos e de rua (oval nao corre no molhado)

## 2. Menus
- [~] Corrida no menu: carros, posicao, voltas, nivel, safety car, incidentes, resultado (falta uso com o jogo aberto pelo piloto)
- [ ] Treino livre e classificacao
- [ ] Navegar pelo volante; opcoes de video, som e camera

## 3. Controles e FFB
- [~] FFB DirectInput: fisica a 2000 Hz, forca enviada a 1000 Hz, rugosidade do asfalto (ISO 8608) e ajuste "Detalhe da pista"; falta sentir na base
- [~] Volante, pedais e botoes em aparelhos USB diferentes
- [ ] Tela para mapear todas as funcoes, perfis por aparelho, zona morta e curva de pedal
- [ ] FFB separado: alinhamento, zebra, turbulencia, batida; medidor de saturacao

## 4. Pneus ligados a fisica
- [ ] Carcaca que deforma (vertical, lateral e torcao), com o modelo 3D seguindo a mesma deformacao
- [ ] Temperatura em camadas, pressao, desgaste, sujeira fora da linha, pneu furado

## 5. Colisoes e danos
- [~] Contato entre carros por retangulos e com o muro
- [ ] Forma real do carro, roda com roda, SAFER que cede e absorve
- [~] Danos na asa, suspensao (roda torta) e pneu mudando carga, arrasto e alinhamento; falta assoalho
- [~] Pecas soltas (asas, placas, lascas); falta amassar a carroceria e roda arrancada
- [x] Carro batido nao escala o muro nem capota sozinho; carroceria encosta no chao

## 6. Setup (garagem)
- [~] Asas, molas, amortecedores, stagger, relacoes de marcha e leitura do peso cruzado
- [ ] Pressoes, cambagem, convergencia, altura
- [ ] Salvar e comparar setups por pista

## 7. Ajustes a bordo, como no carro real
- [~] Weight jacker (curso maximo de meia polegada), barras, mapa do motor e reparticao de freio pelo teclado (falta nos botoes do volante)
- [ ] Mapa com consumo de combustivel; uso e recarga do hibrido
- [ ] Botoes e paginas do volante funcionando

## 8. Pistas da temporada 2026 da IndyCar
18 corridas em 17 tracados (Milwaukee teve rodada dupla). Fontes: https://en.wikipedia.org/wiki/2026_IndyCar_Series e https://www.indycar.com/Schedule?year=2026
A ordem abaixo e a de construcao sugerida: primeiro o que aproveita o que ja existe, depois ovais, mistos e ruas. A coluna "Etapa" e a ordem do calendario.
Antes de cada uma: conferir se ha laser publico do local, medir, e so entao modelar (mesmo metodo de Indianapolis).

| | Pista | Local | Tipo | Etapa | Data |
|---|---|---|---|---|---|
| [~] | Indianapolis Motor Speedway, oval | Indianapolis, Indiana | oval | 7 | 24/05 |
| [ ] | Indianapolis Motor Speedway, misto | Speedway, Indiana | misto | 6 | 09/05 |
| [ ] | Phoenix Raceway | Avondale, Arizona | oval | 2 | 07/03 |
| [ ] | World Wide Technology Raceway | Madison, Illinois | oval | 9 | 07/06 |
| [ ] | Nashville Superspeedway | Lebanon, Tennessee | oval | 12 | 20/07 |
| [ ] | Milwaukee Mile (rodada dupla) | West Allis, Wisconsin | oval | 16 e 17 | 29 e 30/08 |
| [ ] | Road America | Elkhart Lake, Wisconsin | misto | 10 | 21/06 |
| [ ] | WeatherTech Raceway Laguna Seca | Monterey, California | misto | 18 | 06/09 |
| [ ] | Barber Motorsports Park | Birmingham, Alabama | misto | 4 | 29/03 |
| [ ] | Mid-Ohio Sports Car Course | Lexington, Ohio | misto | 11 | 05/07 |
| [ ] | Portland International Raceway | Portland, Oregon | misto | 13 | 09/08 |
| [ ] | St. Petersburg | St. Petersburg, Florida | rua | 1 | 01/03 |
| [ ] | Long Beach | Long Beach, California | rua | 5 | 19/04 |
| [ ] | Detroit | Detroit, Michigan | rua | 8 | 31/05 |
| [ ] | Arlington | Arlington, Texas | rua | 3 | 15/03 |
| [ ] | Markham | Markham, Ontario | rua | 14 | 16/08 |
| [ ] | Washington (Freedom 250) | Washington, D.C. | rua | 15 | 23/08 |

- [ ] Modo temporada: calendario, pontos e classificacao
- [ ] Relargada e safety car em misto e rua (hoje a direcao de prova so conhece o oval de Indianapolis)

## 9. Depois
- [x] Taruma: relevo oficial de 2,5 m, barreiras, zebras, areas de escape medidas e entorno de 4,4 km
- [ ] Volante do MC40 (precisa de fotos); ritmo do MC40 em 1:05 de classificacao e 1:09 de corrida (hoje 1:07)
- [x] Entorno de Indianapolis: 7,2 km de terreno, 11.671 casas, 1.942 predios, mata e centro da cidade no horizonte
- [ ] Entorno distante de St. Petersburg

## 10. Fisica: o que flexiona (pedido em 24/12/2026, logo depois dos bonecos)
- [ ] Pneu flexivel: carcaca que deforma na vertical, de lado e em torcao, com o modelo 3D acompanhando
- [ ] Asas e assoalho que flexionam com a carga do ar, mudando arrasto, carga e equilibrio
- [ ] Turbulencia do carro da frente agindo em cada asa separada, com a asa tremendo
- [ ] Asa traseira em pecas (planos, laterais, suportes): dobra contra o muro e volta, entorta de vez ou quebra conforme a pancada

## 11. St. Petersburg (24/12/2026)
- [x] Tracado medido em foto aerea de 30 cm, relevo de 1 m, muros conferidos em onboard de 2025, pinturas da pista 7/25 medidas
- [x] Corrida com ate 27 carros em circuito misto e de rua (tambem em Taruma, ate 20), largada lancada em fila dupla
- [ ] Ritmo: piloto automatico faz 74,6 s; volta mais rapida da prova de 2025 foi 61,69 s
- [ ] Boxes, safety car, resgate e fiscais na rua
- [ ] Predios reais (museu, estadio), palmeiras, passarelas; linhas amarelas de taxi

## 12. Pedidos de 24/12/2026 (tarde)
- [x] Taruma: relevo, barrancos, zebras finas, concreto atras das zebras, vagas da largada Le Mans das 12 Horas
- [x] Carros nao saem mais da linha ao cruzar a chegada (misto e rua)
- [x] Som da Indy: turbina enchendo, menos vento, aeroscreen e fones no cockpit (falta ouvir)
- [x] Barras de LED de Indianapolis reduzidas a um terco
- [ ] St. Pete: barreiras de pneu; ondulacoes ja no arquivo da pista
- [ ] Fiscais, resgate e box com gente em Taruma e St. Pete; boneco com esqueleto no jogo
- [ ] Largada estilo Le Mans nas 12 Horas de Taruma (modo de prova)
- [ ] Menu separado da pista: escolher carro, pista e prova primeiro, so depois carregar
- [ ] Combustivel e desgaste realistas, conferidos com dados de prova, ligados ao carro do jogador e a parada
- [ ] Multiplayer para 33: servidor dedicado sem tela, IPv6 e IPv4, endereco temporario para quem esta atras de CGNAT
- [x] Menu inicial separado (`legado/godot/inicio.tscn`): a pista so carrega depois da escolha
- [x] Combustivel e pneus: tanque inicial, consumo e desgaste ajustaveis, painel com litros, voltas restantes, borracha e temperatura; box enche o tanque e troca pneus (falta conferir contra dados reais)
- [x] Largada humana em Indianapolis: filas de 31 m desalinhadas, reacao por visao ou spotter, pe no fundo aos poucos, formacao desfeita na curva 1 (tempos estimados)
- [x] St. Pete: barreiras de pneu e ondulacoes no modelo (posicoes parcialmente estimadas)
- [ ] St. Pete: piloto automatico raspa em 9 de 24 largadas fora da linha no `linha_test` (ja raspava antes)
- [x] Spotter com voz do Windows e legenda: carro ao lado, tres lado a lado, parado a frente, bandeiras, box, relargada, posicao e ultima volta (voz gravada propria: a fazer)
- [x] Amarela: carros serpenteiam na reta para aquecer pneu (medido em 70 a 90 s: 3 a 5 C em Taruma, cerca de 1 C no oval) e param antes das curvas, do acidente e da relargada
- [x] Desvio de acidente em pista mista: escolhe o vao livre do grupo inteiro, usa a grama se precisar e espera se nao houver passagem
- [~] Relargada em pista mista: Taruma sai em 3 de 4 casos do `amarela_test`; falta quando ha novo acidente atras do safety car. St. Pete falha nos dois casos rodados
- [x] Taruma: publico nas arquibancadas e no miolo, fotografos no morro da curva 3, arquibancadas no alto, barranco atras dos pneus
- [x] Guia de instalacao (docs/INSTALAR.md) e fisica pronta no repositorio
- [x] Desempenho: pecas dos carros e arvores juntadas, som em fio proprio, retrovisor em todo quadro (Taruma, 20 carros, 2560x1440, RTX 4060: de 72 fps oscilando para 81 fps estaveis na qualidade Alta)
- [x] Aba Imagem no menu: qualidade grafica (Baixa a Ultra) e limite de quadros
- [x] Taruma: barrancos refeitos sobre a foto aerea (anel do miolo, curvas 8 e 9, dique da curva 1), tunel sob a curva 1, brita ao lado das vagas da Le Mans, menos terra e mais grama
- [x] Taruma: carros do publico, barracas, churrasco, bandeiras e som ambiente no miolo
- [x] IA em pista mista: pelotao de 1:11,2 para 1:09 com o MC40, sem bater mais; nivel dos pilotos ate 105%
- [ ] Capim em 3D perto da pista, predio dos boxes de Taruma com detalhe, equipes nos boxes de Taruma
- [x] Arvores: folhas modeladas e fotografadas no Blender (tools/blender/ramos.py), doze plantas, relevo nas folhas e casca nova
- [x] Texturas fotografadas no asfalto, na grama, na terra e no muro de Taruma (Poly Haven, CC0: asphalt_track, sparse_grass, gravel_floor_04, concrete_wall_008), usadas em 4K e 2K
- [x] Aba Imagem: filtro (Natural, Transmissao de TV, Cinema, Cores vivas) e hora do dia (Manha, Dia, Fim de tarde)
- [x] Taruma: muro do box termina na zebra da curva 1, sem linha branca por dentro
- [x] Controle de PS5, PS4 e Xbox: direcao propria, vibracao e menus navegaveis (falta confirmar com um controle de verdade)
- [x] Ajudas: ABS, tracao, estabilidade, freada assistida e linha ideal, em tres niveis (`native/src/carro/ajudas.h`)
- [x] Neutro e re em todos os carros, no controle, teclado e volante
- [x] St. Pete: engavetamento apos a largada (s 350) e MC40 batendo na volta 3 (s 1045 a 1250). Resta cerca de 1 largada em 8 com batida
- [x] St. Pete, ambientacao: marina com 566 barcos e avioes nas posicoes da foto aerea, agua, patios com carros, tendas, bandeiras, publico nas arquibancadas, arvores modeladas, asfalto fotografado, fachadas (alturas, tendas e lotacao estimadas)
- [ ] St. Pete: passarelas, fiscais e postos, fachadas proprias dos predios conhecidos, placas
- [x] Cockpit do IR-18: forro de carbono, espumas, coluna, comandos, pernas, cinto, bracos e maos que acompanham o volante (interior estimado pelas onboards); halo translucido e maos opcionais na aba A bordo
- [x] Tela no estilo de transmissao, desenho proprio: torre com intervalos, faixa de bandeira, legendas
- [x] Painel de ajustes a bordo navegavel, com botoes configuraveis
- [ ] IR-18 em Taruma: cerca de metade das largadas com batida (s 769 e s 1348)
- [x] Rodada: atrito do pneu agora aponta contra o movimento quando ele perde a aderencia, arrasto do ar com o carro de lado, ABS e tracao fora de cena no carro atravessado (`rodada_test`)
- [x] Tremor dos outros carros: todos desenhados no mesmo instante, interpolados (`tests/tremor.gd`: menos de 1 mm)
- [x] Carro da IA preso sai de re em vez de teleportar; abandonado so some longe de quem joga (`robos_test`)
- [x] Muros: colisao em cima do muro desenhado, contato no bico e na traseira, concreto atras dos pneus nas pistas de rua
- [x] Indianapolis: pelotao mais junto (24 para 14 m), trocas de lider, serpente ate ~2,5 m da linha interna, turbulencia +10%, vacuo mais forte (`acao_test`). Resta engavetamento em cerca de 1 em 6 sementes
- [ ] Defesa de posicao do ia.h (Muse) nas pistas mistas: ligada, a semente 8 de Taruma foi ao muro; ficou desligada na 0.6.1.2 (misto.inc)
- [x] Minelli M3 (Formula 1.6), vermelho e azul no 2: modelo novo aprovado e no jogo (docs/minelli_m3.md). Resta: fisica generica, a afinar
- [ ] AJR gaucho (pausado): motor V8, LS (GM) ou Coyote (Ford 5.0), com a restricao do Gaucho de Endurance (usuario). Regra P1 2025: GM 1.000 kg e restritor 44 mm; Ford 5.0 a 5.2 32v 1.000 kg e 45 mm. Alvos: Taruma 1:00, Guapore 1:06

## Fórmula RS: slick e radial (30/12/2026)

- Feito: composto radial (tipo 2 em `pneu_rua.h`, valores estimados), campeonato "Fórmula RS" com classes SLICK e RADIAL, escolha por piloto no menu e na sala online, pneu radial em malha com gomos que baixam com o desgaste, torção da carcaça no desenho.
- Feito na IA: ritmo e freada pelo pneu montado e pelo estado dele; não troca de faixa no meio da curva; alivia o freio quando a dianteira passa do pico.
- Feito: gomo do radial gasta por zona (dentro, meio, fora) com a cambagem de fábrica (`cam_fab_f/r`, estimada), borracha enrolada, bolha e ponto chato no desenho. Os outros carros ainda não têm cambagem de fábrica na ficha.
- Falta: decisões de disputa em cima dessa base, distância de 0,1 s entre carros, conferir a diferença de tempo entre slick e radial com quem conhece a categoria.
- Defeito: gravação ou corrida com um carro só (`--carros 1`) fecha o programa.

## Pedidos do Raphael em 31/12/2026, ainda por fazer
- **Correção de cor na engine.** Visto nos prints de Velopark, Santa Cruz, Guaporé e Tarumã: grama amarelada e muito saturada, asfalto cinza demais, contraste baixo com névoa clara no fundo. Fazer: curva de tons, balanço de branco pela hora e pelo tempo, saturação por faixa de cor, e uma tabela de cor (LUT) por pista. Comparar com foto real de cada autódromo. Fica no último passo da imagem (`tela.hlsl`), com ajuste no menu de gráficos.
- **Defeitos vistos no voo de drone do Velopark:** pontos pretos na grama e manchas pretas em cima dos prédios, de longe. Achar a causa.
- **Carros de turismo dianteiros** e modelo de pneu pela medida real em todos os carros.
- **Tubarão IX:** acabar e colocar no jogo; depois o Tubarão X V8.
- **Materiais dos carros** (hoje parecem massa). Protótipos: fibra de vidro pintada, com verniz brilhante, casca de laranja fina e leve ondulação do painel. Carbono com trama: só partes do Sigma e as asas de quem usa. Hoje `livery`, `paint` e `accent` saem com aspereza 0,42 para todos (`cena.cpp`), nenhum carro tem mapa de relevo e o `carbon` do MC40, MRX e Sigma é preto fosco sem trama.
- **Naturalidade geral dos carros:** frestas entre painéis, sujeira, sombra de contato, borracha nos pneus.
- **Vídeo onboard com um carro 1.4:** depende da base de turismo dianteiro; o jogo ainda não tem nenhum 1.4.
