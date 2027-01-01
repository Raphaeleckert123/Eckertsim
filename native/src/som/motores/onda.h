// Onda propria de cada carro: um ciclo (720 graus) por giro e carga, feito das ordens do motor DELE. Os numeros saem da simulacao de gases com a ficha do motor
// (fichas_gases.h -> native/tests/gera_ondas.cpp -> ondas/<carro>.h). Nenhuma gravacao entra aqui. As fases sao as mesmas em todos os giros: misturar duas linhas nao cancela nota.
#pragma once
#include <cmath>
#include <vector>
#include "perfil.h"
struct OndaNumeros { double giro0, passo; const signed char (*ordem)[12][128]; const short (*fase)[128]; const float (*ruido)[12][6]; };      // ordem em dB (meia em meia volta), fase em graus, ruido ja em ganho
#include "ondas/todas.h"      // uma linha por carro
class OndaCarro {
public:
    static constexpr int R = 12, N = 1024, NO = 128;
    explicit OndaCarro(const OndaNumeros &n) : n_(n), t_(2 * R * N, 0.f) {
        std::vector<float> s(N); for (int i = 0; i < N; i++) s[i] = (float)std::sin(6.283185307179586 * i / N);
        for (int k = 0; k < 2; k++) for (int g = 0; g < R; g++) for (int o = 0; o < NO; o++) { const int q = n.ordem[k][g][o]; if (q <= -90) continue; const float a = (float)std::pow(10., q / 20.); const int f = ((int)std::lround(n.fase[k][o] * N / 360.) + N) & (N - 1); float *w = &t_[(k * R + g) * N]; for (int i = 0; i < N; i++) w[i] += a * s[((o + 1) * i + f) & (N - 1)]; }
    }
    struct Ponto { int a; double u; };
    Ponto em(double rpm) const { const double q = (rpm - n_.giro0) / n_.passo; const int a = q < 0 ? 0 : q >= R - 1 ? R - 2 : (int)q; const double u = q - a; return {a, u < 0 ? 0 : u > 1 ? 1 : u}; }
    double le(int k, const Ponto &p, double ph) const { ph = (ph - std::floor(ph)) * N; const int i = (int)ph & (N - 1), j = (i + 1) & (N - 1); const double f = ph - std::floor(ph); const float *a = &t_[(k * R + p.a) * N], *b = a + N; return (1 - p.u) * (a[i] * (1 - f) + a[j] * f) + p.u * (b[i] * (1 - f) + b[j] * f); }
    double ruido(int k, const Ponto &p, int b) const { return (1 - p.u) * n_.ruido[k][p.a][b] + p.u * n_.ruido[k][p.a + 1][b]; }
private:
    OndaNumeros n_; std::vector<float> t_;
};
// Nulo = o carro continua com a onda medida do K20, do V6 ou a tabela do V8
inline const OndaCarro *onda_de(int som) {
    static const std::vector<const OndaCarro *> T = [] { std::vector<const OndaCarro *> v(SOM_N, nullptr); for (const auto &o : ONDAS) v[o.som] = new OndaCarro(o.n); return v; }();
    return som >= 0 && som < SOM_N ? T[som] : nullptr;
}
