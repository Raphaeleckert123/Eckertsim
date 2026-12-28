// Fonte de som do motor: um metodo so, da marcha lenta ao corte. Notas (ordens) e ruido com nivel por giro e carga (som/motores/k20.h), sem emenda no meio.
// Nao sabe nada de microfone, eco ou volume final: isso e do RaceSound.
#pragma once
#include <algorithm>
#include <cmath>
#include <memory>
#include <vector>
#include "motores/k20.h"

class FonteMotor {
    static constexpr int N = 1024; static constexpr double SR = 48000, PI2 = 6.283185307179586;
    struct Tabelas { std::vector<float> onda; double rui[2][k20::R][k20::NB], niv[2][k20::R]; };
    // Um ciclo (720 graus) por giro e carga. A mesma fase em todos os giros: misturar duas linhas e o mesmo que misturar o nivel de cada nota
    static const Tabelas &tabelas() {
        static const Tabelas T = [] { Tabelas t; t.onda.assign(2 * k20::R * N, 0); double fase[k20::NO]; unsigned r = 7; for (int o = 0; o < k20::NO; o++) { r = r * 1664525 + 1013904223; const double u = (r >> 8) / 8388608. - 1; fase[o] = (o + 1) % 4 == 0 ? .5 * u : 3.1 * u; }      // as explosoes (ordens 2, 4, 6...) quase juntas: e o que faz o pulso
            for (int k = 0; k < 2; k++) for (int g = 0; g < k20::R; g++) { t.niv[k][g] = std::pow(10, k20::NIV[k][g] / 20); for (int b = 0; b < k20::NB; b++) t.rui[k][g][b] = std::pow(10, k20::RUI[k][g][b] / 20) * t.niv[k][g];
                for (int o = 0; o < k20::NO; o++) { const double a = std::sqrt(2.) * std::pow(10, k20::ORD[k][g][o] / 20) * t.niv[k][g]; for (int i = 0; i < N; i++) t.onda[(k * k20::R + g) * N + i] += (float)(a * std::cos(PI2 * (o + 1) * i / N + fase[o])); } }
            return t; }(); return T;
    }
    struct Passa { double b = 0, a1 = 0, a2 = 0, z1 = 0, z2 = 0; void poe(double f, double q) { const double w = PI2 * f / SR, al = std::sin(w) / (2 * q), n = 1 + al; b = al / n; a1 = -2 * std::cos(w) / n; a2 = (1 - al) / n; } double run(double x) { const double y = b * x + z1; z1 = z2 - a1 * y; z2 = -b * x - a2 * y; return y; } };
    Passa f_[2][k20::NB]; double gn_[k20::NB] = {}, alvo_[k20::NB] = {}, var_ = 1, va_ = 1, carga_ = 0; int passo_ = 0, exp_ = -1; unsigned r_ = 4242;
    double rnd() { r_ ^= r_ << 13; r_ ^= r_ >> 17; r_ ^= r_ << 5; return r_ * 4.656612873e-10 - 1; }
    static double ler(const float *t, double p) { p = (p - std::floor(p)) * N; const int i = (int)p & (N - 1); const double u = p - std::floor(p); return t[i] * (1 - u) + t[(i + 1) & (N - 1)] * u; }
public:
    FonteMotor() { for (int e = 0; e < 2; e++) for (int b = 0; b < k20::NB; b++) f_[e][b].poe(k20::FB[b], 2); }
    // ph: posicao no ciclo de 720 graus (0 a 1); carga: 0 a 1; saem as notas (o[0], o[1]) e o ruido (o[2], o[3]), esquerda e direita, com volume 1 no corte de pe embaixo
    void quadro(double ph, double rpm, double carga, double *o) {
        const Tabelas &T = tabelas(); const double q = std::clamp(rpm, (double)k20::RPM[0], (double)k20::RPM[k20::R - 1]); int g = 0; while (g < k20::R - 2 && q > k20::RPM[g + 1]) g++; const double u = (q - k20::RPM[g]) / (k20::RPM[g + 1] - k20::RPM[g]);
        if (passo_-- <= 0) { passo_ = 31; for (int b = 0; b < k20::NB; b++) { double e = 0; for (int k = 0; k < 2; k++) { const double a = T.rui[k][g][b] * (1 - u) + T.rui[k][g + 1][b] * u; e += (k ? 1 - carga : carga) * a * a; } alvo_[b] = std::sqrt(e); } }
        // Nenhuma explosao sai igual a outra: muito em marcha lenta e sem carga, pouco de pe embaixo
        const int ex = (int)(ph * 4); if (ex != exp_) { exp_ = ex; const double s = std::clamp((3200 - rpm) / 1500, 0., 1.); va_ = 1 + (rnd() + rnd()) * (.045 + .20 * s + .05 * (1 - carga)); } var_ += (va_ - var_) * .02;
        const double fr = ph * 4 - std::floor(ph * 4), pulsa = (.55 + std::exp(-4 * fr)) * 1.2, at = .0001 * rpm / 120;
        for (int e = 0; e < 2; e++) {
            double w = 0; for (int k = 0; k < 2; k++) { const float *t = &T.onda[(k * k20::R + g) * N]; w += (k ? 1 - carga : carga) * (ler(t, ph - e * at) * (1 - u) + ler(t + N, ph - e * at) * u); }
            const double x = rnd(); double n = 0; for (int b = 0; b < k20::NB; b++) { if (!e) gn_[b] += (alvo_[b] - gn_[b]) * .004; n += gn_[b] * f_[e][b].run(x); } o[e] = w * var_; o[e + 2] = n * pulsa * var_;
        }
    }
};
