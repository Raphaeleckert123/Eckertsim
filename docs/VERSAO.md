> **Atenção: Guaporé e os carros novos são BETA.** O Autódromo de Guaporé e todos os carros além do MC40 e do IR-18 (MRX, MRX P3, Sigma G5 Audi, Sigma G5 V8, Aldee Spyder, Vettore, Vettore Hayabusa, Aldee 118, Minelli M3 e Techspeed) ainda estão em construção. Medidas, física, som e visual vão mudar.

**Para jogar no Windows 64 bits**, baixe `EckertSim-0.6.6-instalador.exe` e abra: ele instala sem pedir administrador. Quem preferir não instalar baixa `EckertSim-0.6.6-windows.zip`, extrai tudo e abre `JOGAR.bat`. Precisa de placa de vídeo com Direct3D 12.

O Windows pode avisar que o programa não é conhecido, porque ele não tem assinatura digital: **Mais informações** e **Executar assim mesmo**.

Novidades da 0.6.6:
- **Techspeed da Fórmula 1.6 (BETA)**, em oito pinturas, com dois bicos: o levantado do nº 17 e o em agulha do nº 33. A física é genérica, derivada do Minelli M3, e o som é o mesmo dele. Medidas estimadas por foto
- **Guaporé à noite:** pitlane, terraço e torre acesos, público no andar de cima e mastros de luz no pátio, na saída dos boxes, na reta e no morro do Radiador. Posição e altura dos mastros são estimadas
- **Retrovisores modelados** no MC40, MRX, Sigma, Aldee, Vettore e Techspeed: vidro no formato da capa de cada carro, recuado e com moldura, no lugar do retângulo
- **Água da pista mais calma:** ondas mais baixas e lentas
- **Online:** quem está na 0.6.5 precisa atualizar para entrar nas salas da 0.6.6

Já estava na 0.6.5:
- **Segurança do online, atualize antes de abrir sala:** as versões 0.6.1.2 e 0.6.1.3 têm falhas graves no online. Agora todo pacote é assinado com a senha do convite, e só entra quem tem a mesma versão do jogo. Quem está em versão antiga não consegue entrar nas salas da 0.6.5
- **Servidor reserva:** quem usa o servidor dedicado pode ligar um segundo. Se o principal cair, a corrida segue nele em cerca de 3 segundos, com cada um no mesmo lugar. Como ligar está em `docs/seguranca-online.md`
- **Rivais online no lugar certo:** eles apareciam cerca de 0,3 s atrasados na tela; agora são cerca de 0,1 s
- **Chuva em todas as superfícies:** muro, telhado, árvore, zebra, box e grama molham. O gramado empoça, e à noite o spray acende nos faróis
- **A grama em 3D voltou:** desde a 0.6.1.2 um defeito deixava só a textura do chão, em todas as pistas
- **Faróis:** Vettore, Vettore Hayabusa, Aldee 118 e Aldee Spyder acendem o farol do próprio carro. O suporte de faróis virou um extra; só o MRX, que não tem farol no modelo, usa o suporte à noite. A luz de freio ficou bem mais forte que a lanterna
- **Secagem pelo clima:** sol, nuvem, temperatura, umidade e vento mandam na secagem, e os carros abrem o trilho seco. Em noite fria a pista não seca fora dele
- **Limpador nos carros fechados:** duas velocidades, tecla M ou botão do volante, e automático na chuva
- **Luz de chuva** piscando nos carros
- **Asfalto refeito** nas pistas brasileiras, com melhor leitura à noite sob os faróis
- **Minelli M3 (BETA)**, em duas pinturas
- **Guaporé com até 50 carros**
- **Piloto e equipe de box** com capacete e corpo novos no MC40

O que ainda falha ou falta:
- Os capacetes dos pilotos nos outros carros ainda são simples
- No servidor reserva, a troca com carros parados no box em St. Petersburg e Long Beach não foi testada
- Tempo do limpador, posição da luz de chuva e olhos de gato de Guaporé são estimados
- Em Guaporé faltam a passagem do túnel e a batida nos veículos de serviço

