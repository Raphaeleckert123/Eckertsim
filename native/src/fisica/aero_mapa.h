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

// Stall aerodinamico com histerese: asa dianteira colada no chao (efeito solo
// estrangulado), traseira alta demais ou guinada grande descolam o fluxo; a carga
// cai e o arrasto sobe. Entra num limiar e so sai bem abaixo dele, e demora mais
// para recolar do que para descolar. Fora do stall os fatores valem 1 (calibracao
// intacta). Limiares, perdas e tempos sao (E). uf/ur e guinada como em aero_mapa.
struct AeroStall {
    double frente = 0, tras = 0;        // 0 colado, 1 estolado
    void reinicia() { frente = tras = 0; }
    AeroFatores passo(double uf, double ur, double guinada, double dt) {
        const double g = std::fabs(guinada);
        auto persegue = [&](double &s, bool entra, bool sai) {
            const double alvo = entra ? 1 : sai ? 0 : s;                            // entre os limiares fica como esta: histerese
            s += (alvo - s) * std::min(1., dt / (alvo > s ? .08 : .35));            // descola rapido, recola devagar (E)
        };
        persegue(frente, uf > .045 || g > .30, uf < .028 && g < .18);
        persegue(tras, ur < -.040 || g > .34, ur > -.022 && g < .20);
        AeroFatores f;
        f.frente = 1 - .28 * frente; f.tras = 1 - .22 * tras;                       // (E)
        f.arrasto = 1 + .18 * std::max(frente, tras);
        return f;
    }
};
