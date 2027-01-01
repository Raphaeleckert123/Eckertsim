// GUIA DE LEITURA -- Aldee 118 (ficha fisica; base: mc40_spec, sobrescreve o que esta abaixo)
// Simula: o carro pela ficha (massa, geometria, suspensao, aero, motor, marchas, pneu); nao simula modelo 3D nem som
//   (som e so a etiqueta SOM_ALDEE). Alvo de calibracao e fonte de cada numero estao nos comentarios logo abaixo.
// Unidades da ficha (CarSpec): massa kg, fracoes 0 a 1, comprimentos m, inercia kg.m2, molas/barras N/m,
//   amortecedores N.s/m, mu adimensional, fz0 N, cla/cda m2, potencia W, torque Nm, giro rpm, tanque L,
//   marchas calculadas da velocidade no corte; t_bom/janela do pneu em C, esquenta/gasta sao multiplicadores.
// Onde mexer: um parametro por vez e recalibrar a volta; o que nao e sobrescrito aqui vem da base indicada.
// Correcao 2026-12-29: a linha do c.mu tinha // no meio e engolia fz0/cla/cda/abs/tc/freio (valiam os da base);
//   descomentado e recalibrado contra a regua real (comentario de calibracao abaixo).
// Teto: quase tudo (E); sem ABS e sem controle de tracao.
#pragma once
// Aldee 118, cupe com motor central traseiro e asa grande: Honda K20 aspirado (uma fonte diz K24), sequencial Hewland. Entre-eixos de 2.350 mm publicado para o cupe da Aldee; o resto e estimado (E). docs/carros_tripo.md
// Sem ABS e sem controle de tracao (Raphael, 2026-12-28).
// Calibracao 2026-12-29 (cronometragem): alvo Taruma corrida ~1:06,5, junto do MC40 (real 1:06,510, rival direto). mu 1,40->1,34, cla 2,3->1,50, ultima 245->232 km/h (E). Potencia nao sobe agora: so se a reta ficar curta demais contra o MC40 depois do corte de grip/aero, um parametro por vez.
// Recalibracao 2026-12-29 (noite, apos descomentar a linha do mu): metodo = delta contra o MC40 no mesmo piloto do carros_novos_test (pace 0,92, Taruma; MC40 70,48 ali e 1:07,13 real, intocado). Com o pretendido (mu 1,341/cla 1,50/cda 1,20/freio 5800) a volta era 74,50, 4,02 s atras do MC40 contra 0,63 s a frente no real, e a reta curta (188 contra 192 km/h do MC40): a condicao para subir a potencia se cumpriu. Ajustes (E): potencia 176->202 kW e torque 220->250 Nm (K20 preparado, sem fonte publica), cla 1,50->2,00 (a asa grande da ficha) e mu 1,341->1,45 (slick): volta 69,85 no teste (delta -0,63), reta 197 km/h. fz0/cda/freio pretendidos mantidos.
inline CarSpec aldee118_spec() {
    CarSpec c = mc40_spec(); c.sil = &silhueta("aldee118"); c.mass = 760; c.front = .42; c.wheelbase = 2.35; c.track_f = 1.476; c.track_r = 1.534; c.cg = .37; c.ixx = 170; c.iyy = 730; c.izz = 830;
    c.rf = .276; c.rr = .286; c.larg_f = .24; c.larg_r = .26; c.perfil_f = .40; c.perfil_r = .38;   c.kf = 80e3; c.kr = 95e3; c.cf = 4700; c.cr = 5400; c.arb_f = 32e3; c.arb_r = 14e3; c.iw_f = .75; c.iw_r = .95;
    c.mu = 1.45; c.fz0 = 2600; c.cla = 2.00; c.cda = 1.20; c.abs = 0; c.tc = 0; c.brake = 5800; c.brake_front = .57;   // mu/cla recalibrados 2026-12-29 (acima); resto era o pretendido engolido pelo //
    c.som = SOM_ALDEE; c.power = 202e3; c.torque_max = 250; c.rpm_max = 8200; c.rpm_idle = 1400; c.tanque = 60; c.pneu_rua = 1; c.ffb_assist = .1;      // Honda K20 aspirado (a 0.6.1 usava um motor generico de 190 kW); potencia e torque (E)
    const double kmh[6] = {85, 115, 148, 182, 215, 232};
    for (int i = 0; i < 6; i++) c.gear[i] = c.rpm_max * 2 * 3.14159265 / 60 * c.rr / (kmh[i] / 3.6);
    c.t_bom = 90; c.janela = 14; c.queda = 35; c.esquenta = 0.9; c.gasta = 0.8;   // (E)
    return c;
}
