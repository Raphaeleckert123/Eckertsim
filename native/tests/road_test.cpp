// Misto: volta completa do piloto dentro da pista. Uso: road_test pista.trk [ritmo]
#include <cstdio>
#include <cstdlib>
#include "autopilot.h"
int main(int n, char **a) {
    Track t; std::string e; if (!t.load(a[1], e)) { std::printf("%s\n", e.c_str()); return 1; }
    const bool mc = n > 3; Car c; c.c = mc ? mc40_spec() : road_spec(); c.reset(t, t.length() - 150, 0, 40); Autopilot d; d.prepare(t, c.c); d.target = 120; d.pace = n > 2 ? atof(a[2]) : .95;
    double T = 0, off = 0, vm = 1e9, vx = 0, tq = 0, sec = -1; 
    while (T < 260 && c.laps < 2) { Controls u = d.drive(t, c); c.step(t, u, .0005); T += .0005; double h = c.s; V3 p = t.at(c.s, 0); TrackPoint q = t.query(p.x, p.y, h);
        double o = std::max(q.outer + 1 - c.lat, c.lat - q.inner + 1); if (o > off) { off = o; std::printf("  s=%.0f lat=%.1f v=%.0f km/h fora %.2f m slip %.2f %.2f\n", c.s, c.lat, c.speed() * 3.6, o, c.wh[FL].slip, c.wh[RL].slip); off += .5; }
        if (T > 5) { vm = std::min(vm, c.speed()); vx = std::max(vx, c.speed()); } tq = std::max(tq, std::fabs(c.col_torque)); if (!std::isfinite(c.pos.x)) { std::printf("NaN\n"); return 1; } (void)sec; }
    { Car k; k.c = c.c; k.reset(t, 320, 6.5, 30); Autopilot p; p.prepare(t, k.c); double zm = 0, tm = 0, w = 0; p.target = 30;
      for (int i = 0; i < 6000; i++) { Controls u = p.drive(t, k); u.steer = i < 1200 ? .45 : u.steer; k.step(t, u, .0005); tm = std::max(tm, std::fabs(k.col_torque)); w = std::max(w, std::fabs(k.omg.x)); zm = std::max(zm, k.lat); if (!std::isfinite(k.pos.x) || k.pos.z > 100) { std::printf("FALHA zebra: NaN\n"); return 1; } }
      std::printf("zebra da curva 1 a 108 km/h: lat max %.1f, rolagem max %.2f rad/s, volante max %.0f Nm\n", zm, w, tm); }
    bool ok = c.laps == 2 && off < .7 && c.hit == 0; std::printf("%s ritmo %.2f: voltas %d, ultima %.2f s, v %.0f-%.0f km/h, volante max %.0f Nm\n", ok ? "ok" : "FALHA", d.pace, c.laps, c.last_lap, vm * 3.6, vx * 3.6, tq); return !ok;
}
