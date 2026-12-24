// Torque na coluna em cada carro, para a escala do FFB. Uso: torque_test pista.trk mc40|misto|oval|curto
#include <algorithm>
#include <cstdio>
#include <cstring>
#include <vector>
#include "autopilot.h"
int main(int n, char **a) {
    Track t; std::string e; if (n < 3 || !t.load(a[1], e)) return 1; Car c; const char *q = a[2]; c.c = !std::strcmp(q, "mc40") ? mc40_spec() : !std::strcmp(q, "misto") ? road_spec() : !std::strcmp(q, "curto") ? short_spec() : CarSpec();
    c.reset(t, t.length() - 150, 0, 50); Autopilot d; d.prepare(t, c.c); d.target = 120; d.pace = .953; double T = 0; const int v0 = c.laps; std::vector<double> m; double vm = 0, dif = 0, an = 0, liso = 0, hf = 0; long k = 0;
    while (T < 260 && c.laps < v0 + 2) { c.step(t, d.drive(t, c), .0005); T += .0005; if (c.laps == v0 + 1 && ++k % 2 == 0) { m.push_back(std::fabs(c.col_torque)); dif += std::fabs(c.col_torque - an); liso += (c.col_torque - liso) * .049; hf += (c.col_torque - liso) * (c.col_torque - liso); an = c.col_torque; vm = std::max(vm, c.speed()); } }
    if (m.empty()) { std::printf("%s nao fechou a volta\n", q); return 1; } const double md = dif / m.size(); std::sort(m.begin(), m.end()); auto p = [&](double x) { return m[(size_t)(x * (m.size() - 1))]; };
    std::printf("%-6s torque na coluna (Nm): metade do tempo %.1f, 90%% %.1f, 99%% %.1f, 99,9%% %.1f, pico %.1f | muda %.2f Nm por ms | textura acima de 8 Hz: %.2f Nm (%.1f%% da escala)\n", q, p(.5), p(.9), p(.99), p(.999), p(1), md, std::sqrt(hf / m.size()), 100 * std::sqrt(hf / m.size()) / c.c.ffb_ref);
}
