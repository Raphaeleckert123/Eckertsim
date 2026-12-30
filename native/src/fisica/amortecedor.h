// Amortecedor por curva: compressao (bump) e retorno (rebound) separados, com
// joelho de velocidade. Em baixa velocidade a media dos dois lados e o cf/cr da
// ficha (calibracao de rolagem/arfagem intacta); o retorno segura mais que a
// compressao, como no amortecedor real, e em alta velocidade (zebra, buraco) a
// curva achata (digressiva) em vez de travar a roda. Razoes e joelho sao (E).
#pragma once
#include <algorithm>
#include <cmath>
// c: cf/cr da ficha (N.s/m); vu: velocidade do curso (m/s, + = roda subindo = compressao).
// Devolve a forca do amortecedor (N), mesmo sinal de c*vu no modelo antigo.
inline double amortecedor_forca(double c, double vu) {
    const double joelho = .15;                                  // m/s onde a curva achata (E)
    const double baixo = vu > 0 ? .82 : 1.18;                   // bump macio, rebound firme; media = 1 (E)
    const double alto = vu > 0 ? .38 : .52;                     // inclinacao apos o joelho, fracao de c (E)
    const double a = std::fabs(vu);
    const double f = a <= joelho ? baixo * a : baixo * joelho + alto * (a - joelho);
    return c * std::copysign(f, vu);
}
