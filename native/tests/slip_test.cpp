#include <algorithm>
#include <cstdio>
#include <cstring>
#include <vector>
#include "autopilot.h"
int main(int n, char **a) { Track t; std::string e; if (!t.load(a[1], e)) return 1; Car c; const char *q = a[2]; c.c = !std::strcmp(q, "mc40") ? mc40_spec() : !std::strcmp(q, "misto") ? road_spec() : CarSpec();
 c.reset(t, t.length() - 150, 0, 50); Autopilot d; d.prepare(t, c.c); d.target = 120; d.pace = .953; double T = 0; int v0 = c.laps; std::vector<double> m; double on = 0; long k = 0;
 while (T < 260 && c.laps < v0 + 2) { c.step(t, d.drive(t, c), .0005); T += .0005; if (c.laps == v0 + 1 && ++k % 20 == 0) { double s = 0; for (auto &w : c.wh) s = std::max(s, (double)w.slip); m.push_back(s); on += s > .85; } }
 if (m.empty()) { puts("sem volta"); return 1; } double f = on / m.size(); std::sort(m.begin(), m.end()); auto p = [&](double x) { return m[(size_t)(x * (m.size() - 1))]; }; std::printf("%s %s slip 50%% %.2f 75%% %.2f 90%% %.2f 99%% %.2f max %.2f | raspando %.0f%% da volta\n", a[1], q, p(.5), p(.75), p(.9), p(.99), p(1), f * 100); }
