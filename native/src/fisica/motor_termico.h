// Motor termico e turbo com lag. A pressao do turbo persegue o alvo (pe x giro)
// com inercia da turbina: tirou o pe, ela cai; pisou de novo, demora a encher --
// em regime de pe cheio e giro alto o fator vale 1 e a curva de potencia da ficha
// nao muda. Aspirado nao tem lag. A agua esquenta com a carga e esfria pelo
// radiador com a velocidade; atras de outro carro o radiador recebe ar quente e
// lento e a admissao esquenta junto: quente demais, a central corta potencia.
// Tempos, temperaturas e cortes sao (E).
#pragma once
#include <algorithm>
#include <cmath>
struct MotorTermico {
    double pressao = 1;             // pressao do turbo normalizada (1 = cheia em regime)
    double t_agua = 92, t_adm = 38; // C; sai do box quente (E)
    void reinicia() { pressao = 1; t_agua = 92; t_adm = 38; }
    // thr: pe do piloto 0..1 (na troca de marcha o corte e breve e nao despeja a
    // turbina); giro: rpm/rpm_max; vx: m/s; amb: C; def: vacuo do carro da frente
    // (0..~.27); turbo: o carro tem turbo. Devolve o fator do torque do motor.
    double passo(double thr, double giro, double vx, double amb, double def, bool turbo, double dt) {
        const double sujo = std::clamp(def / .27, 0., 1.);                          // 1 = colado atras de outro carro
        double fator = 1;
        if (turbo) {
            const double spool = std::clamp((giro - .28) / .30, .15, 1.);           // giro baixo nao enche a turbina (E)
            const double alvo = std::clamp(thr, 0., 1.) * spool;
            const double tau = alvo > pressao ? .40 - .16 * spool : .22;            // enche devagar, despeja mais rapido (E)
            pressao += (alvo - pressao) * std::min(1., dt / tau);
            fator *= .75 + .25 * pressao;                                           // 25% do torque vem da pressao (E); regime cheio = 1
        } else pressao = 1;
        // Agua: calor da carga contra radiador (velocidade, abafado no ar sujo).
        const double carga = std::clamp(thr, 0., 1.) * std::clamp(giro, 0., 1.1);
        const double calor = 10 + 150 * carga;                                      // kW p/ a agua, escala (E)
        const double rad = (0.9 + .02 * std::fabs(vx)) * (1 - .35 * sujo);          // kW/C do radiador (E)
        t_agua = std::clamp(t_agua + dt * (calor - rad * (t_agua - amb)) / 150, amb, 140.);   // capacidade termica (E)
        // Admissao: ambiente + calor do cofre/intercooler + ar quente do carro da frente.
        const double adm_alvo = amb + 9 + 16 * pressao * std::clamp(thr, 0., 1.) + 22 * sujo;
        t_adm += (adm_alvo - t_adm) * std::min(1., dt / 6);                         // (E)
        if (t_agua > 112) fator *= std::max(.82, 1 - .006 * (t_agua - 112));        // central protege o motor (E)
        if (t_agua < 55) fator *= .94 + .06 * std::clamp((t_agua - 30) / 25, 0., 1.);   // motor frio nao entrega tudo (E)
        if (t_adm > 55) fator *= std::max(.94, 1 - .0015 * (t_adm - 55));           // ar de admissao quente, menos massa (E)
        return fator;
    }
};
