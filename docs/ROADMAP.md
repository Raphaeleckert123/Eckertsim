# Roadmap do Eckert Sim

Atualizado em 31/12/2026. `[x]` pronto, `[~]` feito em parte ou falta conferir, `[ ]` a fazer.
Pedido novo entra aqui antes de começar. O texto antigo está em [roadmap-historico.md](roadmap-historico.md).

**Critério da ordem:** primeiro fechar o que já está quase pronto, depois o que abre caminho para outros itens, por último o que é novo.

## Prioridades

### 1. Fechar a versão com o que já foi feito
Muita coisa está pronta fora da versão publicada. Quanto mais espera, mais difícil juntar.
- [x] Medido na RTX 4060 em 01/01/2027, 1080p, a bordo, 50 MC40, torrencial: Tarumã 160 q/s, Guaporé 130, Velopark 179, Santa Cruz 171, St. Pete 149. A placa sobra; a física usa ~75% do tempo real, com picos de 120%
- [ ] Secagem em Guaporé (time lapse de 01/01/2027): na média da volta a linha dos carros fica com mais água que o lado (0,26 contra 0,02 mm aos 30 min). Achar onde empoça
- [ ] No mesmo time lapse, de 20 carros restaram 12 na contagem aos 30 min: ver se abandonaram e por quê
- [x] Garagem: escolha de carro em tela cheia, com o carro em 3D girando, categorias, fotos e ficha (01/01/2027). Aberta em Corrida e na sala online de campeonato. Falta conferir com controle e volante
- [ ] Sigma usa 3,2 GB de memória de vídeo em Tarumã, contra 1,3 GB com o MC40: achar o que pesa no modelo
- [ ] Ensaio online, largada Le Mans: acelerando reto, o carro para no muro nas vagas de s 2946 e 2952 (nas outras sai limpo)
- [ ] Física com 50 carros: baixar os picos acima do tempo real. Medir também em 1440p, por fora do carro e de noite com chuva
- [ ] Santa Cruz com 50 carros: números aparecem como "?" na tabela
- [~] Testes de água passam em Tarumã, Santa Cruz e Velopark; a corrida que seca voltou ao normal. Falta repetir tudo no PC depois do ajuste do balanço de calor
- [~] Um carro só (`--carros 1`) fechava o programa: corrida em Tarumã não fechou mais; falta testar gravando vídeo
- [x] Shaders compilados (`.cso`) refeitos
- [x] Ramos de luz, pistas do RS, números e Tubarão IX juntos em `rede/numeros`; falta entrar na versão depois dos testes no PC

### 2. Terminar Velopark e Santa Cruz
- [~] Prédios, torre e boxes: forma feita, falta detalhe e conferir de perto
- [ ] Garagens e pitlane equipados
- [ ] Postos de fiscais nas posições reais e placas de distância
- [x] Patrocinadores inventados nos muros e alambrados (quatro pistas do RS, 01/01/2027)
- [ ] Pontos pretos na grama e manchas nos prédios do Velopark, vistos de cima
- [~] Zebras, salsichas, placas de concreto e fardos anticorte opcionais: feitos, falta conferir de perto (posição dos fardos é calculada)
- [x] Robôs nas duas pistas: liberados pela ordem de 01/01/2027

### 3. Suspensão e materiais dos carros
- [~] Braços, amortecedores e semieixos ligados à física: vistos em foto no Minelli e no Sigma; falta conferir em movimento e nos outros carros
- [~] Fibra pintada e carbono com trama: feitos; falta o Raphael dizer quem usa asa de carbono e quais partes do Sigma são de carbono
- [ ] Naturalidade: frestas entre painéis, sujeira, sombra de contato

### 4. Tubarão IX no jogo
- [~] Frente refeita pelas fotos
- [ ] Traseira, ficha técnica, som e entrada no menu

