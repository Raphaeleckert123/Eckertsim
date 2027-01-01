// GUIA DE LEITURA -- Metalmoro MR18 no 4, Audi 20V turbo (ficha fisica; base: sigma_spec, sobrescreve o que esta abaixo)
// Unidades da ficha (CarSpec): massa kg, fracoes 0 a 1, comprimentos m, inercia kg.m2, molas/barras N/m,
//   amortecedores N.s/m, mu adimensional, fz0 N, cla/cda m2, potencia W, torque Nm, giro rpm, tanque L.
// Publicado (Nivelando a Engenharia, 2025): chassi tubular 4130, push-rod nos dois eixos, rodas de 18 polegadas, Audi 20V turbo nos carros 4 e 91, Hewland FTR-200
//   sequencial; melhor marca de um MR18 em Taruma: 59,542 (no 110, motor K20 turbo, 2016).
// Peso, potencia, carga, arrasto e medidas nao foram publicados: estimados (E). Afinado em 31/12/2026 para virar perto de 62,5 s no carros_novos_test (Taruma), entre o Sigma (60,0) e o MC40 (67,1): marca de projeto, nao cronometragem deste carro. docs/carros_tripo.md
#pragma once
inline CarSpec mr18_spec() {
    CarSpec c = sigma_spec(); c.sil = &silhueta("mr18"); c.mass = 910; c.front = .44; c.wheelbase = 2.554; c.track_f = 1.425; c.track_r = 1.401; c.cg = .31; c.ixx = 150; c.iyy = 900; c.izz = 1000;
    c.rf = .317; c.rr = .331; c.larg_f = .276; c.larg_r = .260; c.kf = 125e3; c.kr = 140e3; c.cf = 6400; c.cr = 6900;
    c.som = SOM_MR18; c.power = 280e3; c.torque_max = 400; c.abs = 0; c.tc = 0; c.mu = 1.68; c.cla = 2.95; c.cda = 1.15; c.brake = 7600; c.tanque = 80;
    const double kmh[6] = {98, 129, 159, 189, 218, 244};
    for (int i = 0; i < 6; i++) c.gear[i] = c.rpm_max * 2 * 3.14159265 / 60 * c.rr / (kmh[i] / 3.6);
    return c;
}
