// Gera trechos do som para conferir o espectro: sound_test pasta
#include <cstdio>
#include <string>
#include "sound.h"
static void wav(const std::string &p, const std::vector<float> &x) {
    FILE *f = std::fopen(p.c_str(), "wb"); auto u = [&](unsigned v, int n) { std::fwrite(&v, 1, n, f); }; const unsigned n = (unsigned)x.size() * 2; std::fwrite("RIFF", 1, 4, f); u(36 + n, 4); std::fwrite("WAVEfmt ", 1, 8, f); u(16, 4); u(1, 2); u(2, 2); u(48000, 4); u(192000, 4); u(4, 2); u(16, 2); std::fwrite("data", 1, 4, f); u(n, 4);
    for (float v : x) { short s = (short)(std::fmax(-1.f, std::fmin(1.f, v)) * 32000); std::fwrite(&s, 2, 1, f); } std::fclose(f);
}
int main(int, char **a) {
    const char *nome[10] = {"cockpit", "tcam", "atras", "pista", "pelotao", "mic_capacete", "mic_santantonio", "mic_escapamento", "mic_cambio", "mic_asa"}; bool bad = false;
    for (int k9 = 0; k9 < 10; k9++) {
        RaceSound S; const int k = k9 < 5 ? k9 : 0; if (k9 > 4) S.solo = k9 - 5; std::vector<float> o; const int N = 800, F = 60 * 8; const int nc = k == 4 ? 12 : 1; double rpm = 9500; int gear = 4;
        for (int i = 0; i < F; i++) {
            const double t = i / 60.; std::vector<SoundCar> c(nc);
            if (k < 3) { rpm += 12; if (rpm > 11900 && gear < 6) { gear++; rpm -= 1300; } rpm = std::min(rpm, 11950.); } else rpm = 11800;
            for (int j = 0; j < nc; j++) { c[j].pos = {100 * (t - 4) - j * 22., (j % 2) * 2., .4}; c[j].vel = {100, 0, 0}; c[j].fwd = {1, 0, 0}; c[j].rpm = rpm + 60 * std::sin(j * 2.1); c[j].thr = k < 3 && t > 5 && t < 5.8 ? 0 : 1; c[j].gear = gear; c[j].gap = 3; }
            V3 p = c[0].pos, v = {100, 0, 0}; if (k == 2) p = p + V3{-6, 0, 1.2}; if (k > 2) { p = {0, 14, 4}; v = {0, 0, 0}; }
            std::vector<float> b(N * 2); S.render(c, std::min(k, 3), p, k > 2 ? V3{1, 0, 0} : V3{0, -1, 0}, v, N, b.data()); for (float q : b) { bad |= !std::isfinite(q); o.push_back(q); }
        }
        wav(std::string(a[1]) + "/som_" + nome[k9] + ".wav", o);
    }
    std::printf(bad ? "FALHA\n" : "ok\n"); return bad;
}
