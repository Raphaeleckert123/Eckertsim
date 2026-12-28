// ABS e controle de tracao de fabrica (intensidade 0..1 na ficha; 0 = desligado,
// comportamento antigo intacto). Sigma tem ABS e TC (Raphael, 2026-12-28);
// intensidade e limiares sao (E), sem dado publicado do carro.
#pragma once
#include <algorithm>
// kappa: velocidade de escorregamento longitudinal (m/s); negativo = roda travando.
// Devolve o fator do torque de freio da roda: ABS solta a roda que trava.
inline double abs_fator(double kappa, double vx, double intensidade) {
    if (intensidade <= 0 || vx < 3) return 1;
    const double trava = std::clamp((-kappa - .8) / 4, 0., 1.);
    return 1 - intensidade * .85 * trava;
}
// kappa positivo = roda patinando. Devolve a fracao de corte do torque do motor.
inline double tc_corte(double kappa, double vx, double intensidade) {
    if (intensidade <= 0) return 0;
    double patina = std::clamp((kappa - 1.2) / 5, 0., 1.);
    if (vx < 5) patina *= .5;    // largada: deixa patinar um pouco (E)
    return intensidade * .8 * patina;
}
