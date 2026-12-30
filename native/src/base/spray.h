// Agua que cada roda joga e o que o ar do carro faz com ela. So imagem e som: nao entra na fisica.
// Quantidade: modelo de Flintsch, Viner e Dunford (FHWA, "Splash and Spray and its Impact on Drivers"), por roda e por metro de largura. Feito com caminhao em estrada; acima de ~110 km/h e extrapolado.
// GUIA DE LEITURA -- Spray (agua que a roda joga, so imagem e som)
// Simula: intensidade da nuvem que sobe na esteira e do leque baixo para os lados, por roda. Nao entra na fisica:
//   nao muda aderencia, aquaplanagem nem forca no carro -- quem decide isso e o pneu com a lamina do Piso.
// Entradas: filme de agua sob o pneu (mm), velocidade da roda (m/s), carga relativa (1 = estatica), gasto (0 a 1),
//   chuva = pneu com sulco, atras = roda traseira; sobe/arrasta recebem cla/cda (m2) e deficit da esteira (0 a 1).
// Saidas: nuvem/leque adimensionais com teto 1,3 (nuvem = 1 e a referencia: pneu de chuva novo, 1,5 mm, 180 km/h),
//   sobe em m/s e arrasta como fracao da velocidade do carro que a esteira leva junto.
// Parametros: coeficientes do modelo FHWA (por dentro converte para mph); boia e a aquaplanagem visual que troca
//   nuvem por leque. Onde mexer: reparticao gruda/sulco/onda em roda, subida e arrasto da esteira em sobe/arrasta.
// Teto: modelo feito com caminhao em estrada, extrapolado acima de ~110 km/h; carga/desgaste/traseira sao (E).
#pragma once
#include <algorithm>
#include <cmath>
namespace Spray {
    struct Roda { double filme = 0, v = 0, carga = 1, gasto = 0; bool chuva = false, atras = false; };      // filme em mm sob o pneu; carga 1 = estatica; gasto 0 a 1; chuva: pneu com sulco
    struct Jato { double nuvem = 0, leque = 0; };                                                            // nuvem: agua que sobe na esteira; leque: lamina baixa expulsa para os lados
    // Da agua no caminho do pneu, 0,1 mm gruda na borracha, o sulco leva a sua parte e a solta para tras, e o que sobra vira onda baixa para os lados. A parte de cada uma que vira nevoa cresce com a velocidade.
    // nuvem = 1: pneu de chuva novo em 1,5 mm a 180 km/h. Carga, desgaste, roda de tras e parte da onda que entra na nuvem: (E)
    inline Jato roda(const Roda &r) {
        const double h = std::max(0., r.filme), v = std::fabs(r.v), mph = v * 2.237, K = r.chuva ? .68 + .25 * std::clamp(r.gasto, 0., 1.) : 1, gruda = K * std::min(h, .1), sulco = (1 - K) * std::min(h, 10.), onda = std::max(0., h - gruda - sulco);
        const double sg = std::max(.5, 2.43 - .0269 * mph), ss = std::max(0., .0116 * mph - .0525), so = std::max(0., .0216 * mph - .435), ca = std::pow(std::clamp(r.carga, .1, 2.), .4) * (r.atras ? .65 : 1) * std::clamp((v - 8) / 8, 0., 1.);
        const double boia = std::clamp((h - (r.chuva ? 1.6 : .4)) / 2.2, 0., 1.) * std::clamp((v - 20) / 32, 0., 1.), m = v / 50 * ca / .915;
        return {std::min(1.3, m * (gruda * sg + sulco * ss + .15 * onda * so) * (1 - .25 * boia)), std::min(1.3, m * .45 * onda * so * (1 + .6 * boia))}; }
    // Difusor e asa puxam o ar para cima: velocidade com que a nuvem sobe (m/s). No vacuo de outro carro ha menos ar para isso (E)
    inline double sobe(double cla, double v, double def) { return std::min(.11, .027 * cla) * std::fabs(v) * std::clamp(1 - def, .3, 1.); }
    // Quanto da velocidade do carro a esteira leva junto: mais arrasto, esteira mais presa ao carro (E)
    inline double arrasta(double cda) { return std::clamp(.22 + .08 * cda, .22, .42); }
}
