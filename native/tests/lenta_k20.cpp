// K20 parado, toques de acelerador e uma puxada ate o corte: lenta_k20 <saida.wav> [mic]. Mostra quanto o giro da marcha lenta oscila no som
#include <cstdio>
#include <cstdlib>
#include "sound.h"
int main(int n, char **a) {
    RaceSound S; const int mic = n > 2 ? atoi(a[2]) : 0; std::vector<short> o; double rpm = 1800, x = 0, s1 = 0, s2 = 0; int c1 = 0, c2 = 0;
    for (int i = 0; i < 14 * 60; i++) {
        const double t = i / 60., pe = (t > 5 && t < 5.25) || (t > 6.5 && t < 6.9) ? .7 : t > 9 && t < 12 ? 1 : 0; const int g = 1; rpm = std::clamp(rpm + (t > 9 && t < 12 ? 36 : pe > 0 ? 170 : -45), 1800., 7800.);
        SoundCar c; const double v = t > 9 ? 5 + rpm / 400 : 0; x += v / 60; c.pos = {mic == 3 ? 0 : x, 0, .4}; c.vel = {v, 0, 0}; c.fwd = {1, 0, 0}; c.rpm = rpm; c.thr = pe; c.gear = g; c.cyl = 4; c.rmax = 7900; c.amb = .3; std::vector<float> b(1600);
        S.render({c}, mic, mic == 3 ? V3{3, 7, 1.6} : c.pos, V3{0, -1, 0}, mic == 3 ? V3{} : c.vel, 800, b.data()); for (float q : b) { o.push_back((short)(std::clamp(q, -1.f, 1.f) * 32000)); if (t > 2 && t < 5) s1 += q * q, c1++; if (t > 11 && t < 12) s2 += q * q, c2++; }
    }
    FILE *f = std::fopen(a[1], "wb"); auto u = [&](unsigned v, int k) { std::fwrite(&v, 1, k, f); }; const unsigned nb = (unsigned)o.size() * 2; std::fwrite("RIFF", 1, 4, f); u(36 + nb, 4); std::fwrite("WAVEfmt ", 1, 8, f); u(16, 4); u(1, 2); u(2, 2); u(48000, 4); u(192000, 4); u(4, 2); u(16, 2); std::fwrite("data", 1, 4, f); u(nb, 4); std::fwrite(o.data(), 1, nb, f); std::fclose(f);
    std::printf("marcha lenta %.3f, giro alto %.3f\n", std::sqrt(s1 / c1), std::sqrt(s2 / c2));
}
