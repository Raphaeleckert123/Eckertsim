// Ajusta o motor simulado (gases.h) as ordens medidas na onboard do MC50 (mesmo K20 do MC40, so numeros). ajusta_k20 <segundos>
// Por fora: medidas do motor. Por dentro: mistura do microfone (escape aberto, admissao, mecanica) e uma curva suave de 6 faixas, igual nos 3 giros.
#include "gases.h"
#include <complex>
#include <random>
using namespace gases; typedef std::array<double, 14> Ord; constexpr int NG = 6;      // giros 0 a 2: MC50; 3 a 5: MC40 #5
static const double HM[14] = {.5, 1, 1.5, 2, 2.5, 3, 3.5, 4, 5, 6, 7, 8, 10, 12}, RPM[NG] = {5700, 6750, 7700, 5329, 5964, 6541}, FX[6] = {120, 300, 700, 1400, 2600, 4500};
static const Ord REAL[NG] = {{-23, -18, -22, 0, -22, -22, -18, -12, -24, -14, -27, -26, -31, -33}, {-24, -22, -22, 0, -18, -24, -23, -9, -30, -20, -33, -24, -29, -37}, {-26, -26, -28, 0, -18, -25, -28, -18, -32, -24, -34, -25, -32, -40}, {-11, -11, -10, 0, -10, -10, -18, -7, -18, -9, -22, -10, -23, -23}, {-17, -20, -15, 0, -15, -27, -24, -9, -28, -20, -28, -22, -30, -30}, {-21, -29, -18, 0, -18, -33, -27, -18, -33, -29, -33, -30, -33, -41}};
constexpr int NP = 13, NM = 14, JAN = 6;      // JAN janelas de 8 ciclos
typedef std::array<double, NP> Par; typedef std::array<double, NM> Mix; typedef std::array<std::array<std::array<std::complex<double>, 3>, 14>, JAN> Espectro;
static const Par LO = {.12, .12, .12, .12, .15, .3, .050, 1200, 2500, .5, .3, .9, .01}, HI = {1.0, 1.0, 1.0, 1.0, 1.2, 2.2, .090, 9000, 13000, 1.6, 1.8, 1.5, .10};
static EngineSpec motor(const Par &p) { EngineSpec s = k20(); s.cyl = layout(even(4), {0, 0, 0, 0}, {p[0], p[1], p[2], p[3]}); s.exhaust = {{p[4], p[6], p[7], .95}, {p[5], p[6], p[8], .97}}; s.steep = p[9]; s.boostBar = p[10]; s.breath = p[11]; s.burnVar = p[12]; return s; }
static std::array<Espectro, NG> simula(const Par &p) {
    std::array<Espectro, NG> r; for (int k = 0; k < NG; k++) { Engine e(motor(p), false); e.warmStart(); const double T = 120 / RPM[k]; for (int i = 0; i < (int)(.7 * SR); i++) { double a, b, c, d; e.hold(RPM[k], 1); e.step(a, b, c, d); }
        const int n = (int)std::lround(8 * T * SR); for (auto &w : r[k]) { for (auto &o : w) o.fill(0); std::array<std::complex<double>, 14> g, z; for (int o = 0; o < 14; o++) { z[o] = 1; g[o] = std::polar(1., -2 * PI * HM[o] * RPM[k] / 60 / SR); }
            for (int i = 0; i < n; i++) { double a, b, c, d; e.hold(RPM[k], 1); e.step(a, b, c, d); const double x = .5 * (a + b), h = .5 - .5 * std::cos(2 * PI * i / n); for (int o = 0; o < 14; o++) { const auto q = z[o] * h; w[o][0] += q * x; w[o][1] += q * c; w[o][2] += q * d; z[o] *= g[o]; } } } }
    return r;
}
static double curva(const Mix &m, double f, int j) {      // cada carro tem o seu microfone: j = 2 ou 8
    int i = 0; while (i < 4 && f > FX[i + 1]) i++; const double u = clampd(std::log(f / FX[i]) / std::log(FX[i + 1] / FX[i]), 0, 1); return m[j + i] * (1 - u) + m[j + 1 + i] * u; }
