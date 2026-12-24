// Quanto a roda sobe em cada zebra e o tempo de volta do piloto automatico. Uso: zebra_test pista mc40|road
#include <cstdio>
#include <cstring>
#include <algorithm>
#include "autopilot.h"
int main(int n, char **v) {
    Track t; std::string e; if (!t.load(v[1], e)) return 1; Car k; k.c = !std::strcmp(v[2], "mc40") ? mc40_spec() : road_spec(); Autopilot p; p.race = false; p.pace = n > 3 ? atof(v[3]) : .97; p.prepare(t, k.c);
    double a, b; t.racing(t.length() - 300, a, b); k.reset(t, t.length() - 300, a, 40); double sub[2][100] = {}, tm = 0, fora = -9, sf = 0, muro = 99, ms = 0;
    for (; tm < 200 && k.laps < 2; tm += .0005) { k.step(t, p.drive(t, k), .0005); if (k.laps < 1) continue; double h = k.s; const TrackPoint q = t.query(k.pos.x, k.pos.y, h); const int i = std::min(99, (int)(k.s / 50)); const double l = q.lat + .94 - q.inner, r = q.outer - (q.lat - .94); sub[0][i] = std::max(sub[0][i], l); sub[1][i] = std::max(sub[1][i], r); if (std::max(l, r) > fora) { fora = std::max(l, r); sf = k.s; } muro = std::min(muro, k.wall_gap); ms = std::max({ms, k.wh[0].slip, k.wh[1].slip}); }
    std::printf("%s %s ritmo %.2f: volta %.2f s, roda no maximo %.2f m alem da linha (s %.0f), folga do muro %.2f, avaria %.2f\n  ", v[1], v[2], p.pace, k.last_lap, fora, sf, muro, k.avaria()); for (int i = 0; i < 61; i++) for (int j = 0; j < 2; j++) if (sub[j][i] > .02) std::printf("%d%s+%.2f ", i * 50, j ? "d" : "e", sub[j][i]); std::puts("");
}
