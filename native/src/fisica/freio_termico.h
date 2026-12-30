// Freio termico por roda: o disco esquenta com a energia dissipada (torque x giro
// da roda) e esfria pelo duto, com o ar da velocidade. Frio morde pouco, na faixa
// morde cheio, quente demais da fade. Ar sujo do carro da frente tambem abafa o
// duto. Capacidades, duto e curva de mordida sao (E); na faixa de trabalho o fator
// vale 1 e a calibracao de freada existente nao muda.
#pragma once
#include <algorithm>
#include <cmath>
struct FreioTermico {
    double t = 300;                 // C do disco; sai do box ja morno, como apos a volta de apresentacao (E)
    // Mordida conforme a temperatura: frio fraco, faixa cheia, fade no quente. (E)
    double fator() const {
        if (t < 250) return .80 + .20 * std::clamp((t - 60) / 190, 0., 1.);        // freio frio
        if (t <= 560) return 1;                                                     // faixa de trabalho
        return std::max(.58, 1 - .42 * (t - 560) / 340);                            // fade
    }
    // bt: torque de freio aplicado na roda (Nm, ja com ABS e fator); w: giro da roda
    // (rad/s); vx: velocidade do carro (m/s); amb: C; def: vacuo do carro da frente
    // (0..~.27); agua: 0 seco, 1 encharcado; frente: disco maior na frente.
    void passo(double bt, double w, double vx, double amb, double def, double agua, bool frente, double dt) {
        const double cap = frente ? 4200. : 3200.;                                  // J/C do disco+pastilha (E)
        const double calor = std::fabs(bt * w);                                     // W dissipados; roda travada nao esquenta o disco
        const double duto = (7 + 4.6 * std::fabs(vx)) * (frente ? 1. : .8)          // W/C: duto resfria com a velocidade (E)
                          * (1 - .45 * std::clamp(def / .27, 0., 1.))               // atras de outro carro o duto recebe ar quente e lento (E)
                          + 55 * std::clamp(agua, 0., 1.) * std::min(1., std::fabs(vx) / 25);   // spray esfria (E)
        t = std::clamp(t + dt / cap * (calor - duto * (t - amb)), amb, 980.);
    }
    void reinicia(bool frente) { t = frente ? 320 : 285; }                          // (E) morno, dentro da faixa
};
