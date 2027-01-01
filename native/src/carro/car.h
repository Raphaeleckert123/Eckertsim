// Dinamica do carro: chassi 6 graus de liberdade, 4 massas nao suspensas, pneus com
// escorregamento combinado e relaxacao, aero, V6 turbo com hibrido, cambio de 6 marchas, eixo travado.
#pragma once
#include "track.h"
#include "vec.h"
#include "fisica/pacejka.h"
#include "fisica/aero_mapa.h"
#include "fisica/suspensao.h"
#include "fisica/termo_pneu.h"
#include "fisica/drivetrain.h"
#include "fisica/cambio_manual.h"
#include "fisica/pneu_rua.h"
#include "fisica/eletronica.h"
#include "fisica/ffb.h"
#include "fisica/freio_termico.h"
#include "fisica/amortecedor.h"
#include "fisica/pneu_dano.h"
#include "fisica/motor_termico.h"
#include "fisica/referencia.h"
#include "fisica/patch5.h"
#include "fisica/contato.h"
#include "silhueta.h"
#include "som/motores/perfis.h"      // id do som do motor por carro (nao e fisica)
enum { FL, FR, RL, RR };

// Valores marcados (E) sao ESTIMATIVAS de engenharia, nao dados oficiais da Dallara/IndyCar.
// ===== car.h -- ficha do carro (CarSpec), comandos, roda, ar e estado (Car) =====
// CarSpec e a ficha: todos os numeros que diferenciam um carro do outro, em SI
// (kg, m, N, Nm, W, rad, C), com os padroes do carro de referencia. Cada carro
// sobrescreve o que muda em carros/*.h; (E) = estimativa de engenharia, nao
// dado oficial. Quem consome e o passo em car.cpp, junto das camadas de
// fisica/*.h incluidas acima. Nao renomear campos: ficha, menu de acerto, rede
// e fiscal leem estes nomes. ffb_ref (Nm) e margem (m) sao de FFB/piloto
// automatico, nao de fisica; o resto esta agrupado e comentado por secao.
struct CarSpec {
    const Silhueta *sil = &silhueta("ir18_road");      // contorno de contato, medido no modelo
    double ffb_ref = 51;      // torque na coluna que vale 100% da base no FFB (Nm): 99,9% de uma volta fica abaixo dele (torque_test)
    double margem = 1.3;       // do centro do carro ate a borda que o piloto automatico respeita no misto (m); menor = ataca a zebra
    // --- Massa e geometria (kg, m): onde o peso esta e o tamanho do carro ---
    double mass = 900;                       // manual IR-18 da iRacing: com piloto e fluidos
    double mu_f = 18, mu_r = 21;             // (E) massa nao suspensa por roda
    double wheelbase = 3.05, front = 0.466;  // manual: 3023-3073 mm, 46,6% na frente
    // track_f/track_r: bitola dianteira/traseira (m, centro a centro das rodas);
    // cg: altura do centro de gravidade sobre o chao (m) -- mais alto, mais
    // transferencia de carga e mais rolagem. ixx/iyy/izz: inercia de rolagem/
    // arfagem/guinada (kg.m2) -- maior, mais lento para girar naquele eixo.
    double track_f = 1.72, track_r = 1.64, cg = 0.29;            // (E)
    double ixx = 110, iyy = 900, izz = 980;                      // (E)
    // rf/rr: raio livre do pneu dianteiro/traseiro (m); stagger: quanto a roda
    // traseira direita e maior (m, so oval -- ajuda a virar para a esquerda).
    double rf = 0.325, rr = 0.352, stagger = 0.0035;   // IR-18: pneu 10.0/25.0-15 e 14.5/28.0-15 (largura/diametro em polegadas)             // (E) raio; RR maior ajuda a virar
    // --- Suspencao (N/m e N.s/m na roda): mola, amortecedor, barra e pneu vertical ---
    // kf/kr: mola na roda (N/m); cf/cr: amortecedor na roda (N.s/m, curva em
    // fisica/amortecedor.h); arb_f/arb_r: barra estabilizadora (N/m sobre a
    // diferenca de curso entre os lados); kt/ct: pneu vertical (N/m, N.s/m).
    double kf = 260e3, kr = 230e3, cf = 7500, cr = 7500;         // (E) na roda, acerto rigido de superspeedway
    double arb_f = 120e3, arb_r = 40e3;                          // (E)
    double kt = 290e3, ct = 700;                                 // (E) pneu vertical
    // --- Pneu: aderencia (mu), sensibilidade a carga e onde fica o pico de escorregamento ---
    // mu: aderencia base (adimensional, forca maxima = mu*fz); load_sens:
    // quanto o mu cai por fracao de carga acima de fz0; fz0: carga vertical de
    // referencia (N). peak_a: tangente do angulo de deriva no pico lateral;
    // peak_k: kappa no pico longitudinal; relax_y/relax_x: distancia (m) para
    // a forca lateral/longitudinal se formar (relaxacao da carcaca).
    double mu = 1.72, load_sens = 0.13, fz0 = 4500;              // (E)
    double peak_a = 0.072, peak_k = 0.065, relax_y = 0.30, relax_x = 0.12;  // (E)
    double amort_pneu = 0;   // s: amortecimento da carcaca no escorregamento longitudinal; segura a roda motriz na arrancada (0 = como sempre foi)
    // --- Aerodinamica (m2): arrasto (cda), carga (cla) e quanto dela vai na frente ---
    // cda/cla: area de arrasto/carga (m2, ja com o coeficiente dentro);
    // aero_front: fracao da carga na asa dianteira; rho: densidade do ar de
    // referencia (kg/m3 -- o clima escala por cima no car.cpp).
    double cda = 0.63, cla = 1.40, aero_front = 0.445, rho = 1.17;          // (E) kit de superspeedway
    // --- Motor e cambio (W, Nm, rpm): potencia, torque, giro e relacoes totais ---
    double power = 485e3, hybrid = 45e3;     // (E) pico no virabrequim; hibrido ~60 cv (Honda)
    double torque_max = 410;                 // manual: 410 Nm; limite de 12000 rpm
    // rpm_max/rpm_idle: giro maximo e marcha lenta (rpm); ie: inercia do motor
    // (kg.m2 -- maior, giro sobe e cai mais devagar); eff: eficiencia da
    // transmissao (fracao do torque que chega ao eixo); gear[]: relacao total
    // de cada marcha (adimensional, motor:roda); down_at: fracao do giro.
    double rpm_max = 12000, rpm_idle = 3500, ie = 0.055, eff = 0.93;
    double gear[6] = {10.5, 7.6, 5.8, 4.31, 4.244, 4.18};         // (E) relacao total de oval: 4a, 5a e 6a proximas, para escolher nas curvas
    double down_at = .962;                    // reduz se a marcha de baixo ficar abaixo desta fracao do giro maximo
    // --- Freio (Nm totais) e distribuicao frente/tras (fracao na frente) ---
    // brake: torque total de freio (Nm, somando os dois eixos no pedal cheio);
    // brake_front: fracao desse torque na frente (bias de fabrica; o fade
    // migra um pouco em volta dele, ver fisica/referencia.h).
    double brake = 7800, brake_front = 0.562;                    // (E) Nm totais
    double sujo_f = .6, sujo_r = .45;      // quanto o ar do carro da frente tira da carga das asas (E); o vacuo que puxa na reta e outra conta
    // --- Eletronica de fabrica e direcao: ABS/TC 0..1, relacao e curso do volante (rad) ---
    // abs/tc: intensidade de fabrica (0 desligado, 1 cheio; fisica/eletronica.h);
    // steer_ratio: relacao do volante (adimensional); steer_lock: curso do
    // volante por lado (rad); raio_scrub (m), caster (rad) e trail_mech/
    // trail_pneu (m) sao geometria de direcao para o FFB (fisica/ffb.h).
    double abs = 0, tc = 0;                                      // eletronica de fabrica, 0 a 1
    double steer_ratio = 11.0, steer_lock = 3.4;                 // (E) rad no volante, por lado
    double raio_scrub = .010, caster = .12;                      // (E) m, rad: freada, tracao e carga de cada roda dianteira puxam o volante
    double trail_mech = 0.018, trail_pneu = 0.028;               // (E) m
    // spool: eixo traseiro travado (oval); sem spool vale o autoblocante:
    // lsd_pre = pre-carga (Nm) e lsd_k = fracao do torque do eixo que trava.
    // iw_f/iw_r: inercia da roda dianteira/traseira (kg.m2, com freio e cubo).
    // fwd: tracao dianteira. O torque, o diferencial e o freio motor passam para o eixo da frente (lsd_* valem para o eixo que puxa).
    bool spool = true, fwd = false; double lsd_pre = 90, lsd_k = 0.35;       // (E) autoblocante quando nao ha eixo travado
    double iw_f = 0.95, iw_r = 1.35;                             // (E)
    // --- Piloto automatico (IA): fracoes da aderencia que ele usa; nao e fisica do carro ---
    double cautela = .95, aperta = 0, teme = 2.2;      // pilotos da IA em misto e rua: ritmo da primeira volta; quanto forcam a mais com pneu quente; quanto descontam da curva pelo ar sujo do carro da frente (E, medido com ritmo_test)
    double uso = .775, freia = .72, traciona = .6, rua = 1;      // rua: quanto disso ainda usa com muro colado na pista; (E) fracao da aderencia que o piloto automatico usa na curva, na freada e na saida
    // Acerto (menu): cam_f/cam_r cambagem e conv_f/conv_r convergencia (rad,
    // relativos ao fabrica); alt_f/alt_r altura (m, + = mais alto); psi_f/psi_r
    // pressao do pneu (fracao da nominal, 1 = nominal). Zero/1 = fabrica.
    double cam_fab_f = 0, cam_fab_r = 0;      // cambagem que o carro ja traz de fabrica (rad, negativa = topo para dentro). A aderencia da ficha ja a inclui; aqui ela diz que zona do pneu trabalha e gasta mais, e inclina a roda no desenho
    double cam_f = 0, cam_r = 0, conv_f = 0, conv_r = 0, alt_f = 0, alt_r = 0, psi_f = 1, psi_r = 1;     // acerto: cambagem e convergencia (rad), altura (m) e pressao (fracao), tudo relativo ao carro de fabrica
    // --- Combustivel (litros) e consumo por joule no virabrequim ---
    // tanque: capacidade (litros); queima: litros por joule no virabrequim.
    // cyl: cilindros (som); t_bom/janela/queda: janela de temperatura do pneu
    // (C); esquenta/gasta: multiplicadores de calor e desgaste (1 = nominal);
    // q_ref: pressao dinamica de referencia (Pa) em que cla/cda foram
    // calibrados e a asa cede; dobra: flexibilidade da asa (0 = rigida).
    double tanque = 70, queima = 1.19e-7;       // litros (18,5 galoes); litros por joule no virabrequim: ~32 voltas de Indianapolis por tanque (E)
    int cyl = 6, som = SOM_IR18;      // som: perfil em som/motores/perfis.h; ocupa o preenchimento do cyl, a ficha do fiscal nao muda de tamanho
    // --- Temperatura do pneu (C): faixa boa, queda fora dela, calor e desgaste relativos ---
    double t_bom = 100, janela = 22, queda = 60, esquenta = 1, gasta = 1, q_ref = 5800, dobra = 1;      // temperatura de trabalho do pneu e folga em volta dela (C); quanto menor a queda, mais rapido ele perde aderencia fora da faixa; calor gerado; ritmo de desgaste; pressao do ar em que cla e cda foram calibrados; 0 = asas rigidas (E)
    // Sub-fichas das camadas novas (fisica/pacejka.h, aero_mapa.h, suspensao.h):
    // pacejka por eixo, mapa aerodinamico e geometria da suspensao. Nos padroes
    // de cada struct, o comportamento e o calibrado antigo (nominal neutro).
    // cambio: 0 sequencial, 1 manual em H; marchas: quantas marchas a frente;
    // emb_ponto/emb_faixa: ponto e faixa do pedal (0..1); emb_cap: capacidade
    // da embreagem (Nm). pneu_rua: 1 libera o composto de rua (P4).
    // ffb_assist (0..1), ffb_textura (ganho), ffb_coluna (Nm/rad) e ffb_mz
    // (escala do momento auto-alinhante): sensacao por carro, ver fisica/ffb.h.
    // jack: avanco do weight jacker na mola traseira direita (m, oval);
    // larg_f/larg_r: largura do pneu (m); perfil_f/perfil_r: altura do flanco
    // como fracao da largura. Nominal neutro das contas: 0,28 m e 0,45.
    Pacejka pacejka_f, pacejka_r; AeroMapa aero; Geometria geo;   // camadas novas: padrao = comportamento calibrado antigo
    int cambio = 0, marchas = 6;    // 0 sequencial/paddle (comportamento antigo), 1 manual em H com embreagem de pedal
    double emb_ponto = .45, emb_faixa = .18, emb_cap = 900;   // ponto de acoplamento do pedal, faixa e capacidade da embreagem Nm (E)
    int pneu_rua = 0;               // composto 3 disponivel: 1 = rua (P4), 2 = radial (Formula RS)
    double ffb_assist = 0, ffb_textura = 1, ffb_coluna = 6000, ffb_mz = 1;   // FFB por carro (E): assistencia 0..1, ganho de textura, rigidez da coluna, escala do Mz
    double jack = 0;
    double larg_f = .254, larg_r = .368, perfil_f = .55, perfil_r = .50;   // IR-18 (10"/14,5"); nominal neutro das contas e .28/.45   // dimensoes do pneu (m, fracao da largura): nominal .28/.45 = neutro na calibracao; por carro (E) onde nao ha fonte                         // weight jacker: avanco do macaco hidraulico na mola traseira direita (m); oval, curso de meia polegada
};
// Fichas por carro (fisica): um arquivo por carro, como nos simuladores de mercado.
#include "carros/ir18.h"
#include "carros/mc40.h"
#include "carros/mrx.h"
#include "carros/sigma.h"
#include "carros/sigma_v8.h"
#include "carros/vettore.h"
#include "carros/vettore_hayabusa.h"
#include "carros/spyder.h"
#include "carros/aldee.h"
#include "carros/minelli_m3.h"
#include "carros/mr18.h"
#include "carros/mcr.h"
#include "carros/dtr01.h"
#include "carros/ajr.h"
#include "carros/gt40_p2.h"
#include "carros/tubarao9.h"
#include "carros/techspeed.h"
#include "carros/turismo.h"
#include "carros/palio_fire.h"
// Reduz quando a marcha de baixo ainda fica abaixo de 90% do giro maximo: motor sempre na faixa de potencia.
inline bool want_down(const CarSpec &c, double rpm, int gear) { return gear > 1 && rpm * c.gear[gear - 2] / c.gear[gear - 1] < c.rpm_max * c.down_at; }
inline double relacao(const CarSpec &c, int g) { return g > 0 ? c.gear[g - 1] : g < 0 ? -1.08 * c.gear[0] : 0; }        // re negativa, neutro sem ligacao
// Comandos de um passo (piloto, robo ou rede): steer = angulo do volante
// (rad, travado em +-steer_lock no passo); throttle/brake/clutch = pedais
// 0..1 (clutch 1 = pedal no fundo, embreagem aberta); up/down = botoes de
// marcha (estado segurado -- o passo detecta a borda); boost = hibrido.
struct Controls { double steer = 0, throttle = 0, brake = 0, clutch = 0; bool up = false, down = false, boost = false; };
// Estado de uma roda (ordem FL, FR, RL, RR): u = curso da suspensao (m,
// + = roda subiu/comprimiu); vu = velocidade do curso (m/s); w = giro da roda
// (rad/s); fz/fx/fy = forcas no contato (N); kappa = escorregamento
// longitudinal (fracao); tan_a = tangente do angulo de deriva; slip = modulo
// do escorregamento normalizado pelo pico (1 = no limite); spin = angulo da
// roda (rad, para animacao e flat spot); hint = s da pista onde ela estava
// (m, acelera a consulta); cam/toe = cambagem/convergencia efetivos (rad).
// grass/brita/terra: superficie sob a roda; visto: s/lat/outer/inner (m, na
// pista principal) sao do ultimo passo e podem ser lidos por fora.
struct Wheel { double u = 0, vu = 0, w = 0, fz = 0, fx = 0, fy = 0, kappa = 0, tan_a = 0, slip = 0, spin = 0, hint = -1, cam = 0, toe = 0;   // cam/toe efetivos do passo, p/ animacao de suspensao
    bool grass = false, brita = false, terra = false, visto = false; double s = 0, lat = 0, outer = 0, inner = 0; };      // visto: s, lat e bordas sao do ultimo passo, na pista principal

