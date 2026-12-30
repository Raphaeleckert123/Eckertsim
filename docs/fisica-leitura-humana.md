# Física em linguagem humana

Guia de leitura de **toda** a física do Eckert Motorsport Simulator para quem
não vive dentro do código. Nada aqui muda comportamento: é tradução do que já
existe, com unidade, efeito prático e onde mexer. Valores marcados **(E)** no
código são estimativas de engenharia, não dado oficial do carro/pista real.
Quando este guia cita um número, ele foi conferido no código da branch
`0.6.1.2`; se o código mudar, o código manda.

A ideia central, em uma frase: **um chassi rígido de 6 graus de liberdade,
quatro rodas com massa própria, pneu que escorrega (Pacejka em 5 pontos de
contato), ar que empurra e segura, motor/câmbio/freio com temperatura, e uma
pista viva (borracha, água, clima) que alimenta tudo isso a cada 0,5 ms.**

## 1. Mapa de arquivos: onde cada coisa mora

| Assunto | Arquivo | Em uma frase |
|---|---|---|
| Ficha do carro | `native/src/carro/car.h` (`CarSpec`, `Car`, `Wheel`, `Controls`, `Air`) | Todos os números do carro e todo o estado vivo dele |
| Ficha de cada carro | `native/src/carros/*.h` (ir18, mc40, mrx, sigma, vettore, vettore_hayabusa, spyder, aldee) | Um arquivo por carro; parte do padrão ou de outro carro e só sobrescreve o que muda |
| Dinâmica | `native/src/carro/car.cpp` (`Car::step`, `Car::bate`, `Car::engine`) | O passo de física inteiro: aero, motor, rodas, suspensão, muro, integração |
| Vetores/quatérnio | `native/src/base/vec.h` | `V3`, matriz de eixos do carro e rotação |
| Curva do pneu | `native/src/fisica/pacejka.h` | Quanto o pneu agarra conforme escorrega, por eixo e combinado |
| Contato em 5 pontos | `native/src/fisica/patch5.h` | Área de contato em cruz: centro, ombros, frente e trás; gera força e momento Mz |
| Temperatura do pneu | `native/src/fisica/termo_pneu.h` | Superfície/interno/carcaça × setor interno/centro/externo |
| Dano da borracha | `native/src/fisica/pneu_dano.h` | Desgaste por setor, graining e blistering |
| Pneu de rua | `native/src/fisica/pneu_rua.h` | Composto 3 dos P4: fatores contra o slick da ficha (E) |
| Freio | `native/src/fisica/freio_termico.h` | Temperatura, mordida, fade e desgaste do disco por roda |
| Amortecedor | `native/src/fisica/amortecedor.h` | Compressão e retorno separados, com joelho de velocidade |
| Geometria | `native/src/fisica/suspensao.h` | Cambagem e convergência andando com curso e rolagem |
| Aero por mapa | `native/src/fisica/aero_mapa.h` | Carga/arrasto por altura, arfagem e guinada; vento lateral, rajada, esteira e stall |
| Motor térmico/turbo | `native/src/fisica/motor_termico.h` | Lag do turbo, água, admissão e corte térmico |
| Transmissão | `native/src/fisica/drivetrain.h` | Eixo elástico (torção) e temperatura da embreagem |
| Câmbio manual | `native/src/fisica/cambio_manual.h` | Ponto da embreagem, heel-and-toe, dano por forçar, pé esquerdo automático |
| Eletrônica de fábrica | `native/src/fisica/eletronica.h` | ABS e TC do próprio carro (0 = não tem) |
| Força no volante | `native/src/fisica/ffb.h` | Trail pneumático/mecânico, scrub/caster vivos, textura, zebra, coluna elástica, perfis de base |
| Conceitos de referência | `native/src/fisica/referencia.h` | Pressão/comprimento do contato, calor do aro, rolamento, batente, rampa do diferencial, migração de bias, ciclo térmico |
| Ajudas do jogador | `native/src/carro/ajudas.h` | ABS/TC/estabilidade/freada/ré automática/volante de controle — nunca na IA |
| Destroços | `native/src/carro/pecas.h` | Pedaços soltos que voam, quicam, ficam no asfalto e cortam pneu |
| Barreira de pneus | `native/src/carro/pneus.h` | Pilhas amarradas que cedem, arrebentam e espalham pneus |
| Assoalho (só som) | `native/src/carro/assoalho.h` | Folga do fundo para o ruído de raspada; **não** entra na física |
| Dano visual | `native/src/carro/dano_visual.h` | Amassado no shader por região; sem soft-body |
| Pista | `native/src/pista/track.h` + `track.cpp` | Superfície B-spline, `TrackPoint`, zebra, tinta, muros, box, rugosidade |
| Piso vivo | `native/src/pista/piso.h` | Mapa borracha/bolinhas/água/temperatura do asfalto que os pneus escrevem e leem |
| Clima | `native/src/pista/clima.h` | Tipos de tempo, regimes da região, chuva em campo, vento, densidade do ar |
| Meteorologia real | `native/src/pista/meteo.h` (+ `engine/src/jogo/meteo_real.cpp`) | Open-Meteo + radar RainViewer semeiam o início; durante a corrida, zero rede |
| Corrida/contato/IA | `native/src/corrida/race.h` (+ `misto.inc`, `box.inc`) | Vácuo/turbulência, contato entre carros, box, estratégia e pilotos |
| Piloto automático | `native/src/corrida/autopilot.h` | Linha, perfil de velocidade por aderência e volante por previsão |
| Personalidade/bandeiras | `native/src/corrida/ia.h` | Agressividade/consistência/defesa/erro; regras de bandeira (não é física) |
| Acerto permitido/presets | `native/src/corrida/fiscal.h` | `ACERTOS`, a única conta acerto→carro, presets e fiscalização do online |
| Grade/lastro | `native/src/corrida/grade.h` | Grid de campeonato, lastro até o peso mínimo e composto por regulamento |
| Rede/contato remoto | `native/src/rede/netcode.h` + `rede.inc` | Interpolação, extrapolação curta e contato permissivo do carro remoto |
| Menu de acerto | `engine/src/interface/setups.cpp` | Réguas, presets e salvar/carregar setup por carro+pista |
| Laço do jogo | `engine/src/jogo/sim.h`/`sim.cpp` | Física a 2 kHz em linha própria, FFB, ajudas e corrida; não conhece o desenho |
| Spray (só imagem/som) | `native/src/base/spray.h` | Água que a roda joga; **não** entra na física |
| Som | `native/src/som/*`, `engine/src/jogo/som.cpp` | Motor procedural, rodagem, eco — lê a física, não a altera |

Testes que servem de régua (nomes em `native/tests/`): `fisica_test`,
`fisica_0612_test`, `passo_test`, `pneu_test`, `patch5_test`, `cobertor_test`,
`dimensoes_pneu_test`, `categoria_pneu_test`, `agua_0612_test`,
`referencia_chuva_test`, `clima_test`, `meteo_test`, `zebra_test`,
`muro_test`, `barreira_test`, `box_test`, `setup_test`, `ajudas_test`,
`ffb_test`, `torque_test`, `volta_test`, `aprende_volta`, `netcode_test`,
`online_test`, `oficina_test`, `dano_visual_test`, `spray_test`.

## 2. Convenções, unidades e eixos

| Convenção | Como é |
|---|---|
| Unidades | SI em tudo: m, kg, s, N, Nm, W, rad, °C; rpm só no motor; litro no tanque; mm/h na chuva; mm na lâmina de água |
| Eixos do carro | **x = frente, y = esquerda, z = cima** (`vec.h`); força/momento do passo são somados nesse referencial |
| Mundo | `pos`/`vel` em coordenadas do mapa; `q` (quatérnio) gira mundo↔carro; no desenho vira outro referencial, sem tocar a física |
| Rodas | `enum { FL, FR, RL, RR }` = dianteira esquerda, dianteira direita, traseira esquerda, traseira direita; índice par = esquerda, ímpar = direita, `< 2` = frente |
| Lado na pista | `lat` positivo = para dentro (esquerda do sentido da volta); `outer`/`inner` são as bordas externa/interna naquele ponto |
| Curso da roda | `wh[i].u > 0` = roda subiu em relação ao chassi (compressão); limitado a ±0,08 m |
| Escorregamento | `kappa > 0` = roda patinando (gira mais que o chão); `kappa < 0` = travando; `tan_a` é a tangente do ângulo de deriva lateral |
| Cambagem | Negativa = topo da roda para dentro (mesma convenção do menu, do termo e da aderência) |
| Convergência | Ângulo da roda no carro; positivo vira para a esquerda antes de somar o esterçamento |
| Frações 0..1 | Desgaste, dano, sujeira, bateria, pedal e eletrônica quase sempre são 0..1 (1 = cheio/acabou, conforme o campo — confira a tabela) |
| **(E)** | Estimativa de engenharia no código. Não é dado publicado; troque por fonte quando houver e registre |
| Nominal neutro | Camadas novas nascem valendo **1** (ou força extra 0) no ponto calibrado, para a régua de volta não mudar sozinha |

## 3. O passo de integração (0,5 ms)

`Car::step` pede `dt <= 0,5 ms`. Na corrida, cada carro anda em **dois
subpassos de 0,5 ms a cada 1 ms** (`race.h`); o laço do jogo roda a física a
**2 kHz** em linha própria (`sim.h`). Decisões de IA, fiscal e rede andam mais
devagar (tipicamente a cada 10 ms), mas a força é recalculada a cada subpasso.

Ordem dentro de um passo, em linguagem humana:

1. **Box ou pista?** Se a pista tem via própria de box, o carro troca de
   superfície ao cruzar a borda pintada, nos dois sentidos.
2. **Ar do lugar:** densidade pelo clima, vento médio perto do chão (70% do
   mastro) e rajada amostrada na asa dianteira e na traseira — a frente sente
   antes, e essa diferença gira o carro.
3. **Aerodinâmica:** vácuo/turbulência de quem vai à frente, asas cedendo,
   mapa altura/arfagem/guinada, stall, vento lateral, efeito de muro.
   Contato com outros carros (`push`/`twist`) e ajuda de estabilidade
   (`guina`) entram aqui como força/momento externos.
4. **Câmbio e motor:** troca (sequencial ou manual em H), curva de torque,
   turbo/térmico, híbrido/bateria, TC de fábrica, embreagem, eixo elástico.
5. **Cada roda:** geometria viva, chão sob ela (altura, normal, superfície,
   água, tinta/zebra), carga vertical `fz`, escorregamentos com relaxação,
   Pacejka em 5 pontos, calor/desgaste/sujeira/flat spot, freio térmico e
   giro da roda. O piso vivo é escrito aqui (borracha, bolinhas, trilho seco).
6. **Diferencial:** spool trava as traseiras; autoblocante limita a diferença
   de giro conforme pré-carga, torque e rampa.