Já estava na 0.6.1.3:
- **Autódromo de Guaporé (BETA):** feito do zero, com traçado, muros, brita, box, camping, clube e vegetação. Parte das medidas vem de foto aérea e parte é estimada
- **Sigma P1 G5 V8 (BETA)**, com física ainda genérica
- **Embreagem configurável em botão**, e ajudas de embreagem, autoblip e autolift para carro com câmbio em H
- **Robôs:** personalidade por piloto, erros raros, ultrapassagem só quando há chance de chegar lado a lado antes da freada, e bandeira azul nas pistas mistas
- **Painéis eletrônicos de bandeira** em Guaporé
- **Câmera de TV em Guaporé:** câmeras fixas que esperam os carros passarem, e drone

Já estava na 0.6.1 beta:
- **Sete carros novos**, em Tarumã, St. Petersburg e Long Beach, sozinho, contra os robôs ou online:
  - **Metalmoro MRX (2009):** aberto, modelado por fotos do carro 28. Tamanho e física estimados
  - **Sigma P1 G5 (2023):** o carro 12 de Tarumã, com motor Audi 1.9 turbo e faróis para correr à noite. Peso, potência e carga aerodinâmica estimados, ajustados pelos tempos de Tarumã em 2023
  - **MRX P3 (Duratec):** o mesmo chassi com o Ford Duratec aspirado de pouco mais de 300 cv, na P3 do Endurance
  - **Aldee Spyder:** aberto, com motor AP de 205 cv e câmbio em H de 5 marchas. Chassi estimado, por falta de ficha publicada
  - **Metalmoro Vettore:** fechado. O peso de 600 kg e o motor Duratec 2.0 têm fonte; medidas, potência e aderência são estimadas. Câmbio em H de 6 marchas
  - **Vettore Hayabusa:** a versão com motor de moto Suzuki de 190 cv e câmbio sequencial
  - **Aldee 118:** cupê de motor central, com asa grande e Honda K20 aspirado. Peso, potência e aderência estimados
- **Física nova:** pneu, aerodinâmica que muda com a altura e a inclinação do carro, suspensão que muda o ângulo das rodas na curva e eixo elástico
- **Volante:** FFB novo, com zebra, grama e pneu gasto na mão, e perfil pronto por marca de base. O perfil nunca aumenta o seu teto de segurança
- **Câmbio em H com embreagem** no Aldee Spyder e no Vettore. Sem pedal de embreagem, ou com câmbio automático, o jogo pisa por você
- **MC40 sem ABS e sem controle de tração**, com pneu que dura uma prova. O **Sigma** tem os dois, ajustáveis no menu
- **Pneu de rua** no Spyder, no Vettore e no Aldee 118
- **Acerto completo:** barras, cambagem, convergência, altura, pressão, diferencial e mapa do motor, com quatro acertos prontos e gravação por carro e pista
- **Som próprio para cada carro**, sintetizado a partir de referências do motor de cada um
- **Clima:** direção do vento no menu e no painel, e tempo aleatório que muda durante a sessão. Tinta, zebra e borracha molhadas escorregam muito mais
- **Danos de 0 a 100%**
- **Corridas com carros diferentes**, contra os robôs ou online. No menu Corrida, ou ao abrir uma sala, vá em **Adversários**, troque "todos com o mesmo carro" pelo campeonato, e escolha a duração e as paradas obrigatórias. Vale em Tarumã, St. Petersburg e Long Beach. O placar mostra a classe de cada um, e os pontos são por classe
  - **Gaúcho de Endurance (Endurance RS):** pelo regulamento de 2022, com as mudanças de classe de 2024 e 2025
  - **Super Turismo RS (CGST):** pelo regulamento de 2021
