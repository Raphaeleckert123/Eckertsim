// GUIA DE LEITURA -- Techspeed, monoposto da Formula 1.6 gaucha (ficha fisica; base: minelli_m3_spec, mesma regra: AP 1.6, cambio Del Rey, pneus 19,5 e 21 pol, sem autoblocante)
// Simula: o carro pela ficha; nao simula modelo 3D nem som (etiqueta SOM_TECHSPEED: o mesmo motor da categoria, com outro escape).
// Fisica GENERICA: so a regra e publicada. Entre-eixos, bitolas, inercia, asa e arrasto sao estimados (E); sem tempo de volta deste carro. Unidades: ver CarSpec.
#pragma once
inline CarSpec techspeed_spec() {
    CarSpec c = minelli_m3_spec(); c.sil = &silhueta("techspeed"); c.cg = .295; c.izz = 480; c.cla = 1.18; c.cda = .80; c.aero_front = .37; c.som = SOM_TECHSPEED;      // laterais mais largas e duas asas atras (E)
    return c;
}