7. **Suspensão:** mola + batente + amortecedor + barra + weight jacker por
   roda, somados como força vertical no chassi.
8. **Muros e carroceria:** contato nos cantos/bico/traseira, asa traseira em
   peças, e caixa da carroceria quando o carro está bem inclinado
   (capotando/montado no muro).
9. **Integração semi-implícita:** no plano move a massa total; na vertical, só
   a massa suspensa; rotação com inércias e termos giroscópicos
   `(izz-iyy)·ωy·ωz` etc.; massas não suspensas andam em relação ao chassi.
   Depois: gravidade, posição, quatérnio, FFB e cronômetro de volta.

Detalhes que evitam surpresa: parado e sem acelerador, a velocidade decai
(`exp(-4·dt)`) para o carro não “andar sozinho” no box; se algum número virar
não-finito na corrida, o carro é resetado no lugar em vez de contaminar a
prova; a volta só conta se o carro percorreu >98% do comprimento entre
cruzamentos da linha.

## 4. A ficha do carro (`CarSpec`) completa, por grupo

`CarSpec` em `car.h` é o padrão (números do IR-18); cada carro em
`native/src/carros/*.h` parte dele — ou de outro carro, ex.: Sigma e Vettore
partem do MC40 — e sobrescreve só o que muda. “Onde mexer” abaixo é a ficha do
carro; acerto de menu é outra camada (seção 19) e multiplica/soma sobre isto.

### 4.1 Massa, geometria e rodas (dimensão)

| Campo | Unidade | Efeito prático | Onde mexer / cuidado |
|---|---|---|---|
| `mass` | kg | Massa com piloto e fluidos, contando **meio tanque**; mais massa = mais inércia em tudo | Ficha; lastro de campeonato sobe `mass` e as inércias juntas (`grade.h`) |
| `mu_f` / `mu_r` | kg | Massa **não suspensa** por roda (roda, freio, parte da suspensão). Apesar do nome, **não** é aderência | Ficha (E); roda pesada copia pior a zebra |
| `wheelbase` | m | Entre-eixos; define onde ficam os eixos em relação ao CG | Ficha; mexe em transferência e arfagem |
| `front` | fração | Quanto do peso estático vai na frente | Ficha; junto com `aero_front` manda no equilíbrio |
| `track_f` / `track_r` | m | Bitola dianteira/traseira; bitola larga transfere menos peso de lado | Ficha (E no padrão) |
| `cg` | m | Altura do centro de gravidade; alto = mais rolagem e transferência | Ficha (E) |
| `ixx`/`iyy`/`izz` | kg·m² | Inércia de rolagem/arfagem/guinada; alto = gira devagar e para devagar | Ficha (E) |
| `rf` / `rr` | m | Raio do pneu dianteiro/traseiro; entra em giro da roda, marcha e altura do cubo | Ficha; conferir com a medida publicada do pneu |
| `stagger` | m | Raio extra só na **RR** (oval): ajuda o carro a virar sozinho para a esquerda | Ficha + acerto `stagger` ±0,003 m |
| `larg_f`/`larg_r` | m | Largura do pneu; nominal neutro **0,28 m**. Largo: carcaça vertical mais dura, responde mais rápido de lado, demora mais a aquaplanar, guarda mais calor | Ficha (E onde não há fonte) |
| `perfil_f`/`perfil_r` | fração | Perfil (altura÷largura); nominal neutro **0,45**. Perfil alto flexiona e esquenta mais; perfil baixo endurece a carcaça | Ficha (E) |
| `iw_f` / `iw_r` | kg·m² | Inércia de giro da roda; pesada trava/destrava devagar | Ficha (E) |
| `margem` | m | Do centro do carro até a borda que a IA respeita no misto; menor = ataca mais a zebra | Ficha; **não é física**, é comportamento da IA |
| `ffb_ref` | Nm | Torque na coluna que vale 100% da base no FFB daquele carro | Ficha; sensação, não tempo de volta |

### 4.2 Suspensão

| Campo | Unidade | Efeito | Onde mexer |
|---|---|---|---|
| `kf` / `kr` | N/m na roda | Mola dianteira/traseira; dura segura altura e aero, mas pula na zebra | Ficha (E) + acerto `mola_f/t` 0,7–1,4× |
| `cf` / `cr` | N·s/m | Amortecedor base; a curva real separa bump/rebound (seção 6) | Ficha (E) + acerto `amort` 0,6–1,6× nos dois eixos |
| `arb_f` / `arb_r` | N/m | Barra estabilizadora; frente dura empurra de frente, traseira dura solta a traseira | Ficha (E) + acerto `barra_f/t` 0,5–1,5× |
| `kt` / `ct` | N/m, N·s/m | O pneu como mola vertical e seu amortecimento | Ficha (E); a pressão modula a rigidez viva |
| `jack` | m | Weight jacker: avanço do macaco na mola **traseira direita** (oval, curso de meia polegada) | Acerto `jack` ±0,0127 m |
| `geo` (`Geometria`) | rad/m, fração | Cambagem/convergência dinâmicas por eixo (seção 6) | Ficha; coeficientes (E) |

### 4.3 Pneu (aderência e temperatura da ficha)

| Campo | Unidade | Efeito | Onde mexer |
|---|---|---|---|
| `mu` | — | Aderência máxima: força ÷ carga na roda. É o número que mais manda no tempo de volta | Ficha; calibrado contra volta real por carro — não mexer sem régua |
| `load_sens` | — | Quanto a aderência cai quando a roda carrega demais (transferência custa tempo) | Ficha (E) |
| `fz0` | N | Carga de referência da sensibilidade, da pressão ótima e do patch | Ficha (E) |
| `peak_a` / `peak_k` | rad / fração | Deriva e escorregamento longitudinal onde o pneu agarra mais; passou do pico, a força cai | Ficha (E) |
| `relax_y` / `relax_x` | m | Distância rolando para a força lateral/longitudinal aparecer (o “atraso” da borracha) | Ficha (E) |
| `pacejka_f` / `pacejka_r` | — | Coeficientes B/C/D/E por eixo e sentido + empuxo de cambagem (seção 7) | Ficha; padrão reproduz a curva antiga |
| `t_bom` | °C | Temperatura de trabalho da superfície | Ficha (E) por carro |
| `janela` | °C | Folga em volta de `t_bom` sem perda | Ficha (E) |
| `queda` | °C | Quão rápido perde fora da janela; **menor = perde mais rápido** | Ficha (E) |
| `esquenta` / `gasta` | — | Calor gerado e ritmo de desgaste relativos | Ficha (E) |
| `q_ref` | Pa (pressão dinâmica) | Referência em que a asa cede “normal” (`fl = 1`); **não** é calor do pneu | Ficha (E); por carro conforme a carga típica |
| `dobra` | — | Quanto a asa flexiona com a carga; 0 = asa rígida | Ficha (E) |
| `pneu_rua` | 0/1 | Libera o composto 3 (rua) naquele carro (P4) | Ficha |
| `cam_f/r`, `conv_f/r` | rad | Cambagem/convergência estáticas relativas ao carro de fábrica | Acerto soma sobre a ficha |
| `alt_f/r` | m | Altura relativa frente/trás; alimenta o mapa aero | Acerto ±0,025 m |
| `psi_f/r` | fração | Pressão relativa frente/trás (1 = nominal quente) | Acerto 0,88–1,12× |

### 4.4 Aerodinâmica

| Campo | Unidade | Efeito | Onde mexer |
|---|---|---|---|
| `cda` | m² | Arrasto; manda na velocidade final | Ficha (E); acerto de asa mexe junto |
| `cla` | m² | Carga aerodinâmica total; manda na curva rápida | Ficha (E); acerto `asa_f/t` reparte e soma |
| `aero_front` | fração | Quanto da carga vai na frente (balanço em curva rápida) | Ficha (E) + acerto de asas |
| `rho` | kg/m³ | Densidade do ar em que `cla`/`cda` foram calibrados; o clima escala por cima | Ficha (E) |
| `sujo_f` / `sujo_r` | — | Quanto o ar do carro da frente tira da carga das asas dianteira/traseira (E); o vácuo que puxa na reta é outra conta | Ficha |
| `aero` (`AeroMapa`) | 1/m, 1/rad | Ganho de efeito solo, arfagem e guinada (seção 9) | Ficha; coeficientes (E) |

### 4.5 Motor, câmbio, diferencial e freio

| Campo | Unidade | Efeito | Onde mexer |
|---|---|---|---|
| `power` / `hybrid` | W | Potência de pico no virabrequim e do sistema híbrido | Ficha (E); acerto `mapa` 0,84–1× escala `power` |
| `torque_max` | Nm | Teto de torque da curva do motor | Ficha |
| `rpm_max` / `rpm_idle` | rpm | Corte e marcha lenta (a lenta se segura sozinha) | Ficha |
| `ie` | kg·m² | Inércia do motor; manda em como o giro sobe/cai e no tranco da embreagem | Ficha |
| `eff` | fração | Eficiência da transmissão até o eixo | Ficha |
| `gear[6]` | — | Relação total de cada marcha (motor→roda); maior = mais curta | Ficha + acerto `marchas` 0,92–1,08× em todas |
| `marchas` | — | Quantas marchas para frente o carro usa (o vetor tem 6 casas) | Ficha |
| `down_at` | fração | Reduz (IA/automático) se a marcha de baixo ficar abaixo desta fração do giro máximo | Ficha |
| `cambio` | 0/1 | 0 = sequencial/paddle; 1 = manual em H com embreagem de pedal | Ficha |
| `emb_ponto`/`emb_faixa` | fração do pedal | Ponto de acoplamento e largura da faixa em que a embreagem fecha | Ficha (E) |
| `emb_cap` | Nm | Capacidade da embreagem do manual | Ficha (E) |
| `spool` | bool | Eixo traseiro travado (oval): as duas rodas traseiras giram juntas | Ficha |
| `lsd_pre` / `lsd_k` | Nm / — | Pré-carga e ganho do autoblocante quando não há spool | Ficha (E) + acerto `dif` 0,4–1,8× nos dois |
| `brake` | Nm | Torque total de freio (os quatro discos somados no pedal cheio) | Ficha (E) |
| `brake_front` | fração | Distribuição na frente — o bias que o piloto ajusta a bordo | Ficha (E) + acerto `freio` ±0,05 |
| `tanque` | L | Capacidade; a massa viva conta 0,79 kg/L em volta do meio tanque | Ficha |
| `queima` | L/J | Consumo por joule no virabrequim; tanque vazio corta o acelerador | Ficha (E) |
| `cyl` / `som` | — | Cilindros e perfil de som do motor: **não são física** (o turbo do som decide o lag, seção 10) | Ficha/som |

### 4.6 Direção, eletrônica, FFB e piloto automático

