// Rastro de dois carros antes de um toque. Uso: par_test pista carros semente a b t0 t1
#include <cstdio>
#include <cstdlib>
#include "race.h"
int main(int n_, char **v) {
    Track t; std::string e; if (n_ < 8 || !t.load(v[1], e)) return 1; const int n = atoi(v[2]), A = atoi(v[4]), B = atoi(v[5]); const double t0 = atof(v[6]), t1 = atof(v[7]); Car me; me.c = t.has_line() ? road_spec() : CarSpec(); Race R; R.setup(t, &me, n, 5, atoi(v[3])); R.laps = 0; if (std::getenv("GASTA")) for (Car *c : R.car) c->consumo = c->desgaste = atof(std::getenv("GASTA")); double pr = 0;
    while (R.clock < t1) { R.step(t, nullptr); if (R.clock < t0 || R.clock < pr) continue; pr = R.clock + .2; std::printf("%.1f", R.clock);
        for (int i : {A, B}) { Car &c = *R.car[i]; Driver &d = R.drv[i]; std::printf(" | %d s %.0f lat %.2f v %.0f est %.0f gas %.2f no %d ni %d passa %d esc %.2f %.2f %.2f %.2f suja %.2f asa %.2f box %d tq %.1f fr %.2f mar %d rpm %.0f furo %d%d%d%d gasto %.2f %.2f %.2f %.2f tb %.0f gr %d%d%d%d folga %.2f", i, c.s, c.lat, c.speed() * 3.6, d.u.steer * 57.3, d.u.throttle, d.no, d.ni, d.pass, c.wh[0].slip, c.wh[1].slip, c.wh[2].slip, c.wh[3].slip, c.air.def, c.asa[0], d.box, c.tanque, d.u.brake, c.gear, c.rpm, (int)c.furo[0], (int)c.furo[1], (int)c.furo[2], (int)c.furo[3], c.gasto[0], c.gasto[1], c.gasto[2], c.gasto[3], c.tb[0], (int)c.wh[0].grass, (int)c.wh[1].grass, (int)c.wh[2].grass, (int)c.wh[3].grass, c.wall_gap); }
        std::printf("\n"); }
}
