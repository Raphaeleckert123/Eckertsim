// Dinamica do carro: chassi 6 graus de liberdade, 4 massas nao suspensas, pneus com
// escorregamento combinado e relaxacao, aero, V6 turbo com hibrido, cambio de 6 marchas, eixo travado.
#pragma once
#include "track.h"
#include "vec.h"
enum { FL, FR, RL, RR };

// Valores marcados (E) sao ESTIMATIVAS de engenharia, nao dados oficiais da Dallara/IndyCar.
struct CarSpec {
    double ffb_ref = 45;      // torque na coluna que vale 100% da base no FFB (Nm): 99,9% de uma volta fica abaixo dele (torque_test)
    double margem = 1.3;       // do centro do carro ate a borda que o piloto automatico respeita no misto (m); menor = ataca a zebra
    double mass = 900;                       // manual IR-18 da iRacing: com piloto e fluidos
    double mu_f = 18, mu_r = 21;             // (E) massa nao suspensa por roda
    double wheelbase = 3.05, front = 0.466;  // manual: 3023-3073 mm, 46,6% na frente
    double track_f = 1.72, track_r = 1.64, cg = 0.29;            // (E)
    double ixx = 110, iyy = 900, izz = 980;                      // (E)
    double rf = 0.325, rr = 0.352, stagger = 0.0035;             // (E) raio; RR maior ajuda a virar
    double kf = 260e3, kr = 230e3, cf = 7500, cr = 7500;         // (E) na roda, acerto rigido de superspeedway
    double arb_f = 120e3, arb_r = 40e3;                          // (E)
    double kt = 290e3, ct = 700;                                 // (E) pneu vertical
    double mu = 1.72, load_sens = 0.13, fz0 = 4500;              // (E)
    double peak_a = 0.072, peak_k = 0.065, relax_y = 0.30, relax_x = 0.12;  // (E)
    double cda = 0.63, cla = 1.40, aero_front = 0.445, rho = 1.17;          // (E) kit de superspeedway
    double power = 485e3, hybrid = 45e3;     // (E) pico no virabrequim; hibrido ~60 cv (Honda)
    double torque_max = 410;                 // manual: 410 Nm; limite de 12000 rpm
    double rpm_max = 12000, rpm_idle = 3500, ie = 0.055, eff = 0.93;
    double gear[6] = {10.5, 7.6, 5.8, 4.31, 4.244, 4.18};         // (E) relacao total de oval: 4a, 5a e 6a proximas, para escolher nas curvas
    double down_at = .962;                    // reduz se a marcha de baixo ficar abaixo desta fracao do giro maximo
    double brake = 7800, brake_front = 0.562;                    // (E) Nm totais
    double sujo_f = .6, sujo_r = .45;      // quanto o ar do carro da frente tira da carga das asas (E); o vacuo que puxa na reta e outra conta
    double abs = 0, tc = 0;                                      // eletronica de fabrica, 0 a 1
    double steer_ratio = 11.0, steer_lock = 3.4;                 // (E) rad no volante, por lado
    double raio_scrub = .010, caster = .12;                      // (E) m, rad: freada, tracao e carga de cada roda dianteira puxam o volante
    double trail_mech = 0.018, trail_pneu = 0.028;               // (E) m
    bool spool = true; double lsd_pre = 90, lsd_k = 0.35;       // (E) autoblocante quando nao ha eixo travado
    double iw_f = 0.95, iw_r = 1.35;                             // (E)
    double cautela = .95, aperta = 0, teme = 2.2;      // pilotos da IA em misto e rua: ritmo da primeira volta; quanto forcam a mais com pneu quente; quanto descontam da curva pelo ar sujo do carro da frente (E, medido com ritmo_test)
    double uso = .775, freia = .72, traciona = .6, rua = 1;      // rua: quanto disso ainda usa com muro colado na pista; (E) fracao da aderencia que o piloto automatico usa na curva, na freada e na saida
    double cam_f = 0, cam_r = 0, conv_f = 0, conv_r = 0, alt_f = 0, alt_r = 0, psi_f = 1, psi_r = 1;     // acerto: cambagem e convergencia (rad), altura (m) e pressao (fracao), tudo relativo ao carro de fabrica
    double tanque = 70, queima = 1.19e-7;       // litros (18,5 galoes); litros por joule no virabrequim: ~32 voltas de Indianapolis por tanque (E)
    int cyl = 6;
    double t_bom = 100, janela = 22, queda = 60, esquenta = 1, gasta = 1, q_ref = 5800, dobra = 1;      // temperatura de trabalho do pneu e folga em volta dela (C); quanto menor a queda, mais rapido ele perde aderencia fora da faixa; calor gerado; ritmo de desgaste; pressao do ar em que cla e cda foram calibrados; 0 = asas rigidas (E)
    double jack = 0;                         // weight jacker: avanco do macaco hidraulico na mola traseira direita (m); oval, curso de meia polegada
};
inline CarSpec short_spec() {       // oval curto: asa de misto com menos arrasto, eixo travado e pneu direito maior (E)
    CarSpec c; c.sujo_f = 1.15; c.sujo_r = .8; c.down_at = .93; c.cla = 3.55; c.cda = .98; c.aero_front = .425; c.power = 505e3; c.stagger = .0055; c.kf = 230e3; c.kr = 190e3; c.brake = 10500;
    const double mph[6] = {82, 112, 140, 166, 178, 190};
    for (int i = 0; i < 6; i++) c.gear[i] = 12000 * 2 * 3.14159265 / 60 * c.rr / (mph[i] * .44704);
    return c;
}
inline CarSpec road_spec() {        // acerto de circuito misto
    CarSpec c; c.sujo_f = 1.15; c.sujo_r = .8; c.down_at = .90; c.cla = 4.0; c.cda = 1.08; c.aero_front = .4117;                  // equilibrio e razao 3,705:1 do manual; area (E)
    const double mph[6] = {89.5, 108.2, 128.5, 150.3, 172, 196};                 // 1a a 4a do manual; 5a e 6a (E)
    for (int i = 0; i < 6; i++) c.gear[i] = 12000 * 2 * 3.14159265 / 60 * c.rr / (mph[i] * .44704);
    c.brake = 13500; c.stagger = 0; c.spool = false; c.power = 522e3; c.kf = 190e3; c.kr = 150e3; c.arb_f = 90e3; c.arb_r = 30e3;
    c.cautela = .92; c.aperta = .01; c.teme = 1;
    c.mu = 1.93; c.uso = .87; c.freia = .82; c.traciona = .72; c.q_ref = 1800; c.gasta = 3.6; c.t_bom = 80;      // pneu de misto e rua, mais macio que o de oval; calibrado pelo ritmo real de St. Petersburg (E)
    return c;
}
// MC Tubarao MC40 #5: chassi tubular Metalmoro MR18, carenagem de GT40, Honda K20 turbo (~300 cv, E), Sadev ST90 6 marchas, tracao traseira.
// Potencia e cambio publicados pela equipe/imprensa; todo o resto e estimado (E) e calibrado pela onboard do proprio MC40 em Taruma (2023, 1:07,133, data/mc40_volta_real.csv): com 280 cv o piloto automatico vira 1:07,13. Pneu: ritmo de prova de 1:08 e estavel; volta de 1:05 passa de 100 C e nao se sustenta (pedido de quem conhece o carro). Nao usar os videos do GT40 P2, que e outro carro (motor Audi 20v turbo).
inline CarSpec mc40_spec() {
    CarSpec c; c.sujo_f = 1.15; c.sujo_r = .8; c.margem = .4; c.down_at = .90; c.mass = 820; c.front = .44; c.wheelbase = 2.50; c.track_f = 1.62; c.track_r = 1.62; c.cg = .38; c.ixx = 190; c.iyy = 820; c.izz = 940;
    c.rf = .315; c.rr = .33; c.stagger = 0; c.kf = 85e3; c.kr = 95e3; c.cf = 5200; c.cr = 5600; c.arb_f = 38e3; c.arb_r = 18e3; c.kt = 260e3; c.ct = 600;
    c.mu = 1.43; c.fz0 = 2900; c.peak_a = .10; c.peak_k = .09; c.cda = 1.48; c.uso = .86; c.freia = .78; c.traciona = .70; c.rua = .90; c.raio_scrub = .020;      // limite perto de 1:05 em Taruma; docs/mc40_medidas.md
    c.ffb_ref = 20; c.cla = 2.30; c.aero_front = .42;
    c.cyl = 4; c.power = 221e3; c.hybrid = 0; c.q_ref = 1200; c.dobra = .5; c.tanque = 60; c.queima = 9.3e-8; c.t_bom = 86; c.janela = 7; c.queda = 15; c.esquenta = 1.9; c.gasta = 2.5; c.torque_max = 285; c.rpm_max = 7900; c.rpm_idle = 1800; c.ie = .09; c.eff = .90;
    // giro maximo medido na onboard do MC50 (mesmo motor): trocas entre 7.600 e 7.800
    const double kmh[6] = {88, 117, 146, 174, 203, 236};
    for (int i = 0; i < 6; i++) c.gear[i] = c.rpm_max * 2 * 3.14159265 / 60 * c.rr / (kmh[i] / 3.6);
    c.abs = .8; c.tc = .7;                                       // o MC40 tem ABS e controle de tracao de serie (usuario); intensidade (E)
    c.brake = 6800; c.brake_front = .60; c.steer_ratio = 13; c.steer_lock = 5.2; c.spool = false; c.lsd_pre = 60; c.lsd_k = .30; c.iw_f = .9; c.iw_r = 1.1;
    return c;
}
// Metalmoro MRX aberto, carro 28 de 2009: motor Audi 1.8 turbo, tracao traseira. Publicados: 550 kg sem piloto e 380 a 400 cv (lancamento, com o VW 2.0 turbo), sequencial de 6 marchas (Hewland, MRX de cliente).
// Medidos em foto: entre-eixos, bitolas e raio dos pneus. Todo o resto e estimado (E); aderencia, asa e arrasto calibrados por um tempo so, 57,8 s em Taruma, lido numa foto. docs/mrx_medidas.md
inline CarSpec mrx_spec() {
    CarSpec c = mc40_spec(); c.mass = 680; c.front = .42; c.wheelbase = 2.76; c.track_f = 1.53; c.track_r = 1.47; c.cg = .30; c.ixx = 120; c.iyy = 720; c.izz = 800;
    c.rf = .250; c.rr = .253; c.mu_f = 15; c.mu_r = 17; c.kf = 105e3; c.kr = 120e3; c.cf = 5000; c.cr = 5400; c.arb_f = 45e3; c.arb_r = 20e3; c.iw_f = .6; c.iw_r = .75;
    c.mu = 1.50; c.fz0 = 2400; c.cla = 3.1; c.cda = 1.30; c.uso = .78; c.freia = .74; c.traciona = .70; c.aero_front = .40; c.q_ref = 1600; c.abs = 0; c.tc = 0;
    c.power = 280e3; c.torque_max = 390; c.rpm_max = 7600; c.rpm_idle = 1600; c.tanque = 92;
    const double kmh[6] = {95, 126, 158, 191, 224, 262};
    for (int i = 0; i < 6; i++) c.gear[i] = c.rpm_max * 2 * 3.14159265 / 60 * c.rr / (kmh[i] / 3.6);
    c.brake = 6000; c.brake_front = .57;
    return c;
}
// Sigma P1 G5 em especificacao P2, no 12 de Jindra Kraucher (Taruma, 2023): quatro cilindros turbo (Audi 1.9), cambio Ricardo de 6 marchas, tracao traseira.
// Medidos em foto: entre-eixos, bitolas e raio dos pneus. Peso, potencia, carga e arrasto nao foram publicados e sao estimados (E), calibrados pelos tempos de Taruma em 2023 (1:00,854 na classificacao; prova entre 1:03 e 1:06). docs/sigma_medidas.md
inline void motor_audi19(CarSpec &c) { c.cyl = 4; c.power = 283e3; c.torque_max = 400; c.rpm_max = 7900; c.rpm_idle = 1600; c.ie = .09; }        // Audi 1.9 turbo preparado pela Overboost, como dizem as fontes de 2023; potencia, torque e giro (E)
inline CarSpec sigma_spec() {
    CarSpec c = mc40_spec(); motor_audi19(c);                    // para trocar de motor, troque so esta chamada
    c.mass = 960; c.front = .44; c.wheelbase = 2.88; c.track_f = 1.67; c.track_r = 1.686; c.cg = .31; c.ixx = 190; c.iyy = 1120; c.izz = 1240;
    c.rf = .302; c.rr = .303; c.mu_f = 17; c.mu_r = 19; c.kf = 135e3; c.kr = 150e3; c.cf = 6800; c.cr = 7200; c.arb_f = 70e3; c.arb_r = 20e3; c.iw_f = .85; c.iw_r = 1.0;
    c.mu = 1.55; c.fz0 = 3300; c.cla = 3.3; c.cda = 1.25; c.uso = .77; c.freia = .74; c.traciona = .62; c.aero_front = .41; c.q_ref = 1600; c.abs = 0; c.tc = 0; c.tanque = 80;
    const double kmh[6] = {100, 131, 161, 191, 221, 254};
    for (int i = 0; i < 6; i++) c.gear[i] = c.rpm_max * 2 * 3.14159265 / 60 * c.rr / (kmh[i] / 3.6);
    c.brake = 8200; c.brake_front = .58;
    return c;
}
// Aldee Spyder aberto, primeira geracao: motor VW AP entre eixos, tracao traseira. Sem ficha publicada: TUDO aqui e estimado (E), a partir do cupe da mesma fabrica (680 kg, entre-eixos de 2.350 mm) e das proporcoes do modelo. docs/carros_tripo.md
inline CarSpec aldee_spyder_spec() {
    CarSpec c = mrx_spec(); c.mass = 660; c.front = .42; c.wheelbase = 2.35; c.track_f = 1.49; c.track_r = 1.52; c.cg = .32; c.ixx = 130; c.iyy = 600; c.izz = 680;
    c.rf = .265; c.rr = .283; c.kf = 80e3; c.kr = 95e3; c.cf = 4400; c.cr = 5000; c.arb_f = 32e3; c.arb_r = 15e3; c.iw_f = .7; c.iw_r = .85;
    c.mu = 1.44; c.cla = 1.9; c.cda = 1.05; c.q_ref = 1400;
    c.power = 150e3; c.torque_max = 225; c.rpm_max = 7200; c.rpm_idle = 1400; c.tanque = 60;
    const double kmh[6] = {78, 108, 138, 166, 192, 218};
    for (int i = 0; i < 6; i++) c.gear[i] = c.rpm_max * 2 * 3.14159265 / 60 * c.rr / (kmh[i] / 3.6);
    return c;
}
// Metalmoro Vettore fechado: motor central, tracao traseira. Publicados: 600 kg e Ford Duratec 2.0 (temporada 2024). Todo o resto e estimado (E), inclusive o entre-eixos. docs/carros_tripo.md
inline CarSpec vettore_spec() {
    CarSpec c = mc40_spec(); c.mass = 680; c.front = .44; c.wheelbase = 2.36; c.track_f = 1.56; c.track_r = 1.655; c.cg = .35; c.ixx = 150; c.iyy = 640; c.izz = 730;
    c.rf = .305; c.rr = .315; c.kf = 78e3; c.kr = 90e3; c.cf = 4500; c.cr = 5000; c.arb_f = 32e3; c.arb_r = 15e3; c.iw_f = .8; c.iw_r = 1.;
    c.mu = 1.42; c.fz0 = 2500; c.cla = 1.6; c.cda = .95; c.abs = 0; c.tc = 0; c.brake = 5600; c.brake_front = .58;
    c.power = 132e3; c.torque_max = 210; c.rpm_max = 7000; c.rpm_idle = 1300; c.tanque = 60;
    const double kmh[6] = {74, 104, 134, 162, 190, 218};
    for (int i = 0; i < 6; i++) c.gear[i] = c.rpm_max * 2 * 3.14159265 / 60 * c.rr / (kmh[i] / 3.6);
    return c;
}
// Aldee 118, cupe com motor central traseiro e asa grande. Tudo estimado (E); so o entre-eixos de 2.350 mm e o publicado para o cupe da Aldee. docs/carros_tripo.md
inline CarSpec aldee118_spec() {
    CarSpec c = mc40_spec(); c.mass = 760; c.front = .42; c.wheelbase = 2.35; c.track_f = 1.476; c.track_r = 1.534; c.cg = .37; c.ixx = 170; c.iyy = 730; c.izz = 830;
    c.rf = .276; c.rr = .286; c.kf = 80e3; c.kr = 95e3; c.cf = 4700; c.cr = 5400; c.arb_f = 32e3; c.arb_r = 14e3; c.iw_f = .75; c.iw_r = .95;
    c.mu = 1.40; c.fz0 = 2600; c.cla = 2.3; c.cda = 1.20; c.abs = 0; c.tc = 0; c.brake = 5800; c.brake_front = .57;
    c.power = 190e3; c.torque_max = 320; c.rpm_max = 7000; c.rpm_idle = 1200; c.tanque = 60;
    const double kmh[6] = {78, 110, 142, 172, 202, 232};
    for (int i = 0; i < 6; i++) c.gear[i] = c.rpm_max * 2 * 3.14159265 / 60 * c.rr / (kmh[i] / 3.6);
    return c;
}
// Reduz quando a marcha de baixo ainda fica abaixo de 90% do giro maximo: motor sempre na faixa de potencia.
inline bool want_down(const CarSpec &c, double rpm, int gear) { return gear > 1 && rpm * c.gear[gear - 2] / c.gear[gear - 1] < c.rpm_max * c.down_at; }
inline double relacao(const CarSpec &c, int g) { return g > 0 ? c.gear[g - 1] : g < 0 ? -1.08 * c.gear[0] : 0; }        // re negativa, neutro sem ligacao
struct Controls { double steer = 0, throttle = 0, brake = 0, clutch = 0; bool up = false, down = false, boost = false; };
struct Wheel { double u = 0, vu = 0, w = 0, fz = 0, fx = 0, fy = 0, kappa = 0, tan_a = 0, slip = 0, spin = 0, hint = -1; bool grass = false, brita = false, terra = false, visto = false; double s = 0, lat = 0, outer = 0, inner = 0; };      // visto: s, lat e bordas sao do ultimo passo, na pista principal

