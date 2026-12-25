// Onde os carros ficam presos numa corrida de rua: preso_test pista carros voltas semente -> posicao, box e afastamento de quem anda a menos de 3 m/s por mais de 8 s
#include <cstdio>
#include <cstdlib>
#include "race.h"
int main(int a, char **v) {
    Track t; std::string e; if (!t.load(v[1], e)) return 1; const int n = atoi(v[2]), nv = atoi(v[3]); Car me; me.c = road_spec(); Race R; R.laps = nv; R.setup(t, &me, n, std::min(10, n - 1), atoi(v[4])); std::vector<double> p(n, 0); std::vector<char> dito(n, 0); int tot = 0;
    while (R.clock < 60 + 95 * nv) { R.step(t, nullptr); if (R.phase == Race::FORM) continue; for (int i = 0; i < n; i++) { auto &d = R.drv[i]; auto &c = *R.car[i]; if (d.out) continue; if (c.speed() < 3) p[i] += .001; else { p[i] = 0; dito[i] = 0; }
        if (p[i] > (d.box ? 25 : 8) && !dito[i]) { dito[i] = 1; tot++; const TrackPoint q = t.query(c.pos.x, c.pos.y, c.s); double dr, dl; t.walls(q.s, dr, dl); std::printf("t %.0f carro %d fase %d s %.0f lat %.1f (muro %.1f %.1f) box %d crash %d paradas %d\n", R.clock, i, R.phase, q.s, q.lat, dr, dl, d.box, d.crash, d.paradas); } } }
    std::printf("semente %s presos %d amarelas %d\n", v[4], tot, R.yellows); return 0; }
