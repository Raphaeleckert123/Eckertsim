// Quem para, onde e por que. Uso: trava_test pista carros segundos semente
#include <cstdio>
#include <cstdlib>
#include "race.h"
int main(int a, char **v) {
    Track t; std::string e; if (!t.load(v[1], e)) return 1; const int n = atoi(v[2]); Car me; me.c = t.has_line() ? road_spec() : CarSpec(); Race R; R.setup(t, &me, n, 5, atoi(v[4])); R.laps = 0; if (std::getenv("GASTA")) for (Car *c : R.car) c->consumo = c->desgaste = atof(std::getenv("GASTA")); std::vector<int> f(n, 0), bx(n, 0); std::vector<double> bat(n, 0);
    while (R.clock < atof(v[3])) { R.step(t, nullptr); for (int i = 0; i < n; i++) { Car &c = *R.car[i]; if (R.drv[i].box != bx[i]) { std::printf("%.1f carro %d box %d->%d s %.0f lat %.1f v %.0f tanque %.1f av %.2f\n", R.clock, i, bx[i], R.drv[i].box, c.s, c.lat, c.speed() * 3.6, c.tanque, c.avaria()); bx[i] = R.drv[i].box; } if (c.hit > .25 && R.clock - bat[i] > 2) { bat[i] = R.clock; std::printf("%.1f carro %d bateu s %.0f lat %.1f v %.0f folga %.2f passa %d av %.2f\n", R.clock, i, c.s, c.lat, c.speed() * 3.6, c.wall_gap, R.drv[i].pass, c.avaria()); }
        if (R.drv[i].still > 2 && !f[i]) { f[i] = 1; std::printf("%.1f PARADO %d s %.0f lat %.1f folga %.2f via %d box %d vlim %.1f lim %.2f gas %.2f freio %.2f est %.2f marcha %d rpm %.0f asa %.1f %.1f %.1f pneu %.1f %.1f %.1f %.1f roda %d%d%d%d esc %.2f\n", R.clock, i, c.s, c.lat, c.wall_gap, c.via, R.drv[i].box, R.drv[i].vlim, R.drv[i].limit, R.drv[i].u.throttle, R.drv[i].u.brake, R.drv[i].u.steer, c.gear, c.rpm, c.asa[0], c.asa[1], c.asa[2], c.pneu[0], c.pneu[1], c.pneu[2], c.pneu[3], c.sem_roda[0], c.sem_roda[1], c.sem_roda[2], c.sem_roda[3], c.wh[3].slip); } if (R.drv[i].still == 0) f[i] = 0; } }
}