| Campo | Unidade | Efeito | Onde mexer |
|---|---|---|---|
| `abs` / `tc` | 0..1 | Eletrônica **de fábrica**; 0 = o carro não tem (a ficha do Sigma pretende ABS/TC, mas hoje estão engolidos por comentário — ver alerta na seção 22) | Ficha; intensidade (E) |
| `steer_ratio` | — | Relação volante→roda; o esterço na roda é `steer/steer_ratio` | Ficha (E) |
| `steer_lock` | rad/lado | Curso do volante por lado; o comando é limitado a ele | Ficha (E) |
| `raio_scrub` | m | Geometria que faz freio/tração de cada dianteira puxar o volante | Ficha (E) |
| `caster` | rad | Cáster; com a carga vertical também puxa o volante | Ficha (E) |
| `trail_mech` / `trail_pneu` | m | Braço mecânico e pneumático do momento auto-alinhante | Ficha (E) |
| `ffb_assist` | 0..1 | Assistência de direção por carro (alivia em baixa velocidade) | Ficha (E) |
| `ffb_textura` | — | Ganho do canal de textura (zebra/superfície/flat spot) | Ficha (E) + opção do jogador |
| `ffb_coluna` | Nm/rad | Rigidez da coluna elástica entre pneu e volante | Ficha (E) |
| `ffb_mz` | — | Escala do momento auto-alinhante (trail pneumático) | Ficha (E) |
| `cautela`/`aperta`/`teme` | — | IA: ritmo da 1ª volta; quanto força a mais com pneu quente; quanto desconta da curva pelo ar sujo (E) | Ficha; **não é física** |
| `uso`/`freia`/`traciona` | fração | IA: quanto da aderência usa na curva, na freada e na saída (E) | Ficha; **não é física** |
| `rua` | fração | IA: quanto disso ainda usa com muro colado (circuito de rua) | Ficha; **não é física** |

## 5. Estado vivo: carro, roda e controles

A ficha é o carro parado no papel; isto é o carro andando. Tudo abaixo vive em
`Car`/`Wheel`/`Controls`/`Air` (`car.h`) e muda a cada passo.

### 5.1 Controles e ar (`Controls`, `Air`)

| Campo | Unidade/faixa | Significado |
|---|---|---|
| `steer` | rad | Volante pedido (limitado a ±`steer_lock` no passo) |
| `throttle`/`brake`/`clutch` | 0..1 | Pedais; embreagem 0 = solta, 1 = no fundo |
| `up`/`down` | bool | Pedido de subir/reduzir marcha (vale a borda, não segurar) |
| `boost` | bool | Botão do híbrido |
| `air.def` | fração | Quanto da velocidade do ar o vácuo dos carros à frente tirou (0 = ar limpo) |
| `air.turb` | fração | Intensidade da turbulência da esteira |
| `air.df[3]` | — | Vácuo em cada asa (dianteira esq., dir., traseira) dividido pelo do meio do carro |

### 5.2 Roda (`Wheel wh[4]`, ordem FL/FR/RL/RR)

| Campo | Unidade | Significado |
|---|---|---|
| `u` / `vu` | m, m/s | Curso da suspensão e sua velocidade (+ = comprimindo) |
| `w` / `spin` | rad/s, rad | Giro da roda e ângulo acumulado (flat spot e textura leem daqui) |
| `fz` | N | Carga vertical viva (mola do pneu contra o chão) |
| `fx` / `fy` | N | Força longitudinal/lateral que o pneu devolve |
| `kappa` / `tan_a` | fração / — | Escorregamento longitudinal e tangente da deriva, já com relaxação |
| `slip` | — | Escorregamento combinado normalizado pelo pico (`rho`); 1 = no pico |
| `cam` / `toe` | rad | Cambagem e convergência efetivas do passo (animação e leitura) |
| `grass`/`brita`/`terra` | bool | Superfície sob a roda neste passo |
| `s`/`lat`/`outer`/`inner` | m | Onde a roda está na pista e as bordas ali (`visto` = válido neste passo) |
| `hint` | m | Último `s` consultado, para a busca na pista ser rápida |

### 5.3 Carro (`Car`) — o que importa ler

| Grupo | Campos | Leitura humana |
|---|---|---|
| Posição | `pos`, `vel`, `omg`, `q`, `dir`, `s`, `lat` | Onde está, para onde vai, como gira; `s`/`lat` são a posição na volta |
| Motor | `rpm`, `gear` (−1 ré, 0 neutro), `battery` 0..1, `tanque` L, `consumo` | Giro, marcha, carga do híbrido e combustível vivo |
| Direção/FFB | `steer`, `col_torque`, `tq_pneu`, `tq_geo`, `tq_textura`, `zebra`, `zebra_viva` | Torque no volante e suas três origens (pneu, geometria, textura) |
| Pneu | `tb/ti/tc[4]` °C, `termo[4]`, `pr[4]`, `gasto[4]`, `sujo[4]`, `plat/platg[4]`, `composto`, `cobertor`, `ambiente` | Temperaturas médias e por setor, pressão relativa, desgaste, sujeira, flat spot |
| Dano do pneu | `dano_pneu[4]`, `ciclo[4]`, `recupera[4]`, `pneu[4]` (ar, 1 = cheio), `furo[4]`, `def[4][3]` | Setor/graining/blistering, ciclos térmicos, recuperação de traseirada, deformação da carcaça |
| Freio/motor | `freio[4]`, `motor`, `stall_aero`, `drive` | Disco por roda, turbo/água/admissão, stall aero, eixo elástico/embreagem |
| Dano do carro | `asa[3]`, `ela/pla/queb[3]`, `fl/vfl[3]`, `toe[4]`, `sem_roda[4]`, `amassado[4]`, `solta`, `hit`, `danos` | Asas (0 inteira, 1 arrancada), asa traseira em peças, flexão das asas, roda torta/perdida, lata, pedaços a soltar, intensidade da pancada, escala de dano da sessão |
| Eletrônica | `elet_abs`, `elet_tc`, `guina` | Quanto o piloto deixou ligado do ABS/TC do próprio carro; momento da ajuda de estabilidade (só jogador) |
| Box/volta | `via`, `sp`, `lp`, `lap_time`, `last_lap`, `best_lap`, `laps`, `lap_valid`, `wall_gap`, `buffet`, `quente_` | Superfície do box e posição nela; cronômetro; folga ao muro; rajada atual; aderência do pneu mais fora da temperatura |

`massa()` viva = `mass + 0,79 × (tanque − tanque_da_ficha/2)`: encher o tanque
pesa, queimar alivia. `avaria()` resume o pior dano (asa, pneu furado ou toe)
para IA, box e oficina decidirem.

## 6. Chassi 6DOF, massas não suspensas e suspensão

**Chassi.** Um corpo rígido com 3 translações + 3 rotações. Forças horizontais
dos pneus entram pela área de contato (com o deslocamento lateral da carcaça);
a força vertical passa pela mola. Aero, muro, contato com outros carros e
ajuda de estabilidade somam força/momento no mesmo referencial. A integração é
semi-implícita e separada: plano usa a massa total `mt`; vertical usa só a
massa suspensa `ms = mt − 2(mu_f+mu_r)`; rotação usa `ixx/iyy/izz` com os
termos de acoplamento giroscópico.

**Massas não suspensas.** Cada roda tem curso `u` próprio: acelera com
`(fz − força_da_suspensão)/mu_da_roda` menos a aceleração do chassi naquele
canto (vertical + rolagem + arfagem). Curso limitado a ±80 mm; no limite, a
velocidade do curso zera. É isso que faz a roda copiar (ou não) zebra e
ondulação sem arrastar o chassi junto.

**Mola, batente, barra, jacker.** Por roda:
`fs = pré-carga estática + k·u + batente(u) + amortecedor(vu) + barra·(u − u_do_outro_lado)/2`
(+ `kr·jack` só na RR), com piso de −2000 N (a suspensão não “puxa” o carro
para baixo sem limite). A pré-carga estática sai da distribuição `front` sobre
a massa suspensa de fábrica.

- **Batente progressivo** (`referencia.h`, E): livre até 52 mm de curso;
  depois entra cúbico (`k·2600·d³`, ~4,2 kN a 20 mm além com mola de
  200 kN/m). Curso normal de calibração não encosta nele.
- **Barra** só age na diferença entre os lados: rolagem sim, ondulação de um
  lado só também — por isso barra dura piora zebra de um lado.
- **Amortecedor** (`amortecedor.h`, E): compressão macia (0,82×), retorno firme
  (1,18×), média = `cf/cr` da ficha; joelho a 0,15 m/s e depois a curva achata
  (0,38× bump / 0,52× rebound). Zebra rápida não trava a roda; rolagem lenta
  continua amortecida como calibrado.
- **Geometria viva** (`suspensao.h`, E): cambagem efetiva =
  estática −0,55·curso − lado·rolagem·(1−0,62), limitada a ±0,12 rad.
  Compressão ganha cambagem negativa; a geometria compensa 62% da rolagem.
  Bump steer: frente abre na compressão (−0,06 rad/m), traseira fecha
  (+0,06 rad/m) — os dois fazem o carro virar um pouco menos que o volante
  pede, e a traseira fechando segura o oval.
- **Pneu vertical:** `fz = kt·√(largura/0,28)·(0,45/perfil)^0,3·(0,35+0,65·pr)·compressão − ct·velocidade_normal`,
  compressão limitada a 0,12 m. Murcho, estreito ou perfil alto = carcaça mais
  mole. Sem contato (compressão ≤ 0), `fz = 0` e a roda voa.

## 7. Pneu: o coração da física

### 7.1 Escorregamento, relaxação e Pacejka combinado

O pneu não gera força por “estar virado”: gera por **escorregar**. A cada passo
formam-se dois escorregamentos normalizados pelo pico da ficha:
`sx = kappa/peak_k` (longitudinal) e `sy = tan_a/peak_a` (lateral), e
`rho = √(sx²+sy²)` diz quanto do limite está sendo pedido (1 = pico).

- **Relaxação:** `kappa` e `tan_a` perseguem o alvo com distância, não com
  tempo: lateral usa `relax_y` corrigido por largura (largo responde mais
  rápido), carga, pressão (murcho demora), comprimento do contato e
  aquaplanagem; longitudinal usa `relax_x·√(raio/0,315)`. É o atraso da
  borracha ao virar o volante ou pisar.
- **Pacejka** (`pacejka.h`): curva mágica
  `F = D·sin(C·atan(B·rho − E(B·rho − atan(B·rho))))`, com B/C/D/E separados
  para longitudinal e lateral, misturados pela direção do escorregamento.
  Padrão B=1,732, C=1,5, E=0, D=1 reproduz exatamente a curva antiga: pico 1 em
  `rho=1`, rigidez inicial 2,598. `D` escala o pico (1 = `mu·fz`).
- **Combinado:** frear e virar ao mesmo tempo divide o mesmo orçamento —
  `fx` e `fy` saem da mesma curva pela direção de `(sx, sy)`. Não há dois
  limites independentes.
