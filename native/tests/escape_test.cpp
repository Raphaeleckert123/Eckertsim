// Passa reto a cada 40 m da pista e mede o quanto o carro sai do chao na escape, antes do muro: escape_test pista
#include <cstdio>
#include <cstdlib>
#include "race.h"
int main(int n, char **v) { Track t; std::string e; if (!t.load(v[1], e)) return 1; double pior = 0, sp = 0; int voa = 0, casos = 0;
    for (double s = 0; s < t.length(); s += 40) for (double kmh : {130., 200.}) { Car c; c.c = mc40_spec(); c.reset(t, s, 0, kmh / 3.6); Controls u; u.clutch = 1; double base = 0, voo = 0; int nb = 0;
        for (int k = 0; k < 5000; k++) { c.push = c.twist = {}; c.step(t, u, .0005); c.step(t, u, .0005); double h = c.s; const TrackPoint p = t.query(c.pos.x, c.pos.y, h); double dr, dl; t.walls(p.s, dr, dl); if (std::max(p.outer - dr - p.lat, p.lat - p.inner - dl) > -3) break;
            const double alt = c.pos.z - p.z; if (k > 300 && k < 500) { base += alt; nb++; } if (k >= 500 && nb && (p.lat > p.inner + 1 || p.lat < p.outer - 1)) voo = std::max(voo, alt - base / nb); }
        casos++; voa += voo > .15; if (voo > pior) { pior = voo; sp = s; } if (voo > .25) std::printf("  s %4.0f a %3.0f km/h: %.2f m do chao\n", s, kmh, voo); }
    std::printf("%s: %d saidas, %d com o carro mais de 15 cm acima do normal, pior %.2f m (s %.0f)\n", v[1], casos, voa, pior, sp); return pior > .4; }
