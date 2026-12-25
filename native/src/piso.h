// Piso vivo: borracha depositada no tracado e bolinhas de borracha soltas fora dele. Um mapa (distancia x afastamento) que os pneus escrevem e leem.
// Valores (E): nao ha medida publica por pista; a ordem de grandeza e a que pilotos relatam (tracado emborrachado ~2% mais aderente; fora dele, com bolinhas, ate ~13% menos).
#pragma once
#include <algorithm>
#include <cmath>
#include <vector>
struct Piso {
    static constexpr int N = 1024, M = 64; static constexpr double DL = .5;      // fatias na volta; faixas de meio metro, de -16 a +16 m
    double L, ds, ritmo = 1; std::vector<float> b, m;                            // b: borracha 0..1; m: bolinhas 0..1; ritmo: quantas vezes mais depressa a pista evolui
    explicit Piso(double comp) : L(comp), ds(comp / N), b(N * M, 0.f), m(N * M, 0.f) {}
    static double faixa(double lat) { return std::clamp((lat + 16) / DL - .5, 0., M - 1.001); }
    double le(const std::vector<float> &v, double s, double lat) const {
        double x = s / ds - .5; x -= std::floor(x / N) * N; const int i = (int)x % N, k = (i + 1) % N; const double y = faixa(lat); const int j = (int)y; const double f = x - std::floor(x), g = y - j;
        return (v[i * M + j] * (1 - g) + v[i * M + j + 1] * g) * (1 - f) + (v[k * M + j] * (1 - g) + v[k * M + j + 1] * g) * f;
    }
    int celula(double s) const { int i = (int)std::floor(s / ds) % N; return i < 0 ? i + N : i; }
    // Aderencia do lugar em relacao a pista usada de sempre (tracado com 0,5 de borracha = 1). No molhado a borracha vira sabao.
    double adere(double s, double lat, double agua) const { const double x = le(b, s, lat), seco = 1 - std::min(1., agua / .15); return 1 + seco * (.040 * (x - .5) - .13 * le(m, s, lat)) - (1 - seco) * .06 * x; }
    // Um pneu passando: a energia do escorregamento gruda borracha e solta bolinhas, que saem para fora da curva; a passagem varre o que esta embaixo.
    void rola(double s, double lat, double energia, double anda, double fora, double sorte) {
        const int i = celula(s); const double y = faixa(lat); const int j = (int)y; const double g = y - j, e = energia * ritmo;
        for (int k = 0; k < 2; k++) { const double w = k ? g : 1 - g; float &x = b[i * M + j + k]; x += (float)((1 - x) * e * w * 9e-7); float &q = m[i * M + j + k]; const double sai = q * std::min(1., anda / ds * .30 * w); q -= (float)sai; const int o = std::clamp(j + k + (fora > 0 ? 2 : -2), 0, M - 1); float &z = m[i * M + o]; z += (float)((1 - z) * sai * .6); }
        const int o = std::clamp((int)faixa(lat + fora * (1.3 + 2.4 * sorte)), 0, M - 1); float &z = m[i * M + o]; z += (float)((1 - z) * e * 3.5e-7);
    }
    // Pista ja usada: borracha na linha de corrida e bolinhas por fora das curvas. linha(s, lat, v, curva)
    template <class F> void usada(double nivel, F linha, double meia = 1.9) {      // meia: meia largura emborrachada; no oval sao duas faixas
        const double longe = meia + 2.3;
        for (int i = 0; i < N; i++) { double la, v, k; linha((i + .5) * ds, la, v, k); const double g = std::min(1., v * v * std::fabs(k) / 16), sg = k > 0 ? -1 : 1;
            for (int j = 0; j < M; j++) { const double y = (j + .5) * DL - 16, d = y - la, f = d * sg; b[i * M + j] = (float)std::min(.95, nivel * std::exp(-std::pow(std::fabs(d) / meia, 4)) + .25 * nivel * std::exp(-d * d / 14)); m[i * M + j] = (float)(std::min(1., nivel * 1.1) * .55 * (g * std::exp(-(f - longe) * (f - longe) / 2.2) + .12 * (std::fabs(d) > meia + 1.5 ? 1 : 0))); } }
    }
};