- **Boxes no treino:** escolha pneu e combustível antes de sair
- **Pit stop na corrida:** troca de pneu, combustível e conserto. Os robôs também param
- **Punição por contramão:** 20 segundos
- **Luz de freio em todos os carros**, de dia e de noite, também nos robôs e nos adversários do online
- **Suporte de faróis opcional** nos MRX, no Aldee Spyder, nos Vettore e no Aldee 118: quatro faróis redondos numa travessa no bico, como nas provas de endurance gaúchas. Ligue logo abaixo do carro, no menu, para andar à noite; nos campeonatos, a prova só pode ser à noite com o suporte ligado. No online, vale a escolha de quem abre a sala. Tamanho e posição são estimados
- **Pastas do jogo reorganizadas:** cada carro e cada pista em sua própria pasta
- **Menos trabalho para a placa de vídeo e o processador:** menos triângulos e menos desenhos por quadro. O ganho em quadros por segundo ainda não foi medido
- **Cabine à noite:** o farol de quem vem colado não atravessa mais a traseira do nosso carro
- **Online:** o servidor não tira mais da corrida quem sai longe da pista e passa perto de outro trecho dela

**Online: todos precisam desta mesma versão**, inclusive o servidor dedicado. Ela não entra em salas de versões anteriores.

Já estava na 0.5.3:
- **Spray recalibrado por pesquisa publicada:** a quantidade segue a água sob o pneu, a velocidade e o tipo de pneu. A nuvem ficou mais baixa e mais rala na chuva comum, e só fecha a visão em temporal ou chuva torrencial
- **Menos água na pista:** a chuva comum molha sem encharcar
- **Poças e veios de água sorteados em Tarumã**, que não tem medição a laser. Mudam a cada sessão e são iguais para todos no online
- **Jogo mais leve, sem mudar a imagem.** Na RTX 4060 em Full HD, detalhe fixo no máximo: temporal em Tarumã com 20 carros de 42 para 64 quadros por segundo; Long Beach com 24 carros de 61 para 85; St. Pete de 58 para 75; Indianápolis com 33 carros de 68 para 86. A paisagem distante de Indianápolis também pede menos do processador

Já estava na 0.5.1:
- **Gráficos no menu:** qualidade baixa, média, alta ou máxima, e ajuste separado de resolução, sombras, grama, retrovisor e quadros por segundo a manter. Troca na hora
- **Tarumã:** barranco externo da curva 2 ao Laço, com as árvores atrás, e placas de frenagem penduradas e na borda da pista. As da borda caem quando atropeladas e voltam depois de 30 s. O gramado entre as curvas 2 e 4 agora vai até o barranco, sem limite invisível
- **St. Pete:** a saída do box estava fechada por pneus e foi aberta
- **Indianápolis:** vagas do box pintadas e montadas

Já estava na 0.5:
- **Fim de semana de corrida:** treino, classificação e corrida. Em Correr, troque "Formato" para fim de semana; os minutos de cada sessão são ajustáveis (15 e 10 de fábrica). O grid sai da classificação
- **Também online:** a sala passa de uma sessão para a outra sozinha, com a mesma pista e o mesmo clima. Se todos marcarem pronto, a próxima começa antes
- **Tarumã com 40 carros e garagem para todos:** treino e classificação começam dentro da garagem. Nas outras pistas, na vaga do box
- **Limitador do box:** automático ou no botão. No teclado é L, no controle é a seta para baixo, e no volante você escolhe o botão em Ajustes, Volante
- Os robôs agora respeitam o limite do box até a última linha, e cada um para na própria vaga depois da bandeirada
- A mureta dos boxes não deixa mais o carro atravessar
- A água no para-brisa e na pista acompanha a velocidade do carro

Já estava na 0.4.3:
- **Sons de pista:** pneu rolando e escorregando, zebra, grama e brita, chuva, assoalho raspando no chão, lateral no muro e batidas
- **Mesa de som** em Ajustes, Som: 19 níveis separados. Com o jogo pausado na pista, o som selecionado toca enquanto você ajusta
- **Setup por carro**, de som e de acerto, com salvar e carregar por nome
- **Câmera externa:** o escapamento do MC40 em primeiro plano, com o ruído do gás
- **Spray** conforme a água, a velocidade, o pneu e a aerodinâmica de cada carro
- **Para-brisa do MC40:** o spray vira água que corre com o vento, e o vidro embaça por dentro
- **Água no chão** que desce pelo relevo, ondula com o vento e abre no rastro dos pneus, com outra textura onde há borracha

