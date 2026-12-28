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
