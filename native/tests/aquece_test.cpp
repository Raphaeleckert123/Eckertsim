// Aquecimento de pneu na amarela: com e sem serpentear. Uso: aquece_test pista.trk [segundos de amarela] [semente]
#define private public
#include <cstdio>
#include <cstdlib>
#include "race.h"
int main(int a, char **v) {
    Track t; std::string e; if (a < 2 || !t.load(v[1], e)) return 1; const double dur = a > 2 ? atof(v[2]) : 150; const int n = t.has_line() ? 20 : 33; const unsigned sem_ = a > 3 ? atoi(v[3]) : 2; double tb[2] = {}, amp = 0; int toq[2] = {}, ruim = 0;
    for (int m = 0; m < 2; m++) {
        Car me; if (t.has_line()) me.c = mc40_spec(); Race R; R.laps = 60; R.esquenta_pneu = m; R.setup(t, &me, n, 0, sem_); double t0 = -1, menor = 99; int batidos = 0; long i = 0; std::vector<double> off0(n, 0); int t_ini = 0; double mx = 0, naf = 0; long nn = 0;
        for (; i < 400000; i++) { R.step(t, nullptr); const double T = i * .001; if (t0 < 0 && T > 40 && R.phase == Race::GREEN) { t0 = T; R.yellow(R.car[n - 1]->s, R.car[n - 1]->lat); R.inc_car_ = -1; t_ini = R.touches; }
            if (t0 > 0) { for (int k = 0; k < n; k++) { mx = std::max(mx, R.drv[k].aq); naf += R.drv[k].aq > .5; nn++; if (R.drv[k].aq > .5) menor = std::min(menor, R.car[k]->wall_gap); } if (T > t0 + dur || R.phase == Race::GREEN) break; } }
        double s = 0; int q = 0; for (int k = 0; k < n; k++) if (!R.drv[k].out && !R.drv[k].crash) { for (int w = 0; w < 4; w++) s += R.car[k]->tb[w] / 4; q++; } else batidos++;
        tb[m] = s / q; toq[m] = R.touches - t_ini; std::printf("%s: %.0f s de amarela, pneu %.1f C em media, serpenteando %.0f%% do tempo, toques %d, fora %d, menor folga do muro %.2f m, fila %d\n", m ? "com" : "sem", i * .001 - t0, tb[m], 100. * naf / nn, toq[m], batidos, menor, (int)R.queue.size());
    }
    const bool ok = tb[1] > tb[0] + 1 && toq[1] <= toq[0] + 2; std::puts(ok ? "ok" : "FALHA"); return !ok; }
