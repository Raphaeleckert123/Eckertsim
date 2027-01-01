// GUIA DE LEITURA -- Aldee Spyder (ficha fisica; base: mrx_spec, sobrescreve o que esta abaixo)
// Simula: o carro pela ficha, com cambio em H de 5 marchas e embreagem de pedal (cambio/marchas/emb_*); nao simula
//   modelo 3D nem som (etiqueta SOM_SPYDER). Pneu de rua (pneu_rua=1), sem ABS e sem controle de tracao.
// Unidades da ficha (CarSpec): massa kg, fracoes 0 a 1, comprimentos m, inercia kg.m2, molas/barras N/m,
//   amortecedores N.s/m, mu adimensional, fz0 N, cla/cda m2, potencia W, torque Nm, giro rpm, tanque L,
//   marchas calculadas da velocidade no corte; t_bom/janela do pneu em C, esquenta/gasta sao multiplicadores.
// Onde mexer: um parametro por vez e recalibrar a volta; o que nao e sobrescrito aqui vem da base indicada.
// Teto: chassi (E) a partir do cupe; calibracao pelo tempo real de Taruma, um parametro por vez.
#pragma once
// Aldee Spyder aberto, primeira geracao: motor VW AP entre eixos, tracao traseira. Chassi estimado (E), a partir do cupe da mesma fabrica (680 kg, entre-eixos de 2.350 mm) e das proporcoes do modelo. docs/carros_tripo.md
// O peso minimo de prova (650 kg em H) vem da tabela de campeonato.h. Sem ABS e sem controle de tracao.
// Calibracao 2026-12-29 (cronometragem): alvo Taruma corrida ~1:10,7 (real 1:10,708; pole 1:09,960), ~3,6 s atras do MC40. P4 de pneu de rua nao tem curva de slick: mu 1,44->1,28, cla 1,9->0,95, cda 1,05->1,08, ultima 222->212 km/h (E; ponta real 212 em Interlagos). Subida lenta de giro e caracteristica do AP, manter.
inline CarSpec aldee_spyder_spec() {
    CarSpec c = mrx_spec(); c.sil = &silhueta("aldee_spyder"); c.mass = 660; c.front = .42; c.wheelbase = 2.35; c.track_f = 1.49; c.track_r = 1.52; c.cg = .32; c.ixx = 130; c.iyy = 600; c.izz = 680;
    c.rf = .265; c.rr = .283; c.larg_f = .205; c.larg_r = .225; c.perfil_f = .50; c.perfil_r = .45;   c.kf = 80e3; c.kr = 95e3; c.cf = 4400; c.cr = 5000; c.arb_f = 32e3; c.arb_r = 15e3; c.iw_f = .7; c.iw_r = .85;
    c.mu = 1.28; c.cla = 0.95; c.cda = 1.08; c.q_ref = 1400;
    c.som = SOM_SPYDER; c.power = 151e3; c.torque_max = 279; c.rpm_max = 7000; c.rpm_idle = 1200; c.tanque = 60;      // VW AP 2.0: 205 cv e 28,5 kgfm publicados
    c.down_at = .84; c.cambio = 1; c.marchas = 5; c.emb_ponto = .45; c.emb_cap = 430; c.pneu_rua = 1; c.ffb_assist = .15;      // cambio em H de 5 com embreagem de pedal (Raphael, 2026-12-28; regulamento da Super Turismo)
    const double kmh[5] = {78, 112, 146, 182, 212};
    for (int i = 0; i < 5; i++) c.gear[i] = c.rpm_max * 2 * 3.14159265 / 60 * c.rr / (kmh[i] / 3.6);
    c.t_bom = 88; c.janela = 14; c.queda = 35; c.esquenta = 0.85; c.gasta = 0.75;   // (E)
    return c;
}