// Ar que o carro encontra (E). def: fracao da velocidade do ar tirada pelo vacuo dos carros a frente; turb: intensidade das rajadas (fracao da velocidade). Quem preenche e a corrida.
struct Air { double def = 0, turb = 0, df[3] = {1, 1, 1}; };       // df: vacuo em cada asa (dianteira esquerda, direita, traseira) dividido pelo do meio do carro

class Car {
public:
    CarSpec c; Air air; V3 push, twist;   // push, twist: forca (mundo) e momento (carro) do contato com outros carros
    V3 pos, vel, omg, dir{1, 0, 0}; Quat q; Wheel wh[4];
    double buffet = 0, wall_gap = 99;     // rajada atual (m/s) e folga da lateral ao muro (m)
    double rpm = 3500, steer = 0, col_torque = 0, battery = 1, s = 0, lat = 0, hit = 0;
    double guina = 0;       // momento da ajuda de estabilidade (Nm); so o carro do jogador
    int gear = 1; bool toque_ = false;      // toque de acelerador na reducao
    // Danos (E): asa dianteira esquerda, direita e traseira (0 inteira, 1 arrancada); roda torta (rad); ar no pneu (1 cheio); solta: pedacos a soltar (1, 2: meia asa; 4: traseira; 8: lascas)
    double asa[3] = {0, 0, 0}, toe[4] = {0, 0, 0, 0}, pneu[4] = {1, 1, 1, 1}, danos = 1; bool furo[4] = {false, false, false, false}; unsigned solta = 0;
    // Asa traseira em pecas (E): lateral esquerda, direita e planos. ela: quanto esta dobrada agora (m); pla: torta de vez (m); queb: arrancada
    double ela[3] = {0, 0, 0}, pla[3] = {0, 0, 0}; bool queb[3] = {false, false, false};
    double fl[3] = {0, 0, 0}, vfl[3] = {0, 0, 0};       // quanto cada asa cede com o ar, em fracao da carga de referencia (1 = normal), com oscilacao propria
    // Pneu (E): temperatura da borracha e da carcaca, desgaste (1 = lona), sujeira, pressao relativa, deformacao da carcaca (vertical, lateral em m; torcao em rad)
    double tb[4], tc[4], gasto[4] = {0, 0, 0, 0}, sujo[4] = {0, 0, 0, 0}, pr[4] = {1, 1, 1, 1}, def[4][3] = {}; double plat[4] = {}, platg[4] = {};      // flat spot: fundo (m) e em que angulo da roda
    double quente_ = 1;    // aderencia que sobra no pneu mais fora da temperatura: o piloto sente e alivia
    int composto = 0;       // 0 duro (ou unico), 1 macio, 2 chuva
    bool sem_roda[4] = {false, false, false, false}; double amassado[4] = {0, 0, 0, 0};       // bico, lateral esquerda, lateral direita, traseira
    double tanque = 70, consumo = 1, desgaste = 1, tq_pneu = 0, tq_geo = 0, zebra = 0;      // tq: partes do torque no volante
    int via = 0; double sp = 0, lp = 0;                 // via = 1: esta na superficie do box; sp, lp: posicao nela
    void pneus_novos(int comp = 0, double t = 80) { composto = comp; for (int i = 0; i < 4; i++) { tb[i] = tc[i] = t; gasto[i] = sujo[i] = plat[i] = 0; pr[i] = 1; pneu[i] = 1; furo[i] = false; } }
    void conserta() { for (double &x : asa) x = 0; for (int i = 0; i < 4; i++) { toe[i] = 0; pneu[i] = 1; furo[i] = false; sem_roda[i] = false; amassado[i] = 0; } for (int i = 0; i < 3; i++) { ela[i] = pla[i] = 0; queb[i] = false; } solta = 0; }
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
    double shift_t_ = 0, hint_ = -1, prev_s_ = 0, dist_ = 0; bool up_ = false, dn_ = false;
    double engine(double rpm, double thr) const;
    double gust_[4] = {0, 0, 0, 0}; unsigned rng_ = 2463534242u;      // frente/tras e lado: redemoinhos pequenos (1,5 m) e grandes (12 m)
};