static Ord ordens(const Espectro &e, const Mix &m, int k) { const double rpm = RPM[k]; const int j = k < 3 ? 2 : 8; Ord r; for (int o = 0; o < 14; o++) { double s = 0; for (auto &w : e) s += std::norm(w[o][0] + m[0] * w[o][1] + m[1] * w[o][2]); r[o] = 10 * std::log10(s + 1e-20) + curva(m, HM[o] * rpm / 60, j); } const double z = r[3]; for (double &x : r) x -= z; return r; }
static double erro(const std::array<Espectro, NG> &e, const Mix &m, unsigned fora, double *so = nullptr) { double s = 0; int n = 0; for (int k = 0; k < NG; k++) { if ((fora >> k & 1) != (so != nullptr)) continue; const Ord a = ordens(e[k], m, k); for (int o = 0; o < 14; o++) if (o != 3) { const double d = a[o] - REAL[k][o]; s += so ? d * d : std::min(d * d, 400.); n++; } } if (so) return std::sqrt(s / n); double g = 0; for (int i = 2; i < NM; i++) g += m[i] * m[i]; return std::sqrt(s / n + .002 * g); }
int main(int n, char **a) {
    const double seg = n > 1 ? atof(a[1]) : 40; const unsigned fora = n > 2 ? atoi(a[2]) : 0;      /* bits dos giros escondidos */ Par p0 = {.36, .40, .40, .36, .55, 1.25, .070, 5200, 8500, 1.1, 1.0, 1.15, .04}; Mix m0 = {.75, .55};
    std::mutex mx; Par mp = p0; Mix mm = m0; const auto e0 = simula(p0); double me = erro(e0, m0, fora); std::printf("antes, sem ajuste: erro %.1f dB\n", me); int total = 0; const auto t0 = std::chrono::steady_clock::now(); auto passou = [&] { return std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count(); };
    std::vector<std::thread> fs; for (int f = 0; f < 4; f++) fs.emplace_back([&, f] { flushDenormals(); std::mt19937 g(11 + f); std::normal_distribution<double> N; std::uniform_real_distribution<double> U; bool prim = true;
        while (passou() < seg) { Par p; Mix m; { std::lock_guard<std::mutex> l(mx); p = mp; m = mm; } const double q = passou() / seg, am = .30 * (1 - q) + .03; if (!prim || f) { const bool longe = U(g) < .25 * (1 - q); for (int i = 0; i < NP; i++) if (longe || U(g) < .35) p[i] = longe ? LO[i] + U(g) * (HI[i] - LO[i]) : clampd(p[i] + N(g) * am * (HI[i] - LO[i]) * .5, LO[i], HI[i]); } prim = false;
            const auto e = simula(p); double er = erro(e, m, fora); for (int i = 0; i < 1000; i++) { Mix t = m; const int k = (int)(U(g) * NM); if (k < 2) t[k] = clampd(t[k] * std::exp(N(g) * .4) + .01 * N(g), 0, 2); else t[k] = clampd(t[k] + N(g) * 2.5, -14, 14); const double x = erro(e, t, fora); if (x < er) er = x, m = t; }
            std::lock_guard<std::mutex> l(mx); total++; if (er < me) me = er, mp = p, mm = m; } }); for (auto &t : fs) t.join();
    const auto e = simula(mp); double q = 0; std::printf("%d motores testados. depois: erro %.1f dB\nmotor:", total, erro(e, mm, fora)); for (double x : mp) std::printf(" %.4g,", x); std::printf("\nmistura:"); for (double x : mm) std::printf(" %.3g,", x); if (fora) std::printf("\ngiros escondidos do ajuste: erro %.1f dB, antes %.1f", erro(e, mm, fora, &q), erro(e0, m0, fora, &q)); std::puts("");
    for (int k = 0; k < NG; k++) { const Ord x = ordens(e[k], mm, k); std::printf("%.0f real ", RPM[k]); for (double y : REAL[k]) std::printf("%4.0f", y); std::printf("\n     simul"); for (double y : x) std::printf("%4.0f", y); std::puts(""); }
}
