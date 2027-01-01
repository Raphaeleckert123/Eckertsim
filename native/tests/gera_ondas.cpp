// Gera native/src/som/motores/ondas/<carro>.h: as ordens do motor de um carro em 12 giros, com e sem pe, e o ruido que sobra. Sai tudo da simulacao de gases com a ficha dele
// (motores/fichas_gases.h); nao usa gravacao. Uso: gera_ondas <numero do SOM_> <nome> saida.h
#include <complex>
#include <cstdio>
#include "som/motores/fichas_gases.h"
#include "som/timbre.h"
int main(int n, char **a) {
    gases::Ficha f; if (n < 4 || !gases::ficha(atoi(a[1]), f)) return 9; constexpr int R = 12, NO = 128; const double PI2 = 6.283185307179586, g0 = 2000, passo = (f.s.redline * 1.02 - g0) / (R - 1);
    static std::complex<double> C[2][R][NO]; static double rui[2][R][6]; std::atomic<int> vez{0}; std::vector<std::thread> T;
    for (int t = 0; t < 4; t++) T.emplace_back([&] { for (int q; (q = vez++) < 2 * R;) {
        const int k = q / R, g = q % R; const double rpm = g0 + g * passo; gases::Motor m(f.s); double o[4]; const double P = 48000 * 120 / rpm; const int N = (int)std::lround(P * 64); for (int i = 0; i < 36000; i++) m.quadro(rpm, k ? .02 : 1, false, false, o);
        std::vector<double> x(N); for (double &v : x) { m.quadro(rpm, k ? .02 : 1, false, false, o); v = o[0] + .48 * o[1] + .8 * o[2] + .2 * o[3]; } std::vector<double> y = x;
        for (int h = 1; h <= NO && h * rpm / 120 < 14000; h++) { std::complex<double> c = 0; const std::complex<double> w = std::polar(1., -PI2 * h / P); std::complex<double> r = 1; for (int i = 0; i < N; i++) { c += x[i] * r; r *= w; } c *= 2. / N; C[k][g][h - 1] = c; r = 1; for (int i = 0; i < N; i++) { y[i] -= (c * std::conj(r)).real(); r *= w; } }
        for (int b = 0; b < 6; b++) { const double fq = PI2 * NOI_F[b] / 48000, al = std::sin(fq) / 1.8, a0 = 1 + al; double z1 = 0, z2 = 0, s = 0; for (double v0 : y) { const double v = al / a0 * v0 + z1; z1 = z2 + 2 * std::cos(fq) / a0 * v; z2 = -al / a0 * v0 - (1 - al) / a0 * v; s += v * v; } rui[k][g][b] = std::sqrt(s / N); }
    } });
    for (auto &t : T) t.join();
    for (int k = 0; k < 2; k++) for (int h = 0; h < NO; h++) { double q[R]; for (int g = 0; g < R; g++) { const int i = std::max(0, g - 1), j = std::min(R - 1, g + 1); q[g] = std::sqrt((std::norm(C[k][i][h]) + 2 * std::norm(C[k][g][h]) + std::norm(C[k][j][h])) / 4); } for (int g = 0; g < R; g++) C[k][g][h] = std::polar(q[g], std::arg(C[k][g][h])); }      // alisa de um giro para o outro: sem degrau na subida
    auto eq = [&](double h) { int i = 0; while (i < gases::EQ_N - 2 && h > gases::EQ_F[i + 1]) i++; const double u = std::clamp(std::log(h / gases::EQ_F[i]) / std::log(gases::EQ_F[i + 1] / gases::EQ_F[i]), 0., 1.); return std::pow(10, (f.eq[i] * (1 - u) + f.eq[i + 1] * u) / 20); };
    FILE *s = std::fopen(a[3], "w"); std::fprintf(s, "// Gerado por native/tests/gera_ondas.cpp a partir de fichas_gases.h (simulacao de gases, sem gravacao). Nao editar a mao.\n#pragma once\nnamespace onda_%s {\ninline constexpr signed char ORDEM[2][12][128] = {", a[2]); double nr[2][R];
    for (int k = 0; k < 2; k++) { double alvo = 0; for (float q : K20_TAB[k][1]) alvo += q * q; alvo = std::sqrt(alvo / TAB_N); std::fprintf(s, "{"); for (int g = 0; g < R; g++) { const double rpm = g0 + g * passo; double e = 0; for (int h = 0; h < NO; h++) { C[k][g][h] *= eq((h + 1) * rpm / 120); e += std::norm(C[k][g][h]) / 2; } nr[k][g] = alvo * (.72 + .28 * g / (R - 1)) / std::sqrt(e); std::fprintf(s, "{"); for (int h = 0; h < NO; h++) std::fprintf(s, "%d,", std::max(-99, (int)std::lround(20 * std::log10(std::abs(C[k][g][h]) * nr[k][g] + 1e-9)))); std::fprintf(s, "},\n"); } std::fprintf(s, "},"); }
    std::fprintf(s, "};\ninline constexpr short FASE[2][128] = {"); for (int k = 0; k < 2; k++) { std::fprintf(s, "{"); for (int h = 0; h < NO; h++) { const auto c = C[k][R - 4][h]; std::fprintf(s, "%d,", (int)std::lround(std::arg(c * std::complex<double>(0, 1)) * 360 / PI2)); } std::fprintf(s, "},"); }
    std::fprintf(s, "};\ninline constexpr float RUIDO[2][12][6] = {"); for (int k = 0; k < 2; k++) { std::fprintf(s, "{"); for (int g = 0; g < R; g++) { std::fprintf(s, "{"); for (int b = 0; b < 6; b++) { const double al = std::sin(PI2 * NOI_F[b] / 48000) / 1.8, ga = .577 * std::sqrt(al / (1 + al)); std::fprintf(s, "%.3gf,", std::min(.9, f.chiado * rui[k][g][b] * eq(NOI_F[b]) * nr[k][g] / ga)); } std::fprintf(s, "},"); } std::fprintf(s, "},"); }
    std::fprintf(s, "};\ninline constexpr OndaNumeros N = {%.1f, %.3f, ORDEM, FASE, RUIDO};\n}\n", g0, passo); std::fclose(s);
}
