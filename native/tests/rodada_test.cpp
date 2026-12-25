// Rodada: carro atravessado a v m/s; quanto freia (g) a cada 0,5 s e em quanto para. Uso: rodada_test <trk> <road|mc40|ir18>
#include "race.h"
#include <cstdio>
#include <cstring>
int main(int a, char **v) { Track t; std::string e; if (a < 3 || !t.load(v[1], e)) return 1; const CarSpec sp = !strcmp(v[2], "mc40") ? mc40_spec() : !strcmp(v[2], "road") ? road_spec() : CarSpec();
    const double L = t.length(); struct P { const char *n; double th, br, cl; }; const P ps[] = {{"solto", 0, 0, 0}, {"freio", 0, 1, 1}, {"acelerando", 1, 0, 0}, {"meio freio", 0, .4, 0}};
    for (double v0 : {60., 30.}) for (double ang : {30., 60., 90., 135., 180.}) for (auto &p : ps) { Car c; c.c = sp; c.c.abs = c.c.tc = 0; c.reset(t, L - 150, 0, v0); const double h = ang * 3.14159265 / 360; Quat g; g.w = std::cos(h); g.z = std::sin(h); c.q = g * c.q; c.gear = v0 > 40 ? 4 : 2; for (auto &w : c.wh) w.w = v0 * std::cos(2 * h) / c.c.rf;
        Controls u; u.throttle = p.th; u.brake = p.br; u.clutch = p.cl; std::printf("%s %2.0f m/s %3.0f graus %-10s g:", v[2], v0, ang, p.n); double va = v0, T = 0; for (int k = 1; k <= 12; k++) { double mm = 0, tb = 0, fz = 0, ft = 0; for (int i = 0; i < 1000; i++) { c.step(t, u, .0005); T += .0005; } for (auto &w : c.wh) { fz += w.fz; ft += std::hypot(w.fx, w.fy); } for (double x : c.tb) tb = std::max(tb, x); const double x = c.speed(); (void)mm; if (k < 7) std::printf(" %.2f(%.0f%%,%.0fC%s)", (va - x) / .5 / 9.81, 100 * ft / std::max(1., fz), tb, c.hit > 0 ? ",muro" : ""); va = x; if (x < .5) break; } std::printf(" | %.0f m/s aos %.1f s\n", c.speed(), T); }
}
