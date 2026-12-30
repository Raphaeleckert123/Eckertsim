// ===== pacejka.h -- formula magica do pneu (curva de aderencia) =====
// O que simula: a curva forca x escorregamento do pneu, por eixo e por direcao
// (longitudinal/lateral), com escorregamento combinado: frear e virar ao mesmo
// tempo divide o mesmo limite de aderencia.
// Entradas: PacejkaEixo B/C/E/D (adimensionais) de cada direcao; sx/sy =
// escorregamentos normalizados pelo pico de cada eixo (1 = no pico); rho =
// modulo combinado. Saidas: pacejka_curva = fracao de D; pacejka_k = fator k
// tal que fx = k*sx*D_total e fy = k*sy*D_total (D_total = mu*fz, em N, fora
// daqui). cambagem = empuxo lateral por rad de cambagem, fracao de D.
// Parametros e efeito: B manda na rigidez inicial (resposta ao primeiro
// movimento); C na forma/largura do pico; E na queda depois do pico (maior =
// cai mais e fica mais arisco); D escala o pico (1 = mu*fz cheio).
// Nominal neutro: o padrao B=1,732 C=1,5 E=0 D=1 reproduz exatamente a curva
// antiga -- pico 1 em rho=1 e rigidez inicial 2,598 -- entao a calibracao
// existente nao muda; coeficiente diferente so entra se a ficha do carro pedir.
// Onde mexer: por eixo e por carro, c.pacejka_f/c.pacejka_r na ficha; o padrao
// daqui e o neutro de todos e nao deve virar acerto de um carro so.
// Teto/limite: nao ha clamp -- a curva e limitada pela propria forma (pico em
// torno de D e queda pos-pico); rho perto de zero devolve a rigidez inicial
// para nao dividir por zero.
// Pacejka (formula magica MF) completo, por eixo, com escorregamento combinado.
// F(rho) = D * sin(C * atan(B*rho - E*(B*rho - atan(B*rho)))), rho = escorregamento / pico.
// Padrao B=1,732 C=1,5 E=0 reproduz EXATAMENTE a curva antiga sin(1.5*atan(1.732*rho)):
// pico 1 em rho=1, rigidez inicial 2,598. Calibracao existente nao muda; coeficiente
// diferente por eixo (longitudinal x lateral) entra misturado pela direcao do escorregamento.
#pragma once
#include <algorithm>
#include <cmath>
struct PacejkaEixo { double B = 1.7320508, C = 1.5, E = 0, D = 1; };   // D: escala do pico (1 = mu*fz)
struct Pacejka { PacejkaEixo lon, lat; double cambagem = 0; };       // cambagem: empuxo lateral por rad de cambagem, fracao de D (E)
inline double pacejka_curva(const PacejkaEixo &p, double rho) {
    const double x = p.B * rho;
    return p.D * std::sin(p.C * std::atan(x - p.E * (x - std::atan(x))));
}
// Forca combinada: sx, sy normalizados pelo pico de cada eixo. Devolve fator k tal que
// fx = k*sx*D_total, fy = k*sy*D_total (mesma interface da curva antiga).
inline double pacejka_k(const Pacejka &p, double sx, double sy) {
    const double rho = std::hypot(sx, sy);
    if (rho < 1e-9) return pacejka_curva(p.lon, 1e-6) / 1e-6;
    const double wl = (sx * sx) / (rho * rho), wt = 1 - wl;          // peso pela direcao
    PacejkaEixo m{p.lon.B * wl + p.lat.B * wt, p.lon.C * wl + p.lat.C * wt,
                  p.lon.E * wl + p.lat.E * wt, p.lon.D * wl + p.lat.D * wt};
    return pacejka_curva(m, rho) / rho;
}
