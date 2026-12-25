// Bots na corrida: saltos de posicao, tremida de guinada, cantos dentro do muro e custo do passo. Uso: robos_test <trk> <ir18|road|mc40> [carros] [segundos] [semente] [regra]
#include "../src/race.h"
#include <chrono>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <map>
int main(int a, char **v) {
    Track t; std::string e; if (a < 3 || !t.load(v[1], e)) return 1; const int n = a > 3 ? atoi(v[3]) : 20, seg = a > 4 ? atoi(v[4]) : 100, sem = a > 5 ? atoi(v[5]) : 1, regra = a > 6 ? atoi(v[6]) : 1;
    Car me; me.c = !strcmp(v[2], "mc40") ? mc40_spec() : !strcmp(v[2], "road") ? road_spec() : CarSpec(); Race R; R.setup(t, &me, n, n / 2, sem); R.laps = 0; R.rule = regra;
    std::vector<V3> p(n), vel(n); std::vector<double> w(n), hp(n, 0), trem(n, 0), pior(n, 0), tm(n, 0), pt(n, 0); int saltos = 0, imp = 0, ncusto = 0, lentos = 0; double custo = 0, cmax = 0, dentro = 0; std::map<int, std::pair<double, int>> onde;
    for (int i = 0; i < n; i++) { p[i] = R.car[i]->pos; vel[i] = R.car[i]->vel; }
    for (int k = 1; k <= seg * 1000; k++) {
        if (getenv("BATE") && k % 25000 == 0) { const int q = 1 + (k / 25000 * 5) % (n - 1); R.crash(q, 1 + k / 25000 % 4); R.crash(1 + (q + 6) % (n - 1), 1 + k / 25000 % 4); } auto t0 = std::chrono::steady_clock::now(); R.step(t, nullptr); const double ms = std::chrono::duration<double, std::milli>(std::chrono::steady_clock::now() - t0).count(); custo += ms; ncusto++; cmax = std::max(cmax, ms); lentos += ms > 1;
        for (int i = 0; i < n; i++) { Car &c = *R.car[i]; const V3 d = c.pos - p[i]; const double j = len(d - vel[i] * .001), dv = len(c.vel - vel[i]); if (j > .02 + .001 * dv) { if (saltos++ < 14) std::printf("  SALTO %.1f m carro %d t %.1f s %.0f lat %.1f v %.0f crash %d out %d box %d fase %d\n", j, i, R.clock, c.s, c.lat, c.speed(), R.drv[i].crash, R.drv[i].out, R.drv[i].box, R.phase); } else if (dv > 2.5) { if (imp++ < 6) std::printf("  tranco %.1f m/s em 1 ms carro %d t %.1f s %.0f\n", dv, i, R.clock, c.s); } p[i] = c.pos; vel[i] = c.vel;
            if (R.drv[i].out || k % 10) continue; const double g = c.omg.z; hp[i] += (g - hp[i]) * .06; trem[i] += (g - hp[i]) * (g - hp[i]); if (c.via) continue;
            const M3 m = c.q.m(); double f = -9; int s_ = 0; static const double PX[8][2] = {{1.95, .98}, {1.95, -.98}, {-2.1, .98}, {-2.1, -.98}, {2.62, .9}, {2.62, -.9}, {-2.4, .56}, {-2.4, -.56}}; for (int q = 0; q < 8; q++) { const V3 r = c.pos + m * V3{PX[q][0], PX[q][1], 0}; double h = c.s; const TrackPoint x = t.query(r.x, r.y, h); double wr, wl; t.walls(x.s, wr, wl); const int pn = t.pneus(x.s); const double fo = t.kit ? 0 : .3; double z = std::max(x.outer - wr - x.lat - (pn & 1 ? .95 : fo), x.lat - x.inner - wl - (pn & 2 ? .95 : fo)); if (t.quina(c.s)) { V3 nn; z = t.no_muro(r, c.s, x.lat < 0, nn); if (z <= 0) z = -9; } if (z > f) { f = z; s_ = (int)x.s; } }
            if (f > .5 && getenv("VER")) { static std::vector<double> u(64, -9); if (R.clock - u[i] > 2) { u[i] = R.clock; const V3 x = m.x; std::printf("  MURO carro %d t %.1f s %.1f (canto %d) lat %.2f fundo %.2f v %.2f rumo %.2f quina %d pneus %d crash %d still %.1f z.z %.2f re %.1f\n", i, R.clock, c.s, s_, c.lat, f, c.speed(), std::atan2(c.dir.x * x.y - c.dir.y * x.x, dot(c.dir, x)), (int)t.quina(c.s), t.pneus(c.s), R.drv[i].crash, R.drv[i].still, m.z.z, R.drv[i].re); } }
            if (f > .15) { dentro += .01; tm[i] += .01; auto &o = onde[s_ / 50 * 50]; o.first = std::max(o.first, f); o.second++; } pior[i] = std::max(pior[i], f); }
    }
    double tr = 0, mt = 0; int q = 0; for (int i = 0; i < n; i++) { const double x = std::sqrt(trem[i] / (seg * 100)); tr += x / n; mt = std::max(mt, x); q += tm[i] > 0; }
    std::printf("%s %s %d carros semente %d: saltos %d, trancos %d | custo do passo %.3f ms, max %.1f, acima de 1 ms %.1f%% | tremida de guinada %.3f rad/s, pior %.3f | no muro: %d carros, %.1f carro-s |", v[1], v[2], n, sem, saltos, imp, custo / ncusto, cmax, 100. * lentos / ncusto, tr, mt, q, dentro);
    std::vector<std::pair<int, std::pair<double, int>>> o(onde.begin(), onde.end()); std::sort(o.begin(), o.end(), [](auto &x, auto &y) { return x.second.second > y.second.second; }); for (size_t k = 0; k < std::min<size_t>(6, o.size()); k++) std::printf(" s%d %.2f m %.1f s", o[k].first, o[k].second.first, o[k].second.second * .01); std::puts("");
}
