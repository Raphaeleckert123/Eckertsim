// Largada lancada com 33 carros e uma volta (VOLTAS=n no ambiente para mais), sem tela: ninguem pode rodar, bater forte ou ficar pelo caminho. Uso: race_test pista.trk [sementes] [semente detalhada]
#include <chrono>
#include <cstdio>
#include <cstdlib>
#include "race.h"
int main(int argc, char **argv) {
    std::setvbuf(stdout, nullptr, _IONBF, 0); Track t; std::string e; if (argc < 2 || !t.load(argv[1], e)) { std::printf("FALHA %s\n", e.c_str()); return 1; }
    const int runs = argc > 2 ? std::atoi(argv[2]) : 3, det = argc > 3 ? std::atoi(argv[3]) : 0; int bad = 0; const int nv = std::getenv("VOLTAS") ? std::atoi(std::getenv("VOLTAS")) : 1; const double L = t.length() * nv;
    for (int r = 0; r < runs; r++) {
        const unsigned seed = det ? det : r + 1; Car me; Race R; const int slot = 10; if (const char *q = std::getenv("SOFT")) R.soft = std::atof(q); if (const char *q = std::getenv("PERDA")) R.perda = std::atof(q); if (const char *q = std::getenv("ANTES")) R.antes = std::atof(q); if (const char *q = std::getenv("VCURVA")) R.vcurva = std::atof(q); R.setup(t, &me, 33, slot, seed); if (const char *q = std::getenv("TOBS")) for (auto &d : R.drv) d.ap.tobs = std::atof(q); auto T0 = std::chrono::steady_clock::now();
        double wallgap = 9, inner = 9, vmin = 999, slipmax = 0, alat = 0, side = 0, n = 0, mingap = 99, dmean = 0, off_mid = 0, off_n = 0; int walls = 0, spins = 0, nan = 0, done = 0, dirty = 0; std::vector<double> fin(33, 0); std::vector<int> grid(33), out(33, 0), hitw(33, 0), spun(33, 0); double lead = 0;
        for (int i = 0; i < 33; i++) grid[i] = R.drv[i].row * 3 + R.drv[i].col + 1;
        const double ta = std::getenv("AMARELA") ? std::atof(std::getenv("AMARELA")) : 0; int fase = -1, passo = -1; double trocas = 0; int g0 = 0; R.rule = ta > 0; const double Tmax = 75 + 50 * nv + (ta > 0 ? 330 : 0);
        while (R.clock < Tmax && done < 33 - (ta > 0)) {
            if (ta > 0 && R.clock >= ta && R.clock < ta + .001) { if (std::getenv("BATE")) R.crash(17, std::atoi(std::getenv("BATE"))); else R.breakdown(17); } R.step(t, nullptr); if (me.gear != g0) { trocas++; g0 = me.gear; }
            if (det && (R.phase != fase || R.step_y != passo)) { fase = R.phase; passo = R.step_y; std::printf("  %.1f s: fase %s passo %d lider s %.0f v %.0f | pace car s %.0f lat %.1f v %.0f\n", R.clock, fase == 0 ? "formacao" : fase == 1 ? "VERDE" : "AMARELA", passo, R.car[R.queue[0]]->s, R.car[R.queue[0]]->speed(), R.crew[0].s, R.crew[0].lat, R.crew[0].v); }
            for (int i = 0; i < 33; i++) if (!fin[i] && R.progress(i) > L) { fin[i] = R.clock; done++; if (!lead) lead = R.clock; }
            if (det && argc > 5 && R.clock > std::atof(argv[4]) && R.clock < std::atof(argv[5]) && (int)(R.clock * 1000 + .5) % 250 == 0) {      // quadro a quadro: todos os carros
                std::printf("-- %.2f s\n", R.clock); for (int p = 0; p < 33; p++) for (int i = 0; i < 33; i++) if (R.place[i] == p) { const Car &c = *R.car[i]; const Driver &d = R.drv[i]; double h = c.s; V3 w = t.at(c.s, 0); TrackPoint q = t.query(w.x, w.y, h); std::printf("P%-2d carro %-2d s %6.1f do muro %4.1f linha %4.1f v %5.1f lim %5.1f amax %5.1f off %+4.1f alvo %+4.1f %+4.1f %+4.1f esc %.2f/%.2f gas %.2f freio %.2f passa %d\n", p + 1, i, c.s, c.lat - q.outer, q.inner - c.lat, c.speed(), d.vlim, d.amax, d.off, d.g[0] - c.lat, d.g[4] - c.lat, d.g[9] - c.lat, std::max(c.wh[0].slip, c.wh[1].slip), std::max(c.wh[2].slip, c.wh[3].slip), d.u.throttle, d.u.brake, d.pass); }
            }
            if ((int)(R.clock * 1000 + .5) % 20) continue;
            for (int i = 0; i < 33; i++) {
                const Car &c = *R.car[i]; if (!std::isfinite(c.pos.x + c.rpm)) { nan++; continue; } if (fin[i]) continue;
                wallgap = std::min(wallgap, c.wall_gap); const double v = c.speed(), h = dot(c.q.m() * V3{1, 0, 0}, c.vel) / std::max(1., v); if (v > 20 && h < .9 && !spun[i]) { spun[i] = 1; spins++; if (det) std::printf("  %.2f s: carro %d rodou em s %.0f lat %.1f\n", R.clock, i, c.s, c.lat); }
                if (c.wall_gap < 0 && !hitw[i]) { hitw[i] = 1; walls++; if (det) std::printf("  %.2f s: carro %d tocou o muro em s %.0f lat %.1f v %.0f\n", R.clock, i, c.s, c.lat, v / .44704); }
                if (R.green > 0 && R.clock > R.green + 12) vmin = std::min(vmin, v); slipmax = std::max(slipmax, std::max(c.wh[FL].slip, c.wh[FR].slip)); int g = 0; for (auto &w : c.wh) g += w.grass; if (g > 1 && !out[i]) { out[i] = 1; dirty++; if (det) std::printf("  %.2f s: carro %d na grama em s %.0f lat %.1f v %.0f\n", R.clock, i, c.s, c.lat, v / .44704); }
                dmean += c.air.def; n++; if (R.drv[i].turns >= 0 && R.to_turn(c.s) > 250 && R.to_turn(c.s) < 650) { double hh = c.s; V3 p = t.at(c.s, 0); TrackPoint q = t.query(p.x, p.y, hh); off_mid += c.lat - q.outer; off_n++; }
                for (int j = i + 1; j < 33; j++) { const double x = R.dist(c.s, R.car[j]->s); if (std::fabs(x) < 5 && !fin[j]) { side++; mingap = std::min(mingap, std::fabs(c.lat - R.car[j]->lat)); } }
            }
            if (det && (int)(R.clock * 1000 + .5) % 2000 == 0) { double a = 1e9, b = -1e9; int p = 0; for (int i = 0; i < 33; i++) { a = std::min(a, R.progress(i)); b = std::max(b, R.progress(i)); p += R.drv[i].pass >= 0; } std::printf("  t %4.0f %s lider s %5.0f v %.0f mph | pelotao %4.0f m | passando %d | jogador P%d v %.0f def %.3f turb %.3f\n", R.clock, R.green < 0 ? "amarela" : "verde  ", b, R.car[std::find(R.place.begin(), R.place.end(), 0) - R.place.begin()]->speed() / .44704, b - a, p, R.place[0] + 1, me.speed() / .44704, me.air.def, me.air.turb); }
        }
        const double cpu = std::chrono::duration<double>(std::chrono::steady_clock::now() - T0).count(); int moved = 0, passes = 0; double best = 0; std::vector<std::pair<double, int>> o; for (int i = 0; i < 33; i++) { o.push_back({fin[i] ? fin[i] : 999, i}); passes += R.drv[i].passes; } std::sort(o.begin(), o.end()); for (int k = 0; k < 33; k++) moved += std::abs(grid[o[k].second] - k - 1); (void)alat; (void)best;
        const bool ok = !nan && done >= 33 - (ta > 0) && !spins && !walls && R.touches < 4 && dirty == 0; bad += !ok;
        std::printf("%s semente %u: chegaram %d, volta do lider %.2f s, ultimo +%.1f s | toques %d (max %.0f kN) muro %d rodadas %d grama %d | ultrapassagens %d, posicoes trocadas %d, jogador P%d -> P%d | vacuo medio %.3f, lado a lado %.1f pares, separacao min %.2f m | v min %.0f mph escorreg max %.2f | meio da reta a %.1f m do muro | cpu %.0f%% de 1 nucleo\n",
            ok ? "ok   " : "FALHA", seed, done, lead - R.green, o[32].first - o[0].first, R.touches, R.worst / 1000, walls, spins, dirty, passes, moved, slot + 1, (int)(std::find_if(o.begin(), o.end(), [](auto &q) { return q.second == 0; }) - o.begin()) + 1, dmean / n, side / n * 33, mingap, vmin / .44704, slipmax, off_mid / std::max(1., off_n), 100 * cpu / R.clock);
        if (det) std::printf("  trocas de marcha do jogador: %.0f\n", trocas); if (det) for (auto &h : R.hits) std::printf("  toque %.2f s: carros %d e %d em s %.0f, %.0f kN\n", h.t, h.a, h.b, h.s, h.f / 1000);
        if (det && R.phase == Race::YELLOW) { std::printf("  fila:"); for (size_t k = 0; k < R.queue.size(); k++) std::printf(" %d(%.0f%s)", R.queue[k], k ? R.dist(R.car[R.queue[k]]->s, R.car[R.queue[k - 1]]->s) : 0., R.drv[R.queue[k]].volta ? " volta" : ""); std::printf("\n  servico:"); for (auto &o : R.crew) std::printf(" [%d modo %d s %.0f lat %.1f v %.0f]", o.kind, o.mode, o.s, o.lat, o.v); std::printf(" acidente s %.0f lat %.1f\n", R.inc_s, R.inc_lat); }
        if (det) for (int i = 0; i < 33; i++) if (!fin[i]) { const Car &c = *R.car[i]; const Driver &d = R.drv[i]; std::printf("  sem chegar: carro %d s %.0f lat %.1f v %.0f estado %d fora %d voltas %d asa %.1f %.1f %.1f pneus %.1f %.1f %.1f %.1f na fila %d parado %.1f\n", i, c.s, c.lat, c.speed(), d.crash, d.out, d.turns, c.asa[0], c.asa[1], c.asa[2], c.pneu[0], c.pneu[1], c.pneu[2], c.pneu[3], (int)std::count(R.queue.begin(), R.queue.end(), i), d.still); }
        { int av = 0, fu = 0; for (Car *c : R.car) { av += c->avaria() > .1; for (bool x : c->furo) fu += x; } std::printf("  danos: %d carros avariados, %d pneus furados, %d carros pegaram destroco, amarelas %d\n", av, fu, R.dest.batidas, R.yellows); }
        if (det) { for (int k = 0; k < 33; k++) std::printf("%d(%d) ", o[k].second, grid[o[k].second]); std::printf("\n"); break; }
    }
    std::printf(bad ? "%d FALHA(S)\n" : "tudo ok\n", bad); return bad;
}
