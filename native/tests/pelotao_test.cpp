// Pelotao da Indy passando pelo microfone da beira da pista: quanto o volume sobe e desce a cada carro (janelas de 40 ms). Uso: pelotao_test <afastamento> <altura>
#include <algorithm>
#include <cstdio>
#include <cstdlib>
#include "sound.h"
int main(int n, char **a) {
    const double lat = n > 1 ? atof(a[1]) : 10, alt = n > 2 ? atof(a[2]) : 1.2, V = 97; RaceSound S; std::vector<double> db;
    for (int q = 0; q < 25 * 15; q++) { std::vector<SoundCar> cs; for (int i = 0; i < 33; i++) { SoundCar c; c.pos = {q * .04 * V - 180 - i * 28. - 9 * std::sin(i * 2.4), i % 2 ? 1.5 : -1.5, .4}; c.vel = {V, 0, 0}; c.fwd = {1, 0, 0}; c.rpm = 11000 + 90 * std::sin(i * 1.7); c.thr = 1; c.gear = 6; c.cyl = 6; c.rmax = 12000; cs.push_back(c); }
        std::vector<float> o(1920 * 2); S.render(cs, MIC_TRACK, {0, lat, alt}, {1, 0, 0}, {0, 0, 0}, 1920, o.data()); double e = 0; for (float x : o) e += x * x; db.push_back(10 * std::log10(e / o.size() + 1e-9)); }
    auto faixa = [&](int i, int j) { std::vector<double> v(db.begin() + i, db.begin() + j); std::sort(v.begin(), v.end()); return std::pair<double, double>(v[v.size() / 10], v[v.size() * 9 / 10]); };
    auto m = faixa(60, 220), f = faixa(355, 375); std::printf("no meio do pelotao: %.1f a %.1f dB (sobe e desce %.1f) | depois que passou: %.1f\n", m.first, m.second, m.second - m.first, f.second); return 0;
}