- **Muito além do pico** (`rho > 1,5`): a força gira para apontar contra o
  movimento real da borracha no chão, em rampa até `rho = 4,5`. Carro
  atravessado desliza como borracha, não como gelo em diagonal.
- **Traseira progressiva** (E): atrás, a queda pós-pico é 18% mais suave
  (`sy` comprimido além de 1) e, ao contraesterçar/aliviar com a deriva
  caindo, a aderência volta em rampa (até +10% de `fy`) em vez de morder de
  uma vez. Pico e limite nominal não mudam.
- **Cambagem:** além do efeito no patch, há empuxo lateral direto
  (`pacejka.cambagem·D·cam`, sinal por lado, E) e o fator de carga do ombro
  `gc = 1 − 1,1·carrega·cam − 9·cam²`: cambagem certa para o lado da curva
  ajuda; exagerada cobra dos dois lados.

### 7.2 Patch em 5 pontos (`patch5.h`, E)

A área de contato é uma cruz: centro, ombro interno, ombro externo, frente e
trás (posições normalizadas 0 e ±0,8). Cada ponto tem carga, pressão local,
temperatura do setor e superfície próprias; a soma devolve `fx`, `fy` e o
momento vertical **Mz** do patch. No nominal (pressão 1, carga 1, cambagem 0,
setores parelhos, superfície 1, sem guinada) reproduz exatamente o modelo de
um ponto, com Mz = 0. Fora do nominal:

| Efeito | Como entra |
|---|---|
| Cambagem | Negativa carrega o ombro interno (−3° ≈ +2,9 pontos percentuais de carga) |
| Pressão | Cheio abaula o centro; murcho apoia nos ombros; concentração local custa aderência |
| Tração/freio | Acelerar carrega a traseira do patch; frear, a frente |
| Carga por ponto | Sensibilidade local: ponto sobrecarregado rende menos por newton |
| Temperatura por setor | Setor cozido rende menos que a média esconderia (fator limitado a 0,85–1,05 contra o centro) |
| Tinta/zebra molhada | Só derruba os pontos que estão sobre ela (meio pneu na zebra ≠ pneu inteiro no sabão) |
| Guinada do carro | Frente/trás do patch derivam diferente; ombros rodam a velocidades diferentes → Mz vivo |
| Pressão ótima | Sobe com a carga: `1 + 0,08·clamp(carga−1, −1, 1,5)`; fora dela, perda quadrática |

Meia-largura e meio-comprimento do patch são os do pneu real da ficha
(comprimento corrigido por pressão/carga, `contato_comprimento` 0,75–1,35×).

### 7.3 O `mu` vivo: tudo que multiplica a aderência

O `mu` da ficha é só o começo. A cada passo, por roda, ele é multiplicado por
(todos E, salvo o nominal):

| Fator | Regra em linguagem humana |
|---|---|
| Superfície | Terra 0,55× (molhada cai mais), grama 0,45× (molhada cai muito), asfalto pelo composto/água abaixo |
| Ar no pneu | `0,5 + 0,5·pneu[i]`: furado/murcho perde até metade |
| Carga | `1 − load_sens·(fz/fz0 − 1)`: roda sobrecarregada rende menos por newton |
| Temperatura | Fora de `t_bom ± janela`, perda quadrática até −30% |
| Desgaste/dano | Média e pior setor, lona chegando, graining/blistering (7.5) |
| Pressão | Fora do nominal, perda quadrática (o patch refina por ponto) |
| Sujeira | `1 − 0,16·sujo`: borracha suja de grama/bolinha agarra menos |
| Composto | Macio 1,018×; rua 0,82×; chuva conforme a água (7.4) |
| Sem roda / flat spot | Sem roda 0,3×; flat spot `1 − 12·fundo` |
| Piso vivo | Borracha/bolinhas/água do lugar (seção 8) |
| Asfalto quente | Acima de 37 °C escorrega um pouco; frio agarra um pouco mais (limitado) |
| Ciclo térmico | Cada ciclo quente→frio completo custa 0,8%, teto −3,5% |
| Aquaplanagem | Até −92% quando a lâmina levanta o pneu (8.3) |

E o teto final: `D = max(0,3, mu_vivo)·fz` — nunca zero absoluto, para o carro
sempre responder alguma coisa.

### 7.4 Compostos: duro, macio, chuva e rua

| | 0 duro (ou único) | 1 macio | 2 chuva | 3 rua (P4, se a ficha libera) |
|---|---|---|---|---|
| Aderência seca | 1× | 1,018× | ~0,70–0,80× conforme a água | 0,82× |
| `t_bom` / janela / queda | Da ficha | Da ficha | `t_bom−32` / `janela+14` / `queda×1,7` | 68 °C / 20 °C / 55 (E) |
| Pico de escorregamento | Da ficha | Da ficha | Da ficha | Lateral 1,45× e longitudinal 1,35× mais largo: progressivo, avisa antes |
| Relaxação | Da ficha | Da ficha | Da ficha | 1,45× (carcaça mole demora a responder) |
| Desgaste | 1× | 1,5× | Seco: até ~6× e piora quente; molhado, normal | 0,55× no uso normal; quente demais esfarela |
| Molhado | Perde ~50% com a raiz da água | Igual ao duro | Perde pouco (~7–20%) | Perde 34% (sulco ajuda, sem chegar no chuva) |
| Aquaplanagem | 1× | 1× | 0,38× | 0,55× |
| Calor | `esquenta` da ficha | Igual | No seco cozinha: blocos altos dobram (até +75% de calor); a água apaga isso | 0,75× |

Pneu de chuva no seco é o pior dos dois mundos de propósito: macio, quente e
gastando rápido — por isso a IA procura água na reta para esfriá-lo quando a
pista seca. Pneu de rua sai do cobertor a no máximo 50 °C (rua não usa
cobertor quente de slick).

### 7.5 Temperatura, pressão, desgaste e dano da borracha

**Três camadas × três setores** (`termo_pneu.h`, E). Superfície `tb` (encosta
no asfalto, muda rápido), interno `ti` (borracha de baixo, muda devagar) e
carcaça `tc` (estrutura), cada um em setor interno/centro/externo. O calor do
escorregamento (`Ps = |fx·kappa·v| + |fy·tan_a·v|`, 42% dele) e da flexão
entra na superfície, repartido pela cambagem e pela força lateral: cambagem
negativa esquenta o interno; a roda de fora apoia no ombro externo. Flexão e
calor do aro/freio aquecem interno (55%) e carcaça (45%). Camadas e setores
conduzem entre si; ar, asfalto e água esfriam — pneu quente evapora a lâmina
fina e isso leva muito calor embora. Pneu maior (largura×raio) guarda mais
calor e demora mais a esquentar/esfriar. Temperaturas limitadas a 0–260 °C.

**Pressão segue o gás, não a superfície:**
`pr = psi_do_acerto × (T_gás+273)/(t_bom−5+273) × ar_no_pneu`, com
`T_gás = 0,62·ti_médio + 0,38·tc_médio` (E). Superfície quente com interno
frio ainda não subiu a pressão; cobertor quente já sai com pressão. Pressão
mexe em rigidez vertical, relaxação, comprimento do contato, rolamento e no
patch — é acerto de verdade, não enfeite.

**Desgaste** (`pneu_dano.h`, E): nasce da potência de escorregamento
(`dgasto ∝ Ps·gasta/√largura`), repartido pelos setores pela mesma repartição
do calor; `gasto` é a média, mas quem manda no fim é o **pior setor**: acima
de 0,85 a perda acelera e, com setor na lona (≥1) forçando, o pneu **fura**
mesmo com a média abaixo de 1. Quente demais gasta mais (limiar por composto).

- **Graining:** borracha fria forçada rasga e enrola (até −10% de aderência);
  rodando quente, limpa. Água reduz a formação.
- **Blistering:** carcaça cozida por dentro levanta bolha (até −14%); quase não
  volta no stint e acelera o desgaste do setor.
- **Flat spot:** roda travada com o carro andando come sempre o mesmo ponto
  (fundo até 4,0 mm, com ângulo guardado); marcada, tende a travar no mesmo
  lugar, bate no FFB uma vez por giro e reduz o raio naquele ângulo. Rodando
  sem travar, desgasta de volta devagar.
- **Sujeira:** grama/terra suja rápido (terra molhada, mais); asfalto limpa
  com a distância. Bolinhas do piso também grudam (até o teto de 0,5 por essa
  via).
- **Furo:** `pneu[i]` (ar) esvazia em ~0,7 s; raio cai até 45 mm, pressão e
  aderência caem junto, rolamento pesa. Trocar o pneu no box zera.
- **Ciclo térmico** (`referencia.h`, E): esquentou de verdade (`t_bom−10`) e
  esfriou (`t_bom−35`) = um ciclo; cada um custa 0,8% de aderência, teto −3,5%
  (endurance, chuva, safety car).
- **Cobertor/frio:** ligado, pneu novo sai a 80 °C (chuva, 55 °C no serviço da
  IA); desligado, sai a ambiente+4 °C e as voltas de aquecimento esquentam
  pela física — serpenteio da IA incluso. `quente_` expõe o pior pneu para o
  piloto/IA aliviarem.

**Carcaça como mola:** além da vertical, o pneu anda de lado e torce
(`def[i]`: vertical, lateral em m, torção em rad, com atraso de ~6 ms, E). O
apoio desloca junto, então a força lateral entra no chassi onde a borracha
realmente está. **Rolamento:** murcho, frio e muito carregado rola pesado
(0,75–1,8× do nominal, E); quente na faixa e na pressão, rola leve. Furado
soma arrasto próprio.

## 8. Piso vivo e superfícies

### 8.1 O mapa que os pneus escrevem (`piso.h`, E)

Grade de 1024 fatias ao longo da volta × 64 faixas de 0,5 m (−16 a +16 m).
Camadas por célula: **borracha** `b` 0..1, **bolinhas** `m` 0..1, **lâmina de
água** `a` em mm, **temperatura do asfalto** `T` °C, **altura do piso** `z` em
mm (relevo medido ou sorteado), água correndo `fl` e classe do solo. A leitura
é interpolada (bilinear); a escrita é por onde cada pneu passa.

- **Emborrachar:** a energia de escorregamento gruda borracha no traçado e
  solta bolinhas, que saem para fora da curva; a passagem varre o que está
  embaixo. Pista “usada” nasce com borracha na linha e bolinhas por fora das
  curvas (meia-largura 1,9 m no misto, 4,6 m no oval).
- **Aderência do lugar:** traçado com 0,5 de borracha = 1 (a calibração de
  sempre). Seco: borracha cheia ≈ +4,75%, bolinhas até −17%. **Molhado, o
  traçado emborrachado vira sabão** (até −44% contra o asfalto molhado ao
  lado, bolinha molhada −15%): na chuva se corre fora da linha.
- **Ritmo:** `ritmo` acelera a evolução da pista (sessão curta emborracha
  mais depressa); chuva lava bolinhas rápido e borracha devagar.

