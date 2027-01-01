// GT40 P2 contra a volta real de Guapore (1:06,957, classificacao de 14/03/2026). Velocidade lida a cada segundo no mostrador da onboard da equipe; so os numeros.
// Uso: gt40_real_test <guapore.trk> [mu] [cla] [cda] [kW] [massa]. Mostra a melhor volta do piloto automatico no limite e as velocidades ponto a ponto.
#include <cstdio>
#include <cstdlib>
#include <vector>
#include "autopilot.h"
static const int REAL[68] = {199,207,213,218,224,229,234,238,196,160,131,121,120,114,114,124,136,148,146,122,113,112,122,135,151,163,176,186,196,187,150,116,107,107,112,122,138,152,165,177,187,196,201,195,193,195,200,205,206,166,143,139,138,143,154,163,173,147,135,130,129,135,145,159,172,184,191,200};
int main(int n, char **a) {
    Track t; std::string e; if (n < 2 || !t.load(a[1], e)) return 9; CarSpec s = gt40_p2_spec(); if (n > 2) s.mu = atof(a[2]); if (n > 3) s.cla = atof(a[3]); if (n > 4) s.cda = atof(a[4]); if (n > 5) { s.torque_max *= atof(a[5]) * 1e3 / s.power; s.power = atof(a[5]) * 1e3; } if (n > 6) s.mass = atof(a[6]); if (n > 8) s.brake = atof(a[8]);
    std::vector<double> d(69), vr; for (int i = 1; i < 68; i++) d[i] = d[i - 1] + (REAL[i - 1] + REAL[i]) / 7.2; const double esc = t.length() / d[67]; const int N = (int)(t.length() / 20); double melhor = 999, uso = 0; std::vector<double> bom(N);
    for (double u : {.90, .94, .98, 1.02, 1.06}) {
        CarSpec p = s; p.uso = u; p.freia = std::min(1.05, u * .97); p.traciona = std::min(1.05, u * .94); Autopilot ap; ap.prepare(t, p); ap.race = true; ap.pace = 1; ap.target = 110; Car c; c.c = s; c.reset(t, t.length() - 60, 0, 50);
        std::vector<double> v(N); double fora = 0; int lap = 0; bool ruim = false;
        for (int i = 0; i < 480000 && lap < 2; i++) { c.step(t, ap.drive(t, c), .0005); if (c.laps - 1 > lap) { lap = c.laps - 1; if (lap >= 2) break; } fora += (c.wh[0].grass && c.wh[2].grass) || (c.wh[1].grass && c.wh[3].grass) ? .0005 : 0; if (lap == 1) v[std::min(N - 1, (int)(c.s / 20))] = c.speed() * 3.6; if (i > 20000 && c.speed() < 5) { ruim = true; break; } }
        std::printf("  usa %.0f%%: volta %.2f, fora %.1f s%s\n", u * 100, c.last_lap, fora, ruim ? " PAROU" : ""); if (!ruim && lap >= 2 && fora < .3 && c.last_lap < melhor) melhor = c.last_lap, uso = u, bom = v;
    }
    std::printf("mu %.2f cla %.2f cda %.2f %.0f kW %.0f kg: %.2f s (usa %.0f%%), real 66,957\n", s.mu, s.cla, s.cda, s.power / 1e3, s.mass, melhor, uso * 100);
    if (n > 7) for (int k = 0, i = 0; k < N; k += 3) { const double x = k * 20 + 10; while (i < 66 && d[i + 1] * esc < x) i++; const double f = (x - d[i] * esc) / ((d[i + 1] - d[i]) * esc); std::printf("s %4.0f real %3.0f jogo %3.0f\n", x, REAL[i] + (REAL[i + 1] - REAL[i]) * f, bom[k]); }
    std::printf("escala %.3f\n", esc); return 0;
}
