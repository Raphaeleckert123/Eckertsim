// Testes da fisica sem Godot. Uso: sim_test game/pistas/ims/ims.trk
#include <chrono>
#include <cstdio>
#include "autopilot.h"
static int bad = 0;
#define CHECK(ok, ...) do { bool k_ = (ok); bad += !k_; std::printf(k_ ? "  ok   " : "  FALHA "); std::printf(__VA_ARGS__); std::printf("\n"); } while (0)
int main(int n, char **a) {
    Track t; std::string e; if (!t.load(n > 1 ? a[1] : "game/pistas/ims/ims.trk", e)) { std::printf("%s\n", e.c_str()); return 1; }
    const double dt = .0005; std::printf("pista %.1f m\n", t.length());
    {   double mx = 0, jn = 0, h = -1, h2 = -1; V3 pn{};
        for (double s = 0; s < t.length(); s += .37) for (double l : {-6., 0., 5.}) { V3 p = t.at(s, l); h = -1; if (l == -6.) h = s; else h = h2; TrackPoint q = t.query(p.x, p.y, h); h2 = h; mx = std::max({mx, std::fabs(q.lat - l), std::fabs(q.z - p.z)}); if (l == 0.) { if (s > 0) jn = std::max(jn, len(q.n - pn)); pn = q.n; } }
        CHECK(mx < 1e-3, "ida e volta s/lat na superficie: erro max %.2e m", mx); CHECK(jn < .01, "normal continua: salto max %.4f", jn); }
    {   Car c; c.reset(t, 100, 0, 0); for (int i = 0; i < 8000; i++) c.step(t, {}, dt);
        double f = c.wh[0].fz + c.wh[1].fz, r = c.wh[2].fz + c.wh[3].fz;
        CHECK(std::fabs(f + r - c.massa() * 9.80665) < 60, "peso parado %.0f N (esperado %.0f), frente %.1f%%", f + r, c.massa() * 9.80665, 100 * f / (f + r)); CHECK(c.speed() < .05, "parado fica parado: %.3f m/s", c.speed()); }
    {   Car c; c.reset(t, 200, 0, 0); Autopilot d; d.target = 200; double t100 = 0, T = 0;
        while (T < 12 && c.speed() < 44.7) { c.step(t, d.drive(t, c), dt); T += dt; if (!t100 && c.speed() > 27.8) t100 = T; }
        CHECK(T < 7 && t100 > 1.5, "0-100 km/h %.2f s, 0-160 %.2f s, marcha %d", t100, T, c.gear); }
    {   Car c; c.reset(t, 200, 0, 90); Controls u; u.brake = .8; double T = 0; V3 p = c.pos; while (c.speed() > 40 && T < 8) { u.steer = 0; c.step(t, u, dt); T += dt; }
        CHECK(T < 3, "freada 324-144 km/h: %.2f s, %.0f m (%.1f g)", T, len(c.pos - p), 50 / T / 9.81); }
    for (double mph : {150., 200., 215., 225., 240.}) {
        Car c; c.reset(t, 300, 0, std::min(mph, 215.) * .44704); Autopilot d; d.target = mph * .44704; double T = 0, vmin = 1e9, vmax = 0, w = 0, tq = 0, jt = 0, pt = 0, fzmin = 1e9, ay = 0; bool nan = false;
        auto t0 = std::chrono::steady_clock::now();
        while (T < 200 && c.laps < 2 && !nan) { c.step(t, d.drive(t, c), dt); T += dt; nan = !std::isfinite(c.pos.x + c.rpm);
            if (T > 10) { double v = c.speed(); vmin = std::min(vmin, v); vmax = std::max(vmax, v); w = std::max(w, std::fabs(c.lat)); tq = std::max(tq, std::fabs(c.col_torque)); jt = std::max(jt, std::fabs(c.col_torque - pt)); ay = std::max(ay, std::fabs(c.omg.z * v)); for (auto &x : c.wh) fzmin = std::min(fzmin, x.fz); } pt = c.col_torque; }
        double cpu = std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count();
        std::printf("  alvo %.0f mph: voltas %d ultima %.2f s (%.1f mph) v %.0f-%.0f mph |lat|max %.1f m ay %.2fg volante %.1f Nm (passo %.2f) fzmin %.0f nan=%d cpu %.1f%%\n", mph, c.laps, c.last_lap, c.last_lap ? t.length() / c.last_lap / .44704 : 0, vmin / .44704, vmax / .44704, w, ay / 9.81, tq, jt, fzmin, nan, 100 * cpu / T);
        if (mph <= 240) { CHECK(c.laps == 2 && w < 6 && !nan, "completa a %.0f mph sem sair", mph); CHECK(jt < .5, "FFB sem degrau"); }
    }
    {   Car c; c.reset(t, t.length() - 450, -4.6, 92); Autopilot d; d.target = 110; d.race = true; double T = 0, lo = 9, hi = -9, vmin = 1e9, mh = 0, dv = 9, vmax = 0, vlo = 1e9, gt[7] = {0}; int sh = 0, lg = 0;
        while (T < 95 && c.laps < 2) { c.step(t, d.drive(t, c), dt); T += dt; double h = c.s; V3 p = t.at(c.s, 0); TrackPoint q = t.query(p.x, p.y, h); lo = std::min(lo, c.lat); hi = std::max(hi, c.lat); dv = std::min({dv, c.lat - q.outer, q.inner - c.lat}); vmin = std::min(vmin, c.speed()); mh = std::max(mh, c.hit); if (c.laps == 1) { vmax = std::max(vmax, c.speed()); vlo = std::min(vlo, c.speed()); gt[c.gear] += dt; sh += lg && c.gear != lg; lg = c.gear; } }
        std::printf("  volta: %.1f a %.1f mph, marchas: 4a %.1f s, 5a %.1f s, 6a %.1f s, %d trocas\n", vlo / .44704, vmax / .44704, gt[4], gt[5], gt[6], sh);
        CHECK(sh <= 24 && gt[4] > .5 && gt[5] > .5 && gt[6] > .5, "usa 4a, 5a e 6a sem ficar batendo: %d trocas na volta", sh);
        CHECK(c.laps == 2 && mh == 0 && dv > 1.1, "linha de corrida: volta %.3f s, v min %.0f mph, lat %.1f a %.1f m, folga minima %.2f m", c.last_lap, vmin / .44704, lo, hi, dv); }
    std::printf(bad ? "%d FALHA(S)\n" : "tudo ok\n", bad); return bad;
}