### 8.2 Água: lâmina, veios, poças e trilho seco

A água obedece ao relevo: cada célula passa para o vizinho mais baixo
(altura do piso + lâmina) pela fórmula de Manning, com um grão de 0,08 mm que
o asfalto segura sem escorrer. Onde é fundo vira **poça**; onde inclina vira
**veio** — e veio aberto puxa a água vizinha, concentrando em fios em vez de
lâmina uniforme. Enxurrada do gramado entra por pontos sorteados/medidos
(`nasc`) quando a chuva passa de 3 mm/h; fora do asfalto a terra bebe
(brita drena mais rápido que grama/terra). Depressões de até ~7 mm, trilho
gasto pelos pneus e valeta junto à zebra (em trechos) seguram água onde o
piloto espera. Sem laser, poças/veios são sorteados por sessão com semente do
clima — todos no online veem as mesmas.

O pneu na água **corta** a lâmina: empurra para os lados e aquece o piso. É
assim que nasce o trilho seco — e por isso a linha seca aparece onde os carros
passam, não no relógio. Chuva, evaporação, sereno (orvalho) e temperatura do
asfalto (sol, nuvem, vento, noite limpa esfriando) fecham o balanço; a fatia
atualiza uma por vez, a volta inteira em ~1 s.

### 8.3 Aquaplanagem, tinta, zebra e fora da pista

- **Aquaplanagem** (E): começa com lâmina >0,12 mm e velocidade >12 m/s;
  cresce com a profundidade (satura ~1,47 mm), com a velocidade (satura
  ~38 m/s), com pneu estreito e com **pouco peso** na roda; composto de chuva
  0,38×, rua 0,55×. No limite tira até 92% da aderência e alonga a relaxação
  — o volante fica leve antes de o carro boiar de vez (o FFB corta até 55%).
- **Tinta e zebra molhadas** (`liso`: 1 = linha pintada, 2 = zebra): viram
  sabão por ponto do patch — tinta perde até 64%, zebra até 72% naquele ponto,
  conforme a lâmina/água. Secas, não tiram aderência; a zebra seca cobra em
  altura/ruído (seção 16), não em grip.
- **Grama:** 0,45× de aderência, pior molhada; rugosidade triplicada.
  **Terra:** 0,55×, suja mais e molhada vira lama. **Brita:** além do grip da
  grama, a roda afunda e empurra as pedras — força contrária ao movimento
  proporcional à carga (E), que freia e gira o carro. Fora do asfalto o piso
  vivo não escreve borracha.

## 9. Aerodinâmica

Força do ar é pressão dinâmica × área: `½·rho·v²·cla` para baixo (carga) e
`½·rho·v²·cda` para trás (arrasto), com `v` **em relação ao ar** — vento e
rajada entram, não só a velocidade no chão. A carga é repartida
`aero_front`/resto, com a dianteira dividida em asa esquerda e direita
(dano e vácuo podem ser de um lado só, e a diferença rola o carro).

| Efeito | Como funciona (E onde marcado) |
|---|---|
| Balanço | `aero_front` + acerto de asas + altura (abaixo) decidem frente/trás em curva rápida; em curva lenta quem manda é `front` (peso) |
| Altura do acerto | Baixo dá mais carga; traseira alta põe carga na frente (`alt`/`eqa` em `car.cpp`) |
| Mapa altura/arfagem | `aero_mapa.h`: descer ganha carga com saturação (fluxo estrangula); subir perde acelerado (assoalho descola). Nariz para baixo = mais frente. Rake demais faz a traseira perder antes do stall |
| Guinada (deriva do ar) | De lado, arrasto sobe e carga cai, saturando (não cresce com o quadrado para sempre) |
| Efeito solo/stall | `AeroStall` com histerese: dianteira colada (curso >45 mm) ou guinada >0,30 rad descola (−28% frente); traseira alta (curso <−40 mm) ou guinada >0,34 (−22% trás); arrasto +18%. Descola rápido (~80 ms), recola devagar (~350 ms) e só bem abaixo do limiar |
| Asa cedendo | Cada asa é mola com massa: dianteiras ~28 Hz, traseira ~17 Hz, pouco amortecimento. Carga alta abre o ângulo (menos carga e arrasto, fator 0,80–1,06 conforme `dobra`); rajada faz tremer; guinada/stall aliviam e ela volta a abrir |
| Dano | Asa dianteira arrancada tira até 72% daquele lado; traseira, até 55% da carga traseira; arrasto sobe com a frente quebrada e cai com a traseira |
| Ar sujo | `sujo_f/r` escalam quanto do vácuo de quem vai à frente chega em cada asa; carga cai mais na frente — o carro empurra de frente atrás de outro |
| Vácuo (reta) | O ar arrastado chega mais lento: menos arrasto **e** menos carga, sobretudo na frente. A esteira deriva com o vento lateral ao envelhecer — sair para o lado do vento pode ser entrar nela |
| Turbulência | Rajadas da esteira em duas escalas (redemoinhos ~1,5 m e ~12 m), mais espalhadas que o déficit: sair do centro recupera carga, mas a borda ainda treme. `buffet` resume a intensidade |
| Vento/rajada ambiente | Vento médio a 70% do mastro + campo de turbulência congelado no espaço (escalas ~55 m e ~17 m, mais forte de lado): dois carros no mesmo lugar pegam a mesma rajada, e a conta é determinística para rede/replay. Rajada na frente antes da traseira gira o carro |
| Vento lateral | Empurra, rola e gira pelo centro de pressão (~28 cm acima e ~16 cm atrás do CG): o nariz gira para o vento |
| Muro | Ar preso entre carro e muro dá até +3,5% de pressão dinâmica, decaindo com a folga |
| Densidade | `rho` da ficha × densidade do clima (seção 15): ar quente/de baixa pressão = menos asa, menos arrasto e motor mais fraco (turbo compensa em parte) |

Quem calcula vácuo/turbulência é a corrida (`race.h`, a cada 10 ms): para cada
carro, soma a esteira de quem passou por aquele ponto nos últimos 9 s e até
260 m à frente, com decaimento por distância e largura que abre; lado a lado,
o ar das rodas do vizinho também agita. Oval e misto têm forças próprias
(`vacuo`/`agita` no oval, valores menores no misto, E). Os fatores por asa
(`air.df`) perseguem o alvo suavizados, para não pulsar a cada pacote/decisão.

## 10. Motor, híbrido, câmbio, embreagem e diferencial

### 10.1 Curva do motor e térmico/turbo

Uma curva só para todos, escalada pela ficha (`Car::engine`): potência sobe
com o giro até o pico perto de 95,83% do `rpm_max` (teto 1,02× `power`),
torque limitado a `torque_max`, menos arrasto interno do motor
(14 + 22·giro/giro_máx Nm). Acima do corte, acelerador zero; abaixo da lenta,
ele se segura sozinho. É curva de turbo pequeno: torque cheio no meio,
potência no alto — o caráter de cada carro vem de `power`/`torque_max`/
`rpm_max`/marchas da ficha, não de uma curva desenhada por carro.

Por cima, `motor_termico.h` (E): a pressão do turbo persegue o alvo
(pé × giro) com inércia da turbina — tirou o pé, cai; pisou, demora a encher
(tau ~0,24–0,40 s enchendo, 0,22 s despejando); 25% do torque vem da pressão.
Aspirado não tem lag (quem diz se tem turbo é o perfil de som do carro).
Água esquenta com a carga e esfria pelo radiador com a velocidade; atrás de
outro carro o radiador e a admissão recebem ar quente e lento. Água acima de
112 °C corta potência (piso 0,82×), motor frio entrega menos, admissão acima
de 55 °C também. Em regime de pé cheio e giro alto o fator vale 1: a
calibração não muda.

**Híbrido/bateria:** com `boost`, pé >0,5 e velocidade >20 m/s, soma
`hybrid` ao torque e drena a bateria em ~6 s; sem pé e andando, recarrega em
~9 s segurando um pouco o eixo (recuperação na freada). Bateria é 0..1 e
viaja na “bagagem” do online.

**Combustível:** queima só com torque positivo:
`litros −= torque·giro·queima·consumo·dt`. Tanque vazio = acelerador zero.
A massa viva cai junto (seção 5).

### 10.2 Câmbio sequencial e manual em H

| | Sequencial (`cambio=0`) | Manual em H (`cambio=1`) |
|---|---|---|
| Troca | Subir 45 ms, reduzir 60 ms, 1ª/neutro/ré 120 ms; corte de torque na troca e toque de acelerador automático na redução se o giro estiver abaixo das rodas | Passa pelo neutro: subir 260 ms, reduzir 300 ms (mão na alavanca, E); quem corta e casa o giro é o pé do piloto |
| Embreagem | Automática na saída (capacidade sobe com o giro) e pedal opcional | Pedal com ponto de acoplamento (`emb_ponto`/`emb_faixa`, curva suave); sem saída automática |
| Engatar sem embreagem | — | Subindo só com carga tirada; reduzindo só com giro casado (heel-and-toe, diferença <6% do giro máximo) ou pedal >0,62 |
| Forçar | Redução recusada se a marcha de baixo passaria de 102% do giro máximo | Alavanca recusa, raspa 180 ms e acumula dano (0,03–0,13 por raspada conforme a carga, E); dano 1 quebra o câmbio no neutro |
| Money shift | — | Reduziu cedo demais (giro alvo >105%): dano proporcional ao excesso |
| Ré/neutro | Ré só quase parado; neutro a qualquer hora (`engata`) | Idem, pela mesma porta |

Quem não tem pedal (IA, controle, teclado, câmbio automático) ganha um **pé
esquerdo** (`PeEsquerdo`): abre a embreagem na troca, casa o giro na redução
(acelerador ≥0,55) e patina na saída. O giro que decide a troca no manual é o
que as rodas pedem, não o do motor solto — senão viria outra troca atrás.

### 10.3 Embreagem, eixo elástico e diferencial

O torque do motor passa por uma capacidade de embreagem (900 Nm no sequencial,
`emb_cap` no manual, × capacidade térmica × acoplamento do pedal) e vira
torque no eixo multiplicado pela relação e por `eff`. O **eixo elástico**
(`drivetrain.h`, E: 9000 Nm/rad, amortecimento 140 Nm·s/rad, inércia referida
2,2) entrega em regime exatamente o pedido; o que aparece é a oscilação de
torção na troca, na largada e no pulo da roda. Deslizamento da embreagem
(torque × diferença de giro) vira calor: acima de 280 °C ela perde capacidade
(piso 0,45×) e patina cozida.

**Diferencial:** com `spool`, RL e RR são forçadas à mesma velocidade — o oval
vira “empurrando” e a traseira interna arrasta. Sem spool, o autoblocante
limita a diferença de giro por passo a
`(lsd_pre + lsd_k·|torque_no_eixo|)·rampa/iw_r·dt`, com **rampa**
(`referencia.h`, E): trava mais acelerando (1,18×) que tirando o pé (0,72×),
transição suave pelo sinal do torque. Acerto `dif` escala pré-carga e ganho
juntos. Tração é sempre traseira; não há tração integral no código.