// Ar que o carro encontra (E). def: fracao da velocidade do ar tirada pelo vacuo dos carros a frente; turb: intensidade das rajadas (fracao da velocidade). Quem preenche e a corrida.
// Ar que o carro encontra, preenchido pela corrida: def = fracao da
// velocidade do ar tirada pelo vacuo dos carros a frente (0..~0,27); turb =
// intensidade das rajadas desse vacuo (fracao da velocidade); df[3] = vacuo
// em cada asa (dianteira esquerda, direita, traseira) dividido pelo do meio
// do carro (1 = igual). Sem carro a frente, tudo zero/1 e o ar e o limpo.
struct Air { double def = 0, turb = 0, df[3] = {1, 1, 1}; };       // df: vacuo em cada asa (dianteira esquerda, direita, traseira) dividido pelo do meio do carro

// Estado vivo do carro (a ficha c nao muda no passo; quem muda e isto):
// pos/vel no mundo (m, m/s); omg = velocidade angular no referencial do
// carro (rad/s); dir = direcao da pista onde ele esta (vetor unitario);
// q = orientacao; wh[4] = rodas FL/FR/RL/RR; push/twist = forca (N, mundo) e
// momento (Nm, carro) do contato com outros carros, somados no passo.
class Car {
public:
    CarSpec c; Air air; V3 push, twist;   // push, twist: forca (mundo) e momento (carro) do contato com outros carros
    V3 pos, vel, omg, dir{1, 0, 0}; Quat q; Wheel wh[4];
    double buffet = 0, wall_gap = 99;     // rajada atual (m/s) e folga da lateral ao muro (m)
    // rpm: giro do motor; steer: volante aplicado (rad); col_torque: torque
    // final na coluna para o FFB (Nm); battery: carga do hibrido (0..1);
    // s/lat: posicao na pista (m ao longo, m lateral); hit: intensidade da
    // ultima pancada (0..1, decai sozinha). gear: -1 re, 0 neutro, 1..marchas.
    double rpm = 3500, steer = 0, col_torque = 0, battery = 1, s = 0, lat = 0, hit = 0;
    double guina = 0;       // momento da ajuda de estabilidade (Nm); so o carro do jogador
    double elet_abs = 1, elet_tc = 1;      // quanto o piloto deixou ligado do ABS e da tracao do proprio carro
    int gear = 1; bool toque_ = false;      // toque de acelerador na reducao
    // Danos (E): asa dianteira esquerda, direita e traseira (0 inteira, 1 arrancada); roda torta (rad); ar no pneu (1 cheio); solta: pedacos a soltar (1, 2: meia asa; 4: traseira; 8: lascas)
    // Danos: asa[3] por asa (0 inteira, 1 arrancada); toe[4] roda torta (rad);
    // pneu[4] ar no pneu (1 cheio, 0 murcho); danos = escala geral de dano da
    // corrida (1 normal, 0 desliga); furo[4]: pneu furado vazando; solta:
    // pedacos a soltar (bits para o visual). ela/pla/queb: asa traseira em
    // pecas (dobrada agora/entortada de vez em m, arrancada). fl/vfl: quanto
    // cada asa cede com o ar (fracao da carga de referencia) e sua velocidade.
    double asa[3] = {0, 0, 0}, toe[4] = {0, 0, 0, 0}, pneu[4] = {1, 1, 1, 1}, danos = 1; bool furo[4] = {false, false, false, false}; unsigned solta = 0;
    // Asa traseira em pecas (E): lateral esquerda, direita e planos. ela: quanto esta dobrada agora (m); pla: torta de vez (m); queb: arrancada
    double ela[3] = {0, 0, 0}, pla[3] = {0, 0, 0}; bool queb[3] = {false, false, false};
    double fl[3] = {0, 0, 0}, vfl[3] = {0, 0, 0};       // quanto cada asa cede com o ar, em fracao da carga de referencia (1 = normal), com oscilacao propria
    // Pneu (E): temperatura da superficie, do interno e da carcaca, desgaste (1 = lona), sujeira, pressao relativa, deformacao da carcaca (vertical, lateral em m; torcao em rad)
    // Pneu por roda: tb/ti/tc = temperatura de superficie/interno/carcaca (C,
    // medias dos setores de termo[4]); gasto = desgaste (0 novo, 1 lona);
    // sujo = sujeira da grama/terra (0..1); pr = pressao relativa (1 nominal);
    // def = deformacao da carcaca (vertical/lateral em m, torcao em rad);
    // plat/platg = flat spot (fundo em m e angulo da roda onde esta).
    // termo/drive/freio/dano_pneu/motor/stall_aero/ciclo/recupera: estados
    // das camadas de fisica/*.h (nao sao ficha). quente_: aderencia que sobra
    // no pneu mais fora da temperatura (fracao, para o piloto automatico).
    double tb[4], ti[4] = {80, 80, 80, 80}, tc[4], gasto[4] = {0, 0, 0, 0}, susto[4] = {} /* s que ainda soa o estouro */, sujo[4] = {0, 0, 0, 0}, pr[4] = {1, 1, 1, 1}, def[4][3] = {}; double plat[4] = {}, platg[4] = {};      // flat spot: fundo (m) e em que angulo da roda
    TermoPneu termo[4]; Drivetrain drive;   // setores do pneu e eixo elastico
    double desgaste_freio() const { double m = 0; for (int i = 0; i < 4; i++) m = std::max(m, freio[i].desgaste); return m; }   // pior disco, 0..1
    bool alerta_freio() const { return desgaste_freio() >= FreioTermico::ALERTA; }        // desgaste excessivo: planejar a troca
    bool freio_critico() const { return desgaste_freio() >= FreioTermico::CRITICO; }
    void troca_discos() { for (int i = 0; i < 4; i++) freio[i].troca(); }                 // os quatro discos novos (servico de 10 min no box)
    FreioTermico freio[4]; DanoPneu dano_pneu[4]; FaixasPneu faixa[4]; bool estouro[4] = {false, false, false, false};      /* faixas de contato e pneu que estourou por falta de borracha */ MotorTermico motor; AeroStall stall_aero; CicloPneu ciclo[4]; RecuperaTraseira recupera[4];   // freio termico, dano da borracha, motor/turbo termico, stall aero (estado, nao ficha)
    double inteiro_ = 1;   // aderencia que sobra na roda pior por desgaste, sujeira, plano e ciclo termico (1 = pneu novo e limpo)
    double seco_fator() const { return composto == 3 && c.pneu_rua ? pneu_rua_fatores(c.pneu_rua).mu : 1; }      // aderencia do composto montado contra o slick em que o piloto aprendeu
    double quente_ = 1;    // aderencia que sobra no pneu mais fora da temperatura: o piloto sente e alivia
    int composto = 0;       // 0 duro (ou unico), 1 macio, 2 chuva, 3 rua (P4, se a ficha libera)
    double cambio_dano = 0; int cambio_erros = 0;   // dano acumulado do cambio manual (1 = quebrado) e raspadas
    bool sem_roda[4] = {false, false, false, false}; double amassado[4] = {0, 0, 0, 0};       // bico, lateral esquerda, lateral direita, traseira
    // tanque: combustivel a bordo (litros); consumo/desgaste: multiplicadores
    // da corrida (1 normal, 0 desliga); tq_pneu/tq_geo/tq_textura: partes do
    // torque no volante (Nm); zebra: diferenca de velocidade vertical
    // dianteira filtrada (m/s); zebra_viva: canal de zebra do FFB (Nm);
    // zebra_roda_: dianteira na zebra (-1/0/+1 pelo lado); ffb_g_*: ganhos do
    // jogador sobre zebra/textura; coluna_: elasticidade da coluna (ffb.h).
    // via/sp/lp: superficie do box (via=1) e posicao nela (m); cobertor:
    // cobertor de pneu ligado; ambiente: temperatura do ar (C).
    // lap_time/last_lap/best_lap em s, laps voltas completas, lap_valid.
    double tanque = 70, consumo = 1, desgaste = 1, tq_pneu = 0, tq_geo = 0, tq_textura = 0, zebra = 0, zebra_viva = 0, zebra_roda_[4] = {}, ffb_g_zebra = 1, ffb_g_textura = 1; ColunaElastica coluna_;   // ganhos do jogador (FFB/onboard)      // tq: partes do torque no volante
    double giro_tracao() const { return .5 * (wh[c.fwd ? FL : RL].w + wh[c.fwd ? FR : RR].w); }      // rad/s do eixo que puxa
    double patina() const { return std::max(wh[c.fwd ? FL : RL].slip, wh[c.fwd ? FR : RR].slip); }      // escorregamento do eixo que puxa
    int via = 0; double sp = 0, lp = 0;                 // via = 1: esta na superficie do box; sp, lp: posicao nela
    bool cobertor = true; double ambiente = 24;   // cobertor de pneu: ligado sai quente; desligado sai frio de verdade (ambiente)
    void pneus_novos(int comp = 0, double t = 80) { composto = comp; if (!cobertor) t = std::min(t, ambiente + 4); if (comp == 3) t = std::min(t, cobertor ? 50. : ambiente + 4); for (int i = 0; i < 4; i++) { tb[i] = ti[i] = tc[i] = t; termo[i].inicia(t); faixa[i].reinicia(); estouro[i] = false; gasto[i] = sujo[i] = plat[i] = 0; dano_pneu[i].reinicia(); ciclo[i].reinicia(); recupera[i].reinicia(); pr[i] = 1; pneu[i] = 1; furo[i] = false; } }
    void conserta() { for (double &x : asa) x = 0; for (int i = 0; i < 4; i++) { toe[i] = 0; pneu[i] = 1; furo[i] = estouro[i] = false; sem_roda[i] = false; amassado[i] = 0; } for (int i = 0; i < 3; i++) { ela[i] = pla[i] = 0; queb[i] = false; } solta = 0; if (gear == 0 && cambio_dano >= 1) gear = 1; cambio_dano = 0; pendente_ativo_ = false; }
    // Oficina (prova longa): cada peca danificada e quanto leva para arrumar, em segundos, proporcional ao dano. Tempos estimados (E); a soma para em 20 min
    struct Reparo { const char *peca; double s; };
    static constexpr double OFICINA_MAX = 1200;
    std::vector<Reparo> oficina() const {
        static const char *RODA[4] = {"Suspensao dianteira esquerda", "Suspensao dianteira direita", "Suspensao traseira esquerda", "Suspensao traseira direita"}, *GEO[4] = {"Alinhamento dianteiro esquerdo", "Alinhamento dianteiro direito", "Alinhamento traseiro esquerdo", "Alinhamento traseiro direito"}, *LATA[4] = {"Bico", "Lateral esquerda", "Lateral direita", "Traseira"}, *ASA[3] = {"Asa dianteira esquerda", "Asa dianteira direita", "Asa traseira"};
        std::vector<Reparo> r; auto poe = [&](const char *n, double base, double tudo, double k) { if (k > .03) r.push_back({n, base + (tudo - base) * std::min(1., k)}); };
        for (int i = 0; i < 4; i++) if (sem_roda[i]) r.push_back({RODA[i], i < 2 ? 420. : 540.}); else poe(GEO[i], 25, 180, std::fabs(toe[i]) / .10);
        for (int i = 0; i < 3; i++) poe(ASA[i], 12, i < 2 ? 60 : 120, queb[i] ? 1 : asa[i]);
        for (int i = 0; i < 4; i++) poe(LATA[i], 10, i == 0 ? 240 : i == 3 ? 300 : 150, amassado[i]);
        return r;
    }
    double t_oficina() const { double t = 0; for (const Reparo &q : oficina()) t += q.s; return std::min(t, OFICINA_MAX); }
    double massa() const { return c.mass + .79 * (tanque - .5 * c.tanque); }        // o peso de fabrica conta meio tanque
    Car() { pneus_novos(); }
    void bate(double x, double y, double v);                    // pancada no ponto (x, y) do carro, a v m/s
    double conserto() const { return std::max(avaria(), cambio_dano); }      // o que o box tem para arrumar: batida e cambio
    double avaria() const { double m = std::max({asa[0], asa[1], asa[2]}); for (int i = 0; i < 4; i++) m = std::max({m, 1 - pneu[i], std::fabs(toe[i]) * 20}); return m; }
    double lap_time = 0, last_lap = 0, best_lap = 0; int laps = 0; bool lap_valid = true;
    void reset(const Track &t, double s, double lat, double speed);
    void na_vaga(const Track &t, int k) {      // parado na vaga k do box, pronto para sair
        const Box &b = t.box; const double Lp = t.length(), v = b.vaga(k), y = b["lat_vaga"]; if (!t.via) { reset(t, std::fmod(v + Lp, Lp), y, 0); return; }
        reset(*t.via, v, y, 0); via = 1; sp = v; lp = y; prev_s_ = s = std::fmod(b["s_sai"] + (v - b["p_sai"]) / (b["p_volta"] - b["p_sai"]) * std::fmod(b["s_volta"] - b["s_sai"] + Lp, Lp) + Lp, Lp); lat = y - 55;
    }
    // Garagem k: de frente para a faixa do box. Sem garagem medida, vai para a vaga
    void na_garagem(const Track &t, int k) {
        const Box &b = t.box; if (b["garagens"] <= 0) { na_vaga(t, k % std::max(1, (int)b["vagas"])); return; } k %= (int)b["garagens"]; reset(t, std::fmod(b["gar_s0"] + b.vaga_gar(k), t.length()), b["gar_lat"], 0); q = q * Quat{std::sqrt(.5), 0, 0, -std::sqrt(.5)};
    }
    void leva(const Track &t, double s0, double l0, double rumo, double v, double dt, bool na_via = false) {      // levado por um caminho (saida da garagem, empurrado pela equipe); rumo: angulo com a pista
        double h = s0; const V3 p = t.at(s0, l0); const TrackPoint k = t.query(p.x, p.y, h); M3 r; r.z = k.n; r.y = unit(cross(r.z, k.dir)); r.x = cross(r.y, r.z); q = Quat::from(r) * Quat{std::cos(rumo / 2), 0, 0, std::sin(rumo / 2)}; pos = p + r.z * c.cg; vel = q.m() * V3{v, 0, 0}; omg = {}; hint_ = k.s; if (na_via) sp = k.s; else { dir = k.dir; lat = l0; prev_s_ = s = k.s; } gear = 1; for (int i = 0; i < 4; i++) { wh[i].visto = false; wh[i].hint = k.s; wh[i].w = v / (i < 2 ? c.rf : c.rr); wh[i].spin += wh[i].w * dt; }
    }
    int no_box(const Track &t) const {         // 0: na pista; 1: na via dos boxes; 2: no trecho com limite de velocidade
        const Box &b = t.box; if (!b.ok()) return 0; if (t.via) return !via ? 0 : sp > b["lim0"] && sp < b["lim1"] ? 2 : 1; const double Lp = t.length(); auto d = [&](double x) { return std::fmod(x + 2 * Lp, Lp); }; const double a = b["lim0"], w = d(b["lim1"] - a), x = d(s - a), md = t.mid(s), y = md > 0 ? md : b["lat_via"] - 3.2;
        if (lat < y) return 0; return x < w ? 2 : d(s - b["s_ent"] + 90) < d(b["s_volta"] - b["s_ent"] + 90) ? 1 : 0;
    }
    void step(const Track &t, const Controls &in, double dt);   // use dt <= 0.5 ms
    double speed() const { return len(vel); }
    bool engata(int g) { if (std::fabs(dot(vel, q.m() * V3{1, 0, 0})) > (g < 0 ? 1.5 : g ? 5. : 90.) || g == gear || g < -1 || g > 1) return false; gear = g; shift_t_ = .12; toque_ = false; return true; }      // re (-1) so parado; neutro (0) a qualquer hora
    void encaixa(const Track &t) {       // posicao posta por fora (rede): acha a pista outra vez, sem depender de onde o carro estava
        double h = -1; const TrackPoint k = t.query(pos.x, pos.y, h); hint_ = prev_s_ = s = k.s; lat = k.lat; dir = k.dir; via = 0; for (Wheel &w : wh) { w.hint = k.s; w.u = w.vu = 0; w.visto = false; } push = twist = {};
    }
private:
    // Privados do passo: shift_t_ = tempo restante da troca (s); hint_/prev_s_
    // = s da pista (m) para consulta e cronometro; dist_ = distancia da volta
    // (m); up_/dn_ = botoes de marcha do passo anterior (detectar a borda);
    // pendente_/pendente_ativo_ = marcha a caminho na troca manual (o cambio
    // passa pelo neutro); gust_[4] = redemoinhos do vacuo (adimensionais);
    // rng_ = estado do gerador dessas rajadas (deterministico por carro).
    double shift_t_ = 0, hint_ = -1, prev_s_ = 0, dist_ = 0; bool up_ = false, dn_ = false; int pendente_ = 0; bool pendente_ativo_ = false, parte_neutro_ = false, sobe_troca_ = false; double esperou_ = 0;   // marcha a caminho na troca manual (neutro no meio)
    double engine(double rpm, double thr) const;
    double gust_[4] = {0, 0, 0, 0}; unsigned rng_ = 2463534242u;      // frente/tras e lado: redemoinhos pequenos (1,5 m) e grandes (12 m)
};
// Giro que decide a troca. No cambio em H o motor fica solto com a embreagem no fundo e o giro dele sobe ou cai a toa: vale o que as rodas pedem, senao vem outra troca logo atras e estoura o cambio.
inline double giro_troca(const Car &c) { return c.c.cambio == 1 && c.gear > 0 ? c.giro_tracao() * c.c.gear[c.gear - 1] * 60 / (2 * 3.14159265) : c.rpm; }
inline bool want_down(const Car &c) { return want_down(c.c, giro_troca(c), c.gear); }
