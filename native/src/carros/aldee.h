#pragma once
// Aldee GT (#118), Super Turismo RS classe GT. Publicado: Honda K20 aspirado (conflito K24
// numa fonte), sequencial Hewland, massa min. 800 kg multiválvulas ate 2.100 cm3 e pneu
// aro 13 livre (regulamento ST 2019, FGA) — ficha 860 kg com piloto esta acima do minimo.
// Entre-eixos historico do cupê 2,35 m.
// (E): potencia/torque do K20, aero, dimensoes do #118.
inline CarSpec aldee_spec() {
    CarSpec c; c.mass = 860; c.front = .46; c.wheelbase = 2.35; c.track_f = 1.42; c.track_r = 1.44; c.cg = .36;
    c.mu = 1.40; c.fz0 = 2900; c.peak_a = .10; c.peak_k = .09; c.cla = 1.90; c.cda = 1.25; c.aero_front = .42;
    c.cyl = 4; c.som = SOM_ALDEE; c.power = 176e3; c.hybrid = 0; c.torque_max = 220; c.rpm_max = 8200; c.rpm_idle = 1400; c.tanque = 90;
    c.t_bom = 90; c.janela = 14; c.queda = 35; c.esquenta = .9; c.gasta = .8; c.abs = 0; c.tc = 0; c.pneu_rua = 1;   // sem ABS e sem TC (Raphael, 2026-12-28); P4: composto de rua liberado
    const double kmh[6] = {85, 115, 148, 182, 215, 245};
    for (int i = 0; i < 6; i++) c.gear[i] = c.rpm_max * 2 * 3.14159265 / 60 * c.rr / (kmh[i] / 3.6);
    c.ffb_assist = 0.1;   // assistencia de direcao (E), ajustavel; sensacao fina no volante do Raphael
    return c;
}