### 5. Base de turismo dianteiro
Abre caminho para todos os carros de turismo.
- [x] Tração dianteira na física, com semieixos na frente
- [~] Turismo 1.4, MBR2000 e TNBR com o regulamento de 2026: sete carrocerias, três campeonatos ([fichas](turismo.md)). Falta: som próprio, roda de 15" na MBR e na TNBR, conferir com volante
- [ ] Modelo de pneu pela medida real, em todos os carros
- [ ] Vídeo onboard com um 1.4

### 6. Corrida confiável em Tarumã
- [~] Zebras: saída da 2, interna e saída do Tala e saída da 9 com lugar e largura da foto aérea de 26/09/2025, perfil em rampa nas saídas e asfalto atrás da do Tala. Falta: altura real (hoje estimada) e conferir as outras 14 zebras do mesmo jeito
- [ ] Relargada depois do safety car: demora ou se repete com o pelotão cheio
- [ ] Robôs batendo quando a chuva forte chega de repente
- [ ] Online com pessoas em casas diferentes, pela internet

### 7. Autódromo de Chapecó
- [ ] Pista inédita, do zero ([o que já se sabe e o plano](chapeco.md)). Começa pelo traçado em imagem de satélite recente e pelo pedido da planta ao Automóvel Clube Chapecó

## Feito em 31/12/2026, na 0.6.6.1-beta
- [x] Água simulada no terreno: corre pela gravidade, a drenagem segura chuva fraca e perde para a forte, umidade separada da água livre
- [x] Água ligada à pista viva: pneus, sol, vento e temperatura do asfalto secam a mesma água (`vinculo_test`, em Santa Cruz). [Contas](agua-matematica.md)
- [x] Nota de drenagem de 0 a 100 por autódromo, com as notas do Raphael no RS: Tarumã 20, Guaporé 40, Santa Cruz 45, Velopark 60 e 20 na reta principal (`tools/geo/drenagem.py`)
- [x] Zebra e muro seguram a água; reta principal do Velopark com o centro mais alto
- [x] Asfalto úmido escuro com brilho sutil; poça tratada como água
- [x] Chuva inclinada por vento e velocidade, respingos menores
- [x] Correção de cor, com opção no menu
- [x] Santa Cruz e Velopark: barreiras em laço e cercas duplas removidas, bordas alisadas, linhas do box refeitas

## Depois

**Online e 12 Horas de Tarumã**
- [ ] Equipe com senha (hoje basta escrever o nome dela) e troca de piloto
- [~] 33 carros estáveis, depois 50; relógio certo por 24 horas
- [ ] Servidor dedicado para Linux
- [ ] Livro de regras e direção de prova; largada Le Mans online
- [ ] Transmissão: entrada de broadcaster, câmeras de TV e controle remoto
- [ ] Endurance: reboque até o box e reparo com tempo proporcional ao dano

**Pistas**
- [~] Tarumã: postos de fiscais a conferir; tirar a passarela demolida, depois de confirmar qual é; física que acaba a 44 m do eixo em três trechos; prédio dos boxes e texturas
- [~] Guaporé: áreas de escape novas e boxes antigos
- [ ] Painéis eletrônicos de bandeira por setor
- [ ] Marcas pintadas escorregadias em St. Pete; sombra de árvores e prédios atrasando a secagem

**Carros**
- [ ] Tubarão X com V8
- [ ] DTR-01 ([notas](dtr01.md)); plexiglass traseiro do Aldee
- [~] Techspeed e Minelli M3: medidas e física próprias; cambagem de fábrica dos outros carros
- [ ] Fórmula RS: disputa entre pilotos e diferença de tempo entre slick e radial
- [ ] Volante do MC40 (precisa de fotos)

**Física e danos**
- [ ] Asas e assoalho que flexionam; turbulência em cada asa
- [ ] Contato roda com roda pela forma real; carroceria que amassa; roda arrancada; assoalho

**Clima**
- [ ] Limpador ajustável, visor soltando água, raio e trovão
- [ ] Previsão do tempo no menu e no box

**Som** (tudo aguarda o ouvido do Raphael)
- [~] MC40 parado, por dentro, passagem por fora e turbo; chuva, zebra e pneus
- [ ] V6 biturbo da Indy por simulação

