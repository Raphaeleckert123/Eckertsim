// Temperatura, desgaste, consumo e asas por volta. Uso: pneu_test pista voltas [road]
#include <cstdio>
#include <cstdlib>
#include "autopilot.h"
int main(int a, char **v) {
    Track t; std::string e; if (!t.load(v[1], e)) { std::printf("%s\n", e.c_str()); return 1; } Car k; const bool rd = t.has_line(); k.c = rd ? road_spec() : CarSpec(); k.tanque = k.c.tanque; Autopilot p; p.race = true; p.pace = rd ? .97 : 1; p.prepare(t, k.c); p.target = 101; double x, y; t.racing(0, x, y); k.reset(t, 0, x, rd ? 50 : 90); int n = atoi(v[2]), l = 0; double tmx = 0, fmx = 0, fmn = 9; k.composto = a > 3 ? atoi(v[3]) : 0;
    for (double T = 0; k.laps < n && T < 100. * n; T += .0005) { Controls u = p.drive(t, k); k.step(t, u, .0005); for (double q : k.tb) tmx = std::max(tmx, q); fmx = std::max(fmx, k.fl[2]); fmn = std::min(fmn, k.fl[2]);
        if (k.laps != l) { l = k.laps; if (l < 4 || l % 5 == 0) std::printf("volta %2d %.2f s  borracha %.0f %.0f %.0f %.0f (max %.0f)  carcaca %.0f %.0f  desgaste %.2f %.2f %.2f %.2f  pressao %.2f %.2f  tanque %.1f L  asa tras %.2f..%.2f  batida %.1f\n", l, k.last_lap, k.tb[0], k.tb[1], k.tb[2], k.tb[3], tmx, k.tc[1], k.tc[3], k.gasto[0], k.gasto[1], k.gasto[2], k.gasto[3], k.pr[0], k.pr[3], k.tanque, fmn, fmx, k.hit); tmx = 0; } }
}
