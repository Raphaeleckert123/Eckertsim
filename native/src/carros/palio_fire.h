// GUIA DE LEITURA -- Palio Fire 1.0 8V, 2 portas, 2001 a 2004: carro de rua, sem preparação (ficha física)
// Simula: o Palio prata do dono, como saiu de fábrica, com um piloto e meio tanque. Unidades: as de CarSpec.
// Ficha de fábrica: 915 kg, entre-eixos 2.361 mm, 55 cv a 5.500 rpm, 8,5 kgfm a 2.500 rpm, pneu 165/70 R13, disco na frente e tambor atrás, 5 marchas, Cx 0,33, 150 km/h e 0 a 100 em 16,3 s. Docs: docs/palio_fire.md
// Medido nas fotos: bitolas. (E) = estimado: relações de marcha, aderência, centro de massa, inércias, molas, amortecedores, barras, repartição de freio e direção.
#pragma once
inline CarSpec palio_fire_spec() {
    CarSpec c = turismo_base({2.361, 1.430, 1.404, .62, .54, .653, "turismo_palio"}); c.tanque = 48; c.mass = 915 + 75 - 18;      // ficha com o tanque cheio; aqui, piloto e meio tanque
    c.power = 40.45e3; c.torque_max = 83.4; c.rpm_max = 6200; c.rpm_idle = 850; c.ie = .10; marchas_de(c, {4.273, 2.238, 1.520, 1.156, .872}, 4.357); c.emb_cap = 180; c.som = SOM_PALIO;
    c.ixx = 300; c.iyy = 1150; c.izz = 1280; c.mu_f = 30; c.mu_r = 24; c.rf = c.rr = .280; c.iw_f = c.iw_r = .62; c.larg_f = c.larg_r = .165; c.perfil_f = c.perfil_r = .70;
    c.kf = 19e3; c.kr = 17e3; c.cf = 1500; c.cr = 1350; c.arb_f = 8e3; c.arb_r = 2e3; c.kt = 175e3; c.ct = 400; c.cam_fab_f = -.0087; c.cam_fab_r = -.0087;      // mola de rua: o carro inclina na curva
    c.mu = .95; c.peak_a = .135; c.peak_k = .12; c.relax_y = .50; c.relax_x = .20; c.amort_pneu = .008; c.cla = .004; c.brake = 3000; c.brake_front = .80; c.steer_ratio = 17.5; c.steer_lock = 8.8; c.t_bom = 50; c.janela = 45; c.queda = 60; c.gasta = .4; c.cautela = .92; return c;
}
