// Som das rodas e da chuva, tirado da fisica roda por roda: rolagem, borracha escorregando, roda travada, grama, terra, brita, ranhuras da zebra e agua; e a chuva batendo no carro e no chao.
// Tudo sintetizado. Niveis e timbres sao estimados (E); a batida da zebra sai do passo real das ranhuras (velocidade / passo).
#pragma once
#include "mesa.h"
#include <algorithm>
#include <cmath>
#include <vector>
#include "vec.h"
struct RodaSom { double v = 0, desl = 0, rho = 0, carga = 1, zebra = 0, ranhura = 0, filme = 0, joga = 1; int chao = 0; bool trava = false; };      // v: m/s no chao; desl: borracha contra o chao (m/s); rho: 1 = pico de aderencia; zebra: 0 a 1, altura; ranhura: 0 a 1, fundura; filme: agua (mm); chao: 0 asfalto, 1 grama, 2 terra, 3 brita
struct CarroSom { V3 pos; RodaSom r[4]; double fundo = 0, muro = 0, hit = 0; bool mole = false; int lado = 0; };      // fundo: assoalho raspando (0 a 1); muro: lateral raspando; hit: pancada (0 a 1); mole: fundo em grama ou terra; lado do muro: 0 esquerda, 1 direita
class Rodagem {
    static constexpr double SR = 48000, P2 = 6.283185307179586;
    struct Band { double b = 0, a1 = 0, a2 = 0, z1 = 0, z2 = 0; void set(double f, double q) { const double w = P2 * f / SR, al = std::sin(w) / (2 * q), n = 1 + al; b = al / n; a1 = -2 * std::cos(w) / n; a2 = (1 - al) / n; } double run(double x) { const double y = b * x + z1; z1 = z2 - a1 * y; z2 = -b * x - a2 * y; return y; } };
    struct Roda { Band rg, rm, gr, gc, pe, pc, ra, k0, k1, k2, a0, a1; double rol = 0, gra = 0, bri = 0, ter = 0, esc = 0, tom = 0, zeb = 0, agu = 0, f = 500, ph = 0, kx = 0, vag = 0, mod = 0, v = 0, trv = 0, ran = 0, fo = 0, m1 = 0, m2 = 0, vz = 0, sobe = 0; bool ja = false, em = false; };
    struct Carro { bool ok = false; Roda r[4]; double g = 0, pan = 0, ab[2][2] = {}, fu = 0, mu = 0, tr = 0, pega = 0, ht = 0, bt = 0; Band f0, f1, f2, f3, m0, m1, m2, b0, b1; }; std::vector<Carro> c_;
    Band go_[2][5], ch_[2], ro_[2]; bool pronto_ = false; double gch_ = 0, gca_ = 0, tx_ = 0, sur_[2] = {}; unsigned z_ = 0x5bd1e995u;
    double rnd() { z_ ^= z_ << 13; z_ ^= z_ >> 17; z_ ^= z_ << 5; return (int)z_ / 2147483648.; }
    static double lim(double x, double a = 0, double b = 1) { return std::clamp(x, a, b); }
public:
    static constexpr double GOTA = .085; static constexpr double PASSO = .45;      // passo das ranhuras da zebra (m): o mesmo de track.cpp
    double vol_zebra = 1, vol_chuva = 1; Mesa mesa;
    // mic: 0 dentro, 1 e 2 presos no carro, 3 beira da pista. fechado: carro de teto fechado. chuva em mm/h onde esta o ouvido. Soma em out (dois canais)
    void render(const std::vector<CarroSom> &cs, int mic, V3 ouvido, V3 direita, bool fechado, double chuva, int n, float *out) {
        mesa.passo(); const double *X = mesa.v;
        if (!pronto_) { pronto_ = true; static const double F[5] = {410, 730, 1240, 2150, 3600}; for (int e = 0; e < 2; e++) { for (int k = 0; k < 5; k++) go_[e][k].set(F[k] * (e ? 1.06 : 1), 5 + 1.5 * k); ch_[e].set(2300, .35); ro_[e].set(360, .5); } }
        if (c_.size() < cs.size()) c_.resize(cs.size()); const bool fora = mic == 3, dentro = mic == 0; const double k = 1 - std::exp(-1 / (.012 * SR));
        const double corte = 1 - std::exp(-P2 * (dentro ? fechado ? 750. : 3200. : 11000.) / SR), passa = dentro ? fechado ? .10 : .30 : .8;      // de dentro, o que vem pelo ar chega abafado; pancada e rolagem vem pela carroceria
        for (size_t i = 0; i < cs.size(); i++) {
            Carro &c = c_[i]; const V3 d = cs[i].pos - ouvido; const double D = std::sqrt(dot(d, d)); const bool meu = i == 0 && !fora; const double g = meu ? 1 : std::min(1., 7 / std::max(7., D)) * (1 - lim((D - 120) / 80)) * (dentro && fechado ? .25 : dentro ? .5 : 1) * (i ? X[MS_OUTROS] : 1), pan = meu ? 0 : lim(dot(d, direita) / std::max(D, 1.), -1, 1) * .8;
            if (!c.ok) { c.ok = true; c.f0.set(150, 1); c.f1.set(640, 1.6); c.f2.set(1480, 2.2); c.f3.set(3300, 1.2); c.m0.set(430, 2.5); c.m1.set(1240, 3.5); c.m2.set(2850, 3); c.b0.set(82, 1.1); c.b1.set(390, 1); for (int w = 0; w < 4; w++) { Roda &q = c.r[w]; const double t = 1 + .035 * w; q.rg.set(125 * t, .8); q.rm.set(820 * t, .7); q.gr.set(190 * t, .8); q.gc.set(2700 * t, .5); q.pe.set(2900 * t, 1.6); q.pc.set(880 * t, 1.8); q.ra.set(1250 * t, .7); q.k0.set(74 * t, 1.4); q.k1.set(205 * t, 1.8); q.k2.set(560 * t, 1.3); q.a0.set(2500 * t, .45); q.a1.set(620 * t, .6); q.kx = .23 * w; } }
            if (g < .004 && c.g < .004) { c.g = 0; continue; }
            double al[4][8]; for (int w = 0; w < 4; w++) { const RodaSom &r = cs[i].r[w]; Roda &q = c.r[w]; const double v = std::fabs(r.v), ca = lim(r.carga, 0, 2.2), seco = 1 - lim(r.filme / .15), as = r.chao == 0 ? 1 : 0, e = lim((r.rho - .92) / .9) * lim(r.desl / 3.5) * ca * as;
                al[w][0] = as * .20 * std::pow(v / 50, 1.3) * std::sqrt(ca) * (1 - .4 * lim(r.zebra * 3)); al[w][1] = r.chao == 1 ? .62 * std::pow(lim(v / 40, 0, 1.6), .8) * ca : 0; al[w][2] = r.chao == 3 ? 1. * lim(v / 14) * std::sqrt(ca) : 0; al[w][3] = r.chao == 2 ? .75 * std::pow(lim(v / 40, 0, 1.6), .8) * ca : 0;
                al[w][4] = e * (.30 + .70 * seco); al[w][5] = e * seco * (r.trava ? 1.25 : 1); al[w][6] = r.chao ? 0 : r.zebra * lim(v / 9) * (.45 + .55 * lim(v / 45)) * std::sqrt(ca); al[w][7] = r.joga * as * std::pow(lim(r.filme / 1.2, 0, 1.6), .6) * std::pow(v / 50, 1.5) * std::sqrt(ca); q.trv = r.trava; q.ran = r.ranhura; const bool em = r.zebra > 0; if (em != q.em) { q.em = em; if (q.v > 2) q.sobe = (em ? 1 : .55) * lim(v / 40, .15, 1) * std::sqrt(ca); } }
            const CarroSom &y = cs[i]; const double va_ = std::fabs(y.r[0].v), fa = y.fundo > 0 ? (.35 + .65 * std::sqrt(y.fundo)) * lim(va_ / 35, 0, 1.4) : 0, ma = y.muro * lim(va_ / 25, 0, 1.4); if (y.hit > c.ht + .04) c.bt = std::max(c.bt, y.hit); c.ht = y.hit;
            for (int j = 0; j < n; j++) {
                c.g += (g - c.g) * k * .5; c.pan += (pan - c.pan) * k * .5; double car[2] = {}, ar[2] = {};
                c.fu += (fa - c.fu) * (fa > c.fu ? .004 : .0007); c.mu += (ma - c.mu) * (ma > c.mu ? .004 : .0009);
                if (c.fu + c.mu + c.bt > 1e-4) {      // raspar e pegar e soltar: aspereza irregular, nunca nota limpa
                    const double x = rnd(); c.pega += (rnd() - c.pega) * .012; c.tr += (rnd() - c.tr) * .0012; const double as = lim(.55 + 5.5 * c.pega + 9 * c.tr, .04, 1.9), e = c.fu * x * as, w = c.mu * x * as; const double g0 = c.f0.run(e), fd = y.mole ? .55 * g0 + .10 * c.f1.run(e) : .85 * g0 + .75 * c.f1.run(e) + .42 * c.f2.run(e), fr = y.mole ? 0 : .34 * c.f2.run(0) + .42 * c.f3.run(e);
                    const double md = 1. * c.m0.run(w), mr = .62 * c.m1.run(w) + .50 * c.m2.run(w), bb = c.bt * x, ba = 2.6 * c.b0.run(bb) + 1.1 * c.b1.run(bb); c.bt *= .99965; for (int k2 = 0; k2 < 2; k2++) { const double l = k2 == y.lado ? 1 : .35; car[k2] += fd * X[MS_ASSOALHO] + ba * X[MS_PANCADA] + md * l * X[MS_MURO]; ar[k2] += fr * X[MS_ASSOALHO] + mr * l * X[MS_MURO] + .5 * ba * X[MS_PANCADA]; } }      // pela carroceria e pelo ar
                for (int w = 0; w < 4; w++) { Roda &q = c.r[w]; const RodaSom &r = cs[i].r[w]; const double *a = al[w]; q.v += (std::fabs(r.v) - q.v) * k; double *alvo[8] = {&q.rol, &q.gra, &q.bri, &q.ter, &q.esc, &q.tom, &q.zeb, &q.agu}; for (int m = 0; m < 8; m++) *alvo[m] += (a[m] - *alvo[m]) * k; const double x = rnd(); double cc = 0, aa = 0;
                    if (q.rol > 1e-4) { cc += X[MS_ROLA] * q.rol * q.rg.run(x) * .9; aa += X[MS_ROLA] * q.rol * q.rm.run(x) * .55; }
                    if (q.gra + q.ter > 1e-4) { q.mod += (rnd() - q.mod) * .0011; const double m = 1 + 22 * q.mod, y = q.gr.run(x) * m; cc += X[MS_FORA] * (q.gra * .9 + q.ter * 1.25) * y; aa += X[MS_FORA] * (q.gra * .34 + q.ter * .12) * q.gc.run(x); }      // chao fofo: ronco irregular; a grama ainda chicoteia
                    if (q.bri > 1e-4) { const double p = q.v * 42 / SR, t = rnd() * .5 + .5 < p ? rnd() * (1 + 3 * std::fabs(rnd())) : 0; cc += X[MS_FORA] * q.bri * (q.pc.run(t * 1.3) + .8 * q.gr.run(x)); aa += X[MS_FORA] * q.bri * q.pe.run(t * 1.05); }      // cada pedra e uma batida no assoalho
                    if (q.esc + q.tom > 1e-4) { q.vag += (rnd() - q.vag) * .0016; const double f = (q.trv > .5 ? 760 : 430) * (1 + .035 * w) + 24 * std::min(r.desl, 16.); q.f += (f * (1 + 7 * q.vag) - q.f) * .004; q.ph += q.f / SR; if (q.ph > 1) q.ph -= 1;      // a borracha prende e solta: nota rouca que vagueia
                        const double s = std::sin(P2 * q.ph), t = s + .55 * std::sin(2 * P2 * q.ph + .7) + .30 * std::sin(3 * P2 * q.ph + 1.9), m = lim(.62 + 14 * q.vag + .35 * x, 0, 1.5); aa += X[MS_DERRAPA] * (.105 * q.tom * t * m + .62 * q.esc * q.ra.run(x) * (.75 + .5 * std::fabs(s))); cc += X[MS_DERRAPA] * .35 * q.esc * q.rg.run(x); }
                    if (q.zeb > 1e-4 || q.sobe > 1e-4) {      // subir e descer dao um tranco; em cima, ronco aspero e irregular; ranhura so onde a zebra tem, cada uma com sua forca e fora do passo exato, amaciada pela borracha
                        q.kx += q.v / PASSO / SR; double b = 0; if (!q.ja && q.kx >= .5 + q.fo) { q.ja = true; b = q.ran * (.35 + .95 * std::fabs(rnd())) * 21; } if (q.kx >= 1) { q.kx -= std::floor(q.kx); q.ja = false; q.fo = .16 * rnd(); }
                        const double cb = 1 - std::exp(-P2 * std::clamp(q.v / .11, 60., 420.) / SR); q.m1 += (b - q.m1) * cb; q.m2 += (q.m1 - q.m2) * cb; q.vz += (rnd() - q.vz) * .0009; const double ir = lim(.75 + 18 * q.vz, .15, 1.8); q.sobe *= .9988;
                        const double ex = q.zeb * (q.m2 * 9 * std::pow(17 / std::max(q.v, 17.), .95) + x * 2.3 * ir) + q.sobe * x * 1.5; cc += X[MS_ZEBRA] * vol_zebra * (.95 * q.k0.run(ex) + .60 * q.k1.run(ex) + .16 * q.k2.run(ex)); aa += X[MS_ZEBRA] * vol_zebra * q.zeb * ir * .07 * q.rm.run(x); }
                    if (q.agu > 1e-4) { aa += X[MS_AGUA] * q.agu * (.22 * q.a0.run(x) + .19 * q.a1.run(x)); cc += X[MS_AGUA] * q.agu * .26 * q.a1.z1; }
                    const int e = w & 1; car[e] += cc * .75; car[1 - e] += cc * .20; ar[e] += aa * .75; ar[1 - e] += aa * .25; }
                for (int e = 0; e < 2; e++) { c.ab[e][0] += (ar[e] - c.ab[e][0]) * corte; c.ab[e][1] += (car[e] - c.ab[e][1]) * (fora ? .10 : fechado && dentro ? .16 : .30); const double o = c.g * (c.ab[e][0] * (dentro && fechado ? .85 : 1) + ar[e] * passa * .25 + c.ab[e][1] * (fora ? .45 : dentro ? .80 : .65)); out[2 * j + e] += (float)(o * (1 + (e ? 1 : -1) * c.pan)); }
            } }
        // Chuva: gotas no teto, no para-brisa e no capo (so com o ouvido no carro) e o chiado do chao; forte, vira ronco
        const double c = std::max(0., chuva), va = cs.empty() || fora ? 0 : std::fabs(cs[0].r[0].v), alvo = std::sqrt(lim(c / 60, 0, 1.6)), taxa = fora ? 0 : std::min(3200., c * 32 * (1 + va / 40)) / SR, peso = (fechado ? 1 : 1.5) * std::pow(1 + taxa * SR / 500, -.28); if (alvo <= 0 && gch_ < 1e-4) return;
        for (int j = 0; j < n; j++) { gch_ += (alvo - gch_) * .00015; tx_ += (taxa - tx_) * .0004; gca_ += (peso - gca_) * .0003;
            for (int e = 0; e < 2; e++) { const double w = rnd(); double s = gch_ * (ch_[e].run(w) * (dentro ? fechado ? .045 : .08 : .14) + ro_[e].run(w) * (dentro ? .26 : .14) * gch_); if (rnd() * .5 + .5 < tx_) { const double a = std::fabs(rnd()); const int k5 = (int)(std::fabs(rnd()) * 4.99); go_[e][k5].z1 += (.05 + .32 * a * a * a) * (dentro && fechado ? 1.15 - .17 * k5 : .75 + .08 * k5) * (rnd() > 0 ? 1 : -1); }
                double t = 0; for (auto &q : go_[e]) t += q.run(0); if (dentro && fechado) { sur_[e] += (t - sur_[e]) * .22; t = sur_[e]; } out[2 * j + e] += (float)(X[MS_CHUVA] * vol_chuva * (s + (fora ? 0 : gca_ * t * GOTA))); } }
    }
};
