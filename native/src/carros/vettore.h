#pragma once
// Metalmoro Vettore fechado: motor central, tracao traseira. Publicados: 600 kg e Ford Duratec 2.0 (temporada 2024). Todo o resto e estimado (E), inclusive o entre-eixos. docs/carros_tripo.md
// Correu na P4 ate 2024 e foi para a GT2 do Gaucho de Endurance em 2025. Sem ABS e sem controle de tracao.
// Calibracao 2026-12-29 (cronometragem FastCrono jul/2026): alvo Taruma quali ~1:12,1 / corrida ~1:13,0 (real 1:12,100 / 1:12,954), ~5,8 s atras do MC40; era o mais fora da regua. cla 1,6->1,05, mu 1,42->1,29, ultima 218->214 km/h (E). Potencia 132 kW ja era a sugerida (E, ate haver ficha).
inline CarSpec vettore_spec() {
    CarSpec c = mc40_spec(); c.mass = 680; c.front = .44; c.wheelbase = 2.36; c.track_f = 1.56; c.track_r = 1.655; c.cg = .35; c.ixx = 150; c.iyy = 640; c.izz = 730;
    c.rf = .305; c.rr = .315; c.larg_f = .225; c.larg_r = .245; c.perfil_f = .45; c.perfil_r = .42;   c.kf = 78e3; c.kr = 90e3; c.cf = 4500; c.cr = 5000; c.arb_f = 32e3; c.arb_r = 15e3; c.iw_f = .8; c.iw_r = 1.;
    c.mu = 1.29; c.fz0 = 2500; c.cla = 1.05; c.cda = .95; c.abs = 0; c.tc = 0; c.som = SOM_VETTORE; c.brake = 5600; c.brake_front = .58;
    c.power = 132e3; c.torque_max = 210; c.rpm_max = 7000; c.rpm_idle = 1300; c.tanque = 60;
    const double kmh[6] = {74, 104, 134, 162, 190, 214};
    for (int i = 0; i < 6; i++) c.gear[i] = c.rpm_max * 2 * 3.14159265 / 60 * c.rr / (kmh[i] / 3.6);
    c.down_at = .84; c.cambio = 1; c.marchas = 6; c.emb_ponto = .45; c.emb_cap = 340; c.pneu_rua = 1; c.ffb_assist = .15;      // cambio em H com embreagem de pedal (Raphael, 2026-12-28; o tipo nao e publicado, (E))
    c.t_bom = 90; c.janela = 14; c.queda = 35; c.esquenta = 0.9; c.gasta = 0.8;   // (E)
    return c;
}
