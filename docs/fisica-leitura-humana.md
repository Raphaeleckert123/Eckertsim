# Física em linguagem humana

Guia de leitura da física do Eckert Motorsport Simulator para quem não vive
dentro do código. Nada aqui muda comportamento: é tradução das declarações
que já existem, com unidade e efeito prático. Valores marcados **(E)** no
código são estimativas de engenharia, não dado oficial do carro real.

## Onde cada coisa mora

| Assunto | Arquivo | Em uma frase |
|---|---|---|
| Ficha do carro | `native/src/carro/car.h` (`CarSpec`) | Todos os números do carro: massa, pneu, aero, motor, freio |
| Ficha de cada carro | `native/src/carros/*.h` | Um arquivo por carro, só os valores que mudam |
| Dinâmica | `native/src/carro/car.cpp` | Chassi 6 graus, 4 rodas, forças a cada passo de até 0,5 ms |
| Curva do pneu | `native/src/fisica/pacejka.h` | Quanto o pneu agarra conforme escorrega |
| Contato em 5 pontos | `native/src/fisica/patch5.h` | A área de contato repartida: centro, lados, frente e trás |
| Temperatura do pneu | `native/src/fisica/termo_pneu.h` | Superfície, interno e carcaça, por setor |
| Dano da borracha | `native/src/fisica/pneu_dano.h` | Desgaste por setor, graining e blistering |
| Freio | `native/src/fisica/freio_termico.h` | Temperatura, fade e desgaste do disco |
| Amortecedor | `native/src/fisica/amortecedor.h` | Compressão e retorno separados, com joelho |
| Geometria | `native/src/fisica/suspensao.h` | Cambagem e convergência andando com o curso |
| Aero por mapa | `native/src/fisica/aero_mapa.h` | Carga/arrasto por altura, arfagem e guinada |
| Motor térmico/turbo | `native/src/fisica/motor_termico.h` | Lag do turbo, água e admissão |
| Transmissão | `native/src/fisica/drivetrain.h` | Eixo elástico e temperatura da embreagem |
| Câmbio manual | `native/src/fisica/cambio_manual.h` | Ponto da embreagem, heel-and-toe, dano por forçar |
| Eletrônica | `native/src/fisica/eletronica.h` | ABS e TC de fábrica (0 = não tem) |
| Força no volante | `native/src/fisica/ffb.h` | Momento auto-alinhante, textura, zebra |
| Conceitos de referência | `native/src/fisica/referencia.h` | Pressão no contato, calor do aro, rolamento, diferencial |

## A ficha do carro (`CarSpec`), traduzida

### Massa e geometria
- `mass` (kg): massa com piloto e fluidos. Mais massa = mais inércia em tudo.
- `mu_f`/`mu_r` (kg): massa não suspensa por roda (roda, freio, parte da suspensão).
  Atenção: apesar do nome, **não** é aderência.
- `wheelbase` (m): entre-eixos. `front` (fração): quanto do peso vai na frente.
- `track_f`/`track_r` (m): bitola dianteira/traseira. `cg` (m): altura do centro de gravidade.
- `ixx`/`iyy`/`izz` (kg·m²): inércia de rolagem, arfagem e guinada.
- `rf`/`rr` (m): raio do pneu dianteiro/traseiro. `stagger` (m): diferença de raio
  esquerda/direita do oval, que ajuda o carro a virar sozinho.
- `larg_f`/`larg_r` (m) e `perfil_f`/`perfil_r` (fração): largura e perfil do pneu.
  O nominal neutro das contas é 0,28 m / 0,45: pneu mais largo segura mais carga
  e demora mais para aquaplanejar; perfil mais alto flexiona e esquenta mais.

### Suspensão
- `kf`/`kr` (N/m): mola na roda, frente/trás. `cf`/`cr` (N·s/m): amortecedor base.
- `arb_f`/`arb_r` (N/m): barra estabilizadora. Barra dianteira dura = carro empurra
  de frente; traseira dura = traseira solta.
- `kt` (N/m) e `ct` (N·s/m): o pneu como mola vertical.
- O amortecedor de verdade separa compressão (bump, macia) de retorno (rebound,
  firme) e achata em alta velocidade: zebra não trava a roda.

### Pneu
- `mu` (sem unidade): aderência máxima, força lateral ÷ peso na roda. É o número
  que mais manda no tempo de volta; foi calibrado contra volta real por carro.
- `load_sens`: quanto a aderência cai quando a roda carrega demais (transferência
  de peso custa tempo). `fz0` (N): carga de referência dessa conta.
- `peak_a`/`peak_k` (rad / fração): ângulo e escorregamento onde o pneu agarra mais.
  Passou do pico, a força cai — é a traseirada.
- `relax_y`/`relax_x` (m): distância que o pneu precisa rolar para a força aparecer.
  É o "atraso" da borracha ao virar o volante ou pisar.
