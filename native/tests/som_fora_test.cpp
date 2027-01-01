// Som da beira da pista sem abrir o jogo: um carro sozinho e um pelotao de 12 passando a 7 m. Mede se a onda chega achatada.
// Uso: som_fora_test [saida.wav]
#include <cstdio>
#include <memory>
#include "car.h"
#include "sound.h"
#include "../src/som/limite.h"
int main(int n, char **a) {
    const CarSpec E[] = {mc40_spec(), sigma_spec(), t14_onix_spec(), ajr_spec(), gt40_p2_spec(), mbr_onix_spec(), mr18_spec(), vettore_spec(), mrx_spec(), tnbr_onix_spec(), sigma_v8_spec(), mc40_spec()}; std::vector<float> tudo; bool ruim = false;
    for (int caso = 0; caso < 2; caso++) {
        auto S = std::make_unique<RaceSound>(); Limite L; std::vector<float> o; const int N = 400, K = caso ? 12 : 1; double pre = 0;
        for (int i = 0; i < 7 * 120; i++) { const double t = i / 120.; std::vector<SoundCar> cs; for (int k = 0; k < K; k++) { const CarSpec &s = E[k]; SoundCar m; m.pos = {55 * (t - 3) - 14. * k, k % 2 ? 2.5 : 0., .4}; m.vel = {55, 0, 0}; m.fwd = {1, 0, 0}; m.rpm = s.rpm_max * (.80 + .05 * t / 7 + .01 * (k % 5)); m.thr = 1; m.gear = 4; m.cyl = s.cyl; m.som = s.som; m.rmax = s.rpm_max; m.amb = .2; cs.push_back(m); }
            std::vector<float> b(2 * N); S->render(cs, MIC_TRACK, V3{0, 8, 1.5}, {0, -1, 0}, V3{0, 0, 0}, N, b.data()); for (float q : b) pre = std::max(pre, (double)std::fabs(q)); L.passa(b.data(), N); o.insert(o.end(), b.begin(), b.end()); }
        double p = 0, longe = 0, perto = 0; int chato = 0, alto = 0, nl = 0, np = 0; for (float q : o) p = std::max(p, (double)std::fabs(q)); for (size_t i = 2; i < o.size(); i++) { const double t = i / 96000., q = std::fabs(o[i]); if (t > 1 && t < 1.6) longe += q * q, nl++; if (t > 2.9 && t < 3.5) { perto += q * q; np++; alto += q > .8 * p; chato += q > .55 && std::fabs(o[i] - o[i - 2]) < .004; } }
        longe = std::sqrt(longe / nl); perto = std::sqrt(perto / np); const double crista = 20 * std::log10(p / perto); std::printf("%s: antes do limite %.2f, pico %.2f, perto %.3f, longe %.3f (%.0f dB), pico sobre a media %.1f dB, no topo %.2f%%, achatado %.3f%%\n", caso ? "pelotao" : "sozinho", pre, p, perto, longe, 20 * std::log10(perto / longe), crista, 100. * alto / np, 100. * chato / np); ruim |= p > .985 || crista < 9; tudo.insert(tudo.end(), o.begin(), o.end());
    }
    if (n > 1) { FILE *f = std::fopen(a[1], "wb"); auto u = [&](unsigned q, int k) { std::fwrite(&q, 1, k, f); }; const unsigned L = (unsigned)tudo.size() * 2; std::fwrite("RIFF", 1, 4, f); u(36 + L, 4); std::fwrite("WAVEfmt ", 1, 8, f); u(16, 4); u(1, 2); u(2, 2); u(48000, 4); u(192000, 4); u(4, 2); u(16, 2); std::fwrite("data", 1, 4, f); u(L, 4); for (float q : tudo) { const short z = (short)(q * 32000); std::fwrite(&z, 2, 1, f); } std::fclose(f); }
    std::puts(ruim ? "FALHOU" : "som_fora_test OK"); return ruim;
}
