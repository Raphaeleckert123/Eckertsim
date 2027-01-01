// GUIA DE LEITURA -- MC Tubarao IX no 5, Ford Duratec 2.0 16V turbo (ficha fisica; base: mrx_spec, sobrescreve o que esta abaixo)
// Publicado (Blog do Passatao, lido em 12/2026): Duratec 2.0 turbo, cerca de 450 cv na ficha de 2016, Taruma em 59 s, maxima perto de 240 km/h, vencedor das 12 Horas de Taruma de 2018.
// Medido em foto: raio do pneu .258 e bitolas; entre-eixos do MRX por ordem do Raphael. Peso, torque, relacoes, carga, arrasto e inercias sem fonte: estimados (E). docs/tubarao9.md
#pragma once
inline CarSpec tubarao9_spec() {
    CarSpec c = mrx_spec(); c.sil = &silhueta("tubarao9"); c.mass = 760; c.front = .42; c.wheelbase = 2.76; c.track_f = 1.384; c.track_r = 1.354; c.cg = .29; c.ixx = 125; c.iyy = 780; c.izz = 860;
    c.rf = .258; c.rr = .258; c.larg_f = .24; c.larg_r = .27; c.som = SOM_TUBARAO9; c.power = 331e3; c.torque_max = 470; c.rpm_max = 7600; c.rpm_idle = 1500; c.brake = 6600;
    c.mu = 1.66; c.cla = 3.45; c.cda = 1.28;
    const double kmh[6] = {98, 130, 162, 193, 222, 250};
    for (int i = 0; i < 6; i++) c.gear[i] = c.rpm_max * 2 * 3.14159265 / 60 * c.rr / (kmh[i] / 3.6);
    return c;
}
