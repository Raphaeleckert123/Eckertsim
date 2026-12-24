// Som ao longo de uma corrida inteira: volume e tom contra o giro real. Uso: som_longo_test pista.trk carros segundos mic
#include <cstdio>
#include <cstdlib>
#include "race.h"
#include "sound.h"
int main(int, char **v) {
    Track t; std::string e; if (!t.load(v[1], e)) return 1; const int n = atoi(v[2]), T = atoi(v[3]), mic = atoi(v[4]); Car me; if (t.has_line()) me.c = road_spec(); Race R; R.setup(t, &me, n, n / 2, 1); R.laps = 0; RaceSound S; const int N = 800; double sq = 0, pk = 0, rs = 0, ts = 0; std::vector<float> m; FILE *f = std::fopen("build/tmp/longo.raw", "wb");
    for (int k = 0; k < T * 60; k++) {
        for (int i = 0; i < (k % 3 == 2 ? 16 : 17); i++) R.step(t, nullptr);
        std::vector<SoundCar> cs; for (size_t i = 0; i < R.car.size(); i++) { const Car &c = *R.car[i]; SoundCar s; s.pos = c.pos; s.vel = c.vel; s.fwd = c.q.m() * V3{1, 0, 0}; s.rpm = c.rpm; s.thr = R.drv[i].u.throttle; s.gap = c.wall_gap; s.def = c.air.def; s.turb = c.air.turb; s.gear = c.gear;
#ifndef ANTIGO
            s.cyl = c.c.cyl; s.rmax = c.c.rpm_max * .97;
#endif
            for (auto &w : c.wh) s.slip = std::max(s.slip, (double)w.slip); cs.push_back(s); }
        std::vector<float> b(2 * N); S.render(cs, mic, me.pos + me.q.m() * V3{-.3, 0, .8}, me.q.m() * V3{0, -1, 0}, me.vel, N, b.data()); std::fwrite(b.data(), 4, 2 * N, f);
        for (float x : b) { sq += x * x; pk = std::max(pk, (double)std::fabs(x)); } rs += me.rpm; ts += R.drv[0].u.throttle;
        if (k % 240 == 239) { std::printf("t %3d fase %d v %3.0f marcha %d giro %5.0f pe %.2f nivel %.1f dB pico %.2f\n", k / 60 + 1, R.phase, me.speed() * 3.6, me.gear, rs / 240, ts / 240, 10 * std::log10(sq / 240 / N / 2 + 1e-12), pk); sq = pk = rs = ts = 0; }
    }
    std::fclose(f); return 0;
}
