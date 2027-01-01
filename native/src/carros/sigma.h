// GUIA DE LEITURA -- Sigma P1 em especificacao P2 (ficha fisica; base: mc40_spec + motor_audi19)
// Simula: o carro pela ficha; nao simula modelo 3D nem som (etiqueta SOM_SIGMA). Para trocar de motor, trocar so a
//   chamada motor_audi19. Alvo de calibracao e fontes estao nos comentarios logo abaixo.
// Unidades da ficha (CarSpec): massa kg, fracoes 0 a 1, comprimentos m, inercia kg.m2, molas/barras N/m,
//   amortecedores N.s/m, mu adimensional, fz0 N, cla/cda m2, potencia W, torque Nm, giro rpm, tanque L,
//   marchas calculadas da velocidade no corte; t_bom/janela do pneu em C, esquenta/gasta sao multiplicadores.
// Onde mexer: um parametro por vez e recalibrar a volta; o que nao e sobrescrito aqui vem da base indicada.
// Correcao 2026-12-29: a linha do c.mu tinha // no meio e engolia fz0/cla/cda/uso/abs/tc/som/tanque (valiam os da
//   base); descomentado e recalibrado contra a regua real (comentario de calibracao abaixo).
// Teto: peso/potencia/carga/arrasto nao publicados, (E) calibrados pelo tempo real.
#pragma once
// Sigma P1 G5 em especificacao P2, no 12 de Jindra Kraucher (Taruma, 2023): quatro cilindros turbo (Audi 1.9, Raphael 2026-12-28; o V8 e o Sigma P1 do Endurance Brasil), cambio Ricardo de 6 marchas, tracao traseira.
// Medidos em foto: entre-eixos, bitolas e raio dos pneus. Peso, potencia, carga e arrasto nao foram publicados e sao estimados (E). docs/sigma_medidas.md
// Calibracao 2026-12-29 (relatorio de referencia real, cronometragem FastCrono jul/2026): alvo Taruma qualy 59,455 / corrida 1:00,521, reta 215-220 km/h no radar. O real ganha em curva e e contido na reta: mu 1,55->1,48, cla 3,3->3,0, ultima marcha 254->245 km/h (E). Potencia mantida como hipotese (E), calibrar pelo tempo.
// Recalibracao 2026-12-29 (noite, apos descomentar a linha do mu): metodo = delta contra o MC40 no mesmo piloto do carros_novos_test (pace 0,92, Taruma; MC40 70,48 ali e 1:07,13 real, intocado). Com o pretendido (cla 3,0/cda 1,25/abs/tc) e uso 0,77 a volta era 69,93, so 0,55 s a frente do MC40 contra 6,63 s do real, com a reta ja certa (209-212 km/h): faltava curva, nao reta. uso/freia/traciona alinhados ao piloto do MC40 (0,86/0,78/0,70, mesmo piloto de IA) e mu 1,484->1,66 (E, slick de prototipo): volta 63,81 no teste (delta -6,67), reta 214 km/h. Potencia/cda/cla pretendidos mantidos.
// Tem ABS e controle de tracao (Raphael, 2026-12-28); a intensidade e (E).
inline void motor_audi19(CarSpec &c) { c.cyl = 4; c.power = 283e3; c.torque_max = 400; c.rpm_max = 7900; c.rpm_idle = 1600; c.ie = .09; }        // Audi 1.9 turbo preparado pela Overboost, como dizem as fontes de 2023; potencia, torque e giro (E)
inline CarSpec sigma_spec() {
    CarSpec c = mc40_spec(); c.sil = &silhueta("sigma"); c.cam_fab_f = -.0524; c.cam_fab_r = -.0349; /* 3 e 2 graus negativos (E) */ motor_audi19(c);                    // para trocar de motor, troque so esta chamada
    c.mass = 960; c.front = .44; c.wheelbase = 2.88; c.track_f = 1.67; c.track_r = 1.686; c.cg = .31; c.ixx = 190; c.iyy = 1120; c.izz = 1240;
    c.rf = .302; c.rr = .303; c.larg_f = .30; c.larg_r = .32; c.perfil_f = .36; c.perfil_r = .34;   c.mu_f = 17; c.mu_r = 19; c.kf = 135e3; c.kr = 150e3; c.cf = 6800; c.cr = 7200; c.arb_f = 70e3; c.arb_r = 20e3; c.iw_f = .85; c.iw_r = 1.0;
    c.mu = 1.66; c.fz0 = 3300; c.cla = 3.0; c.cda = 1.25; c.uso = .86; c.freia = .78; c.traciona = .70; c.aero_front = .41; c.q_ref = 1600; c.abs = .8; c.tc = .7; c.som = SOM_SIGMA; c.ffb_ref = 45; c.ffb_assist = .35; c.tanque = 80;   // mu/uso recalibrados 2026-12-29 (acima); resto era o pretendido engolido pelo //
    const double kmh[6] = {100, 131, 161, 191, 221, 245};
    for (int i = 0; i < 6; i++) c.gear[i] = c.rpm_max * 2 * 3.14159265 / 60 * c.rr / (kmh[i] / 3.6);
    c.brake = 8200; c.brake_front = .58;
    c.t_bom = 95; c.janela = 16; c.queda = 40; c.esquenta = 0.9; c.gasta = 0.8;   // calor e desgaste da 0.5.5 (E)
    return c;
}
