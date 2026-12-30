// Gera native/src/som/motores/sigma_v8_tab.h: um ciclo (720 graus) do V8 por giro e carga, mais o ruido em 6 bandas, tirados da simulacao de gases.
// Uso: gera_v8 saida.h . Leva menos de um minuto. Nao usa gravacao nenhuma.
#include <cstdio>
#include <complex>
#include "som/gases.h"
#include "som/timbre.h"
int main(int n, char **a) {
    if (n < 2) return 9; constexpr int R = 5; const double G[R] = {2400, 3600, 4800, 5900, 6800}; const double PI2 = 6.283185307179586; std::vector<double> W[2][R]; double rui[2][R][6]; std::vector<std::thread> T;
    for (int k = 0; k < 2; k++) for (int g = 0; g < R; g++) T.emplace_back([&, k, g] {
        gases::Motor m(gases::v8()); double o[4]; const double P = 48000 * 120 / G[g]; const int ciclos = 60, N = (int)std::lround(P * ciclos); for (int i = 0; i < 48000; i++) m.quadro(G[g], k ? .02 : 1, false, false, o);
        std::vector<double> x(N); for (double &q : x) { m.quadro(G[g], k ? .02 : 1, false, false, o); q = o[0] + .48 * o[1] + .25 * o[2] + .2 * o[3]; }
        // ordens do ciclo (meia em meia volta) ate 5,5 kHz; o que sobra e o ruido
        std::vector<double> w(TAB_N), y = x; const int M = std::min(200, (int)(5500 / (G[g] / 120))); for (int h = 1; h <= M; h++) { std::complex<double> c = 0; for (int i = 0; i < N; i++) c += x[i] * std::polar(1., -PI2 * h * i / P); c *= 2. / N; for (int i = 0; i < TAB_N; i++) w[i] += (c * std::polar(1., PI2 * h * i / TAB_N)).real(); for (int i = 0; i < N; i++) y[i] -= (c * std::polar(1., PI2 * h * i / P)).real(); }
        for (int b = 0; b < 6; b++) { const double f = PI2 * NOI_F[b] / 48000, al = std::sin(f) / 1.8, a0 = 1 + al; double z1 = 0, z2 = 0, s = 0; for (double q : y) { const double v = al / a0 * q + z1; z1 = z2 + 2 * std::cos(f) / a0 * v; z2 = -al / a0 * q - (1 - al) / a0 * v; s += v * v; } rui[k][g][b] = std::sqrt(s / N); }
        W[k][g] = w; });
    for (auto &t : T) t.join();
    // mesmo volume do K20 a bordo: com pe e sem pe
    double alvo[2]; for (int k = 0; k < 2; k++) { double s = 0; for (float q : K20_TAB[k][1]) s += q * q; alvo[k] = std::sqrt(s / TAB_N); }
    FILE *f = std::fopen(a[1], "w"); std::fprintf(f, "// Gerado por native/tests/gera_v8.cpp (simulacao de gases, sem gravacao). Nao editar a mao.\n#pragma once\nstatic const float V8_RPM[%d] = {", R); for (double g : G) std::fprintf(f, "%.0f,", g); std::fprintf(f, "};\nstatic const float V8_TAB[2][%d][1024] = {", R);
    double nr[2][R]; for (int k = 0; k < 2; k++) { std::fprintf(f, "{"); for (int g = 0; g < R; g++) { double s = 0; for (double q : W[k][g]) s += q * q; s = std::sqrt(s / TAB_N); nr[k][g] = alvo[k] * (.80 + .20 * G[g] / 6800) / s; std::printf("carga %d %4.0f rpm: rms %.4f, ruido", k, G[g], s); for (double q : rui[k][g]) std::printf(" %.4f", q / s); std::printf("\n"); std::fprintf(f, "{"); for (double q : W[k][g]) std::fprintf(f, "%.4g,", q * nr[k][g]); std::fprintf(f, "},\n"); } std::fprintf(f, "},"); }
    // o ruido entra depois de uma banda branca (rug_): divide pelo ganho dela
    std::fprintf(f, "};\nstatic const float V8_NOI[2][%d][6] = {", R); for (int k = 0; k < 2; k++) { std::fprintf(f, "{"); for (int g = 0; g < R; g++) { std::fprintf(f, "{"); for (int b = 0; b < 6; b++) { const double al = std::sin(PI2 * NOI_F[b] / 48000) / 1.8, ga = .577 * std::sqrt(al / (1 + al)); std::fprintf(f, "%.4g,", std::min(.9, .5 * rui[k][g][b] * nr[k][g] / ga)); } std::fprintf(f, "},"); } std::fprintf(f, "},"); } std::fprintf(f, "};\n"); std::fclose(f);
}
