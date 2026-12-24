// Passa reto na curva e bate na barreira: passareto_test pista s lat km/h -> inclinacao, posicao em relacao ao muro
#include <cstdio>
#include <cstdlib>
#include "race.h"
int main(int n, char **v) { Track t; std::string e; if (!t.load(v[1], e)) return 1; const bool ver = n > 5; int ruim = 0;
    const double casos[][3] = {{1118, -2, 158}, {560, -2, 200}, {210, -2, 200}, {880, 2, 190}, {1780, 2, 180}, {2080, -2, 190}, {2330, -2, 170}, {1118, -2, 110}, {1780, 2, 120}, {1590, 4, 130}, {1700, 3, 170}};
    for (auto &q : casos) { Barreira b; b.monta(t); Car c; c.c = mc40_spec(); c.reset(t, q[0], q[1], q[2] / 3.6); std::vector<Car *> cs{&c}; Controls u; u.clutch = 1; double fora = -99, resto = 0, incl = 1, voo = 0;
        for (int k = 0; k < 9000; k++) { c.push = c.twist = {}; b.passo(t, cs, .001); c.step(t, u, .0005); c.step(t, u, .0005); double h = c.s; const TrackPoint p = t.query(c.pos.x, c.pos.y, h); double dr, dl; t.walls(p.s, dr, dl); const double f = std::max(p.outer - dr - p.lat, p.lat - p.inner - dl); const M3 R = c.q.m(); const V3 nl{-p.dir.y, p.dir.x, 0}; double canto = -99; for (int i = 0; i < 4; i++) { const double a_ = p.lat + dot(R * V3{i < 2 ? 1.95 : -2.1, i & 1 ? -.98 : .98, 0}, nl); canto = std::max(canto, std::max(p.outer - dr - a_, a_ - p.inner - dl) - 1.); } fora = std::max(fora, canto); resto = canto; incl = std::min(incl, R.z.z); voo = std::max(voo, c.pos.z - p.z);
            if (ver && k % 100 == 0 && f > -8) std::printf("  %.1f s %.0f lat %.1f muro %.2f v %.0f alt %.2f cima %.2f push %.0f %.0f\n", k * .001, p.s, p.lat, f, c.speed() * 3.6, c.pos.z - p.z, R.z.z, len(c.push), c.push.z); }
        const double fim = c.q.m().z.z; const bool r = fora > 1. || resto > .3 || voo > 1.3; ruim += r; std::printf("%s s %4.0f a %3.0f km/h: canto entrou %.2f m na terra (parado %.2f), subiu %.2f m, inclinou %.0f graus, terminou a %.0f, %d desfeitas\n", r ? "RUIM" : fim < .8 ? "LADO" : "ok  ", q[0], q[2], fora, resto, voo, std::acos(std::clamp(incl, -1., 1.)) * 57.3, std::acos(std::clamp(fim, -1., 1.)) * 57.3, b.arrebentou); }
    return ruim; }
