// Volta do piloto automatico com o MC40 contra a volta real (data/mc40_volta_real.csv). Uso: volta_test pista.trk ritmo [mu cla cda massa potencia]
#include <cstdio>
#include <cstdlib>
#include "autopilot.h"
int main(int n, char **a) {
    Track t; std::string e; if (n < 3 || !t.load(a[1], e)) return 1; Car c; c.c = mc40_spec(); if (n > 3) c.c.mu = atof(a[3]); if (n > 4) c.c.cla = atof(a[4]); if (n > 5) c.c.cda = atof(a[5]); if (n > 6) c.c.mass = atof(a[6]); if (n > 7) c.c.power = atof(a[7]) * 1e3;
    c.reset(t, t.length() - 150, 0, 50); Autopilot d; d.prepare(t, c.c); d.target = 120; d.pace = atof(a[2]); double T = 0, p = -1; int v0 = c.laps;
    while (T < 240 && c.laps < v0 + 3) { c.step(t, d.drive(t, c), .0005); T += .0005; if (c.laps == v0 + 2 && T - p > .1) { p = T; std::printf("%.2f %.1f %.1f %d %.0f\n", T, c.s, c.speed() * 3.6, c.gear, c.rpm); } }
}
