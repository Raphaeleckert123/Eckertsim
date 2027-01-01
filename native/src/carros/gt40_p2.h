// GUIA DE LEITURA -- MC Tubarao GT40 P2 no 5, Audi 20V turbo (ficha fisica; base: mr18_spec, sobrescreve o que esta abaixo)
// Publicado (Nivelando a Engenharia): chassi Metalmoro MR18 no 1, carroceria cerca de 20 cm mais larga, para-brisa mais baixo, Audi 20V turbo, Hewland TMT, push-rod nos dois eixos.
// Guapore 2026, classificacao do no 5: 1:06,957. Entre-eixos, bitolas e pneus medidos em foto e no modelo (E); peso, potencia, carga e arrasto estimados (E). Corte medido na onboard da classificacao: o motor chega a ~7.200 rpm. Piloto no centro. docs/carros_tripo.md
// Calibrado contra a volta real de Guapore (gt40_real_test, velocidade do mostrador segundo a segundo): fim de reta 238 km/h igual; aceleracao nas saidas a 1-2 km/h; meio de curva a poucos km/h.
// O piloto automatico no limite vira 63,8 s porque freia ~80 m mais tarde que o piloto real (1,5 g contra 1,1 g de media): margem de quem dirige, nao do carro.
#pragma once
inline CarSpec gt40_p2_spec() {
    CarSpec c = mr18_spec(); c.sil = &silhueta("gt40_p2"); c.som = SOM_GT40_P2; c.mass = 960; c.wheelbase = 2.50; c.track_f = 1.545; c.track_r = 1.510; c.cg = .30; c.iyy = 880; c.izz = 980;
    c.rf = .324; c.rr = .324; c.larg_f = .265; c.larg_r = .300; c.power = 300e3; c.torque_max = 440; c.rpm_max = 7300; c.cla = 3.15; c.cda = 1.17; c.brake = 6400;
    const double kmh[6] = {104, 133, 159, 186, 217, 255};      // 3a a 6a medidas na onboard (giro pelo espectro x velocidade do mostrador); 1a e 2a (E)
    for (int i = 0; i < 6; i++) c.gear[i] = c.rpm_max * 2 * 3.14159265 / 60 * c.rr / (kmh[i] / 3.6);
    return c;
}
