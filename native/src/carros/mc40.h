// GUIA DE LEITURA -- MC40 (ficha fisica; base: CarSpec padrao; e a base de varios outros carros gauchos)
// Simula: o carro pela ficha (massa, geometria, suspensao, aero, motor, marchas, pneu); nao simula modelo 3D nem som
//   (som e so a etiqueta SOM_MC40). E a referencia calibrada por onboard: mexer aqui muda quem herda dele.
// Unidades da ficha (CarSpec): massa kg, fracoes 0 a 1, comprimentos m, inercia kg.m2, molas/barras N/m,
//   amortecedores N.s/m, mu adimensional, fz0 N, cla/cda m2, potencia W, torque Nm, giro rpm, tanque L,
//   marchas calculadas da velocidade no corte; t_bom/janela do pneu em C, esquenta/gasta sao multiplicadores.
// Onde mexer: um parametro por vez e recalibrar a volta; o que nao e sobrescrito aqui vem da base indicada.
// Teto: potencia/cambio publicados, resto (E) calibrado pela volta real; sem ABS e sem controle de tracao.
// Fisica do MC Tubarao MC40. Calibracao: onboard Taruma 1:07,133; docs/mc40_medidas.md.
#pragma once
// MC Tubarao MC40 #5: chassi tubular Metalmoro MR18, carenagem de GT40, Honda K20 turbo (~300 cv, E), Sadev ST90 6 marchas, tracao traseira.
// Potencia e cambio publicados pela equipe/imprensa; todo o resto e estimado (E) e calibrado pela onboard do proprio MC40 em Taruma (2023, 1:07,133, data/mc40_volta_real.csv): com 280 cv o piloto automatico vira 1:07,13. Pneu: ritmo de prova de 1:08 e estavel; volta de 1:05 passa de 100 C e nao se sustenta (pedido de quem conhece o carro). Nao usar os videos do GT40 P2, que e outro carro (motor Audi 20v turbo).
inline CarSpec mc40_spec() {
    CarSpec c; c.sil = &silhueta("mc40"); c.sujo_f = 1.15; c.sujo_r = .8; c.margem = .4; c.down_at = .90; c.mass = 820; c.front = .44; c.wheelbase = 2.50; c.track_f = 1.62; c.track_r = 1.62; c.cg = .38; c.ixx = 190; c.iyy = 820; c.izz = 940;
    c.cam_fab_f = -.0436; c.cam_fab_r = -.0262;      // 2,5 e 1,5 graus negativos (E); quem deriva desta ficha herda
    c.rf = .315; c.rr = .33; c.larg_f = .28; c.larg_r = .30; c.perfil_f = .40; c.perfil_r = .38;   c.stagger = 0; c.kf = 85e3; c.kr = 95e3; c.cf = 5200; c.cr = 5600; c.arb_f = 38e3; c.arb_r = 18e3; c.kt = 260e3; c.ct = 600;
    c.mu = 1.43; c.fz0 = 2900; c.peak_a = .10; c.peak_k = .09; c.cda = 1.48; c.uso = .86; c.freia = .78; c.traciona = .70; c.rua = .90; c.raio_scrub = .020;      // limite perto de 1:05 em Taruma; docs/mc40_medidas.md
    c.ffb_ref = 22; c.cla = 2.30; c.aero_front = .40;   // leve subviracao de saida com os 4 pneus iguais (Arthur Gama)
    c.cyl = 4; c.som = SOM_MC40; c.power = 221e3; c.hybrid = 0; c.q_ref = 1200; c.dobra = .5; c.tanque = 60; c.queima = 9.3e-8; c.t_bom = 92; c.janela = 14; c.queda = 35; c.esquenta = .9; c.gasta = .8;   // pneu de prova (Arthur Gama, 2026-12-28): stint 1h40 cai 2 decimos, gasta pouco, gera pouca temperatura (pouco arrasto lateral); janela larga e queda lenta, nao pneu de qualy
    c.torque_max = 285; c.rpm_max = 7900; c.rpm_idle = 1800; c.ie = .09; c.eff = .90;
    // giro maximo medido na onboard do MC50 (mesmo motor): trocas entre 7.600 e 7.800
    const double kmh[6] = {88, 117, 146, 174, 203, 236};
    for (int i = 0; i < 6; i++) c.gear[i] = c.rpm_max * 2 * 3.14159265 / 60 * c.rr / (kmh[i] / 3.6);
    c.abs = 0; c.tc = 0;                                         // sem ABS e sem controle de tracao (Raphael, 2026-12-28)
    c.brake = 6800; c.brake_front = .60; c.steer_ratio = 13; c.steer_lock = 5.2; c.spool = false; c.lsd_pre = 60; c.lsd_k = .30; c.iw_f = .9; c.iw_r = 1.1;
    return c;
}
