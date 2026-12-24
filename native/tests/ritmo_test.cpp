// Varre aderencia do pneu e fracao usada pelo piloto. Uso: ritmo_test pista mu lat freio trac
#include <cstdio>
#include <cstdlib>
#include "autopilot.h"
int main(int a, char **v) {
    Track t; std::string e; if (!t.load(v[1], e)) return 1; CarSpec c = road_spec(); if (a > 5) { c.mu = atof(v[2]); c.uso = atof(v[3]); c.freia = atof(v[4]); c.traciona = atof(v[5]); } Car k; k.c = c; Autopilot p; p.race = true; p.pace = 1; p.prepare(t, c); p.target = 99;
    double x, y; t.racing(t.length() - 300, x, y); k.reset(t, t.length() - 300, x, 40); double muro = 99, tm = 0, mx = 0, mn = 99, gl = 0; int gr = 0;
    for (; tm < 160 && k.laps < 2; tm += .0005) { Controls u = p.drive(t, k); k.step(t, u, .0005); if (tm > 8) { muro = std::min(muro, k.wall_gap); mx = std::max(mx, k.speed()); mn = std::min(mn, k.speed()); gl = std::max(gl, std::fabs(k.omg.z * k.speed()) / 9.81); } gr += k.hit > 0; }
    std::printf("mu %s uso %s freio %s trac %s: volta %.2f  %3.0f-%3.0f km/h  g max %.1f  folga %.2f  batida %d\n", v[2], v[3], v[4], v[5], k.laps >= 2 ? k.last_lap : 999., mn * 3.6, mx * 3.6, gl, muro, gr > 0);
}
