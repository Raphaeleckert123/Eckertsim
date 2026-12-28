// Ritmo dos pilotos em pista mista: volta de cada um, prova limpa. Uso: ritmo_test <trk> <mc40|road> [carros] [voltas] [nivel] [semente]
#include <cstdlib>
#include "../src/race.h"
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <algorithm>
int main(int a, char **v) {
    Track t; std::string e; if (!t.load(v[1], e)) { std::printf("%s\n", e.c_str()); return 1; } const bool mc = !std::strcmp(v[2], "mc40"), mrx = !std::strcmp(v[2], "mrx"); const int n = a > 3 ? atoi(v[3]) : 20, nv = a > 4 ? atoi(v[4]) : 6;
    Car me; me.c = mc ? mc40_spec() : mrx ? mrx_spec() : !std::strcmp(v[2], "sigma") ? sigma_spec() : road_spec(); if (getenv("USO")) { me.c.uso = atof(getenv("USO")); me.c.freia = atof(getenv("FREIA")); me.c.traciona = atof(getenv("TRAC")); } if (getenv("APERTA")) me.c.aperta = atof(getenv("APERTA")); if (getenv("MU")) { me.c.mu = atof(getenv("MU")); me.c.cda = atof(getenv("CDA")); } Race R; R.laps = nv; R.nivel = a > 5 ? atof(v[5]) : 1; R.setup(t, &me, n, n - 1, a > 6 ? atoi(v[6]) : 3); const double L = t.length();
    std::vector<std::vector<double>> tv(n); std::vector<double> t0(n, -1); std::vector<int> vl(n, -99); double lim = 60 + 100. * nv, am = 0; int k = 0;
    for (; R.clock < lim; k++) { R.step(t, nullptr); if (R.phase == Race::YELLOW && am == 0) { std::printf("batida em t %.0f s %.0f lat %.1f:", R.clock, R.inc_s, R.inc_lat); for (int i = 0; i < n; i++) if (R.drv[i].crash || R.car[i]->hit > .1 || R.car[i]->speed() < 8) std::printf(" [%d s %.0f lat %.1f v %.0f crash %d]", i, R.car[i]->s, R.car[i]->lat, R.car[i]->speed(), R.drv[i].crash); std::printf(" // "); if (a > 7) return 0; } am += R.phase == Race::YELLOW ? .001 : 0; if (k % 10) continue; for (int i = 0; i < n; i++) { const int q = (int)std::floor(R.progress(i) / L); if (q > vl[i]) { if (t0[i] > 0 && q >= 2) tv[i].push_back(R.clock - t0[i]); t0[i] = R.clock; vl[i] = q; } } }
    double prev = 0; { Autopilot p; p.prepare(t, me.c); for (double s = 0; s < L; s += 1) prev += 1 / std::max(3., p.planned(s)); }
    std::vector<double> best, med; for (auto &x : tv) if (x.size()) { auto y = x; std::sort(y.begin(), y.end()); best.push_back(y[0]); med.push_back(y[y.size() / 2]); } std::sort(best.begin(), best.end()); std::sort(med.begin(), med.end());
    if (best.empty()) { std::printf("sem voltas\n"); return 1; } std::printf("%s nivel %.2f, %d carros: melhor volta %.2f, volta tipica do mais rapido %.2f, do pelotao %.2f, do ultimo %.2f | volta prevista %.2f | amarela %.0f s, toques %d\n", v[2], R.nivel, n, best[0], med[0], med[med.size() / 2], med.back(), prev, am, R.touches);
}
