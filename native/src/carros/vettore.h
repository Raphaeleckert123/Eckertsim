#pragma once
// Vettore (MetalMoro). Categoria: correu de P4 ate 2024 e foi pra GT2 do Gaucho Endurance
// em 2025 (Nivelando, regulamento 2025) — P4 so aceita 2 valvulas/cilindro e o Duratec e
// multiválvulas. Publicado: motor Ford Duratec 2.0 desde 2024; 600 kg no lancamento (sem piloto). Massa da ficha inclui piloto/combustivel (E). Todo o resto (E):
// nao ha ficha publica de massa/potencia/dimensoes; calibrar contra volta real quando houver.
// Cambio manual em H com embreagem de pedal (Raphael, 2026-12-28; tipo nao publicado, (E)).
// Nao confundir com a variante Hayabusa, sequencial de moto. Composto de rua liberado (P4).
inline CarSpec vettore_spec() {
    CarSpec c = mc40_spec(); c.mass = 720; c.front = .43; c.wheelbase = 2.45; c.track_f = 1.45; c.track_r = 1.45; c.cg = .32;   // base do MC40: chassi de turismo e prototipo daqui, nao o do IR-18 de oval
    c.ixx = 150; c.iyy = 640; c.izz = 730; c.rf = .305; c.rr = .315; c.kf = 78e3; c.kr = 90e3; c.cf = 4500; c.cr = 5000; c.arb_f = 32e3; c.arb_r = 15e3; c.iw_f = .8; c.iw_r = 1.; c.brake = 5600; c.brake_front = .58;   // molas, rodas, inercias e freio (E)
    c.mu = 1.38; c.fz0 = 2600; c.peak_a = .10; c.peak_k = .09; c.cla = 1.60; c.cda = 1.05; c.aero_front = .42;
    c.cyl = 4; c.som = SOM_VETTORE; c.power = 147e3; c.hybrid = 0; c.torque_max = 210; c.rpm_max = 7200; c.rpm_idle = 1200; c.tanque = 80;
    c.t_bom = 90; c.janela = 14; c.queda = 35; c.esquenta = .9; c.gasta = .8; c.abs = 0; c.tc = 0;
    c.down_at = .84; c.cambio = 1; c.marchas = 6; c.emb_ponto = .45; c.emb_cap = 340; c.pneu_rua = 1;   // manual H, embreagem (E)
    const double kmh[6] = {80, 110, 140, 170, 200, 228};
    for (int i = 0; i < 6; i++) c.gear[i] = c.rpm_max * 2 * 3.14159265 / 60 * c.rr / (kmh[i] / 3.6);
    c.ffb_assist = 0.15;   // assistencia de direcao (E), ajustavel; sensacao fina no volante do Raphael
    return c;
}
