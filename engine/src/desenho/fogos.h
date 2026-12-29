// Fogos de artificio: foguete sobe, estoura em bola, anel, salgueiro ou palmeira. Cada faisca tem posicao calculada pelo tempo (arrasto e peso), com rastro.
#pragma once
#include "fumo.h"
#include "luz.h"
class Fogos {
public:
    struct Estouro { F3 p; float forca; bool estala; };
    void comeca(F3 centro, F3 ao_longo, F3 para_fora) { c_ = centro; a_ = ao_longo; f_ = para_fora; t_ = 0; prox_ = 0; v_.clear(); s_.seed(11); ate_ = -1; }
    void para() { v_.clear(); }
    // desde: segundos desde a bandeira. Abertura de 100 s, depois uma salva a cada 2 a 3 minutos, ate completar uma hora de corrida
    void anda(double desde, double dt, std::vector<Estouro> &saiu) {
        t_ += dt; if (desde > -.9 && desde < 3600) { if (ate_ < 0) { ate_ = desde + 100; prox_ = desde; } if (desde < ate_) while (prox_ < desde) { solta(); prox_ += desde < 8 ? .12 + .18 * u() : .18 + .32 * u(); } else if (desde > ate_ + espera_) { ate_ = desde + 9 + 6 * u(); prox_ = desde; espera_ = 110 + 70 * u(); } }
        size_t n = 0; for (Bomba &b : v_) { const double x = t_ - b.t0; if (x > b.sobe && !b.foi) { b.foi = true; saiu.push_back({b.p, b.raio / 45, b.tipo == 2 || b.tipo == 3}); } if (x < b.sobe + b.vida) v_[n++] = b; } v_.resize(n);
    }
    void saida(std::vector<Fumo::Luz> &l, std::vector<Lampada> &lamp) const {
        const size_t l0 = lamp.size(); for (const Bomba &b : v_) { const float x = (float)(t_ - b.t0); std::minstd_rand s(b.sem); auto u = [&] { return (s() & 0xffff) / 65535.f; };
            if (x < b.sobe) { for (int k = 0; k < 9; k++) { const float q = x - k * .035f; if (q <= 0) break; const float w = 1 - q / b.sobe; l.push_back({b.p - F3{b.des.x * w, b.p.y * 0 + b.alto * w * w * .55f + b.alto * .45f * w, b.des.z * w}, .35f - .025f * k, .8f - .08f * k, {3.2f, 1.9f, .8f}}); } continue; }
            const float t = x - b.sobe, f = t / b.vida; if (t < .5f) { const float q = (1 - t / .5f); l.push_back({b.p, 5 + 26 * t, .75f * q * q, {b.cor.x * 5 + 2, b.cor.y * 5 + 2, b.cor.z * 5 + 2}}); }
            if (f < .55f) { const float q = 260 * std::pow(1 - f / .55f, 2.f) * b.raio / 45; Lampada m; m.p = b.p; m.d = {0, -1, 0}; m.cor[0] = q * (b.cor.x + .12f); m.cor[1] = q * (b.cor.y + .12f); m.cor[2] = q * (b.cor.z + .12f); m.alcance = 420; m.cone = -1; lamp.push_back(m); }
            const bool longo = b.tipo == 2; const float k = longo ? 1.15f : 2.1f, G = longo ? 5.5f : 4.2f; const int N = b.tipo == 1 ? 46 : b.tipo == 3 ? 22 : longo ? 72 : 96, R = longo ? 5 : b.tipo == 3 ? 5 : 4;
            const F3 e0 = unit(F3{u() - .5f, u() * .8f + .2f, u() - .5f}), e1 = unit(cross(e0, F3{.3f, .2f, 1})), e2 = cross(e0, e1);
            for (int i = 0; i < N; i++) {
                F3 d; if (b.tipo == 1) { const float g = i * 6.2831853f / N; d = e1 * std::cos(g) + e2 * std::sin(g); } else { const float z = 1 - 2 * (i + .5f) / N, r = std::sqrt(std::max(0.f, 1 - z * z)), g = i * 2.39996f; d = {r * std::cos(g), z, r * std::sin(g)}; if (b.tipo == 3) d = unit(d + F3{0, .55f, 0}); }
                const float vel = b.raio * k * (.9f + .2f * u()), dura = b.vida * (.72f + .28f * u()), pis = u(); const F3 cor = b.dupla && i % 2 ? b.cor2 : b.cor;
                auto onde = [&](float q) { const float a = (1 - std::exp(-k * q)) / k; return b.p + d * (vel * a) - F3{0, G / k * (q - a), 0}; }; const float passo = longo ? .20f : b.tipo == 3 ? .16f : .085f;
                for (int j = 0; j < R; j++) { const float q = t - j * passo; if (q <= 0 || q > dura) continue; const float h = q / dura; float br = (1 - h) * (1 - h * .4f) * (1 - (float)j / R); if (h > .55f && (b.tipo == 0 || longo)) br *= std::sin(t * 34 + pis * 40) > -.1f ? 1.25f : .25f; if (br < .03f) continue; const F3 p = onde(q), r = p - onde(std::max(0.f, q - passo));
                    const float quente = std::max(0.f, 1 - q * 2.6f); Fumo::Luz z; z.p = p; z.raio = (b.tipo == 3 ? .62f : .42f) * (1 - .1f * j); z.forca = std::min(1.f, br * 1.7f); z.cor = {cor.x * 6 + 4 * quente, cor.y * 6 + 4 * quente, cor.z * 6 + 3.4f * quente}; z.risco = r; l.push_back(z); } } }
        std::sort(lamp.begin() + l0, lamp.end(), [](const Lampada &a, const Lampada &b) { return a.cor[0] + a.cor[1] + a.cor[2] > b.cor[0] + b.cor[1] + b.cor[2]; }); if (lamp.size() > l0 + 3) lamp.resize(l0 + 3);
    }
    size_t vivos() const { return v_.size(); }
private:
    struct Bomba { F3 p, des; float alto, raio, sobe, vida; int tipo; F3 cor, cor2; bool dupla, foi; double t0; unsigned sem; };
    void solta() {
        static const F3 C[7] = {{1, .10f, .06f}, {.12f, 1, .22f}, {.18f, .38f, 1}, {1, .62f, .14f}, {.95f, .95f, 1}, {.85f, .18f, 1}, {.1f, .9f, .95f}}; if (v_.size() > 20) return; Bomba b; const float r = u(); b.tipo = r < .5f ? 0 : r < .64f ? 1 : r < .84f ? 2 : 3; b.raio = b.tipo == 1 ? 28 + 8 * u() : 34 + 22 * u(); b.alto = 58 + 46 * u(); b.des = F3{(u() - .5f) * 24, 0, (u() - .5f) * 24};
        b.p = c_ + a_ * ((u() - .5f) * 150) + f_ * (u() * 40) + F3{0, b.alto, 0}; b.sobe = 1.25f + .5f * u(); b.vida = b.tipo == 2 ? 3.6f + u() : 2.1f + .8f * u(); b.cor = b.tipo == 2 ? C[3] : C[(int)(u() * 6.99f)]; b.cor2 = C[(int)(u() * 6.99f)]; b.dupla = u() < .4f; b.foi = false; b.t0 = t_; b.sem = s_(); v_.push_back(b);
    }
    float u() { return (s_() & 0xffff) / 65535.f; }
    F3 c_{0, 0, 0}, a_{1, 0, 0}, f_{0, 0, 1}; double t_ = 0, prox_ = 0, ate_ = -1, espera_ = 120; std::vector<Bomba> v_; std::minstd_rand s_{11};
};