**Pilotos da IA**
- [ ] Linha de chuva nas pistas de rua; fugir da sujeira fora do traçado; volta de classificação
- [ ] IR-18 em Tarumã: cerca de metade das largadas com batida

## Existe no código, falta conferir jogando
Estava como "a fazer" na lista antiga.
- [~] Fim de semana de prova: treino, classificação e corrida
- [~] Replay gravado, com câmera lenta e troca de carro
- [~] Acertos salvos por carro e por pista, com pressão, cambagem, convergência e altura
- [~] Mapear eixos e botões
- [~] Servidor reserva que assume se o principal cair

## Pausado
- AJR gaúcho com V8
- AJR nº 46: no jogo (P1 do Gaúcho, V8 LS3). Piloto automático: Tarumã 1:00,13, Guaporé 1:07,47. Falta o Raphael ver a forma e ouvir o som
- MR18: refeito a partir do modelo bruto e de volta no jogo (menus, grade, P2 do Gaúcho, sala). Tarumã no piloto automático: 1:02,61
- Indianápolis, St. Pete, Long Beach e as outras pistas da temporada da IndyCar
- Bandeira vermelha por chuva
- Vídeos: suspensos por enquanto

## Cancelado
- Física a 720 Hz: fica em 2000 Hz
- Godot: descontinuado

- 01/01/2027, pedidos do usuario: publico denso, arquibancadas de Santa Cruz, tendas e convivencia nas 4 pistas do RS (`tools/geo/vida.py`), piso da arrancada do Velopark. Feito.

## Ordem de 01/01/2027 (Raphael): fazer toda a lista de pendências, menos os sons que estão com o Duet
IA: foco nas quatro pistas do RS (libera robôs em Velopark e Santa Cruz).
- [x] Velopark: buraco no terreno atrás da arquibancada oeste; postos; luzes
- [x] Santa Cruz: postos; luzes acesas; placas; altura das arquibancadas
- [x] Turismos: roda de 15" na MBR e na TNBR; capacete na altura da câmera
- [x] Retrovisores do Minelli (lugar estimado pelo Techspeed); faróis do MRX; vidro traseiro do Aldee; mãos no Sigma V8
- [x] Tabela de tempos: mostrar radial ou slick (R, S, C na torre e no resultado)
- [x] St. Pete: relargada e resgate (carro que para com a fila pronta incluído)
- [x] IA no RS: lado a lado sem sair, 0,1 s, box e perda de aderência, treino nas quatro
- [x] Executável no repositório e instalação
- [ ] **Foco (Raphael, 01/01/2027): treino de disputa e largada**, para ficar natural e no limite (`tools/treina_disputa.py`)
- [ ] **Transito multiclasse (Raphael, 01/01/2027):** o mais lento e o retardatario nao mudam de linha; quem chega resolve. Rede propria, `tools/ensina_disputa.py 4 --modo transito`
- [ ] main e ramos (confirmar com ele antes de apagar)
- [x] **Primeiro (Raphael, 01/01/2027):** linhas de saída do box nas pistas; reta de Guaporé torta na entrada e na saída; procurar erros do mesmo tipo nas quatro
- [ ] Trailer: refazer em 02/01 com o som de fora novo (ele ouviu estourado)
- [x] Som de fora natural: sem saturar a soma, limitador de pico no fim da mesa (`native/src/som/limite.h`, `som_fora_test`)
- [x] IA: em plena aceleracao busca passar em vez de frear; freia no ponto dela, nao junto com o da frente. Vale 25 s depois da largada, so em autodromo
- [ ] Treino ate 02/01 20h com essa regra pesando mais
- [ ] Engavetamento na primeira volta do multiclasse em Guapore (ja existia; semente 8 do classes_test)
- [x] Trailer do RS de 3 min (`tools/monta_trailer.py`, `tools/trilha_ambicao.py`)
- [ ] Santa Cruz: mancha preta com halo branco ao lado da reta, visivel da beira da pista
- [ ] Treino da IA: cortar cedo os candidatos ruins e compilar para o processador daqui, para acelerar
