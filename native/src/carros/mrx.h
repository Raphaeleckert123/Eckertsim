// GUIA DE LEITURA -- MRX e MRX P3 (fichas fisicas; mrx parte de mc40_spec, mrx_p3 parte de mrx_spec)
// Simula: dois carros do mesmo chassi pela ficha; nao simula modelo 3D nem som (etiquetas SOM_MRX_TURBO/SOM_MRX).
//   Alvos de calibracao e fontes estao nos comentarios de cada funcao, logo abaixo.
// Unidades da ficha (CarSpec): massa kg, fracoes 0 a 1, comprimentos m, inercia kg.m2, molas/barras N/m,
//   amortecedores N.s/m, mu adimensional, fz0 N, cla/cda m2, potencia W, torque Nm, giro rpm, tanque L,
//   marchas calculadas da velocidade no corte; t_bom/janela do pneu em C, esquenta/gasta sao multiplicadores.
// Onde mexer: um parametro por vez e recalibrar a volta; o que nao e sobrescrito aqui vem da base indicada.
// Correcao 2026-12-29: a linha do c.mu do mrx_p3 tinha // no meio e engolia cla/cda (valiam os do mrx turbo);
//   descomentado e recalibrado contra a regua real (comentario de calibracao do mrx_p3 abaixo).
// Teto: aderencia/asa/arrasto calibrados por poucos tempos reais; resto (E).
#pragma once
// Metalmoro MRX aberto. Dois carros sobre o mesmo chassi e o mesmo modelo 3D.
// mrx: carro 28 de 2009, motor Audi 1.8 turbo. Publicados: 550 kg sem piloto e 380 a 400 cv (lancamento, com o VW 2.0 turbo), sequencial de 6 marchas (Hewland, MRX de cliente).
// Medidos em foto: entre-eixos, bitolas e raio dos pneus. Todo o resto e estimado (E); aderencia, asa e arrasto calibrados por um tempo so, 57,8 s em Taruma, lido numa foto. docs/mrx_medidas.md
inline CarSpec mrx_spec() {
    CarSpec c = mc40_spec(); c.sil = &silhueta("mrx"); c.cam_fab_f = -.0524; c.cam_fab_r = -.0349; /* 3 e 2 graus negativos (E) */ c.mass = 680; c.front = .42; c.wheelbase = 2.76; c.track_f = 1.53; c.track_r = 1.47; c.cg = .30; c.ixx = 120; c.iyy = 720; c.izz = 800;
    c.rf = .250; c.rr = .253; c.larg_f = .24; c.larg_r = .26; c.perfil_f = .38; c.perfil_r = .36;   c.mu_f = 15; c.mu_r = 17; c.kf = 105e3; c.kr = 120e3; c.cf = 5000; c.cr = 5400; c.arb_f = 45e3; c.arb_r = 20e3; c.iw_f = .6; c.iw_r = .75;
    c.mu = 1.502; c.fz0 = 2400; c.cla = 3.1; c.cda = 1.30; c.uso = .78; c.freia = .74; c.traciona = .70; c.aero_front = .40; c.q_ref = 1600; c.abs = 0; c.tc = 0; c.som = SOM_MRX_TURBO;      // motor Audi 1.8 turbo, com som proprio
    c.power = 280e3; c.torque_max = 390; c.rpm_max = 7600; c.rpm_idle = 1600; c.tanque = 92;
    const double kmh[6] = {95, 126, 158, 191, 224, 262};
    for (int i = 0; i < 6; i++) c.gear[i] = c.rpm_max * 2 * 3.14159265 / 60 * c.rr / (kmh[i] / 3.6);
    c.brake = 6000; c.brake_front = .57;
    c.t_bom = 92; c.janela = 15; c.queda = 38; c.esquenta = 0.9; c.gasta = 0.8;   // slick de prova; calor e desgaste da 0.5.5 (E)
    return c;
}
// mrx_p3: o aspirado da P3 do Gaucho de Endurance (Raphael, 2026-12-28: "na p3 mesmo, motor aspirado").
// Publicado (NC Racing): 660 kg vazio, Ford Duratec 2.1, mais de 300 hp a 7.500, Hewland FTR200 sequencial de 6, tanque 92 L. Torque, relacoes e o resto (E). Anda de slick: composto de rua e da P4.
// Calibracao 2026-12-29 (cronometragem FastCrono): alvo Taruma quali ~1:05,0 / corrida ~1:05,8 (real 1:04,497-1:06,856 quali, 1:05,238-1:06,111 corrida), so 1-2 s a frente do MC40. Nao herda mais mu/cla/cda do MRX turbo: mu 1,40, cla 1,70, cda 1,12, ultima 258->242 km/h (E). Massa/potencia mantidas.
// Recalibracao 2026-12-29 (noite, apos descomentar cla/cda): metodo = delta contra o MC40 no mesmo piloto do carros_novos_test (pace 0,92, Taruma; MC40 70,48 ali e 1:07,13 real, intocado). Com o pretendido (mu 1,402/cla 1,70/cda 1,12) e o uso herdado do turbo (0,78/0,74) a volta era 73,15, 2,67 s atras do MC40 contra 1,33 s a frente no real. uso/freia alinhados ao piloto do MC40 (0,86/0,78; traciona ja era 0,70) e mu 1,402->1,45 (E): volta 69,10 no teste (delta -1,38), reta 206 km/h. cla/cda pretendidos e massa/potencia mantidos; o mrx turbo nao foi mexido.
inline CarSpec mrx_p3_spec() {
    CarSpec c = mrx_spec(); c.mass = 740; c.som = SOM_MRX; c.power = 224e3; c.torque_max = 349; c.rpm_max = 7800; c.rpm_idle = 1300;
    c.mu = 1.45; c.cla = 1.70; c.cda = 1.12; c.uso = .86; c.freia = .78;   // mu/uso recalibrados 2026-12-29 (acima); cla/cda eram o pretendido engolido pelo //
    const double kmh[6] = {88, 120, 155, 190, 225, 242};
    for (int i = 0; i < 6; i++) c.gear[i] = c.rpm_max * 2 * 3.14159265 / 60 * c.rr / (kmh[i] / 3.6);
    return c;
}
