// Depois da bandeirada: todos recolhem ao box sem bater, e o resultado respeita as voltas. Uso: chegada_test <trk> <mc40|road|ir18> carros semente
#include "race.h"
#include <cstdio>
#include <cstdlib>
#include <string>
int main(int a, char **v) {
    Track t; std::string e; if (a < 5 || !t.load(v[1], e)) { std::printf("%s\n", e.c_str()); return 1; } const std::string m = v[2]; const int n = atoi(v[3]); Car eu; eu.c = m == "mc40" ? mc40_spec() : m == "road" ? road_spec() : CarSpec();
    Race R; eu.reset(t, 0, 0, 0); R.setup(t, &eu, n, n / 2, atoi(v[4])); R.laps = 1; double fim = -1, toque = 0; int k = 0;
    for (; R.clock < 900; k++) { R.step(t, nullptr); if (R.over && fim < 0) { fim = R.clock; toque = R.touches; } if (fim > 0 && R.clock > fim + 200) break; }
    int vaga = 0, ruim = 0, ordem = 0; for (int i = 0; i < n; i++) { const Driver &d = R.drv[i]; vaga += d.box == 3 && R.car[i]->speed() < .5; ruim += d.crash || d.out; for (int j = 0; j < n; j++) if (d.fin > 0 && R.drv[j].fin > 0 && d.vfim > R.drv[j].vfim && R.place[i] > R.place[j]) ordem++; if (!(d.box == 3)) std::printf("  carro %d: box %d crash %d fora %d s %.0f lat %.1f v %.1f fin %.0f\n", i, d.box, d.crash, d.out, R.car[i]->s, R.car[i]->lat, R.car[i]->speed(), d.fin); }
    std::printf("%s %s %d carros semente %s: chegada em %.0f s, no box %d, batidos %d, toques depois %.0f, ordem errada %d\n", v[1], v[2], n, v[4], fim, vaga, ruim, R.touches - toque, ordem); return ruim || ordem || vaga < n;
}
