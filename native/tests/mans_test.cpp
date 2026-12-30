// Largada Le Mans em Taruma, qualquer carro: quem sai da vaga, em quanto tempo, toques e batidas. mans_test <trk> carros semente [carro]
#include <cstdio>
#include <cstdlib>
#include "race.h"
#include "sala.h"
int main(int a, char **v) {
    Track t; std::string e; if (!t.load(v[1], e)) return 9; int n = std::atoi(v[2]); Car me; const auto *mod = rede::modelo(a > 4 ? v[4] : "mc40"); if (!mod) return 8; me.c = mod->faz(); Race R; R.mans = true; R.laps = 3; R.setup(t, &me, n, n / 2, std::atoi(v[3])); const int n0 = n; n = R.n(); if (n0 > Race::MANS_N && n != Race::MANS_N) { std::printf("FALHA grid Le Mans %d passou das %d vagas\n", n, Race::MANS_N); return 7; } if (std::atoi(v[3]) == 1) for (int i = 0; i < n; i++) std::printf("  %2d s %.1f lat %.2f volta %d sai %.1f\n", i, R.car[i]->s, R.car[i]->lat, R.drv[i].turns, R.drv[i].sai_vaga);
    double toque = 0; int hits = 0; std::vector<double> foi(n, 0); double mexeu = 0; for (int k = 0; k < 100000; k++) { R.step(t, nullptr); for (int i = 0; i < n; i++) { const Car &c = *R.car[i]; if (R.na_vaga(i)) mexeu = std::max(mexeu, c.speed()); if (!foi[i] && c.lat > -4.5 && c.speed() > 5) foi[i] = R.clock; if (c.hit > .25) { hits++; toque = std::max(toque, c.hit); } } }
    int cr = 0, par = 0; double pr = 1e9, ul = 0; for (int i = 0; i < n; i++) { cr += R.drv[i].crash > 0 || R.drv[i].out; par += !foi[i]; pr = std::min(pr, foi[i]); ul = std::max(ul, foi[i]); if (R.drv[i].crash || R.drv[i].out || !foi[i]) std::printf("   carro %d crash %d s %.0f lat %.1f v %.1f avaria %.2f\n", i, R.drv[i].crash, R.car[i]->s, R.car[i]->lat, R.car[i]->speed(), R.car[i]->avaria()); }
    std::printf("%d carros semente %s: sairam de %.1f a %.1f s, presos %d, batidos %d, toque max %.2f, parado mexeu %.2f m/s, amarelas %d, lider %.0f m\n", n, v[3], pr, ul, par, cr, toque, mexeu, R.yellows, R.progress(0)); return par + cr;
}
