// GUIA DE LEITURA -- Dallara IR-18 (fichas short oval e road; base: CarSpec padrao, o speedway de car.h)
// Simula: variantes do mesmo carro pela ficha; nao simula modelo 3D nem som. Marchas aqui sao calculadas de mph
//   no corte (12.000 rpm), nao de km/h como nos carros gauchos. stagger e a diferenca de raio dos pneus (m).
// Unidades da ficha (CarSpec): massa kg, comprimentos m, molas/barras N/m, mu adimensional, cla/cda m2,
//   potencia W, freio na escala da ficha, t_bom em C, gasta multiplicador. O que nao esta aqui vem do padrao.
// Onde mexer: um parametro por vez e recalibrar a volta (docs/ir18_medidas.md). Teto: valores (E), manual so em parte.
// Fisica do Dallara IR-18: variantes speedway (CarSpec padrao em car.h), short oval e road.
// Valores (E) = estimativas; calibracao em docs/ir18_medidas.md. Nao mudar numero sem recalibrar volta.
#pragma once
inline CarSpec short_spec() {       // oval curto: asa de misto com menos arrasto, eixo travado e pneu direito maior (E)
    CarSpec c; c.sujo_f = 1.15; c.sujo_r = .8; c.down_at = .93; c.cla = 3.55; c.cda = .98; c.aero_front = .425; c.power = 505e3; c.stagger = .0055; c.kf = 230e3; c.kr = 190e3; c.brake = 10500;
    const double mph[6] = {82, 112, 140, 166, 178, 190};
    for (int i = 0; i < 6; i++) c.gear[i] = 12000 * 2 * 3.14159265 / 60 * c.rr / (mph[i] * .44704);
    return c;
}
inline CarSpec road_spec() {        // acerto de circuito misto
    CarSpec c; c.sujo_f = 1.15; c.sujo_r = .8; c.down_at = .90; c.cla = 4.0; c.cda = 1.08; c.aero_front = .4117;                  // equilibrio e razao 3,705:1 do manual; area (E)
    const double mph[6] = {89.5, 108.2, 128.5, 150.3, 172, 196};                 // 1a a 4a do manual; 5a e 6a (E)
    for (int i = 0; i < 6; i++) c.gear[i] = 12000 * 2 * 3.14159265 / 60 * c.rr / (mph[i] * .44704);
    c.cam_fab_f = -.0524; c.cam_fab_r = -.0262;      // misto e rua: 3 e 1,5 graus negativos (E). No oval cada lado tem a sua cambagem: ficha sem valor
    c.brake = 13500; c.stagger = 0; c.spool = false; c.power = 522e3; c.kf = 190e3; c.kr = 150e3; c.arb_f = 90e3; c.arb_r = 30e3;
    c.cautela = .92; c.aperta = .01; c.teme = 1;
    c.mu = 1.93; c.uso = .87; c.freia = .82; c.traciona = .72; c.q_ref = 1800; c.gasta = 3.6; c.t_bom = 80;      // pneu de misto e rua, mais macio que o de oval; calibrado pelo ritmo real de St. Petersburg (E)
    return c;
}