- `t_bom` (°C): temperatura de trabalho. `janela` (°C): folga em volta dela.
  `queda`: quanto perde fora da faixa (menor = perde mais rápido).
  `esquenta`/`gasta`: calor gerado e ritmo de desgaste relativos.
  `q_ref` (W): calor de referência. `dobra`: quanto a carcaça flexiona e esquenta.
- Temperaturas por roda: `tb` superfície (o que encosta no asfalto, muda rápido),
  `ti` interno (a borracha de baixo, muda devagar) e `tc` carcaça (a estrutura).
  A pressão `pr` segue o gás interno (`ti`+`tc`), não a superfície: superfície
  quente com interno frio ainda não subiu a pressão.
- `gasto` (0..1): desgaste, 1 = lona. `sujo`: sujeira pegada fora da pista.
  `plat`: flat spot (fundo em m e ângulo na roda). `composto`: 0 duro, 1 macio,
  2 chuva, 3 rua (P4).
- Cobertor: ligado, o pneu sai quente (80 °C); desligado, sai frio de verdade
  (ambiente + 4 °C) e as voltas de aquecimento esquentam pela física.

### Aerodinâmica
- `cda` (m²): arrasto — manda na velocidade final. `cla` (m²): carga aerodinâmica —
  manda na curva rápida. `aero_front` (fração): quanto da carga vai na frente
  (balanço: mais frente = mais dianteira em curva rápida).
- `rho` (kg/m³): densidade do ar. `sujo_f`/`sujo_r`: quanto o ar do carro da frente
  tira da carga das asas; o vácuo que puxa na reta é outra conta.
- O mapa aero faz carga e arrasto variarem com altura (efeito solo), arfagem e
  guinada; no ponto nominal todos os fatores valem 1 e a calibração não muda.

### Motor, câmbio e freio
- `power` (W) e `hybrid` (W): potência de pico e do sistema híbrido.
  `torque_max` (Nm), `rpm_max`/`rpm_idle`: giro máximo e marcha lenta.
  `ie` (kg·m²): inércia do motor. `eff`: eficiência da transmissão.
- `gear[6]`: relação total de cada marcha (motor → roda). `down_at`: fração do
  giro máximo abaixo da qual ele reduz. `cambio`: 0 sequencial, 1 manual em H.
- `brake` (Nm): torque total de freio. `brake_front` (fração): distribuição na
  frente — é o brake bias que o piloto ajusta a bordo (tecla V).
- Freio por roda: `freio[i].t` (°C) é a temperatura do disco (frio morde pouco,
  250–560 °C morde cheio, acima dá fade) e `freio[i].desgaste` (0..1) é a vida
  gasta do disco. Alerta de desgaste excessivo a partir de 0,75 e crítico a
  partir de 0,90; em endurance dá para trocar os discos no box (10 min de pit).
- `spool`: eixo traseiro travado (oval). `lsd_pre` (Nm) e `lsd_k`: autoblocante.
- `abs`/`tc` (0..1): eletrônica de fábrica; 0 = o carro não tem.
- `steer_ratio` e `steer_lock` (rad): relação e curso do volante por lado.
  `raio_scrub`, `caster`, `trail_mech`, `trail_pneu` (m/rad): geometria que faz
  o volante pesar, puxar na freada e aliviar no limite.

### Combustível e piloto automático
- `tanque` (L) e `queima` (L/J): capacidade e consumo. A massa do carro cai
  conforme queima (`massa()` conta meio tanque na ficha).
- `cautela`, `aperta`, `teme`, `uso`, `freia`, `traciona`, `rua`, `margem`:
  comportamento do piloto automático (IA), não física do carro.

## Regras de corrida ligadas à física
- **Pitbox compartilhado** (`carros_por_box`, 1–4, padrão 2): carros seguidos no
  grid dividem a mesma vaga; só um em serviço por vez, o outro espera atrás.
- **Tempo mínimo de parada** (`tempo_min_parada`, s): mínimo parado no serviço,
  vale o maior entre serviço e mínimo. A janela obrigatória de campeonato é outra regra.
- **Ghost no pit** (`ghost_box`): só multiplayer; dentro do pit os carros se
  atravessam sem contato, estilo iRacing. Na pista o contato é normal.
- **Voltas de aquecimento** (`voltas_aquecimento`): formação antes da verde, com
  serpenteio; não contam no progresso nem nas voltas da prova.
- **Troca de disco** (`troca_disco`): só em endurance (1 h+ ou 80+ voltas),
  opcional, 600 s parado; o alerta de desgaste aparece antes no HUD.

## Como mexer sem quebrar a calibração
1. Um parâmetro por vez, e anote o antes/depois.
2. `mu`, `cla` e `cda` mexem no tempo de volta: confira contra a volta real do carro.
3. Camadas novas nascem neutras no nominal (fator 1): se um fator novo não vale 1
   no ponto calibrado, a régua de volta muda junto.
4. (E) é estimativa: troque por dado publicado quando houver, e registre a fonte.