## 11. Freio: bias, migração térmica, fade e desgaste

Torque por roda = pedal × `brake` × bias do eixo ÷ 2 × ABS × mordida do disco.
O **bias vivo** é o da ficha/acerto mais a **migração térmica**
(`referencia.h`, E): eixo em fade entrega menos e o bias migra até ±0,03 para
o outro eixo, limitado a 0,35–0,75 no total. O piloto ajusta o bias a bordo
sobre o valor da ficha.

Cada disco (`freio_termico.h`, E) tem temperatura e desgaste próprios:

| Estado do disco | Mordida |
|---|---|
| Frio (<250 °C) | 0,80× subindo até 1× na faixa |
| Faixa (250–560 °C) | 1× (calibração intacta) |
| Fade (>560 °C) | Cai até 0,58×; pedal longo, freada alonga |
| Desgaste >0,85 | Mordida cai mais até −30% no fim da vida |

Calor = torque × giro da roda (roda travada não esquenta o disco); duto
resfria com a velocidade, pior atrás de outro carro, melhor com spray da
chuva. Disco dianteiro tem mais capacidade térmica e gasta antes
(vida 700 MJ frente / 900 MJ trás, E; quente demais gasta muito mais rápido).
Sai do box morno (320 °C frente / 285 °C trás). **Alerta** de desgaste
excessivo a 0,75, **crítico** a 0,90 — a IA só para para trocar disco se
estiver crítico, com prova longa pela frente. **Troca de discos** no box:
600 s parado, só em endurance (1 h+ ou 80+ voltas) e se a regra permitir;
disco novo sai a 180 °C e pede aquecimento. O calor do disco também cozinha o
pneu por dentro via aro (seção 7.5) e sobe a pressão sem escorregar.

## 12. Eletrônica de fábrica × ajudas do jogador

São duas coisas diferentes e não se somam: se o carro tem eletrônica própria,
ela manda no lugar das ajudas de ABS/TC do jogador.

| | De fábrica (`eletronica.h`) | Ajuda do jogador (`ajudas.h`) |
|---|---|---|
| Quem tem | Carro com `abs`/`tc` > 0 na ficha (intensidade E) | Qualquer carro, se o jogador ligar; **nunca** atua na IA |
| ABS | Por roda: solta o torque da roda que passa de 1,4× o pico de escorregamento (até −85%×intensidade); abaixo de 3 m/s não atua | Segura o **pedal** inteiro (`lb`): solta pouco e devolve rápido, para ondulação não alongar a freada |
| TC | Corta torque do motor quando a traseira patina além de 1,4× o pico (até −80%×intensidade; largada deixa patinar um pouco) | Segura o **acelerador** (`lt`) pelo escorregamento traseiro |
| Atravessado | — | ABS/TC de ajuda saem de cena: pneu de lado não é roda travada, e pé no fundo tem de segurar o carro |
| Estabilidade | Não existe de fábrica | Momento de guinada `guina` (teto ±5200 Nm × intensidade, E) só contra o giro que passa do pedido no volante; é ajuda, não física do carro |
| Freada assistida | — | Tira o pé e freia pela velocidade planejada da curva, descontando a água |
| Ré automática / volante de controle | — | Parado, soltar e pisar de novo no freio engata a ré; alavanca vira volante pedindo fração do ângulo de pico do pneu, com contra-esterço natural ao soltar |

`elet_abs`/`elet_tc` guardam quanto o piloto deixou ligado da eletrônica do
próprio carro (0..1 multiplicando a ficha).

## 13. Direção e FFB: canais, opções e zebra

O esterço na roda é `delta = steer/steer_ratio`, somado à convergência viva e
ao toe de dano. O torque que volta para o volante (`col_torque`, Nm na coluna)
tem três origens somadas e depois passa pela **coluna elástica**
(mola-amortecedor, rigidez `ffb_coluna`; 6000 Nm/rad ≈ 87 Hz e ~3 ms de
atraso, E — baixar amacia o tranco):

| Canal | Origem | O que o piloto sente |
|---|---|---|
| `tq_pneu` | Força lateral dianteira × trail pneumático vivo (`ffb_mz_trail`: some com escorregamento combinado e com freio/acelerador comendo o contato; pode inverter levemente) | Volante pesa na curva e **alivia antes do limite** |
| `tq_geo` | Trail mecânico vivo com o curso + scrub/caster vivos com curso e cambagem, roda contra roda | Puxada na freada torta, ondulação, zebra de um lado, roda travando |
| `tq_textura` | Diferença de velocidade vertical dianteira, vibração de grama/brita/terra com a velocidade, flat spot batendo 1×/giro e zebra viva; teto macio anti-clipping | Textura do piso sem serrilha nem clipping |

**Zebra viva** (`ffb_zebra`, E): ranhura da zebra batendo na dianteira que está
nela — amplitude pela altura da ranhura (`rib` da pista) e velocidade, fase
pela distância (passo ~0,45 m), sinal pelo lado: uma roda na zebra puxa para o
lado dela; as duas batem juntas. Filtrada a ~25 Hz. Aquaplanagem na frente
corta o torque principal até 55%: volante leve é o aviso.

**Opções do jogador** (`sim.h`): ganho, teto, amortecimento, inverter,
detalhe, ganho de zebra, ganho de textura, curva e torque mínimo; curso do
volante em graus. **Perfis por base** (`ffb.h`, E): Personalizado, Logitech
(engrenagem), Thrustmaster (correia), Fanatec e Moza/Simagic (direct drive),
cada um com ganho/teto/amortecimento/detalhe de partida. `ffb_ref` da ficha
normaliza: 100% da base é o torque que 99,9% de uma volta fica abaixo.
Assistência de direção (`ffb_assist`) alivia em baixa velocidade e firma na
reta. Sensação fina é validação no volante; o código entrega os canais.

## 14. Danos, muros, barreira, destroços e capotamento

Dano nasce de velocidade de impacto no ponto atingido (`Car::bate(x, y, v)`,
escalado por `danos` da sessão; abaixo de 1,8 m/s, nada). Tudo (E):

| Pancada | Efeito |
|---|---|
| Frente (`x > 1,5`), v > 1,8 | Asa daquele lado amassa/arranca (`asa[lado]` 0..1); cruzando 0,5 solta meia asa + placa |
| Frente, v > 3 | Toe da roda dianteira entorta (até 0,10 rad) |
| Frente, v > 7,5 | Fura o pneu dianteiro daquele lado |
| Traseira (`x < −1,5`), v > 4 / 8,5 | Toe traseiro (até 0,08 rad) / furo traseiro; lata traseira amassa (a asa traseira tem contato próprio) |
| Lateral | Amassado da região (bico/laterais/traseira) — alimenta aero? Não: alimenta visual e oficina |
| v > 12 numa ponta | **Roda arrancada** (`sem_roda`): raio cai 0,16 m, pneu vazio, aderência 0,3×, solta pedaço |
| v > 4 | Lascas de carbono soltas |

**Asa traseira em peças** (lateral esq., dir. e planos): encosta antes do
resto quando a traseira vem primeiro. Até 3,5 cm (laterais) / 4,5 cm (planos)
dobra e volta; além, entorta de vez (`pla`); 11 cm arranca a lateral, 16 cm os
planos — e plano arrancado leva as laterais. O dano aero da traseira sai das
peças, não de um número solto. Asa dianteira também flexiona com o ar
(seção 9) mesmo inteira.

**Muro** (`car.cpp`): contato em 8 pontos (rodas, bico com asa, traseira)
contra as faces esquerda/direita, com inclinação do muro (quina de rua medida
no desenho), atrito de raspada e amortecimento de rolagem/arfagem no contato.
Concreto é duro (mola forte com teto); **SAFER** (`soft(s)`, oval) cede até
~40 cm e devolve pouca energia antes de o concreto atrás segurar. Muro do pit
(`mid`) vale dos dois lados. Encostar invalida a volta e chama `bate()` pela
velocidade normal — raspar devagar não destrói, bater de frente destrói.

**Barreira de pneus** (`pneus.h`, E): pilhas de 4 pneus de rua (34 kg a pilha,
0,64 m de passo, até 4 fileiras onde reforçada) amarradas por cinta na frente
do muro, com barranco de terra ou concreto atrás conforme a pista. A fileira
cede junta (molas entre vizinhas e entre fileiras); só batida forte arrebenta
a cinta — aí a pilha vira 4 pneus soltos que rolam, quicam, podem ficar presos
na fita arrebentada e viram perigo no asfalto (amarela). Bater em pneu solto
empurra o carro e amassa bem menos que muro. A física do carro vê a barreira
como face recuada 0,95 m (`PNEU_FUNDO`) mais as forças das pilhas em
`push`/`twist`.

**Destroços** (`pecas.h`, E): meia asa, placa, asa traseira e lascas voam com
gravidade e arrasto, quicam no chão e no muro, escorregam e param no asfalto
(teto de 90 peças). Passar por cima de peça grande amassa a asa e pode cortar
pneu (chance maior que lasca); peça grande parada no asfalto chama amarela.
Peça recém-solta tem 0,6 s de “liberdade” antes de poder atingir alguém.

**Capotamento/carroceria no chão:** com o carro bem inclinado (topo fora da
normal do chão), 8 pontos da caixa da carroceria encostam com mola, atrito e
amortecimento de rolagem/arfagem. É o que segura o carro montado no muro ou
de cabeça para baixo sem atravessar o chão. O assoalho raspando em altura
normal é **só som** (`assoalho.h`) — não há força de fundo raspando na física.

**Oficina** (prova longa, E): cada peça danificada tem tempo de reparo
proporcional ao dano — suspensão arrancada 420 s (frente) / 540 s (trás),
alinhamento 25–180 s, asa dianteira 12–60 s, traseira 12–120 s, lata
10–300 s conforme a região; soma limitada a 20 min. No box comum, conserto é
um serviço só (seção 18); `conserta()` zera asa/toe/furo/roda/lata/peças.

## 15. Clima e meteorologia: como alimenta a física

`Clima` (`clima.h`) é o tempo da sessão; `Piso` é o que ele faz com o asfalto;
o carro lê os dois. Tipos: limpo, parcial, nublado, garoa, chuva, temporal,
torrencial, pancadas (+ aleatório/real no menu, que sorteiam/semeiam o começo
e seguem dinâmicos). Oval não corre molhado, nem pedindo.

