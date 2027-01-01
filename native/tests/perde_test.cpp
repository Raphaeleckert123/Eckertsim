// Onde o pelotao perde tempo, e para que. Uso: perde_test <trk> <carro> <carros> <voltas> <semente>
#define private public
#include <cstdio>
#include <cstdlib>
#include "race.h"
#include "../src/rede/sala.h"
int main(int a, char **v) {
    Track t; std::string e; if (a < 6 || !t.load(v[1], e)) return 1; Autopilot::escola() = true; t.emborracha(.5, 1); Car me; me.c = rede::modelo(v[2])->faz(); const int n = atoi(v[3]), nv = atoi(v[4]); Race R; R.laps = nv + 2; R.nivel = 1; R.setup(t, &me, n, n - 1, atoi(v[5]));
    const double L = t.length(); const int B = (int)(L / 50) + 1; struct Q { double tot = 0, seg = 0, faixa = 0, lim = 0, v = 0, pl = 0, m = 0; }; std::vector<Q> q(B); std::vector<std::vector<double>> tl(n); std::vector<int> vl(n, 0); struct C { double so = 0, pso = 0, ac = 0, pac = 0, lim = 0, m = 0, qu = 0, in = 0, se = 0, th = 0, cu = 0, mc = 0, av = 0; }; std::vector<C> cc(n);
    for (long k = 0; R.clock < 75. * nv; k++) { R.step(t, nullptr); if (k % 20 || R.phase != Race::GREEN || R.clock < R.green + 8) continue;
        for (int i = 0; i < n; i++) { const int w = (int)std::floor(R.progress(i) / L); if (w > vl[i]) { vl[i] = w; tl[i].push_back(R.clock - R.green); } }
        for (int i = 1; i < n; i++) { const Driver &d = R.drv[i]; const Car &c = *R.car[i]; if (d.out || d.crash || false) continue; const double P = R.ref(i).planned(c.s), V = std::max(3., c.speed()); Q &b = q[std::min(B - 1, (int)(c.s / 50))]; const double p = .02 * (1 - V / P); b.tot += p; b.m += .02; b.v += V * .02; b.pl += P * .02;
            if (R.clock > R.green + 75) { bool so = true; for (int j = 0; j < n; j++) if (j != i && std::fabs(R.dist(c.s, R.car[j]->s)) < 45) so = false; C &z = cc[i]; (so ? z.so : z.ac) += .02; (so ? z.pso : z.pac) += p; z.lim += d.limit * .02; z.m += .02; z.qu += .02 * c.quente_; z.in += .02 * c.inteiro_; z.se += .02 * (d.aseg < 49); z.av = c.avaria(); if (V * V * std::fabs(R.at(R.k_, c.s)) > 12) { z.cu += p; z.mc += .02; } else if (d.u.throttle < .9 && d.u.brake < .02) z.th += .02; if (so) { b.seg += 0; } }
            const double pf = R.plano(i, c.s) * d.limit; (d.vlim < pf - .5 && d.vlim < V + 3 ? b.seg : d.mescla > .1 ? b.faixa : b.lim) += p; } }
    double T = 0, S = 0, F = 0, M = 0; for (auto &b : q) { T += b.tot; S += b.seg; F += b.faixa; M += b.lim; } std::printf("perda total %.0f s: seguindo %.0f, fora da linha %.0f, resto %.0f\n", T, S, F, M);
    for (int i = 1; i < n; i++) std::printf("carro %d ritmo %.3f limite medio %.3f | sozinho %.0f s perde %.1f%% | em grupo %.0f s perde %.1f%% | quente %.3f inteiro %.3f segue %.0f%% avaria %.2f em curva perde %.1f%% reta sem pe %.0f%% motor %.3f massa %.0f\n", i, R.ritmo(i), cc[i].lim / std::max(.1, cc[i].m), cc[i].so, 100 * cc[i].pso / std::max(.1, cc[i].so), cc[i].ac, 100 * cc[i].pac / std::max(.1, cc[i].ac), cc[i].qu / cc[i].m, cc[i].in / cc[i].m, 100 * cc[i].se / cc[i].m, cc[i].av, 100 * cc[i].cu / std::max(.1, cc[i].mc), 100 * cc[i].th / cc[i].m, R.car[i]->c.power / me.c.power, R.car[i]->c.mass + R.car[i]->tanque);
    for (size_t w = 0; w < 6; w++) { std::vector<std::pair<double, int>> x; for (int i = 0; i < n; i++) if (tl[i].size() > w) x.push_back({tl[i][w], i}); std::sort(x.begin(), x.end()); if (x.empty()) break; std::printf("volta %d lider %.1f:", (int)w, x[0].first); for (auto &o : x) std::printf(" %d+%.1f", o.second, o.first - x[0].first); std::printf("\n"); }
    for (int i = 0; i < B; i++) if (q[i].tot > T * .02) std::printf("  s %4d perde %.1f s (seguindo %.1f, faixa %.1f, resto %.1f) anda %.0f de %.0f m/s\n", i * 50, q[i].tot, q[i].seg, q[i].faixa, q[i].lim, q[i].v / q[i].m, q[i].pl / q[i].m);
}
