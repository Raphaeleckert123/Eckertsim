// Vao entre o assoalho e o chao numa volta do piloto automatico: diz quando o fundo raspa. vao_test <trk> <mc40|road|ims>
#include <algorithm>
#include <cstdio>
#include <cstring>
#include "autopilot.h"
#include "rodagem.h"
#include "assoalho.h"
int main(int n, char **a) { Track t; std::string e; if (n < 3 || !t.load(a[1], e)) return 9; Car c; if (!strcmp(a[2], "mc40")) c.c = mc40_spec(); else if (!strcmp(a[2], "road")) c.c = road_spec(); c.reset(t, 0, 0, 30); Autopilot ap; std::vector<double> v[3]; std::vector<std::pair<double, double>> onde; double tr = 0, T = 0;
    for (int k = 0; k < 110000; k++) { Controls u = ap.drive(t, c, .001); c.step(t, u, .0005); c.step(t, u, .0005); T += .001; if (k > 5000 && k % 5 == 0) { double g[3]; Assoalho::vao(t, c, g); double m = 9; for (int i = 0; i < 3; i++) { v[i].push_back(g[i]); m = std::min(m, g[i]); } if (Assoalho::forca(t, c) > 0) { tr += .005; if (onde.empty() || std::fabs(onde.back().first - c.s) > 25) onde.push_back({c.s, m}); } } }
    const char *nm[] = {"frente", "meio", "tras"}; for (int i = 0; i < 3; i++) { std::sort(v[i].begin(), v[i].end()); auto q = [&](double p) { return v[i][(size_t)(p * (v[i].size() - 1))] * 1000; }; std::printf("%s: minimo %.0f, 0,2%% %.0f, 1%% %.0f, 5%% %.0f, meio %.0f, 95%% %.0f mm\n", nm[i], q(0), q(.002), q(.01), q(.05), q(.5), q(.95)); }
    std::printf("raspou %.2f s de %.0f, em %zu lugares:", tr, T - 5, onde.size()); for (size_t i = 0; i < onde.size() && i < 14; i++) std::printf(" s %.0f (%.0f mm)", onde[i].first, onde[i].second * 1000); std::printf("\n"); return 0; }
