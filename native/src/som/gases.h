// Motor por simulacao dos gases (ramo som-gases): cada cilindro, coletor, turbina e escape a 96 kHz, por "Firing Order", de Meenic (MIT, third_party/firing-order).
// Aqui so entra o que o jogo sabe: giro, acelerador e corte. Saem escape (2 lados), admissao com o turbo e mecanica, ja a 48 kHz.
#pragma once
#include <algorithm>
#include <array>
#include <atomic>
#include <chrono>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <filesystem>
#include <functional>
#include <memory>
#include <mutex>
#include <string>
#include <thread>
#include <vector>
#include <xmmintrin.h>
#define FIRING_ORDER_NO_APP
namespace gases {
#include "../../../third_party/firing-order/firing-order.cpp"

// Honda K20 turbo do MC40. Cilindrada, diametro x curso (86 x 86 mm) e ordem 1-3-4-2 sao do motor. Coletor, escape, pressao e queima foram achados por native/tests/ajusta_k20.cpp:
// os que mais aproximam as ordens medidas em onboards do MC50 e do MC40 #5 (6 giros; nos 2 escondidos do ajuste o erro foi de 15,2 para 6,8 dB). Nao sao medidas tiradas do carro
inline EngineSpec k20() {
    EngineSpec s; s.name = "K20 turbo"; s.cyl = layout(even(4), {0, 0, 0, 0}, {.6286, .6282, .564, .6292});
    s.litres = 1.998; s.boreStroke = 1; s.compression = 9.6; s.rodRatio = 1.62; s.idle = 1660; s.redline = 7900; s.inertia = .18; s.breath = .9545;
    s.evo = 122; s.evc = 378; s.ivo = 340; s.ivc = 596; s.burnVar = .01453; s.idleVar = .07; s.headerDia = .042;
    s.exhaust = {{1.046, .05367, 5917, .95}, {1.318, .05367, 5767, .97}};      // turbina e tubo reto curto
    s.steep = .7445; s.exNoise = 1.1; s.crackle = .45; s.plenum = 3; s.runnerLen = .22; s.ductLen = .6;
    s.blown = Blown::Turbo; s.boostBar = 1.34; s.spool = .85; s.whistle = 0; s.bov = Valve::None;      // o som do turbo (sopro, chiado, alivio) vem de RaceSound::sopro: no pacote ele fica 40 dB abaixo do escape
    s.inLevel = .55; s.mechLevel = .16; s.shiftTime = .07; return s;
}

// V8 Chevrolet 6.8 aspirado do Sigma no 121: virabrequim em cruz, ordem 1-8-4-3-6-5-7-2, dois canos de competicao sem abafador. Medidas de coletor e comando estimadas (E)
inline EngineSpec v8() {
    EngineSpec s; s.name = "V8 6.8"; s.cyl = layout(even(8), {0, 1, 1, 0, 1, 0, 0, 1}, {.62, .74, .57, .80, .68, .60, .84, .66});
    s.litres = 6.8; s.boreStroke = 1.10; s.compression = 11.5; s.idle = 1100; s.redline = 6800; s.inertia = .30; s.evo = 114; s.evc = 388; s.ivo = 334; s.ivc = 604; s.burnVar = .03; s.headerDia = .048;
    s.exhaust = {{1.0, .076, 7000, .97}, {1.1, .076, 6500, .97}}; s.crossAfter = 0; s.crossMix = .15; s.steep = 1.0; s.crackle = .5; s.exNoise = 1.0; s.inLevel = .35; s.mechLevel = .16; s.shiftTime = .07; return s;
}

// Curva do microfone (dB em 6 frequencias) como filtro de 511 pontos
template <int N = 511> class Curva {
    static constexpr int M = N < 1024 ? 1024 : 4096; float c_[N] = {}, h_[2 * N] = {}; int p_ = 0;
public:
    void poe(const double *F, const double *db, int k0) {
        std::vector<double> g(M / 2 + 1); for (int k = 0; k <= M / 2; k++) { const double f = std::max(20., k * 48000. / M); int i = 0; while (i < k0 - 2 && f > F[i + 1]) i++; const double u = clampd(std::log(f / F[i]) / std::log(F[i + 1] / F[i]), 0, 1); g[k] = std::pow(10, (db[i] * (1 - u) + db[i + 1] * u) / 20); }
        std::vector<double> co(M); for (int k = 0; k < M; k++) co[k] = std::cos(2 * PI * k / M);
        for (int n = 0; n < N; n++) { const int m = n - N / 2; double x = g[0]; for (int k = 1; k <= M / 2; k++) x += (k < M / 2 ? 2 : 1) * g[k] * co[(size_t)(((long long)k * m % M + M) % M)]; c_[n] = (float)(x / M * (.5 - .5 * std::cos(2 * PI * (n + 1) / (N + 1)))); }
    }
    void poe(const std::array<double, 6> &db) { static const double F[6] = {120, 300, 700, 1400, 2600, 4500}; poe(F, db.data(), 6); }
    void guarda(double x) { h_[p_] = h_[p_ + N] = (float)x; p_ = (p_ + 1) % N; }      // sem somar: quando a curva esta fora da mistura
    double run(double x) { guarda(x); const float *h = h_ + p_; float s[8] = {}; int i = 0; for (; i + 8 <= N; i += 8) for (int k = 0; k < 8; k++) s[k] += c_[i + k] * h[i + k]; double r = 0; for (float y : s) r += y; for (; i < N; i++) r += c_[i] * h[i]; return r; }
};

class Motor {
    static constexpr int N = 47; double fir_[N], h_[4][2 * N] = {}; int p_ = 0; double salto_ = 0; bool livre_ = false; Engine e_;
public:
    explicit Motor(const EngineSpec &s) : e_(s) {
        double soma = 0; for (int i = 0; i < N; i++) { const double x = i - (N - 1) / 2., w = .42 - .5 * std::cos(2 * PI * i / (N - 1)) + .08 * std::cos(4 * PI * i / (N - 1)); soma += fir_[i] = (x == 0 ? .46 : std::sin(PI * .46 * x) / (PI * x)) * w; } for (double &x : fir_) x /= soma;
        e_.warmStart();
    }
    // um quadro de 48 kHz: escape esquerdo, direito, admissao + turbo, mecanica
    void quadro(double rpm, double gas, bool corte, bool lenta, double *o) {
        // Marcha lenta: o motor fica solto e o regulador de ar dele procura o giro, como no carro; ao acelerar volta ao giro do jogo sem degrau
        const bool solta = lenta && std::fabs(e_.rpm() / rpm - 1) < .15; if (livre_ && !solta) salto_ = e_.rpm() - rpm; livre_ = solta; salto_ *= .9996; e_.spec.exNoise = lenta ? .45 : 1.1; if (solta) { e_.release(); e_.setThrottle(0); }
        static thread_local bool uma = (flushDenormals(), true); (void)uma; if (!solta) e_.hold(rpm + salto_, gas, corte); for (int k = 0; k < 2; k++) { double a, b, c, d; e_.step(a, b, c, d); const double x[4] = {a, b, c, d}; for (int q = 0; q < 4; q++) h_[q][p_] = h_[q][p_ + N] = x[q]; p_ = (p_ + 1) % N; }
        for (int q = 0; q < 4; q++) { double s = 0; const double *h = h_[q] + p_; for (int i = 0; i < N; i++) s += fir_[i] * h[i]; o[q] = std::isfinite(s) ? s : 0; }
    }
    double pressao() const { return e_.telemetry().boost; }
};
}
