// GUIA DE LEITURA -- Sigma P1 G5 no 121 com V8 aspirado (ficha fisica; base: sigma_spec)
// Simula: o carro pela ficha; nao simula modelo 3D nem som (etiqueta SOM_SIGMA_V8).
// Unidades: iguais as de sigma.h. Onde mexer: um parametro por vez e recalibrar a volta; o resto vem de sigma_spec.
// Teto: so motor e donos sao publicados; potencia, torque, peso, carga e arrasto sao (E). docs/sigma_v8.md
#pragma once
// Sigma P1 G5 azul no 121 da Tech Force, chassi G5-4 (Gaucho de Endurance, 2025 e 2026): V8 Chevrolet 6.8 da Audace, da Stock Car (dailysportscar, 28/08/2026), sequencial de 6 marchas, tracao traseira.
// Perto do no 12: mais motor e mais peso atras, sem turbo. "Capado" (Raphael, 2026-12-30) contra o G5 da P1 nacional, de 7 litros: sem asa movel e sem barbatana nas fotos, e motor mais manso. 450 cv e o mapa de corrida do V8 do G5 Evo; o 6.8 nao tem numero publicado (E).
// Alvo: ritmo do no 12. Em Taruma, 16/08/2025, os dois fizeram 1o e 2o com ritmo muito proximo (nivelandoaengenharia, 30/08/2025), o 12 com 1:01,237, reta de 215 a 220 km/h.
inline CarSpec sigma_v8_spec() {
    CarSpec c = sigma_spec(); c.sil = &silhueta("sigma_v8"); c.cyl = 8; c.som = SOM_SIGMA_V8; c.power = 331e3; c.torque_max = 600; c.rpm_max = 6800; c.rpm_idle = 1100; c.ie = .16;      // 450 cv, giro e torque (E); a Stock Car de V8 5.7 dava 460 a 500 cv a 6.000 rpm (motorshow)
    c.mass = 1010; c.front = .44; c.iyy = 1170; c.izz = 1290; c.cg = .315; c.kr = 156e3;                                                                  // V8 e caixa mais pesados que o conjunto do 12 (E)
    c.mu = 1.60; c.cla = 3.05; c.cda = 1.38; c.aero_front = .37; c.tanque = 95;                                                                                                    // asa e placas maiores atras: com .41 na frente ele rodava ao aliviar na curva 1 a 178 km/h (E)
    const double kmh[6] = {98, 129, 159, 189, 218, 242};
    for (int i = 0; i < 6; i++) c.gear[i] = c.rpm_max * 2 * 3.14159265 / 60 * c.rr / (kmh[i] / 3.6);
    return c;
}
