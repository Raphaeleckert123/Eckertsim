// Ultimo estagio da mesa: limitador de pico com 3 ms de antecedencia. Abaixa o volume por inteiro antes do pico chegar e solta devagar.
// Nao entorta a onda: quem entortava (tanh em cima de tanh) deixava o som de fora estourado quando passavam varios carros juntos.
#pragma once
#include <algorithm>
#include <array>
#include <cmath>
class Limite {
    static constexpr int A = 144; std::array<std::array<float, 2>, A> d_{}; std::array<float, A> g_{}; int i_ = 0; double solta_ = 1, soma_ = A; bool novo_ = true;
public:
    void passa(float *x, int n, float teto = .89f) {
        if (novo_) { g_.fill(1); novo_ = false; }
        for (int j = 0; j < n; j++, x += 2) {
            const double p = std::max(std::fabs(x[0]), std::fabs(x[1])), q = p > teto ? teto / p : 1; solta_ = std::min(q, solta_ + (1 - solta_) * 1.2e-4);      // solta em uns 170 ms
            d_[i_] = {x[0], x[1]}; soma_ -= g_[i_]; g_[i_] = (float)solta_; soma_ += g_[i_]; i_ = (i_ + 1) % A;      // media de 3 ms: o ganho chega no pico sem degrau
            const float m = (float)(soma_ / A); for (int e = 0; e < 2; e++) x[e] = std::clamp(d_[i_][e] * m, -.98f, .98f);
        }
    }
};
