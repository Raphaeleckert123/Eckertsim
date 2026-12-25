// Som de uma freada: pe em baixo, tira o pe, quatro reducoes, retomada. Uso: reducao_test saida.wav [4]   (4 = MC40)
#include <cstdio>
#include <cstdlib>
#include "sound.h"
int main(int n, char **a) {
    RaceSound S; const bool q = n == 3; const double mx = q ? 7900 : 12000; const double G[6] = {2.9, 2.2, 1.75, 1.42, 1.18, 1.}; double v = .80; int g = 6; std::vector<float> o; FILE *lg = std::fopen("build/tmp/reducao.txt", "w"); const int N = 800; double rpm = 9000;
    for (int i = 0; i < 60 * 9; i++) {
        const double t = i / 60., thr = t < 3 || t > 6.2 ? 1 : 0; if (t < 3) v += .05 / 60; else if (t < 6.2) v -= .18 / 60; else v += .10 / 60;
        if (thr < .5 && g > 2 && v * G[g - 2] < .93) g--; if (thr > .5 && t > 3 && v * G[g - 1] > .97 && g < 6) g++;
        rpm += (v * G[g - 1] * mx - rpm) * .45; std::vector<SoundCar> c(1); SoundCar &m = c[0]; m.pos = {70 * t, 0, .4}; m.vel = {70 * v, 0, 0}; m.fwd = {1, 0, 0}; m.rpm = rpm; m.thr = thr; m.gear = g; if (n > 4) { m.amb = atof(a[3]); m.arq = atof(a[4]); }
#ifndef ANTIGO
        m.cyl = q ? 4 : 6; m.rmax = mx * .97;
#endif
        std::vector<float> b(N * 2); S.render(c, 0, m.pos, {0, -1, 0}, m.vel, N, b.data()); o.insert(o.end(), b.begin(), b.end()); std::fprintf(lg, "%.4f %.1f %.0f %d\n", t, rpm, thr, g); if (i % 20 == 0 && n > 3) std::printf("%.2f g%d %.0f\n", t, g, rpm);
    }
    std::fclose(lg); FILE *f = std::fopen(a[1], "wb"); auto u = [&](unsigned x, int k) { std::fwrite(&x, 1, k, f); }; const unsigned L = (unsigned)o.size() * 2; std::fwrite("RIFF", 1, 4, f); u(36 + L, 4); std::fwrite("WAVEfmt ", 1, 8, f); u(16, 4); u(1, 2); u(2, 2); u(48000, 4); u(192000, 4); u(4, 2); u(16, 2); std::fwrite("data", 1, 4, f); u(L, 4);
    bool bad = false; for (float x : o) { bad |= !std::isfinite(x); short s = (short)(std::fmax(-1.f, std::fmin(1.f, x)) * 32000); std::fwrite(&s, 2, 1, f); } std::fclose(f); std::printf(bad ? "FALHA\n" : "ok\n"); return bad;
}
