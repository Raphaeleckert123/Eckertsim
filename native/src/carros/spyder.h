#pragma once
// Spyder P4 (protótipo aberto). Publicado: VW AP 2.0, 205 cv, 28,5 kgfm, pneus
// 225/540 R13 e 265/540 R13, tanque 100 L (regulamento), massa min. 685 kg sequencial (regulamento).
// (E): massa com piloto, dimensoes, aero.
inline CarSpec spyder_spec() {
    CarSpec c; c.mass = 760; c.front = .42; c.wheelbase = 2.35; c.track_f = 1.40; c.track_r = 1.42; c.cg = .30;
    c.rf = .27; c.rr = .27; c.mu = 1.36; c.fz0 = 2400; c.peak_a = .105; c.peak_k = .095; c.cla = 1.30; c.cda = .98; c.aero_front = .41;
    c.cyl = 4; c.som = SOM_SPYDER; c.power = 151e3; c.hybrid = 0; c.torque_max = 279; c.rpm_max = 7000; c.rpm_idle = 1200; c.tanque = 100;
    c.t_bom = 88; c.janela = 14; c.queda = 35; c.esquenta = .85; c.gasta = .75; c.abs = 0; c.tc = 0;
    const double kmh[6] = {78, 108, 138, 168, 196, 222};
    for (int i = 0; i < 6; i++) c.gear[i] = c.rpm_max * 2 * 3.14159265 / 60 * c.rr / (kmh[i] / 3.6);
    return c;
}
