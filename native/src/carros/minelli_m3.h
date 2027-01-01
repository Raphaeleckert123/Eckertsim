// GUIA DE LEITURA -- Minelli M3, monoposto da Formula 1.6 gaucha (ficha fisica; base: mrx_spec, sobrescreve o que esta abaixo)
// Simula: o carro pela ficha, com cambio de Del Rey em H e embreagem de pedal, diferencial aberto; nao simula modelo 3D nem som (etiqueta SOM_MINELLI).
// Unidades da ficha (CarSpec): massa kg, fracoes 0 a 1, comprimentos m, inercia kg.m2, molas/barras N/m,
//   amortecedores N.s/m, mu adimensional, fz0 N, cla/cda m2, potencia W, torque Nm, giro rpm, tanque L; marchas: relacao total.
// Publicado: 580 kg com piloto (regra 2013/14), AP 1.6 de 1.596 cm3 com uns 150 cv, cambio Del Rey sem a 1a (2a 2,05, 3a 1,33, 4a 0,97, 5a 0,86) com diferencial 4,125 e sem autoblocante (regulamento FGA 2017),
//   pneus 19,5x7x13 e 21x8x13, tanque de 28 L, push rod com um amortecedor so na frente (Minelli Racing, 2012).
// Medido em foto: entre-eixos 2,49 m (+-0,08) e bitolas 1,47 m. Todo o resto e estimado (E). docs/minelli_m3.md
// Sem tempo de volta de referencia: mu, asa e arrasto sao palpite, calibrar um parametro por vez quando houver.
#pragma once
inline CarSpec minelli_m3_spec() {
    CarSpec c = mrx_spec(); c.sil = &silhueta("minelli_m3"); c.mass = 580; c.front = .40; c.wheelbase = 2.49; c.track_f = 1.47; c.track_r = 1.47; c.cg = .29; c.ixx = 62; c.iyy = 430; c.izz = 470;
    c.rf = .2475; c.rr = .2665; c.larg_f = .178; c.larg_r = .203; c.perfil_f = .46; c.perfil_r = .50; c.mu_f = 13; c.mu_r = 16; c.kf = 62e3; c.kr = 76e3; c.cf = 3300; c.cr = 4000; c.arb_f = 24e3; c.arb_r = 8e3; c.iw_f = .42; c.iw_r = .55;
    c.mu = 1.40; c.fz0 = 1600; c.cla = 1.15; c.cda = .78; c.aero_front = .38; c.q_ref = 1400; c.sujo_f = .35; c.sujo_r = .25; c.teme = 1.3; /* formula de base, asa pequena: perde pouco no ar sujo (E) */ c.uso = .84; c.freia = .76; c.traciona = .68;
    c.cam_fab_f = -.0524; c.cam_fab_r = -.0349;      // 3 e 2 graus negativos (E, tipico de formula leve)
    c.pneu_rua = 2;      // composto 3 = radial, a outra categoria da Formula RS
    c.som = SOM_MINELLI; c.power = 110e3; c.torque_max = 172; c.rpm_max = 7000; c.rpm_idle = 1100; c.tanque = 28;      // torque e corte (E)
    c.brake = 3900; c.brake_front = .55; c.spool = false; c.lsd_pre = 0; c.lsd_k = 0;
    c.down_at = .80; c.cambio = 1; c.marchas = 4; c.emb_ponto = .45; c.emb_cap = 300; c.steer_ratio = 12;
    const double cx[4] = {2.05, 1.33, .97, .86}; for (int i = 0; i < 6; i++) c.gear[i] = 4.125 * cx[i < 4 ? i : 3];
    c.t_bom = 85; c.janela = 15; c.queda = 36; c.esquenta = 1.; c.gasta = .7;   // slick estreito em carro leve (E)
    return c;
}
