#pragma once
// Spyder P4 (protótipo aberto). Publicado: VW AP 2.0, 205 cv, 28,5 kgfm, pneus
// 225/540 R13 e 265/540 R13, tanque 100 L (regulamento). Regulamento da Super
// Turismo (Nivelando a Engenharia, temporada 2022): Aldee Spyder 4 cil. 8V ate
// 2.150 cm3 com cambio H de 5 marchas (min. 650 kg) ou sequencial de 5 (685 kg).
// Categoria confere com a P4 do Gaucho Endurance 2025 (Nivelando): prototipo 2 valvulas/
// cilindro. Esta ficha e a manual em H de 5 marchas com embreagem de pedal (Raphael,
// 2026-12-28). (E): massa com piloto, dimensoes, aero, relacoes. Rua liberado.
inline CarSpec spyder_spec() {
    CarSpec c = mc40_spec(); c.mass = 760; c.front = .42; c.wheelbase = 2.35; c.track_f = 1.40; c.track_r = 1.42; c.cg = .30;   // base do MC40: chassi de turismo e prototipo daqui, nao o do IR-18 de oval
    c.ixx = 130; c.iyy = 600; c.izz = 680; c.mu_f = 15; c.mu_r = 17; c.kf = 80e3; c.kr = 95e3; c.cf = 4400; c.cr = 5000; c.arb_f = 32e3; c.arb_r = 15e3; c.iw_f = .7; c.iw_r = .85; c.brake = 5600; c.brake_front = .57; c.q_ref = 1400;   // molas, rodas, inercias e freio (E)
    c.rf = .27; c.rr = .27; c.mu = 1.36; c.fz0 = 2400; c.peak_a = .105; c.peak_k = .095; c.cla = 1.30; c.cda = .98; c.aero_front = .41;
    c.cyl = 4; c.som = SOM_SPYDER; c.power = 151e3; c.hybrid = 0; c.torque_max = 279; c.rpm_max = 7000; c.rpm_idle = 1200; c.tanque = 100;
    c.t_bom = 88; c.janela = 14; c.queda = 35; c.esquenta = .85; c.gasta = .75; c.abs = 0; c.tc = 0;   // sem ABS e sem TC (Raphael, 2026-12-28)
    c.down_at = .84; c.cambio = 1; c.marchas = 5; c.emb_ponto = .45; c.emb_cap = 430; c.pneu_rua = 1;   // manual H de 5, embreagem (E)
    const double kmh[5] = {78, 112, 146, 182, 222};   // 5 marchas do regulamento, relacoes (E)
    for (int i = 0; i < 5; i++) c.gear[i] = c.rpm_max * 2 * 3.14159265 / 60 * c.rr / (kmh[i] / 3.6);
    c.ffb_assist = 0.15;   // assistencia de direcao (E), ajustavel; sensacao fina no volante do Raphael
    return c;
}
