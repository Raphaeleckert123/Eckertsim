// Aero por mapa: carga e arrasto variam com altura (dianteira/traseira), arfagem,
// guinada (angulo de deriva do ar) — alem do ar sujo por asa que ja existia em car.cpp.
// No ponto nominal (altura de referencia, guinada zero) todos os fatores valem 1:
// a calibracao de velocidade final/ritmo nao muda. Coeficientes (E).
#pragma once
#include <algorithm>
#include <cmath>
struct AeroMapa {
    double k_alt_f = 2.2, k_alt_r = 1.4;   // ganho de carga por metro que a asa desce (efeito solo) (E)
    double k_arf = .9;                     // balanco dianteiro por rad de arfagem (nariz p/ baixo = mais frente) (E)
    double k_guin_cda = 1.8, k_guin_cla = .55;  // guinada: arrasto sobe, carga cai (E)
    double alt_ref = 0;                    // altura nominal (m, relativa ao acerto de fabrica)
};
struct AeroFatores { double frente = 1, tras = 1, arrasto = 1; };
// uf/ur: curso medio da suspensao dianteira/traseira (m, + = roda subiu = carro desceu), ja
// descontado o quanto a propria carga aerodinamica afunda as molas: cla foi calibrado andando
// guinada: rad entre o eixo do carro e o ar
inline AeroFatores aero_mapa(const AeroMapa &m, double uf, double ur, double guinada) {
    AeroFatores f;
    const double arf = std::atan2(uf - ur, 2.8);                       // arfagem aproximada pelo curso
    f.frente = std::clamp(1 + m.k_alt_f * (uf - m.alt_ref) + m.k_arf * arf, .55, 1.6);
    f.tras   = std::clamp(1 + m.k_alt_r * (ur - m.alt_ref) - m.k_arf * arf * .6, .55, 1.6);
    const double g2 = guinada * guinada;
    f.arrasto = 1 + m.k_guin_cda * g2;
    const double perda = std::clamp(1 - m.k_guin_cla * g2, .6, 1.);
    f.frente *= perda; f.tras *= perda;
    return f;
}
