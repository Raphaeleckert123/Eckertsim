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
#include "../../third_party/firing-order/firing-order.cpp"

// Honda K20 turbo do MC40. Cilindrada, diametro x curso (86 x 86 mm) e ordem 1-3-4-2 sao do motor; pressao, coletor e escape sao estimados (E)
inline EngineSpec k20() {
    EngineSpec s; s.name = "K20 turbo"; s.cyl = layout(even(4), {0, 0, 0, 0}, {.36, .40, .40, .36});
    s.litres = 1.998; s.boreStroke = 1; s.compression = 9.6; s.rodRatio = 1.62; s.idle = 1200; s.redline = 7900; s.inertia = .10; s.breath = 1.15;
    s.evo = 122; s.evc = 378; s.ivo = 340; s.ivc = 596; s.burnVar = .04; s.headerDia = .042;
    s.exhaust = {{.55, .070, 5200, .95}, {1.25, .070, 8500, .97}};      // turbina e tubo reto curto
    s.steep = 1.1; s.exNoise = 1.1; s.crackle = .45; s.plenum = 3; s.runnerLen = .22; s.ductLen = .6;
    s.blown = Blown::Turbo; s.boostBar = 1.0; s.spool = .85; s.whistle = .45; s.bov = Valve::BlowOff;      // pouco apito: quem apita e o GT40 P2
    s.inLevel = .55; s.mechLevel = .16; s.shiftTime = .07; return s;
}

class Motor {
    static constexpr int N = 47; double fir_[N], h_[4][2 * N] = {}; int p_ = 0; Engine e_;
public:
    explicit Motor(const EngineSpec &s) : e_(s) {
        double soma = 0; for (int i = 0; i < N; i++) { const double x = i - (N - 1) / 2., w = .42 - .5 * std::cos(2 * PI * i / (N - 1)) + .08 * std::cos(4 * PI * i / (N - 1)); soma += fir_[i] = (x == 0 ? .46 : std::sin(PI * .46 * x) / (PI * x)) * w; } for (double &x : fir_) x /= soma;
        e_.warmStart();
    }
    // um quadro de 48 kHz: escape esquerdo, direito, admissao + turbo, mecanica
    void quadro(double rpm, double gas, bool corte, double *o) {
        static thread_local bool uma = (flushDenormals(), true); (void)uma; e_.hold(rpm, gas, corte); for (int k = 0; k < 2; k++) { double a, b, c, d; e_.step(a, b, c, d); const double x[4] = {a, b, c, d}; for (int q = 0; q < 4; q++) h_[q][p_] = h_[q][p_ + N] = x[q]; p_ = (p_ + 1) % N; }
        for (int q = 0; q < 4; q++) { double s = 0; const double *h = h_[q] + p_; for (int i = 0; i < N; i++) s += fir_[i] * h[i]; o[q] = std::isfinite(s) ? s : 0; }
    }
    double pressao() const { return e_.telemetry().boost; }
};
}
