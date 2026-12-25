// Agua que cada roda joga e o que o ar do carro faz com ela. So imagem e som: nao entra na fisica (niveis E, formas conhecidas)
#pragma once
#include <algorithm>
#include <cmath>
namespace Spray {
    struct Roda { double filme = 0, v = 0, carga = 1, gasto = 0; bool chuva = false, atras = false; };      // filme em mm sob o pneu; carga 1 = estatica; gasto 0 a 1; chuva: pneu com sulco
    struct Jato { double nuvem = 0, leque = 0; };                                                            // nuvem: agua que sobe na esteira; leque: lamina baixa expulsa para os lados
    // O sulco leva a agua e a solta para tras; o liso so espreme para os lados. Roda de tras pega a pista ja varrida. Carga e velocidade espremem mais; boiando, sobe menos e abre mais para o lado
    inline Jato roda(const Roda &r) {
        const double h = std::max(0., r.filme), v = std::fabs(r.v), pega = 1 - std::exp(-h / .30), vel = std::pow(std::clamp((v - 8) / 45, 0., 1.2), 1.4), ca = std::pow(std::clamp(r.carga, .1, 2.), .4), sulco = r.chuva ? 1 - .45 * std::clamp(r.gasto, 0., 1.) : .55, boia = std::clamp((h - (r.chuva ? 1.6 : .4)) / 2.2, 0., 1.) * std::clamp((v - 20) / 32, 0., 1.);
        const double base = pega * vel * ca * (r.atras ? .65 : 1); return {base * sulco * (1 - .25 * boia), base * std::clamp(h / 1.2, 0., 1.2) * ((r.chuva ? .45 : .8) + .6 * boia)}; }
    // Difusor e asa puxam o ar para cima: velocidade com que a nuvem sobe (m/s). No vacuo de outro carro ha menos ar para isso
    inline double sobe(double cla, double v, double def) { return std::min(.18, .045 * cla) * std::fabs(v) * std::clamp(1 - def, .3, 1.); }
    // Quanto da velocidade do carro a esteira leva junto: mais arrasto, esteira mais presa ao carro
    inline double arrasta(double cda) { return std::clamp(.22 + .08 * cda, .22, .42); }
}
