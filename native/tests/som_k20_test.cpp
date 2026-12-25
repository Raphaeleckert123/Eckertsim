// K20 turbo do MC40, 16 s: arrancada, trocas, tirar o pe e reducoes. som_k20_test <saida.wav> [0 capacete | 1 santantonio | 3 beira da pista]
#include <cstdio>
#include <cstdlib>
#include "sound.h"
int main(int n, char **a) {
    RaceSound S; S.usa_gases = n <= 3; const int mic = n > 2 ? atoi(a[2]) : 0; std::vector<short> o; double rpm = 3000, pe = 0; int g = 2; bool bad = false; double x = -200; double mx[4] = {}; int cn[4] = {};
    for (int i = 0; i < 16 * 60; i++) {
        const double t = i / 60.; const bool acel = t > 1 && t < 9.5, red = t >= 9.5 && t < 12; pe = acel ? 1 : t >= 13 ? .6 : 0;
        if (t < 1) rpm = 3000; else if (acel) { rpm += 70. / (g - 1); if (rpm > 7700 && g < 6) { g++; rpm *= .80; } } else if (red) { rpm -= 38; if (rpm < 5600 && g > 2) { g--; rpm *= 1.22; } } else rpm = std::clamp(rpm + (pe > 0 ? 25 : -25), 2800., 7700.);
        SoundCar c; const double v = 15 + rpm / 7900 * 10 * g; x += v / 60; c.pos = {x, 0, .4}; c.vel = {v, 0, 0}; c.fwd = {1, 0, 0}; c.rpm = rpm; c.thr = pe; c.gear = g; c.cyl = 4; c.rmax = 7900; std::vector<SoundCar> cs{c}; std::vector<float> b(1600);
        S.render(cs, mic, mic == 3 ? V3{0, 12, 2} : c.pos, mic == 3 ? V3{1, 0, 0} : V3{0, -1, 0}, mic == 3 ? V3{} : c.vel, 800, b.data()); const int k = t < 1 ? 0 : acel ? 1 : red ? 2 : 3; for (float q : b) { bad |= !std::isfinite(q); mx[k] += q * q; cn[k]++; o.push_back((short)(std::clamp(q, -1.f, 1.f) * 32000)); }
    }
    FILE *f = std::fopen(a[1], "wb"); auto u = [&](unsigned v, int k) { std::fwrite(&v, 1, k, f); }; const unsigned nb = (unsigned)o.size() * 2; std::fwrite("RIFF", 1, 4, f); u(36 + nb, 4); std::fwrite("WAVEfmt ", 1, 8, f); u(16, 4); u(1, 2); u(2, 2); u(48000, 4); u(192000, 4); u(4, 2); u(16, 2); std::fwrite("data", 1, 4, f); u(nb, 4); std::fwrite(o.data(), 1, nb, f); std::fclose(f);
    std::printf("%s volume: parado %.3f, acelerando %.3f, freando %.3f, meio pe %.3f\n", bad ? "FALHA" : "ok", std::sqrt(mx[0] / cn[0]), std::sqrt(mx[1] / cn[1]), std::sqrt(mx[2] / cn[2]), std::sqrt(mx[3] / cn[3])); return bad;
}
