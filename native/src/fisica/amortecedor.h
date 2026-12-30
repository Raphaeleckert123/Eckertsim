// ===== amortecedor.h -- forca do amortecedor por curva =====
// O que simula: a forca do amortecedor com compressao (bump) e retorno (rebound)
// separados e joelho de velocidade: firme em baixa velocidade (controle de
// rolagem/arfagem), digressivo em alta (zebra/buraco nao trava a roda).
// Entradas: c = cf/cr da ficha (N.s/m, na roda); vu = velocidade do curso (m/s,
// + = roda subindo = compressao). Saida: forca do amortecedor (N), mesmo sinal
// do modelo antigo c*vu; quem soma na suspensao e o car.cpp.
// Parametros/constantes (E): joelho = 0,15 m/s onde a curva achata; baixo =
// 0,82 na compressao e 1,18 no retorno (fracoes de c); alto = inclinacao depois
// do joelho, 0,38/0,52 de c. Subir o retorno segura a roda na saida da zebra;
// subir o alto deixa o impacto seco.
// Nominal neutro: em baixa velocidade a media dos dois lados e 1, ou seja, o
// cf/cr da ficha continua valendo e a calibracao de rolagem/arfagem nao muda.
// Onde mexer: firmeza por carro, cf/cr na ficha; carater bump/rebound e joelho,
// nas constantes daqui (vale para todos os carros).
// Teto/limite: nao ha clamp -- a forca cresce linear por trechos sem teto; o
// limite pratico e o curso da suspensao travado no car.cpp (+-0,08 m).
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
