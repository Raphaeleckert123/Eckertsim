// Aprende a volta de classificacao: muda aos poucos quanto da aderencia usar em cada pedaco da pista e fica com o que baixa o tempo sem sair.
// Uso: aprende_volta <trk> <saida.txt> <semente> <segundos> [entrada.txt]     Primeira linha do arquivo: freia traciona; depois um numero por pedaco.
#include <cstdio>
#include <cstdlib>
#include <chrono>
#include <fstream>
#include <algorithm>
#include "../src/autopilot.h"
struct Ep { double fr = .75, tr = .78; std::vector<double> q = std::vector<double>(60, .82); };
int main(int n, char **a) {
    Track t; std::string e; if (n < 5 || !t.load(a[1], e)) return 1; uint32_t x = atoi(a[3]) * 2654435761u + 7; auto u = [&] { x ^= x << 13; x ^= x >> 17; x ^= x << 5; return (x >> 8) / 16777216.; };
    t.emborracha(.5, 1); Clima c; c.comeca(0, 26, 2.5, 17.8, -30, true, 5); t.faz_tempo(c); const Piso p0 = *t.piso; const Clima c0 = *t.clima; const double L = t.length();
    auto volta = [&](const Ep &p, bool fala) {
        *t.piso = p0; *t.clima = c0; Car k; k.c = mc40_spec(); CarSpec s = k.c; s.freia = p.fr; s.traciona = p.tr; Autopilot ap; ap.quanto = p.q; ap.prepare(t, s); ap.race = true; ap.target = 110; ap.pace = 1; double la, v; t.racing(L - 150, la, v); k.reset(t, L - 150, la, std::min(v * .85, 45.)); k.tanque = 14; k.pneus_novos(0);
        double fora = 0, lim = 0, tt = 0, anda = 0, ps = k.s; for (int i = 0; i < 90000; i++) { t.tempo(.001); ap.pace = std::sqrt(t.confia(k.s, k.lat, k.speed(), 0)); const Controls f = ap.drive(t, k, .001); k.step(t, f, .0005); k.step(t, f, .0005); double d = k.s - ps; if (d < -L / 2) d += L; ps = k.s; anda += d; tt += .001;
            const bool g = (k.wh[0].grass && k.wh[2].grass) || (k.wh[1].grass && k.wh[3].grass); fora += g ? .001 : 0; double m = 0; for (auto &w : k.wh) m = std::max(m, std::fabs(w.slip)); lim += m > .85 ? .001 : 0; if (i > 5000 && (k.speed() < 9 || k.avaria() > .02)) return 1000 - anda / 10; if (anda > L + 230) break; }
        if (fala) printf("volta %.3f, fora %.2f s, pneu no limite em %.0f%% do tempo, pneus %.0f %.0f %.0f %.0f C\n", k.last_lap, fora, 100 * lim / tt, k.tb[0], k.tb[1], k.tb[2], k.tb[3]); return k.last_lap > 0 ? k.last_lap + 8 * fora : 900.; };
    Ep m; if (n > 5) { std::ifstream f(a[5]); f >> m.fr >> m.tr; for (double &z : m.q) f >> z; } double b = volta(m, false); const double b0 = b; const auto t0 = std::chrono::steady_clock::now(); int k = 0, bom = 0;
    while (std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count() < atof(a[4])) { Ep p = m; if (u() < .12) { p.fr = std::clamp(p.fr + (u() - .5) * .12, .5, 1.); p.tr = std::clamp(p.tr + (u() - .5) * .12, .5, 1.); } else { const int j = (int)(u() * 60), w = 1 + (int)(u() * 4); const double d = u() < .7 ? .01 + .06 * u() : -.05 * u(); for (int i = 0; i < w; i++) p.q[(j + i) % 60] = std::clamp(p.q[(j + i) % 60] + d, .6, 1.1); } const double r = volta(p, false); k++; if (r < b) { b = r; m = p; bom++; } }
    std::ofstream f(a[2]); f << m.fr << ' ' << m.tr << '\n'; for (double z : m.q) f << z << ' '; f.close(); printf("%.3f -> %.3f em %d voltas (%d melhoras) ", b0, b, k, bom); volta(m, true);
}
