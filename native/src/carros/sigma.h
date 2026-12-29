#pragma once
// Sigma do Gaucho (Kraucher #12): Audi 1.9 turbo 4 cilindros (Raphael, 2026-12-28; nao e V8 —
// o V8 e o Sigma P1 do Endurance Brasil/G5 Evo). Publicado: Audi 1.9 turbo Overboost, transeixo
// Ricardo 6 marchas, especificacao P2 (Motor On Line; Nivelando a Engenharia, Sigma P2 G5);
// pole 1:00.854 em Taruma na estreia. Categoria: P1 do Gaucho Endurance 2025 na
// especificacao P2 do Endurance Brasil (Nivelando, regulamento 2025); motor da familia
// 4 cilindros 20V turbo ate 2.0 admitida na P1 do Endurance Brasil 2024 (Nivelando). Potencia/torque/giro nao publicados: ~400 cv, 520 Nm e
// corte 7.200 sao (E) pelo ritmo P2. Massa/aero (E) a partir do G5 (asa P2 mais baixa, sem DRS).
inline CarSpec sigma_spec() {
    CarSpec c = mc40_spec(); c.mass = 980; c.front = .44; c.wheelbase = 2.98; c.track_f = 1.71; c.track_r = 1.69; c.cg = .30;   // base do MC40: chassi de turismo e prototipo daqui, nao o do IR-18 de oval
    c.ixx = 190; c.iyy = 1120; c.izz = 1240; c.rf = .302; c.rr = .303; c.mu_f = 17; c.mu_r = 19; c.kf = 135e3; c.kr = 150e3; c.cf = 6800; c.cr = 7200; c.arb_f = 40e3; c.arb_r = 20e3; c.iw_f = .85; c.iw_r = 1.0; c.brake = 8200; c.brake_front = .58; c.q_ref = 1600; c.margem = .7; c.uso = .77; c.ffb_ref = 45; c.freia = .74; c.traciona = .62;   // molas, rodas, inercias e freio (E)
    c.mu = 1.55; c.fz0 = 4200; c.peak_a = .085; c.peak_k = .075; c.cla = 4.20; c.cda = 1.10; c.aero_front = .41;
    c.cyl = 4; c.som = SOM_SIGMA; c.power = 295e3; c.hybrid = 0; c.torque_max = 520; c.rpm_max = 7200; c.rpm_idle = 1400; c.tanque = 100;
    c.t_bom = 95; c.janela = 16; c.queda = 40; c.esquenta = .9; c.gasta = .8;
    c.abs = .8; c.tc = .7;   // Sigma tem ABS e TC (Raphael, 2026-12-28); intensidade (E), sem dado publicado
    const double kmh[6] = {90, 128, 168, 208, 248, 285};
    for (int i = 0; i < 6; i++) c.gear[i] = c.rpm_max * 2 * 3.14159265 / 60 * c.rr / (kmh[i] / 3.6);
    c.ffb_assist = 0.35;   // assistencia de direcao (E), ajustavel; sensacao fina no volante do Raphael
    return c;
}
