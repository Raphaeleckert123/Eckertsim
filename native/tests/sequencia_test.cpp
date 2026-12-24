// Varias voltas seguidas do MC40: tempo, temperatura e desgaste do pneu. Uso: sequencia_test pista ritmo voltas [mu janela gasta]
#include <algorithm>
#include <cstdio>
#include <cstdlib>
#include "autopilot.h"
int main(int n, char **a) {
    Track t; std::string e; if (n < 4 || !t.load(a[1], e)) return 1; Car c; c.c = mc40_spec(); if (n > 4) c.c.mu = atof(a[4]); if (n > 5) c.c.janela = atof(a[5]); if (n > 6) c.c.gasta = atof(a[6]); if (n > 7) c.c.queda = atof(a[7]); if (n > 8) c.c.esquenta = atof(a[8]); if (n > 9) c.c.t_bom = atof(a[9]);
    c.reset(t, t.length() - 150, 0, 50); Autopilot d; d.prepare(t, c.c); d.target = 120; d.pace = atof(a[2]); double T = 0, t0 = 0, mx = 0; int v = c.laps; const int fim = v + atoi(a[3]) + 1; std::printf("ritmo %s:", a[2]);
    while (T < 900 && c.laps < fim) { c.step(t, d.drive(t, c), .0005); T += .0005; for (double x : c.tb) mx = std::max(mx, x); if (c.laps != v) { if (v != fim - atoi(a[3]) - 1) std::printf("  %.2f (%.0fC %.0f%%)", T - t0, mx, 100 * *std::max_element(c.gasto, c.gasto + 4)); t0 = T; v = c.laps; mx = 0; } } std::puts("");
}
