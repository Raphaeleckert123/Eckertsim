// ===== eletronica.h -- ABS e controle de tracao de fabrica =====
// O que simula: o ABS soltando a roda que esta travando e o TC cortando torque
// do motor quando a roda patina, cada um com intensidade propria do carro.
// Entradas: kappa = escorregamento longitudinal (fracao; negativo = freando,
// -1 = roda travada; positivo = patinando); pico = peak_k da ficha (fracao);
// vx = velocidade do carro (m/s); intensidade = c.abs/c.tc da ficha (0..1),
// ja multiplicada pelo liga/desliga do piloto no car.cpp.
// Saidas: abs_fator = fracao do torque de freio que fica na roda (0..1);
// tc_corte = fracao do torque do motor a cortar (0..1).
// Parametros/constantes (E): os dois so entram depois de 1,4x o pico de
// escorregamento (nao roubam freada/tracao boa); ABS solta ate 85% do freio da
// roda; TC corta ate 80% do torque; na largada (vx < 5 m/s) o TC deixa patinar
// metade. Limiar menor = eletronica mais presente e mais lenta no limite.
// Nominal neutro: intensidade 0 devolve 1 (ABS) e 0 (TC) -- comportamento
// antigo, sem eletronica, e a calibracao intacta.
// Onde mexer: intensidade por carro, na ficha (c.abs/c.tc); limiar e forca dos
// cortes, nas constantes daqui.
// Teto/limite: ABS nao atua abaixo de 3 m/s (a roda pode travar no fim da
// freada); fatores sempre dentro de 0..1 pelos clamps internos.
// ABS e controle de tracao de fabrica (intensidade 0..1 na ficha; 0 = desligado,
// comportamento antigo intacto). Sigma tem ABS e TC (Raphael, 2026-12-28);
// intensidade e limiares sao (E), sem dado publicado do carro.
#pragma once
#include <algorithm>
// kappa: escorregamento longitudinal em fracao da velocidade (-1 = roda travada); pico: onde a
// borracha agarra mais (peak_k da ficha). Entra depois do pico, para nao roubar freada boa.
// Devolve o fator do torque de freio da roda: ABS solta a roda que trava.
inline double abs_fator(double kappa, double pico, double vx, double intensidade) {
    if (intensidade <= 0 || vx < 3) return 1;
    const double trava = std::clamp((-kappa / pico - 1.4) / 1.6, 0., 1.);
    return 1 - intensidade * .85 * trava;
}
// kappa positivo = roda patinando. Devolve a fracao de corte do torque do motor.
inline double tc_corte(double kappa, double pico, double vx, double intensidade) {
    if (intensidade <= 0) return 0;
    double patina = std::clamp((kappa / pico - 1.4) / 2.2, 0., 1.);
    if (vx < 5) patina *= .5;    // largada: deixa patinar um pouco (E)
    return intensidade * .8 * patina;
}
