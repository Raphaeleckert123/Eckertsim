// Som de um carro sem abrir o jogo: a bordo sai de curva, sobe as marchas, freia reduzindo e retoma; depois passa na beira da pista. Giro e marchas da ficha do carro; a aceleracao e conta simples.
// Uso: som_mostra carro saida.wav [0 = so a bordo | giro fixo para medir, com "giro carga"]. Tem de ligar com car.cpp e track.cpp.
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include "car.h"
#include "sound.h"
static CarSpec acha(const char *q) {
    struct { const char *n; CarSpec (*f)(); } L[] = {{"mc40", mc40_spec}, {"sigma", sigma_spec}, {"mrx", mrx_spec}, {"mrx_p3", mrx_p3_spec}, {"ajr", ajr_spec}, {"sigma_v8", sigma_v8_spec}, {"vettore", vettore_spec}, {"vettore_hayabusa", vettore_hayabusa_spec}, {"aldee", aldee118_spec}, {"spyder", aldee_spyder_spec}, {"minelli", minelli_m3_spec}, {"techspeed", techspeed_spec}, {"turismo14", t14_onix_spec}, {"mbr2000", mbr_onix_spec}, {"tnbr", tnbr_onix_spec}, {"gt40_p2", gt40_p2_spec}, {"mr18", mr18_spec}, {"dtr01", dtr01_spec}, {"mcr", mcr_spec}, {"palio", palio_fire_spec}};
    for (auto &l : L) if (!strcmp(l.n, q)) return l.f(); std::printf("carro desconhecido\n"); std::exit(9);
}
int main(int n, char **a) {
    if (n < 3) return 9; const CarSpec s = acha(a[1]); const bool fixo = n > 4; auto S = std::make_unique<RaceSound>(); std::vector<float> o; const int N = 400, M = s.marchas ? s.marchas : 6;
    auto giro = [&](double v, int g) { return v / s.rr * s.gear[g - 1] * 60 / 6.2831853; }; double v = 0; int g = std::min(2, M); v = .58 * s.rpm_max / giro(1, g); double rpm = giro(v, g), x = -230, tr = 0; const double T = fixo ? 1.5 : n > 3 ? 11 : 15.5;
    for (int i = 0; i < T * 120; i++) {
        const double t = i / 120.; const bool fora = !fixo && t >= 11; double thr = fixo ? atof(a[4]) : t < .35 ? .15 : t < 6.6 ? 1 : t < 8.9 ? 0 : t < 9.3 ? .4 : 1;
        if (fora && t - 1 / 120. < 11) { S->reset(); v = .80 * s.rpm_max / giro(1, M - 1); g = M - 1; x = -v * 2.1; }
        const double forca = std::min(.95 * 9.81 * s.mass, thr * s.power * .88 / std::max(v, 12.)) - .6 * s.cda * v * v - 180; v += (!fixo && !fora && thr < .05 ? -11 - .0012 * v * v : forca / (s.mass * 1.08)) / 120; x += v / 120;
        if (tr > 0) tr -= 1 / 120.; else if (!fixo) { if (thr > .3 && giro(v, g) > s.rpm_max * .97 && g < M) g++, tr = s.cambio ? .25 : .1; else if (thr < .05 && g > 2 && giro(v, g - 1) < s.rpm_max * .90) g--, tr = .22; }
        rpm = fixo ? atof(a[3]) : std::max(s.rpm_idle + 900., giro(v, g)); SoundCar m; m.pos = {fora ? x : 0, 0, .4}; m.vel = {fixo ? 45 : v, 0, 0}; m.fwd = {1, 0, 0}; m.rpm = rpm; m.thr = thr; m.gear = fixo ? 4 : g; m.cyl = s.cyl; m.som = s.som; m.rmax = s.rpm_max; m.amb = .2; m.arq = 0;
        std::vector<float> b(2 * N); S->render({m}, fora ? MIC_TRACK : MIC_COCKPIT, fora ? V3{0, 8, 1.5} : m.pos, {0, -1, 0}, fora ? V3{0, 0, 0} : m.vel, N, b.data()); o.insert(o.end(), b.begin(), b.end());
    }
    FILE *f = std::fopen(a[2], "wb"); auto u = [&](unsigned q, int k) { std::fwrite(&q, 1, k, f); }; const unsigned L = (unsigned)o.size() * 2; std::fwrite("RIFF", 1, 4, f); u(36 + L, 4); std::fwrite("WAVEfmt ", 1, 8, f); u(16, 4); u(1, 2); u(2, 2); u(48000, 4); u(192000, 4); u(4, 2); u(16, 2); std::fwrite("data", 1, 4, f); u(L, 4);
    bool mau = false; for (float q : o) { mau |= !std::isfinite(q); const short z = (short)(std::clamp(q, -1.f, 1.f) * 32000); std::fwrite(&z, 2, 1, f); } std::fclose(f); return mau;
}
