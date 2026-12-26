// Custo do passo da corrida e assinatura do estado de todos os carros, para comparar duas versoes. Uso: passo_test <trk> <mc40|road|ir18> <carros> <segundos> <seco|chuva|liso> [semente]
#include "race.h"
#include <chrono>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <string>
static uint64_t H = 1469598103934665603ull; static void h(const void *p, size_t n) { auto *b = (const uint8_t *)p; for (size_t i = 0; i < n; i++) { H ^= b[i]; H *= 1099511628211ull; } }
template <class T> static void hv(const T &x) { h(&x, sizeof x); }
int main(int a, char **v) {
    if (a < 6) return 2; Track t; std::string e; if (!t.load(v[1], e)) { std::printf("%s\n", e.c_str()); return 1; } const int n = atoi(v[3]), seg = atoi(v[4]), sem = a > 6 ? atoi(v[6]) : 1; const bool ch = !strcmp(v[5], "chuva");
    if (strcmp(v[5], "liso")) { t.emborracha(.5, 1); Clima c; c.comeca(ch ? Clima::CHUVA : Clima::PARCIAL, 24, 2.5, 14, -30, true, 7); t.faz_tempo(c); }
    Car me; me.c = !strcmp(v[2], "mc40") ? mc40_spec() : !strcmp(v[2], "road") ? road_spec() : CarSpec(); Race R; R.setup(t, &me, n, n / 2, sem); R.laps = 0; if (ch) for (Car *c : R.car) c->pneus_novos(2, 55);
    std::vector<double> ms; ms.reserve(seg * 1000); const int marcas = 4; uint64_t eu = 0;
    for (int k = 1; k <= seg * 1000; k++) { auto t0 = std::chrono::steady_clock::now(); R.step(t, nullptr); t.tempo(.001); if (t.clima) R.molha(t.agua); ms.push_back(std::chrono::duration<double, std::milli>(std::chrono::steady_clock::now() - t0).count());
        if (k % 100 == 0) { hv(me.pos); hv(me.vel); hv(me.omg); hv(me.col_torque); hv(me.tb); eu = H; for (Car *c : R.car) { hv(c->pos); hv(c->vel); hv(c->q); hv(c->tb); hv(c->sujo); hv(c->rpm); for (auto &w : c->wh) { hv(w.fx); hv(w.fy); hv(w.spin); } } if (t.piso) { h(t.piso->b.data(), t.piso->b.size() * 4); h(t.piso->m.data(), t.piso->m.size() * 4); h(t.piso->a.data(), t.piso->a.size() * 4); h(t.piso->T.data(), t.piso->T.size() * 4); } }
        if (k % (seg * 1000 / marcas) == 0) std::printf("  t %.0f assinatura %016llx eu(%.4f %.4f) v %.4f volante %.4f\n", R.clock, (unsigned long long)H, me.s, me.lat, me.speed(), me.col_torque); }
    std::vector<double> o(ms.begin() + ms.size() / 10, ms.end()); double s = 0; for (double x : o) s += x; std::sort(o.begin(), o.end()); int out = 0; for (auto &d : R.drv) out += d.out || d.crash;
    std::printf("%s %s %d carros %s: media %.3f ms, mediana %.3f, p99 %.3f, max %.2f | fora %d toques %d fase %d\n", strrchr(v[1], '/') + 1, v[2], n, v[5], s / o.size(), o[o.size() / 2], o[o.size() * 99 / 100], o.back(), out, R.touches, R.phase); (void)eu;
}
