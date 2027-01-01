// GUIA DE LEITURA -- DTR-01 no 110, Honda K20 turbo (ficha fisica; base: mr18_spec, sobrescreve o que esta abaixo)
// Publicado (Nivelando a Engenharia, 2021 e 2025, resumo em docs/dtr01.md): Honda K20 turbo, Hewland TMT, suspensao derivada do MR18 com push-rod, freios de carbono, asa de dois
//   elementos pescoco de cisne; pole de Taruma em 2025 com 1:00,045.
// Sem fonte, estimados (E): massa, entre-eixos e bitolas (escala do modelo 3D por duas fotos), pneu, torque, relacoes, carga, arrasto e inercias.
#pragma once
inline CarSpec dtr01_spec() {
    CarSpec c = mr18_spec(); c.sil = &silhueta("dtr01"); c.mass = 900; c.wheelbase = 2.515; c.track_f = 1.58; c.track_r = 1.60; c.cg = .30; c.ixx = 145; c.iyy = 850; c.izz = 940;
    c.rf = .295; c.rr = .300; c.larg_f = .280; c.larg_r = .290;
    c.som = SOM_MC40; c.power = 300e3; c.torque_max = 420; c.tc = 1; c.cla = 3.20; c.cda = 1.15;      // som do K20 turbo do MC40, provisorio
    const double kmh[6] = {98, 129, 160, 192, 223, 252};
    for (int i = 0; i < 6; i++) c.gear[i] = c.rpm_max * 2 * 3.14159265 / 60 * c.rr / (kmh[i] / 3.6);
    return c;
}
