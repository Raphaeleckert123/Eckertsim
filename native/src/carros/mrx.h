#pragma once
// MetalMoro MRX aspirado. Publicado (NC Racing): 660 kg vazio, Duratec 2.1, +300 hp a 7.500,
// Hewland FTR200 sequencial 6, tanque 92 L etanol. (E): massa com piloto/combustivel,
// torque e entre-eixos/bitolas (AMS2: 349 Nm, 2,65 m, 1,39/1,39), aero.
inline CarSpec mrx_spec() {
    CarSpec c; c.mass = 740; c.front = .43; c.wheelbase = 2.65; c.track_f = 1.39; c.track_r = 1.39; c.cg = .30;
    c.mu = 1.45; c.fz0 = 2700; c.peak_a = .095; c.peak_k = .085; c.cla = 2.10; c.cda = 1.02; c.aero_front = .43;
    c.cyl = 4; c.som = SOM_MRX; c.power = 224e3; c.hybrid = 0; c.torque_max = 349; c.rpm_max = 7800; c.rpm_idle = 1300; c.tanque = 92;
    c.t_bom = 92; c.janela = 15; c.queda = 38; c.esquenta = .9; c.gasta = .8; c.abs = 0; c.tc = 0; c.pneu_rua = 1;   // sem ABS e sem TC (Raphael, 2026-12-28); P4 e afins: composto de rua liberado
    const double kmh[6] = {88, 120, 155, 190, 225, 258};
    for (int i = 0; i < 6; i++) c.gear[i] = c.rpm_max * 2 * 3.14159265 / 60 * c.rr / (kmh[i] / 3.6);
    return c;
}
