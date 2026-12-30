// ===== motor_termico.h -- turbo com lag e temperaturas do motor =====
// O que simula: a pressao do turbo perseguindo o alvo (pe x giro) com inercia
// da turbina, a agua esquentando com a carga e esfriando pelo radiador, e a
// admissao esquentando no ar sujo -- quente demais, a central corta potencia.
// Entradas: thr = pe do piloto (0..1); giro = rpm/rpm_max (fracao); vx (m/s);
// amb (C); def = vacuo do carro da frente (0..~0,27); turbo = o carro tem
// turbo; dt (s). Saida: fator que multiplica o torque do motor no car.cpp.
// Estado: pressao normalizada (1 = cheia em regime); t_agua e t_adm (C);
// reinicia sai do box quente (92/38 C) e com pressao cheia.
// Parametros/constantes (E): spool sobe entre 28% e 58% do giro; encher leva
// tau de 0,24..0,40 s e despejar 0,22 s; 25% do torque vem da pressao; calor
// para a agua ate ~160 kW contra radiador de (0,9 + 0,02*|vx|) kW/C, abafado
// no ar sujo; admissao persegue o alvo com tau de 6 s.
// Nominal neutro: pe cheio e giro alto em regime => pressao 1 e fator 1, curva
// de potencia da ficha intacta; aspirado nao tem lag (pressao sempre 1).
// Onde mexer: tempos/cortes/temperaturas, nas constantes daqui; potencia e
// torque do carro, na ficha (c.power/c.torque_max); quem diz se tem turbo e o
// perfil de som do carro, nao este arquivo.
// Teto/limite: t_agua travada entre o ambiente e 140 C; cortes com piso --
// agua acima de 112 C corta ate 0,82, motor frio abaixo de 55 C ate 0,94 e
// admissao acima de 55 C ate 0,94. O fator nunca sobe acima de 1.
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
