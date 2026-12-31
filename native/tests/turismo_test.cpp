// Turismo 1.4, MBR2000 e TNBR: tracao na frente, tres voltas limpas, saida de frente no acelerador e grid de cada campeonato. Uso: turismo_test pista.trk [carro]
#include <cstdio>
#include "race.h"
#include "sala.h"
#include "grade.h"
int main(int n, char **a) {
    Track t; std::string e; if (n < 2 || !t.load(a[1], e)) { puts(e.c_str()); return 9; } int ruim = 0; double melhor[3] = {1e9, 1e9, 1e9};
    for (auto &m : turismos()) { if (n > 2 && std::string(a[2]) != m.first) continue; Car c; c.c = m.second(); c.reset(t, t.length() - 60, 0, 38); Autopilot p; p.prepare(t, c.c); p.race = true; double T = 0, fora = 0, vm = 0, tf = 0, tt = 0;
        while (T < 260 && c.laps < 2) { const Controls u = p.drive(t, c); c.step(t, u, .0005); T += .0005; fora += (c.wh[0].grass && c.wh[2].grass) || (c.wh[1].grass && c.wh[3].grass) ? .0005 : 0; vm = std::max(vm, c.speed()); if (u.throttle > .9 && c.speed() < 40) { tf += c.wh[0].kappa + c.wh[1].kappa; tt += c.wh[2].kappa + c.wh[3].kappa; } if (T > 20 && c.speed() < 3) break; }
        const bool ok = c.laps >= 2 && fora < 2 && c.c.fwd && tf > 0 && tf > std::fabs(tt) * 4 && !c.cambio_erros; ruim += !ok; const int k = camp_turismo(m.first) - CAMP_T14; if (c.laps >= 2) melhor[k] = std::min(melhor[k], c.last_lap); printf("%s %-16s volta %.2f s, %.0f km/h, fora %.1f s, raspadas %d\n", ok ? "ok   " : "FALHA", m.first, c.last_lap, vm * 3.6, fora, c.cambio_erros); }
    if (n < 3) { const bool o = melhor[2] < melhor[1] && melhor[1] < melhor[0]; ruim += !o; printf("%s ordem: TNBR %.2f, MBR %.2f, 1.4 %.2f\n", o ? "ok   " : "FALHA", melhor[2], melhor[1], melhor[0]);
        for (int k = CAMP_T14; k <= CAMP_TNBR; k++) { const auto g = rede::escala(k, 12, {}); bool o2 = g.size() == 12; for (auto &x : g) o2 &= camp_turismo(x) == k; ruim += !o2; printf("%s grid do campeonato %d: %zu carros, %zu modelos\n", o2 ? "ok   " : "FALHA", k, g.size(), rede::aceitos(k).size()); } }
    puts(ruim ? "TURISMO_FALHOU" : "TURISMO_OK"); return ruim;
}
