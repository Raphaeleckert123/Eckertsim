// Multijogador sem placa de rede: um servidor e varios jogadores na mesma conta, com atraso, variacao e perda de pacotes. Uso: rede_test pista.trk jogadores segundos atraso_ms perda
#include <chrono>
#include <cstdio>
#include <cstdlib>
#include <deque>
#include <thread>
#include "race.h"
struct Cx { double t; Race::Bytes b; };
int main(int a, char **v) {
    Track t; std::string e; if (a < 2 || !t.load(v[1], e)) return 1; const int nj = a > 2 ? std::atoi(v[2]) : 8; const double dur = a > 3 ? std::atof(v[3]) : 60, lag = a > 4 ? std::atof(v[4]) / 1000 : .04, perda = a > 5 ? std::atof(v[5]) : .02; const int n = t.has_line() ? 20 : 33;
    unsigned g = 77; auto u = [&] { g ^= g << 13; g ^= g >> 17; g ^= g << 5; return g * 2.3283064e-10; };
    Car sc; if (t.has_line()) sc.c = road_spec(); Race S; S.laps = 50; S.setup(t, &sc, n, 0, 2); S.rede(1, 0);
    struct J { Car me; Race R; int k; std::deque<Cx> desce, sobe, prova; }; std::vector<std::unique_ptr<J>> js; for (int j = 0; j < nj; j++) { js.push_back(std::make_unique<J>()); J &p = *js.back(); p.k = j * n / nj; if (t.has_line()) p.me.c = road_spec(); p.R.laps = 50; p.R.setup(t, &p.me, n, p.k, 2); p.R.rede(2, p.k); S.humano(p.k, true); }
    double em = 0, ex = 0, re = 0, bytes = 0, prova = 0; long ne = 0; int ruim = 0; const auto T0 = std::chrono::steady_clock::now(); std::vector<double> ult(nj, 0);
    for (long i = 0; i < (long)(dur * 1000); i++) {
        const double T = i * .001; S.step(t, nullptr);
        if (i % 33 == 0) { const auto b = S.manda_todos(); bytes = b.size(); for (auto &p : js) if (u() > perda) p->desce.push_back({T + lag + lag * .4 * u(), b}); } if (i % 100 == 0) { const auto b = S.manda_prova(); prova = b.size(); for (auto &p : js) if (u() > perda) p->prova.push_back({T + lag, b}); }
        std::vector<std::thread> th; for (int j = 0; j < nj; j++) { J &p = *js[j]; while (!p.sobe.empty() && p.sobe.front().t <= T) { S.recebe_estado(p.k, p.sobe.front().b.data(), p.sobe.front().b.size()); p.sobe.pop_front(); } }
        for (int j = 0; j < nj; j++) { J &p = *js[j]; if (std::getenv("QUEDA") && j == 1 && T > 38 && T < 46) { p.sobe.clear(); p.desce.clear(); p.prova.clear(); if (T > 45.99) p.R.entrei = false; continue; }      // j 1 cai a 340 km/h e volta 8 s depois
            while (!p.prova.empty() && p.prova.front().t <= T) { if (!p.R.recebe_prova(p.prova.front().b.data(), p.prova.front().b.size())) ruim++; p.prova.pop_front(); } while (!p.desce.empty() && p.desce.front().t <= T) { if (!p.R.recebe_todos(p.desce.front().b.data(), p.desce.front().b.size(), lag * 1.2)) ruim++; p.desce.pop_front(); }
            if (!p.R.entrei) continue; p.R.step(t, nullptr); if (i % 16 == j % 16) { const auto b = p.R.manda_estado(); if (u() > perda) p.sobe.push_back({T + lag + lag * .4 * u(), b}); }
        }
        if (std::getenv("VER")) { static int fa = -1; if (S.phase != fa) { fa = S.phase; std::printf("  %.2f fase %d em s %.0f lat %.1f\n", T, fa, S.inc_s, S.inc_lat); if (fa == 2) for (int q = 0; q < n; q++) if (std::fabs(S.dist(S.car[q]->s, S.inc_s)) < 25) std::printf("    carro %d humano %d v %.0f lat %.1f muro %.2f crash %d avaria %.2f still %.1f\n", q, S.fora(q), S.car[q]->speed(), S.car[q]->lat, S.car[q]->wall_gap, S.drv[q].crash, S.car[q]->avaria(), S.drv[q].still); } static size_t h = 0; for (; h < S.hits.size(); h++) std::printf("  %.2f toque %d-%d s %.0f %.0f kN\n", S.hits[h].t, S.hits[h].a, S.hits[h].b, S.hits[h].s, S.hits[h].f / 1000);
            if (js.size() > 1 && T > 36 && T < 52 && i % 1000 == 0) { J &p = *js[1]; const Car &x = *S.car[p.k]; std::printf("  %.0f servidor: humano %d s %.0f lat %.1f v %.0f | jogador: entrou %d s %.0f lat %.1f v %.0f relogio %.2f/%.2f\n", T, S.fora(p.k), x.s, x.lat, x.speed(), p.R.entrei, p.me.s, p.me.lat, p.me.speed(), p.R.clock, S.clock); } }
        if (i > 3000 && i % 50 == 0 && !(std::getenv("QUEDA") && T > 37.5 && T < 47)) for (int j = 0; j < nj; j++) { J &p = *js[j]; const double es = len(S.car[p.k]->pos - p.me.pos); em += es; ne++; if (es > ex) ex = es; if (j) { J &q = *js[0]; re = std::max(re, len(p.R.car[p.R.de_lugar(q.k)]->pos - q.me.pos)); } }
    }
    double vm = 1e9; int fora = 0; for (auto &p : js) { vm = std::min(vm, p->me.speed()); fora += p->me.wall_gap < 0; } int nan = 0, dif = 0; for (Car *c : S.car) nan += !std::isfinite(c->pos.x); for (auto &p : js) { dif += p->R.phase != S.phase; for (Car *c : p->R.car) nan += !std::isfinite(c->pos.x); }
    const double cpu = std::chrono::duration<double>(std::chrono::steady_clock::now() - T0).count(); const bool ok = !ruim && !nan && !dif && ex < 3 && S.phase == Race::GREEN && S.touches < 12;
    std::printf("%s %d jogadores, atraso %.0f ms, perda %.0f%%, %.0f s: erro no servidor medio %.2f m, max %.2f m; entre jogadores max %.2f m | fase %d, bandeiras diferentes %d, pacotes ruins %d, nan %d, toques %d, mais lento %.0f m/s, lider em %.0f m | pacote %.0f + %.0f bytes: desce %.0f kB/s, sobe %.1f kB/s por jogador | conta %.1f s\n", ok ? "ok   " : "FALHA", nj, lag * 1000, perda * 100, dur, em / std::max(1L, ne), ex, re, S.phase, dif, ruim, nan, S.touches, vm, S.progress(std::find(S.place.begin(), S.place.end(), 0) - S.place.begin()), bytes, prova, (bytes * 30.3 + prova * 10) / 1000, 33 * 62.5 / 1000, cpu); return !ok;
}
