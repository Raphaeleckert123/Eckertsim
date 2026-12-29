#pragma once
// Sigma P1 G5 em especificacao P2, no 12 de Jindra Kraucher (Taruma, 2023): quatro cilindros turbo (Audi 1.9, Raphael 2026-12-28; o V8 e o Sigma P1 do Endurance Brasil), cambio Ricardo de 6 marchas, tracao traseira.
// Medidos em foto: entre-eixos, bitolas e raio dos pneus. Peso, potencia, carga e arrasto nao foram publicados e sao estimados (E), calibrados pelos tempos de Taruma em 2023 (1:00,854 na classificacao; prova entre 1:03 e 1:06). docs/sigma_medidas.md
// Tem ABS e controle de tracao (Raphael, 2026-12-28); a intensidade e (E).
inline void motor_audi19(CarSpec &c) { c.cyl = 4; c.power = 283e3; c.torque_max = 400; c.rpm_max = 7900; c.rpm_idle = 1600; c.ie = .09; }        // Audi 1.9 turbo preparado pela Overboost, como dizem as fontes de 2023; potencia, torque e giro (E)
inline CarSpec sigma_spec() {
    CarSpec c = mc40_spec(); motor_audi19(c);                    // para trocar de motor, troque so esta chamada
    c.mass = 960; c.front = .44; c.wheelbase = 2.88; c.track_f = 1.67; c.track_r = 1.686; c.cg = .31; c.ixx = 190; c.iyy = 1120; c.izz = 1240;
    c.rf = .302; c.rr = .303; c.mu_f = 17; c.mu_r = 19; c.kf = 135e3; c.kr = 150e3; c.cf = 6800; c.cr = 7200; c.arb_f = 70e3; c.arb_r = 20e3; c.iw_f = .85; c.iw_r = 1.0;
    c.mu = 1.55; c.fz0 = 3300; c.cla = 3.3; c.cda = 1.25; c.uso = .77; c.freia = .74; c.traciona = .62; c.aero_front = .41; c.q_ref = 1600; c.abs = .8; c.tc = .7; c.som = SOM_SIGMA; c.ffb_ref = 45; c.ffb_assist = .35; c.tanque = 80;
    const double kmh[6] = {100, 131, 161, 191, 221, 254};
    for (int i = 0; i < 6; i++) c.gear[i] = c.rpm_max * 2 * 3.14159265 / 60 * c.rr / (kmh[i] / 3.6);
    c.brake = 8200; c.brake_front = .58;
    c.t_bom = 95; c.janela = 16; c.queda = 40; c.esquenta = 0.9; c.gasta = 0.8;   // calor e desgaste da 0.5.5 (E)
    return c;
}
