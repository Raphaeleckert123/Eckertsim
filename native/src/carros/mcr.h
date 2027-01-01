// GUIA DE LEITURA -- MCR no 71, VW 1.8 8V turbo (ficha fisica; base: mrx_spec, sobrescreve o que esta abaixo)
// Publicado (curvados.com.br, "Em Taruma, Ian Ely retorna ao Gaucho de Endurance com o MCR #71 da Overboost", 2026): VW 1.8 8 valvulas turbo, mais de 400 cv,
//   cerca de 700 kg, Hewland sequencial com borboletas, slick de aro 13, controle de tracao, campeao da P2 em 2023.
// Sem fonte, estimados (E): entre-eixos e bitolas (escala do modelo 3D por duas fotos), tamanho do pneu, torque, relacoes, carga, arrasto e inercias. docs/mcr.md
#pragma once
inline CarSpec mcr_spec() {
    CarSpec c = mrx_spec(); c.sil = &silhueta("mcr"); c.mass = 780; c.front = .44; c.wheelbase = 2.333; c.track_f = 1.64; c.track_r = 1.59; c.cg = .31; c.ixx = 125; c.iyy = 690; c.izz = 770;      // 700 kg mais piloto
    c.rf = .285; c.rr = .300; c.larg_f = .23; c.larg_r = .28; c.kf = 112e3; c.kr = 128e3; c.cf = 5400; c.cr = 5900;
    c.som = SOM_SIGMA; c.power = 298e3; c.torque_max = 430; c.rpm_max = 7400; c.rpm_idle = 1500; c.tanque = 80; c.tc = 1; c.brake = 6600;      // som do Audi 1.8 turbo, provisorio
    c.mu = 1.60; c.cla = 3.00; c.cda = 1.25;      // (E), perto do MRX e do MR18
    const double kmh[6] = {96, 127, 158, 190, 222, 255};
    for (int i = 0; i < 6; i++) c.gear[i] = c.rpm_max * 2 * 3.14159265 / 60 * c.rr / (kmh[i] / 3.6);
    return c;
}
