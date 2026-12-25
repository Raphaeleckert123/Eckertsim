// Mesa de som. Sem argumento de mesa grava a saida crua (para comparar bit a bit com a versao anterior); com MESA mede o que cada nivel muda.
#include <algorithm>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <memory>
#include "sound.h"
#include "rodagem.h"
static std::vector<float> toca(int cyl, int mic, int canal, double nivel) {
    auto S = std::make_unique<RaceSound>(); auto R = std::make_unique<Rodagem>(); std::vector<float> o;
#ifdef MESA
    if (canal >= 0) { S->mesa.alvo[canal] = S->mesa.v[canal] = nivel; R->mesa.alvo[canal] = R->mesa.v[canal] = nivel; }
#endif
    double rpm = 3000; int gear = 2; const double rm = cyl == 4 ? 7900 : 12000;
    for (int i = 0; i < 700; i++) { const double t = i * .01; const bool pe = std::fmod(t, 3.5) < 2.4; rpm += pe ? rm * .006 : -rm * .007; if (rpm > rm * .95) { rpm *= .75; gear++; } rpm = std::max(rpm, 2000.); if (!pe && gear > 2 && rpm < rm * .45) { gear--; rpm *= 1.3; }
        std::vector<SoundCar> c(2); for (int k = 0; k < 2; k++) { c[k].pos = {t * 50 + k * 14, k * 3., 0}; c[k].vel = {50, 0, 0}; c[k].fwd = {1, 0, 0}; c[k].rpm = rpm * (k ? .93 : 1); c[k].thr = pe; c[k].gear = std::min(gear, 6); c[k].cyl = cyl; c[k].rmax = rm; c[k].gap = 2; c[k].amb = .5; }
        std::vector<CarroSom> r(1); r[0].pos = c[0].pos; for (int w = 0; w < 4; w++) { r[0].r[w].v = 50; if (i > 100 && i < 160) r[0].r[w].zebra = .7; if (i > 200 && i < 260) r[0].r[w].rho = 1.7, r[0].r[w].desl = 5; if (i > 300 && i < 360) r[0].r[w].chao = 1 + w % 3; if (i > 500) r[0].r[w].filme = 1; } if (i > 400 && i < 440) r[0].fundo = .5; if (i > 450 && i < 480) r[0].muro = 1; r[0].hit = i > 485 && i < 490 ? .8 : 0;
        const V3 ouv = mic == 3 ? V3{170, -9, 1} : mic == 2 ? c[0].pos + V3{-7, 0, 2} : c[0].pos + V3{0, 0, .7}; std::vector<float> b(960, 0.f); S->render(c, mic, ouv, {0, -1, 0}, mic == 3 ? V3{} : V3{50, 0, 0}, 480, b.data()); R->render(r, mic, ouv, {0, -1, 0}, cyl == 4, i > 550 ? 20 : 0, 480, b.data()); o.insert(o.end(), b.begin(), b.end()); }
    return o; }
static double db(const std::vector<float> &x) { double s = 0; for (float a : x) s += a * a; return 10 * std::log10(s / x.size() + 1e-12); }
int main(int, char **) {
#ifndef MESA
    for (int c : {4, 6}) for (int m = 0; m < 4; m++) { const auto o = toca(c, m, -1, 1); unsigned long long h = 1469598103934665603ull; for (float f : o) { unsigned u; std::memcpy(&u, &f, 4); h = (h ^ u) * 1099511628211ull; } std::printf("%d cil mic %d %016llx %.2f dB\n", c, m, h, db(o)); } return 0;
#else
    int ruim = 0; for (int c : {4, 6}) { const auto a = toca(c, 0, -1, 1), a3 = toca(c, 3, -1, 1); const double A = db(a); for (int k = 0; k < MS_N; k++) { const auto z = toca(c, 0, k, 0), d = toca(c, 0, k, 2), f = toca(c, 3, k, 0); std::vector<float> e(a.size()), e3(a.size()); bool fin = true; for (size_t i = 0; i < a.size(); i++) { e[i] = a[i] - z[i]; e3[i] = a3[i] - f[i]; fin &= std::isfinite(z[i]) && std::isfinite(d[i]) && std::fabs(d[i]) < 3; }
        const bool ok = fin && (db(e) > -75 || db(e3) > -75 || k == MS_AMBIENTE || (c == 6 && (k == MS_CARROCERIA || k == MS_ESTALO || k == MS_JATO))); ruim += !ok; std::printf("%s %d cil %-28s mudo tira %6.1f dentro, %6.1f fora; total %.1f -> mudo %.1f, dobro %.1f dB\n", ok ? "ok   " : "FALHA", c, Mesa::I[k].nome, db(e), db(e3), A, db(z), db(d)); } } return ruim;
#endif
}
