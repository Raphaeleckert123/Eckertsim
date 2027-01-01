// Fichas novas (Aldee, MRX, Sigma, Vettore, Hayabusa, Spyder) andando de verdade: o piloto automatico
// tem de fechar voltas limpas, o cambio em H nao pode raspar, e um grid de carros em H tem de correr.
// Uso: carros_novos_test game/data/taruma.trk
#include <cstdio>
#include <cstring>
#include "race.h"
int main(int n, char **a) {
    Track t; std::string e; if (n < 2 || !t.load(a[1], e)) return 9; int ruim = 0;
    struct M { const char *n; CarSpec (*f)(); }; const M M_[] = {{"mc40", mc40_spec}, {"aldee", aldee118_spec}, {"mrx", mrx_spec}, {"mrx_p3", mrx_p3_spec}, {"sigma", sigma_spec}, {"sigma_v8", sigma_v8_spec}, {"vettore", vettore_spec}, {"hayabusa", vettore_hayabusa_spec}, {"spyder", aldee_spyder_spec}, {"minelli", minelli_m3_spec}, {"mr18", mr18_spec}, {"mcr", mcr_spec}, {"dtr01", dtr01_spec}, {"ajr", ajr_spec}, {"gt40_p2", gt40_p2_spec}, {"tubarao9", tubarao9_spec}, {"techspeed", techspeed_spec}, {"palio", palio_fire_spec}};
    for (const M &m : M_) { if (n > 2 && std::strcmp(a[2], m.n)) continue;      // 2o argumento: so este carro
        Car c; c.c = m.f(); c.reset(t, t.length() - 60, 0, 40); Autopilot p; p.prepare(t, c.c); p.race = true; p.pace = .92; double T = 0, fora = 0, vm = 0, giro = 0, tq = 0; int trocas = 0, g = c.gear;
        while (T < (c.c.power < 60e3 ? 345 : 260) && c.laps < 3) { c.step(t, p.drive(t, c), .0005); T += .0005; fora += (c.wh[0].grass && c.wh[2].grass) || (c.wh[1].grass && c.wh[3].grass) ? .0005 : 0; vm = std::max(vm, c.speed()); giro = std::max(giro, c.rpm / c.c.rpm_max); tq = std::max(tq, std::fabs(c.col_torque)); if (c.gear != g && c.gear) { trocas++; g = c.gear; } if (T > 20 && c.speed() < 3) break; }
        const bool ok = c.laps >= 3 && fora < 4 && giro < 1.1 && !c.cambio_erros && !c.c.spool && c.c.stagger == 0; ruim += !ok;
        std::printf("%s %-9s volta %.2f s, %.0f km/h, %d trocas, raspadas %d, giro %.2f, fora %.1f s, volante %.0f Nm\n", ok ? "ok   " : "FALHA", m.n, c.last_lap, vm * 3.6, trocas, c.cambio_erros, giro, fora, tq);
    }
    if (n < 3) { Car eu; eu.c = vettore_spec(); Race R; R.laps = 3; R.setup(t, &eu, 8, 7, 3); int raspa = 0, topo = 0; while (R.clock < 190) { R.step(t, nullptr); for (auto &c : R.car) topo = std::max(topo, c->gear); } double anda = 0; for (int i = 0; i < 8; i++) { raspa += R.car[i]->cambio_erros; anda = std::max(anda, R.progress(i)); }
      const bool ok = !raspa && topo >= 5 && anda > 1.5 * t.length(); ruim += !ok; std::printf("%s corrida de 8 em H: raspadas %d, maior marcha %d, lider andou %.0f m, toques %d\n", ok ? "ok   " : "FALHA", raspa, topo, anda, R.touches); }
    std::printf("CARROS_NOVOS %s\n", ruim ? "COM FALHA" : "OK"); return ruim;
}
