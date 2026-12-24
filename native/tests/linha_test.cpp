// Piloto automatico largando fora da linha: tem de voltar a ela sem encostar no muro e fechar a volta. Uso: linha_test pista.trk
#include <cstdio>
#include "autopilot.h"
int main(int n, char **v) {
    Track t; std::string e; if (n < 2 || !t.load(v[1], e)) return 1; int bad = 0;
    for (int m = 0; m < 2; m++) for (double s0 : {t.length() - 60, 300., 1500.}) for (double lat : {99., 0., -3., 3.}) {
        Car k; k.c = m ? mc40_spec() : road_spec(); Autopilot p; p.race = false; p.pace = .97; p.prepare(t, k.c); double a, b; t.racing(s0, a, b); k.reset(t, s0, lat > 50 ? a : lat, std::min(62., p.planned(s0) * .88)); double tm = 0, g = 9;
        const int l0 = k.laps; double d = 0, sp = k.s; while (tm < 100 && d < t.length() + 50) { k.step(t, p.drive(t, k), .0005); tm += .0005; double x = k.s - sp; if (x < -t.length() / 2) x += t.length(); d += x; sp = k.s; g = std::min(g, (double)k.wall_gap); if (tm > 4 && k.speed() < 2) break; }
        const bool ok = d > t.length() && g > 0; bad += !ok; std::printf("%s %s de s %.0f lat %.1f: %.0f m em %.1f s, folga do muro %.2f\n", ok ? "ok   " : "FALHA", m ? "MC40 " : "IR-18", s0, lat > 50 ? a : lat, d, tm, g); (void)l0; }
    return bad;
}
