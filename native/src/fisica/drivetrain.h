// Drivetrain elastico: eixo de transmissao como mola-amortecedor entre a embreagem
// e as rodas traseiras, mais temperatura da embreagem pelo deslizamento.
// Em regime o torque entregue iguala o pedido (calibracao intacta); o que aparece e
// a oscilacao de torcao na troca de marcha, na largada e no pulo da roda.
#pragma once
#include <algorithm>
#include <cmath>
struct Drivetrain {
    double torcao = 0, dtorcao = 0;         // rad e rad/s no eixo (referido a roda)
    double embreagem_t = 90;                // C
    double k_eixo = 9000, c_eixo = 140;     // Nm/rad e Nm.s/rad no eixo: metade do amortecimento critico, passa uns 16% do pedido e assenta (E)
    // pedido: torque no eixo (Nm); dt s. Devolve torque entregue as rodas.
    double passo(double pedido, double dt) {
        const double alvo = pedido / k_eixo;
        dtorcao += ((alvo - torcao) * k_eixo - c_eixo * dtorcao) / 2.2 * dt;   // inercia referida (E)
        torcao += dtorcao * dt;
        return torcao * k_eixo;
    }
    // deslizamento da embreagem: torque (Nm) x diferenca de giro (rad/s) vira calor.
    void embreagem(double torque, double dgiro, double dt) {
        const double calor = std::fabs(torque * dgiro);
        embreagem_t += dt * (calor / 900. - .012 * (embreagem_t - 90));
        embreagem_t = std::clamp(embreagem_t, 40., 420.);
    }
    double capacidade() const {             // embreagem cozida patina: acima de 280 C perde capacidade (E)
        return embreagem_t <= 280 ? 1 : std::max(.45, 1 - (embreagem_t - 280) / 220);
    }
};