Já estava na 0.4.2:
- **Som de dentro do MC40** mais perto do carro real, com os níveis medidos numa onboard do MC50
- **Eco no MC40:** o som volta do muro, do barranco e da mata, e o escapamento ressoa conforme o giro sobe

Já estava na 0.4.1:
- **Som do MC40 refeito:** motor girador até o corte, com a parte de baixa rotação acertada pelos números de um MC50CA real, e bem menos chiado por dentro do carro
- **Som por fora corrigido:** cresce quando o carro chega e some quando ele se afasta. No pelotão, o carro que passa se destaca dos outros
- **Tarumã, reta dos boxes:** muro de concreto de 2 m, os dois barrancos até o público e o PSDP refeito por fotos
- **Tarumã, curva 1:** quatro fileiras de pneus onde antes o carro ia reto no concreto, com muro atrás e alambrado em cima do morro
- **Tarumã, postos fiscais** em posições medidas na foto aérea; os das curvas com mata em volta ainda são estimados
- O contador de voltas não passa mais do total da corrida

Já estava na 0.4:
- **Multiplayer no motor novo:** sala por convite direto do menu, robôs completando o grid, volta à corrida depois de queda da internet
- **Servidor dedicado** (`EckertServidor.exe`), sem janela, que confere versão, física, regras e acerto e remove quem não bate
- **Menu principal** antes de carregar a pista, tela de carregamento e abertura em cerca de um segundo
- **Sons de menu**, com volume próprio em Ajustes, Som

A versão antiga, em Godot, foi descontinuada e não vem mais neste lançamento.

Falta saber:
- **Em Long Beach e St. Petersburg os robôs ainda batem**, e a bandeira amarela pode tomar quase toda a prova
- Em Indianápolis os robôs largam de tanque cheio e ainda batem
- No pit stop, a equipe não se mexe. Troca de piloto e tabela de pontos da temporada ainda não existem
- São estimativas nossas: a classe de alguns carros, a potência reduzida do MRX e do Aldee 118 no Endurance RS, os 20 segundos da contramão e os tempos de parada
- **O IR-18 corre só de dia**, das 8h às 19h. MRX, Aldee Spyder, Aldee 118 e Vettore também, enquanto o suporte de faróis estiver desligado
- Na cabine do Aldee 118, a borda do para-brisa aparece serrilhada e o retrovisor esquerdo não mostra reflexo
- Os tempos de volta dos MRX, do Aldee Spyder, do Aldee 118 e dos Vettore não foram comparados com tempos reais
- As mudanças de desempenho desta versão foram conferidas por contagem e por imagem, sem placa de vídeo real
- Na classificação com 40 carros, a pista recebe os robôs em grupos, e alguns podem ficar sem tempo; eles largam no fundo
- A largada Le Mans vai até 31 carros
- O multiplayer foi testado em um computador só, com queda e atraso de internet simulados. Em um dos testes de campeonato, com o computador sobrecarregado, o servidor tirou um jogador honesto da prova. Falta testar entre casas diferentes
- Em Indianápolis os carros ainda não voltam ao box depois da bandeirada
- A relargada depois da amarela ainda demora ou se repete em parte dos casos
- Na chuva, os pilotos do IR-18 ainda batem em parte das corridas em St. Petersburg e Long Beach
- A brita das áreas de escape de Tarumã segura o carro, mas ainda aparece como grama
- O motor novo só foi testado em uma placa RTX 4060. A física, o som e a força no volante desta versão ainda não foram sentidos num volante de verdade
- No temporal, o piloto automático ainda pode rodar em Tarumã, bem menos do que antes
