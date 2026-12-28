// Limite do carro: o mesmo piloto usando cada vez mais aderencia, ate sair da pista. Uso: limite_test <trk> <mc40|road> [mu] [cla]
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <algorithm>
#include "../src/autopilot.h"
int main(int n, char **a) {
    Track t; std::string e; if (!t.load(a[1], e)) return 1; const bool mc = !std::strcmp(a[2], "mc40"); CarSpec s = mc ? mc40_spec() : !std::strcmp(a[2], "mrx") ? mrx_spec() : !std::strcmp(a[2], "sigma") ? sigma_spec() : road_spec(); if (n > 3) s.mu = atof(a[3]); if (n > 4) s.cla = atof(a[4]); if (n > 5) s.cda = atof(a[5]);
    printf("mu %.3f cla %.2f\n", s.mu, s.cla); double melhor = 999;
    for (double u : {.775, .82, .86, .90, .94, .98, 1.02}) {
        CarSpec p = s; p.uso = u; p.freia = std::min(1., u * .97); p.traciona = std::min(1., u * .92); Autopilot ap; ap.prepare(t, p); ap.race = true; ap.pace = 1; ap.target = 110;
        double prev = 0; for (double x = 0; x < t.length(); x += 1) prev += 1 / std::max(3., ap.planned(x)); Car c; c.c = s; c.reset(t, t.length() - 60, 0, 45); double fora = 0, desv = 0, vmax = 0, vmin = 99, tv[4] = {}, ay = 0; int lap = 0; bool parou = false;
        for (int i = 0; i < 640000 && lap < 4; i++) { Controls f = ap.drive(t, c); c.step(t, f, .0005); if (c.last_lap > 0 && c.laps - 1 > lap) { lap = c.laps - 1; tv[lap - 1 < 3 ? lap - 1 : 3] = c.last_lap; if (lap >= 3) break; }
            const double v = c.speed(); if (lap >= 1) { vmax = std::max(vmax, v); vmin = std::min(vmin, v); ay = std::max(ay, std::fabs(v * c.omg.z)); double la, b; t.racing(c.s, la, b); desv = std::max(desv, std::fabs(c.lat - la)); } fora += (c.wh[0].grass && c.wh[2].grass) || (c.wh[1].grass && c.wh[3].grass) ? .0005 : 0; if (i > 20000 && v < 3) { parou = true; break; } }
        double b = 999; for (double x : tv) if (x > 0) b = std::min(b, x); if (!parou && fora < .3 && desv < 3) melhor = std::min(melhor, b);
        printf("  usa %.0f%%: prevista %.2f, voltas %.2f %.2f %.2f, max %.0f min %.0f km/h, %.2f g, desvio %.1f m, fora %.1f s, pneu %.0f C%s\n", u * 100, prev, tv[0], tv[1], tv[2], vmax * 3.6, vmin * 3.6, ay / 9.81, desv, fora, c.wh[RL].slip, parou ? " PAROU" : "");
    }
    printf("LIMITE mu %.3f cla %.2f cda %.2f: %.2f s\n", s.mu, s.cla, s.cda, melhor);
}
