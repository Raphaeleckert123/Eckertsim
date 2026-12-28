#pragma once
// Sigma P1 G5 Evo (Kraucher #12). Fontes: docs/contexto-claude-organizacao.md.
// Publicado: 980 kg (G5 Evo), LT 6.2 V8 450 hp mapa de corrida, sequencial 6, tanque 100 L,
// downforce 1.000 kgf a 200 km/h -> cla 5,44. (E): massa com piloto, torque, giro, entre-eixos/bitolas (AMS2).
inline CarSpec sigma_spec() {
    CarSpec c; c.mass = 1050; c.front = .44; c.wheelbase = 2.98; c.track_f = 1.71; c.track_r = 1.69; c.cg = .30;
    c.mu = 1.55; c.fz0 = 4200; c.peak_a = .085; c.peak_k = .075; c.cla = 5.44; c.cda = 1.10; c.aero_front = .44;
    c.cyl = 8; c.som = SOM_SIGMA; c.power = 336e3; c.hybrid = 0; c.torque_max = 650; c.rpm_max = 6800; c.rpm_idle = 1200; c.tanque = 100;
    c.t_bom = 95; c.janela = 16; c.queda = 40; c.esquenta = .9; c.gasta = .8; c.abs = 0; c.tc = 0;
    const double kmh[6] = {95, 135, 175, 215, 255, 295};
    for (int i = 0; i < 6; i++) c.gear[i] = c.rpm_max * 2 * 3.14159265 / 60 * c.rr / (kmh[i] / 3.6);
    return c;
}