**Regimes da região** (mês + latitude sul; pesos E): convectivo de verão à
tarde (pancada nasce à tarde, abre depois), frontal (abafamento N/NO → linha →
chuva atrás → minuano S/SO, com o vento virando ao longo da sessão), temporal
de primavera, minuano pós-frontal (seco, frio, ventoso, rajado), nevoeiro de
manhã de inverno (garoa/nublado segurando a manhã, dissipa perto das 10 h) e
ciclone raro (sustentado e ventoso, cauda torrencial). Sem mês, vale a cadeia
antiga de transições entre tempos vizinhos. Normais mensais de Porto Alegre
(INMET 1991–2020) ancoram temperatura/umidade; Guaporé entra com desconto de
~2,5 °C. Transições misturam em minutos, não em degrau.

**Chuva em campo:** não é um número global — é um mapa no espaço (faixas e
pancadas de quilômetros que o vento de cima empurra). Por um ou dois minutos
chove numa curva e não na outra; a borda da frente é marcada, a cauda se
desfaz devagar, a nuvem chega antes da chuva. `chuva_em(x, y)` e
`nuvem_em(x, y)` respondem por lugar e daqui a pouco (a IA olha a chuva que
chega para decidir o pneu).

**Meteorologia real** (`meteo.h`): Open-Meteo (estado + próximas horas) e
radar RainViewer (últimas 2 h) semeiam só a abertura — tipo, regime, vento,
rajada, umidade, nuvem, vento de cima e até 3 células de chuva com distância,
direção e hora de chegada. Radar manda na célula que existe; API manda no
estado médio; radar vazio nunca apaga chuva indicada. Cache vale fresco até
1 h e rotulado até 6 h. Durante a corrida a engine evolui sozinha, sem rede.
Falha de rede cai no procedural.

Como cada variável chega na física:

| Variável do clima | Alimenta |
|---|---|
| Temperatura do ar, umidade, pressão, nuvem | Densidade do ar (gás ideal, referência 22 °C) → aero e fôlego do motor; temperatura ambiente de pneu/freio/motor |
| Vento médio + direção + rajada | Velocidade em relação ao ar, rajada por asa, força lateral, deriva da esteira, resfriamento do asfalto |
| Chuva por lugar (mm/h) | Lâmina do piso, veios/poças, tinta/zebra sabão, aquaplanagem, resfriamento de pneu/freio, lavagem de bolinhas |
| Nuvem + hora + latitude | Sol no asfalto → temperatura do piso → aderência e temperatura do pneu; noite limpa esfria mais |
| Umidade/orvalho | Sereno de manhã (lâmina fina onde os carros não passam), evaporação |
| Regime/tipo | Ritmo das transições, vento que vira, pancada que nasce — o “personagem” da sessão |

Nevoeiro em si não tem força: ele aparece como garoa/nublado úmido de manhã,
sereno no piso e visibilidade — a física sente o molhado e o frio, não a
névoa.

## 16. Pista: `TrackPoint`, banking, zebra, muro e box

A superfície é **B-spline cúbica C2** (altura e normal sem degraus, para o FFB
não serrilhar), pré-compilada em polinômios por fatia/célula. Cada consulta
`query(x, y, hint)` devolve um `TrackPoint`:

| Campo | Significado |
|---|---|
| `s` / `lat` | Distância na volta e afastamento lateral (+ = dentro) |
| `z` / `n` | Altura do chão e normal da superfície — **banking** mora aqui: pista inclinada inclina a normal, e carga, força e gravidade aparente seguem |
| `dir` / `curv` | Direção da pista no plano e curvatura (IA e linha de corrida leem) |
| `outer` / `inner` | Bordas externa/interna naquele `s` |

Por cima da superfície: **zebra** com rampa, topo e queda de derivada contínua
mais ranhura senoidal de passo 0,45 m (`rib` = altura da ranhura; `kerb0` =
recuo a partir da borda) — a roda sobe, o FFB bate e, molhada, o patch perde
aderência por ponto. **Tinta** da linha de borda é faixa lisa própria.
**Rugosidade** do asfalto (perfil tipo ISO 8608, ondas de 0,3 a 10 m, desvio
em mm no arquivo `.box`, sorteio fixo igual em todo PC) soma na altura sob a
roda — triplicada na grama. **Mapa de pavimento** (1 m) diz asfalto/grama/
brita/terra onde há vetor do circuito; sem mapa, vale a distância das bordas.

**Muros** são distância da borda por lado e por `s` (`walls`), com variantes:
SAFER (`soft`, oval), barreira de pneus (`pneus`: 1 = direita, 2 = esquerda,
só misto), muro do pit entre pista e boxes (`mid`, com espessura) e **quina**
(muro com degrau, rua que segue reto depois da curva: contato medido no
desenho do muro, não na aproximação lateral). Em circuito misto, além da face
do barranco ninguém ganha a altura do topo.

**Box** (`Box`, números do arquivo `<pista>.box`): ou via própria (outra
superfície/rua, com entrada, vagas, limite e saída medidos nela) ou ao lado da
pista (oval, posições a partir de `s`). Vagas, garagens, faixa de rolagem,
trecho de limite de velocidade (`lim0/lim1/vlim`) e faixa de aquecimento são
dados da pista, não constantes do código. `no_box()` classifica: 0 pista,
1 via do box, 2 trecho com limite.

## 17. Contato entre carros: local, remoto e ghost no pit

Contato é silhueta com mola e amortecedor (E), não caixa única: 6 pontos ao
longo de cada carro (bico, rodas, lateral, traseira; carro fechado usa as
medidas dele, `Medida`) testados contra a silhueta do outro, nos dois
sentidos. Penetração vira força normal (lateral 1,2×10⁵ N/m, longitudinal
2,5×10⁵ N/m, amortecimento 9000 N·s/m, teto 60 kN) mais atrito tangencial
(0,15; roda com roda em carro aberto 0,45 e ainda **sobe** — borracha agarra
e levanta, até 0,55× da força normal conforme a velocidade relativa). Força e
momento entram em `push`/`twist` dos dois carros e `bate()` registra o dano
pelo ponto e velocidade normal. Carro de resgate/pace car é caixa que não se
move (só empurra quem bate), porque oficial anda por roteiro, sem física
completa.

**Remoto permissivo** (`netcode.h`, E): cada pessoa simula o próprio carro; o
remoto é posição estimada (interpolação Hermite entre pacotes com buffer de
jitter adaptativo ~45–160 ms, extrapolação curta com decaimento até 250 ms).
Contato com remoto ignora folga de penetração (3,5 cm lateral, 2 cm
longitudinal), usa 45% da rigidez, 1,8× o amortecimento, teto menor
(22 kN lateral / 42 kN longitudinal), atrito 0,10 e subida roda-roda bem
menor: encosta e empurra, não catapulta por erro de rede. Dois remotos entre
si não se tocam nesta máquina (quem resolve é a máquina de cada um/servidor).
Quem some por 0,4 s é assumido pelo bot na hora, em vez de congelar na pista.

**Ghost no pit** (`ghost_box`): opcional, só multiplayer — sem contato quando
os dois estão na via/vaga do box **e** pelo menos um veio da rede. Na pista,
contato normal; offline, sem ghost. É regra de convivência no pit, não física
nova.

## 18. Box: pitbox compartilhado, tempo mínimo, serviço e aquecimento

| Regra | Como funciona |
|---|---|
| Pitbox compartilhado | `carros_por_box` 1–4 (padrão 2), só na corrida: carros seguidos no grid dividem a vaga; **só um em serviço por vez**, o outro espera atrás (a IA freia para parar atrás do ocupante). Se faltam vagas, grupos reusam vagas — compartilha mais, nunca trava. Treino/classificação: garagem/vaga própria |
| Tempo de serviço | Tudo ao mesmo tempo, vale o mais demorado: 4 pneus 7 s, combustível 9,5 L/s (+1,2 s), conserto 14 s se avaria >0,1, discos 600 s (endurance), piso de 2 s (E) |
| Tempo mínimo de parada | `tempo_min_parada` (s, limitado a 600) entra na mesma conta: vale o maior entre serviço e mínimo. Janela obrigatória de campeonato é outra regra e conta até a saída do limite |
| O que o serviço faz | Enche até o pedido, `conserta()` (asa/toe/furo/roda/lata), pneus novos no composto pedido (seco 80 °C, chuva 55 °C, respeitando cobertor), discos novos se pedido e permitido. Desgaste, sujeira, flat spot, graining/blistering e ciclo zeram com pneu novo |
| Estratégia da IA | Para por combustível, pneu gasto (projetado pela volta), dano, troca seco↔chuva com histerese, janela em amarela ou disco crítico em endurance; entra só com a entrada livre e respeita fila dentro do box |
| Voltas de aquecimento | `voltas_aquecimento`: formação antes da verde com serpenteio (amarela idem); não contam no progresso nem nas voltas — mas o pneu aquece de verdade, pela física. Cobertor desligado sai frio e esquenta na volta |
| Limite no box | Trecho com `vlim`: limitador corta o acelerador do jogador; online, excesso sustentado multa. Robôs guiam pelo roteiro do box com velocidade pela aderência viva (chuva/pneu frio entram mais devagar) |

## 19. Acerto (setup) e presets

Acerto é camada sobre a ficha, com **uma única conta** (`acerta()` em
`fiscal.h`) usada pelo jogo para montar e pelo servidor para conferir no
online. Fora da faixa permitida, o fiscal recusa o carro. Réguas do menu
(`setups.cpp`) mostram % (100% = fábrica), graus ou mm conforme o item;
setup salva por carro+pista em JSON, com nome.

| Acerto | Faixa | O que a conta faz no `CarSpec` |
|---|---|---|
| `asa_f` / `asa_t` | 0,85–1,20× | Reparte `cla` frente/trás e soma; `cda` acompanha (+10% do delta da frente, +22% do da traseira) |
| `mola_f` / `mola_t` | 0,70–1,40× | `kf`/`kr` multiplicadas |
| `amort` | 0,60–1,60× | `cf` e `cr` juntos (não há bump/rebound separados no menu) |
| `barra_f` / `barra_t` | 0,50–1,50× | `arb_f`/`arb_r` multiplicadas |
| `camb_f` / `camb_t` | −0,05 a +0,02 rad | Soma em `cam_f/r` (menu em graus) |
| `conv_f` / `conv_t` | ±0,012 rad | Soma em `conv_f/r` |
| `alt_f` / `alt_t` | ±0,025 m | Soma em `alt_f/r` (menu em mm); alimenta o mapa aero |
| `psi_f` / `psi_t` | 0,88–1,12× | Multiplica `psi_f/r` (pressão relativa quente) |
| `freio` | ±0,05 | Soma em `brake_front`, limitado a 0,40–0,75 |
| `dif` | 0,40–1,80× | `lsd_pre` e `lsd_k` juntos (sem efeito com spool) |
| `marchas` | 0,92–1,08× | Todas as relações juntas (maior = mais curtas) |
| `mapa` | 0,84–1,00× | Escala `power` (mapa econômico/proteção) |
| `stagger` | ±0,003 m | Soma no stagger da ficha (oval; fora das réguas comuns do menu) |
| `jack` | ±0,0127 m | Weight jacker na RR (oval; idem) |

