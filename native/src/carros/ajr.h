// GUIA DE LEITURA -- Metalmoro JLM AJR no 46, V8 Chevrolet LS3 do Gaucho de Endurance (ficha fisica; base: sigma_v8_spec, sobrescreve o que esta abaixo)
// Unidades da ficha (CarSpec): massa kg, fracoes 0 a 1, comprimentos m, inercia kg.m2, molas/barras N/m,
//   amortecedores N.s/m, mu adimensional, fz0 N, cla/cda m2, potencia W, torque Nm, giro rpm, tanque L.
// Publicado (Nivelando a Engenharia): chassi tubular, triangulos duplos e push-rod nos dois eixos, V8 LS3 (442 kW e 700 Nm na versao nacional), sequencial de 6 marchas, 920 a 950 kg.
//   Regra P1 do Gaucho em 2025: motor GM com 1.000 kg e restritor de 44 mm. Guapore, 14/03/2026: pole do no 46 em 1:05,080, melhor volta de corrida 1:06,252.
// Potencia com restritor, carga, arrasto e inercias nao foram publicados: estimados (E). Entre-eixos, bitolas e pneus: medidos em foto (E). Alvo do usuario: Taruma 1:00, Guapore 1:06. docs/carros_tripo.md
#pragma once
inline CarSpec ajr_spec() {
    CarSpec c = sigma_v8_spec(); c.sil = &silhueta("ajr"); c.som = SOM_AJR; c.power = 365e3; c.torque_max = 640; c.rpm_max = 6900; c.rpm_idle = 1000; c.ie = .17;
    c.mass = 1010; c.front = .44; c.wheelbase = 2.752; c.track_f = 1.622; c.track_r = 1.571; c.cg = .30; c.ixx = 185; c.iyy = 1130; c.izz = 1250;
    c.rf = .312; c.rr = .327; c.larg_f = .285; c.larg_r = .316;
    c.mu = 1.74; c.cla = 3.40; c.cda = 1.32; c.aero_front = .39; c.tanque = 95;
    const double kmh[6] = {98, 129, 160, 190, 220, 245};
    for (int i = 0; i < 6; i++) c.gear[i] = c.rpm_max * 2 * 3.14159265 / 60 * c.rr / (kmh[i] / 3.6);
    return c;
}
