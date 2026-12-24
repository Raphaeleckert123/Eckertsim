// Conta quantas vezes cada carro inverte o lado (mais de 0,8 m) em plena reta: serpente_test pista.trk carros voltas semente
#include <cstdio>
#include <cstdlib>
#include "race.h"
int main(int a, char **v) {
    Track t; std::string e; if (!t.load(v[1], e)) return 1; const int n = atoi(v[2]), nv = atoi(v[3]); Car me; me.c = road_spec(); Race R; R.laps = nv; R.setup(t, &me, n, std::min(10, n - 1), atoi(v[4])); R.laps = nv; R.rule = 0;
    std::vector<double> ex(n, 0), dir(n, 0), lat(n, 0); std::vector<int> on(n, 0), inv(n, 0); int trechos = 0, com = 0; long k = 0; std::vector<double> t0(n, 0);
    while (R.clock < 95 * nv + 40) { R.step(t, nullptr); if (++k % 50 || R.clock < R.green + 20 || R.green < 0) continue;
        for (int i = 0; i < n; i++) { if (R.drv[i].out) continue; const Car &c = *R.car[i]; double w[9]; (void)w; const double s = c.s; bool reta = c.speed() > 40; for (double x = 0; x <= 60 && reta; x += 20) { double h0 = s + x, h1 = s + x + 12; const V3 p = t.at(h0, 0), q = t.at(h0 + 6, 0), r = t.at(h1, 0); const double a1 = std::atan2(q.y - p.y, q.x - p.x), a2 = std::atan2(r.y - q.y, r.x - q.x); if (std::fabs(std::remainder(a2 - a1, 6.283185307)) / 6 > 1 / 350.) reta = false; }
            if (!reta) { on[i] = 0; continue; } if (!on[i]) { on[i] = 1; ex[i] = c.lat; dir[i] = 0; trechos++; continue; }
            const double d = c.lat - ex[i]; if (dir[i] == 0) { if (std::fabs(d) > .8) { dir[i] = d > 0 ? 1 : -1; ex[i] = c.lat; } } else if (d * dir[i] > 0) ex[i] = c.lat; else if (std::fabs(d) > .8) { inv[i]++; if (std::fabs(R.drv[i].off) > .3) com++; if (getenv("VER")) printf("car %d t %.1f s %.0f lat %.1f (extremo %.1f) off %.2f prog %.0f fase %d passe %d v %.0f lugar %d\n", i, R.clock-R.green, c.s, c.lat, ex[i], R.drv[i].off, R.progress(i), R.phase, R.drv[i].pass, c.speed()*3.6, R.place[i]); dir[i] = -dir[i]; ex[i] = c.lat; } } if (R.over) { bool f = true; for (int i = 0; i < n; i++) f &= R.drv[i].fin || R.drv[i].out; if (f) break; } }
    int s = 0, m = 0, ps = 0; for (int i = 0; i < n; i++) { s += inv[i]; m = std::max(m, inv[i]); ps += R.drv[i].passes; } printf("%s semente %s: inversoes em reta %d (%.2f por carro por volta, pior %d), fora da linha ideal %d, trechos %d, passagens tentadas %d\n", v[1], v[4], s, (double)s / n / nv, m, com, trechos, ps); return 0; }
