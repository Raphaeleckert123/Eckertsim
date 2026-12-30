// ===== freio_termico.h -- temperatura e desgaste do disco de freio, por roda =====
// O que simula: o disco esquentando pela energia da freada e esfriando pelo
// duto de ar, a mordida conforme a temperatura (frio fraco, faixa cheia, fade
// no quente) e o desgaste da vida do disco, que acelera cozinhando.
// Entradas do passo: bt = torque de freio na roda (Nm, ja com ABS e fator);
// w = giro da roda (rad/s); vx (m/s); amb (C); def = vacuo do carro da frente
// (0..~0,27); agua (0 seco, 1 encharcado); frente (disco maior); dt (s).
// Estado/saidas: t = temperatura do disco (C); desgaste 0 (novo) a 1 (acabou);
// fator() = fracao da mordida; alerta() a partir de 0,75 e critico() de 0,90.
// Parametros/constantes (E): capacidade termica 4200 J/C na frente e 3200 atras;
// duto (7 + 4,6*|vx|) W/C, abafado no ar sujo e ajudado pelo spray; vida de
// 700 MJ na frente e 900 MJ atras (a frente gasta antes); faixa cheia de
// 250 a 560 C.
// Nominal neutro: disco na faixa e desgaste ate 0,85 => fator 1, freada
// calibrada intacta. Sai do box morno (300 C; reinicia 320/285 C); disco
// trocado no box volta novo e frio (180 C), pedindo aquecimento.
// Onde mexer: faixa/fade/capacidades/vida, nas constantes daqui (todos os
// carros); forca e bias do freio, na ficha (c.brake/c.brake_front).
// Teto/limite: t travada entre o ambiente e 980 C; desgaste travado em 0..1;
// fator minimo de 0,80 frio, 0,58 em fade e queda extra de ate 30% com o disco
// no fim (desgaste acima de 0,85). Roda travada nao esquenta o disco.
// Freio termico e desgaste por roda, em linguagem simples:
// - t (C): temperatura do disco. Frio morde pouco, na faixa (250-560 C) morde
//   cheio, acima disso da fade (o pedal fica longo e a freada alonga).
// - desgaste (0..1): quanto da vida do disco ja foi gasto (0 novo, 1 acabou).
//   Gasta pela energia de freada; disco quente demais gasta bem mais rapido.
//   Alerta de desgaste excessivo a partir de 0,75; critico a partir de 0,90,
//   quando a mordida comeca a cair de vez. Trocar o disco zera o desgaste.
// Capacidades, duto, curva de mordida e vida do disco sao estimativas (E);
// na faixa de trabalho e com disco novo o fator vale 1 (calibracao intacta).
#pragma once
#include <algorithm>
#include <cmath>
struct FreioTermico {
    double t = 300;                 // temperatura do disco (C); sai do box morno (E)
    double desgaste = 0;            // vida do disco gasta, 0 (novo) a 1 (acabou)
    static constexpr double ALERTA = .75, CRITICO = .90;   // limiares do alerta de desgaste excessivo
    bool alerta() const { return desgaste >= ALERTA; }
    bool critico() const { return desgaste >= CRITICO; }
    // Mordida conforme a temperatura: frio fraco, faixa cheia, fade no quente. (E)
    double fator() const {
        if (t < 250) return .80 + .20 * std::clamp((t - 60) / 190, 0., 1.);        // freio frio
        double f = t <= 560 ? 1 : std::max(.58, 1 - .42 * (t - 560) / 340);        // faixa cheia / fade
        if (desgaste > .85) f *= 1 - .30 * std::clamp((desgaste - .85) / .15, 0., 1.);   // disco no fim: mordida cai (E)
        return f;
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
        const double vida = frente ? 700e6 : 900e6;                                // energia de freada ate acabar o disco, J (E): frente gasta antes
        const double quente = 1 + std::max(0., t - 560) / 180;                     // disco cozinhando gasta muito mais rapido (E)
        desgaste = std::clamp(desgaste + calor * dt * quente / vida, 0., 1.);
    }
    void reinicia(bool frente) { t = frente ? 320 : 285; desgaste = 0; }            // disco novo, morno e dentro da faixa (E)
    void troca() { desgaste = 0; t = 180; }                                         // disco trocado no box: novo e ainda frio, pede aquecimento (E)
};