**Presets** (`valor_preset`, ponto de partida, não verdade): Fábrica (tudo no
padrão), **Chuva** (mais asa, molas/barras/amortecedor macios, altura +10 mm,
pressão 0,94×, bias −0,02 para trás, marchas 0,98×, dif 0,7×, mapa 0,92×),
**Classificação** (asa dianteira 1,05×, molas/barras/amortecedor firmes,
altura −12/−10 mm, pressão 1,02×, cambagem −0,03/−0,025 rad, dif 1,2×,
marchas 1,03×) e **Endurance** (asa traseira 1,05×, barra traseira 0,95×,
cambagem moderada, mapa 0,97×, resto perto da fábrica). Itens fora da tabela
do preset voltam ao padrão.

Acerto não muda `mu`, massa, potência máxima além do mapa, nem geometria da
ficha: quem quer outro carro mexe na ficha (e recalibra), quem quer outro
equilíbrio mexe no acerto.

## 20. IA: parâmetros que não são física, mas usam a física

A IA pilota o **mesmo** `Car::step` do jogador, com os mesmos pneus, aero e
danos. O que é dela é a decisão: onde apontar, quanto da aderência pedir e
quando aliviar. Parâmetros principais:

| Parâmetro | Onde | O que faz |
|---|---|---|
| `uso`/`freia`/`traciona`/`rua` | `CarSpec` | Frações da aderência que o perfil de velocidade usa em curva/freada/saída (e o desconto de rua) |
| `cautela`/`aperta`/`teme` | `CarSpec` | 1ª volta, força a mais com pneu quente, desconto pelo ar sujo |
| `margem` | `CarSpec` | Quanto ataca a zebra no misto |
| Personalidade | `ia.h` | Agressividade, consistência, defesa e erro (0..1 por piloto, sorteados por semente); ataque só com sobreposição real, defesa é uma mudança de linha, erro é raro/pequeno/recuperável, sem rubber banding |
| `ritmo`, `nivel`, `mao` | `race.h` | Ritmo por piloto/classe, nível geral (escala potência dos robôs) e variação individual de curva no oval |
| Reação/headway/bias/limit | `Driver` | Reação na largada, distância ao da frente, gosto de linha, escorregamento da frente em que alivia |
| Perfil de velocidade | `autopilot.h` | `grip = uso·mu·(g + ½·rho·cla·v²/mass)` por ponto da linha, com passadas de freada (círculo de aderência + arrasto + rampa) e de aceleração (tração × potência); volta de classificação aprendida pode substituir o `uso` por trecho |
| Leitura viva | `race.h`/`misto.inc` | `quente_` (pneu frio alivia), `confia()` (água/borracha à frente), `air.def` (ar sujo), desgaste, dano, busca de água para esfriar pneu de chuva, serpenteio de aquecimento |

Detalhe honesto: robôs nascem com variação pequena de fábrica
(potência ±0,5%, `cda`/`mu` ±0,6%, E) para o pelotão não ser clones — é
variação de piloto/carro, não outra física. Oficiais (pace car, resgate,
ambulância) andam por roteiro com velocidade/linha próprias, sem física
completa; só empurram quem bate neles.

## 21. O que NÃO é física

| Coisa | Por que não é |
|---|---|
| Som do motor/rodagem/eco/mesa de som | Lê giro, carga, escorregamento e superfície para sintetizar; não devolve força. `cyl`/`som` na ficha são perfil de som (só o “tem turbo” do perfil alimenta o lag) |
| Spray e leque de água | `spray.h` é imagem/som a partir da lâmina sob a roda; quem tira aderência é a aquaplanagem da seção 8.3 |
| Dano visual (amassado no shader) | Desloca vértices por região com teto pequeno; quem tira carga/grip é o dano físico (`asa`, `toe`, `furo`, `sem_roda`) |
| Assoalho raspando | Folga calculada só para o ruído; fundo só encosta fisicamente capotando |
| HUD, menu, câmera, desenho/interpolação | Leem o estado; a física roda a 2 kHz sem conhecer o desenho |
| Bandeiras, fiscal, campeonato, grade | Regras e fiscalização; usam a física (ex.: conferir ficha/acerto, movimento plausível), não a alteram |
| Personalidade/estratégia da IA | Decisão sobre a mesma física (seção 20) |
| Meteorologia real (rede) | Semeia o clima na abertura; durante a corrida não há rede nem força externa |

## 22. Limites e teto do modelo (o que ele não promete)

- **Sem FEA/soft-body:** chassi e carroceria são rígidos; dano é número por
  região/peça, não malha deformando. Suspensão não tem braços/pivôs reais:
  curso + coeficientes de cambagem/convergência (E).
- **Sem CFD:** aero é `cla`/`cda` + mapa de fatores (altura/arfagem/guinada),
  stall com histerese e esteira paramétrica. Não resolve escoamento, asa em
  detalhe nem efeito de roda girando no ar.
- **Pneu é modelo, não borracha:** Pacejka combinado + patch de 5 pontos +
  térmica de 3×3. Não há composto molecular, carcaça por elementos, nem
  pressão absoluta em psi — pressão é relativa ao nominal quente.
- **Motor é uma curva escalada:** sem mapa por giro/carga desenhado por carro,
  sem falha mecânica aleatória de motor/câmbio (só dano por forçar o manual e
  quebra roteirizada da IA).
- **Contato é silhueta 2D com pontos:** sem altura fina de bico/asa no
  contato entre carros (roda-com-roda sobe por regra, E); remoto é estimado e
  permissivo de propósito.
- **Pista é superfície, não sólido:** banking e zebra vêm da normal/altura;
  não há meio-fio com volume, tampa de bueiro, óleo, detrito miúdo nem
  temperatura de pneu por contato com zebra quente.
- **Clima é ordem de grandeza (E):** regimes e pesos são desenho sustentado
  por pesquisa da região, não probabilidade medida; coeficientes do asfalto e
  da água são estimativas. Meteorologia real semeia, não garante a sessão.
- **Números (E) são o teto de honestidade:** onde não há dado publicado do
  carro/pista, o valor é estimativa calibrada por volta/ritmo. Trocar (E) por
  fonte é melhoria; fingir precisão é regressão.
- **Código engolido por comentário (achado e corrigido em 29/12/2026):**
  nas fichas do Sigma, do Aldee e do MRX P3, a linha do `c.mu` tinha `//` no
  meio e tudo depois dele era comentário, não executava (no Sigma valiam
  `fz0/cla/cda/abs/tc/som/tanque` da base; no Aldee, `fz0/cla/cda/freio`; no
  MRX P3, `cla/cda` do MRX turbo). Corrigido na mesma noite: descomentado o
  pretendido e recalibrado contra as réguas reais de Tarumã por delta contra
  o MC40 no mesmo piloto do `carros_novos_test` (pace 0,92; MC40 70,48 ali,
  1:07,13 real, intocado) — Sigma 63,81 (real ~1:00,5), MRX P3 69,10 (real
  ~1:05,8), Aldee 69,85 (real ~1:06,5). O que mudou além de descomentar está
  nos comentários de calibração de cada ficha. `tools/engolido.py` acusa esse
  padrão e roda no `build.py`.

## 23. Receitas seguras de ajuste e calibração (réguas)

Regras de ouro, nesta ordem:

1. **Um parâmetro por vez**, anotando antes/depois. Dois ao mesmo tempo e
   ninguém sabe quem fez o quê.
2. **`mu`, `cla` e `cda` mexem no tempo de volta:** confira contra a volta
   real do carro (qualy e corrida, reta e curva) antes de aceitar.
3. **Camada nova nasce neutra no nominal** (fator 1 ou força extra 0). Se um
   fator novo não vale 1 no ponto calibrado, a régua de volta muda junto —
   e aí a calibração antiga deixa de ser comparável.
4. **(E) é estimativa:** troque por dado publicado quando houver, registre a
   fonte no comentário da ficha e recalibre o que dependia dele.
5. **Sintoma antes de número:** primeiro diga o que o carro faz (empurra de
   frente na rápida, patina na saída, cozinha o ombro), depois escolha o
   parâmetro que governa aquilo — e só ele.

| Sintoma | Mexer primeiro | Conferir na régua |
|---|---|---|
| Volta lenta em tudo, reta certa | `mu` (pouco) ou `uso` se for só a IA | Volta real; não roubar da reta |
| Reta lenta, curva certa | `cda` ou última marcha/`marchas` | Velocidade final no radar/reta |
| Curva rápida lenta, lenta certa | `cla` (e balanço `aero_front`) | Setor rápido × setor lento |
| Empurra de frente só atrás de outro | `sujo_f`/`teme` (IA), não `mu` | Ritmo em ar limpo intacto |
| Traseira solta na saída | `lsd_pre/lsd_k` ou `dif`, barra traseira, `peak_k` | Saída de curva lenta; spool não tem dif |
| Ombro interno cozido | Cambagem (acerto) antes de `t_bom` | Setores do `termo` parelhos em ritmo |
| Pneu nunca esquenta / cozinha | `esquenta`, depois `t_bom`/`janela` | Pressão quente perto de 1 em ritmo |
| Freada longa só no fim do stint | Fade/desgaste do disco, bias vivo | Temperatura do disco na faixa 250–560 °C |
| Volante leve demais no limite | `ffb_mz`/`trail_pneu`, depois `ffb_ref` | Torque de uma volta abaixo do teto |
| Zebra joga o carro | `cf/cr` (joelho do amortecedor), barra, `mu_f/r` | Curso da roda sem bater no batente |
| Chuva impossível / fácil demais | Composto e `confia`/piso antes de `mu` seco | Linha fora do emborrachado andando mais |
| IA lenta/rápida sem o jogador mudar | `uso/freia/traciona`, `ritmo`, `nivel` | Volta do jogador intacta |

**Réguas que já existem:** volta real por carro/pista (comentários de
calibração nas fichas, ex.: Sigma e Vettore em Tarumã), velocidade de reta,
`torque_test` para o `ffb_ref`, testes de `native/tests/` listados na seção 1
e a volta aprendida (`aprende_volta`) para o perfil da IA. Calibrou, registre
alvo, fonte e o que mudou — a próxima pessoa (ou o próximo agente) agradece.

## 24. Resumo de bolso

- Ficha (`CarSpec`) é o carro; estado (`Car`) é o carro andando; acerto é
  camada limitada sobre a ficha; IA é decisão sobre a mesma física.
- Pneu manda: escorregamento combinado, patch de 5 pontos, temperatura por
  camada/setor e pressão pelo gás. Piso vivo e clima mudam o chão embaixo dele.
- Aero manda na rápida, peso manda na lenta, e o ar dos outros carros muda os
  dois. Motor/câmbio/freio têm temperatura e memória.
- Dano, muro, barreira e destroços são físicos; som, spray e amassado visual
  não são. (E) é estimativa assumida — calibre contra a régua, não contra o
  desejo.
