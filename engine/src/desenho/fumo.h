// Agua levantada pelos pneus, fumaca de pneu e poeira: nuvens que nascem no carro, crescem, perdem velocidade no ar e somem.
#pragma once
#include <array>
#include <random>
#include <vector>
#include "sim.h"
class Fumo {
public:
    void anda(const Tela &t, double dt, F3 vento, float ceu) {
        const float d = (float)std::min(dt, .05); size_t n = 0; for (Grao &x : g_) { x.id += d; if (x.id >= x.vida) continue; const float k = std::exp(-d / x.freia); x.v = vento + (x.v - vento) * k; if (x.cor.x > .99f) x.p.y -= .4f * d;      /* gota de ~0,15 mm cai a uns 0,4 m/s */ x.p = x.p + x.v * d; x.r += x.cresce * d; x.cresce *= std::exp(-d * .9f); g_[n++] = x; } g_.resize(n);
        falta_.resize(t.c.size(), {0, 0, 0}); agua_.resize(t.c.size()); for (size_t i = 0; i < t.c.size(); i++) { const CarroTela &c = t.c[i]; const F3 lado = c.m.linha(0), sobe = c.m.linha(1), fre = c.m.linha(2) * -1, o = c.m.linha(3); const float v = (float)c.v;
            auto &f = falta_[i]; f.y += d * 45 * c.fumaca; f.z += d * 30 * c.terra * std::clamp(v / 25, 0.f, 1.f); const float q = std::min(1.2f, (c.jato[0] + c.jato[1] + c.jato[2] + c.jato[3]) / 3.3f), puxa = std::min(1.f, c.sobe / std::max(1.f, .18f * v));      // puxa: quanto o difusor junta a agua no meio e a levanta
            for (int w = 0; w < 4; w++) { const float s = w & 1 ? 1.f : -1.f, ex = c.eixo[w / 2]; auto &a = agua_[i][w];
                const float jt = std::sqrt(std::max(0.f, c.jato[w])); a.first += d * 40 * jt;      /* metade na quantidade, metade na opacidade: a agua no ar fica proporcional */
                 while (a.first >= 1) { a.first -= 1; const float k = u(); const bool meio = u() < .55f * puxa; const F3 p = o + lado * (meio ? .55f * (2 * u() - 1) : s * (.60f + .30f * u())) + fre * ((c.aberta ? ex - .35f : w > 1 || meio ? -1.75f : ex - .55f) - v * d * u()) + sobe * ((c.aberta ? .05f : -.15f) + .3f * u());
                    nasce(p, fre * (v * (c.arrasta + .35f * k)) + sobe * (.6f + 1.2f * u() + c.sobe * (meio ? .55f + .9f * u() : .20f + .55f * u()) + (c.aberta && w > 1 ? .07f * v * u() : 0)) + lado * (meio ? .8f * (2 * u() - 1) : s * 2.2f * u()), .40f + .25f * u(), 1.4f + 1.2f * q, .21f * std::min(1.f, jt), 1.4f + 1.5f * u(), .75f, {1, 1.02f, 1.05f}); }
                const float jl = std::sqrt(std::max(0.f, c.leque[w])); a.second += d * 16 * jl; while (a.second >= 1) { a.second -= 1; nasce(o + lado * (s * (.85f + .1f * u())) + fre * (ex - .3f - v * d * u()) + sobe * -.3f, fre * (v * (.35f + .3f * u())) + lado * (s * (2.5f + .07f * v * (.4f + u()))) + sobe * (.4f + 1.4f * u()), .22f + .15f * u(), 1.3f, .19f * std::min(1.f, jl), .45f + .5f * u(), .35f, {1, 1.02f, 1.05f}); } }      // lamina baixa, some logo
            while (f.y >= 1) { f.y -= 1; nasce(o + lado * (u() < .5f ? -.8f : .8f) + fre * (-1.2f - v * d * u()) + sobe * -.2f, fre * (v * .25f) + sobe * (.8f + u()) + lado * (u() - .5f), .3f, 1.7f, .26f, 1.6f + 1.4f * u(), .6f, {.95f, .95f, .97f}); }
            while (f.z >= 1) { f.z -= 1; nasce(o + lado * (u() < .5f ? -.8f : .8f) + fre * (-1.2f - v * d * u()) + sobe * -.2f, fre * (v * .3f) + sobe * (1 + 2 * u()) + lado * (u() - .5f), .35f, 1.9f, .24f, 1.4f + 1.4f * u(), .6f, {.52f, .36f, .22f}); } }
        (void)ceu; motor_.resize(t.c.size(), 0); for (size_t i = 0; i < t.c.size(); i++) { const CarroTela &c = t.c[i]; if (c.motor <= 0) { motor_[i] = 0; continue; } const F3 lado = c.m.linha(0), sobe = c.m.linha(1), fre = c.m.linha(2) * -1, o = c.m.linha(3); const float v = (float)c.v, m = c.motor;
            motor_[i] += d * (26 + 34 * m); while (motor_[i] >= 1) { motor_[i] -= 1; const float a = u(), cz = .30f + .34f * u(); nasce(o + lado * (.9f * (u() - .5f)) + fre * (-1.7f - v * d * u()) + sobe * (.25f + .2f * u()), fre * (v * (.12f + .2f * a)) + sobe * (1.3f + 1.5f * u()) + lado * (.9f * (u() - .5f)), .28f + .2f * u(), 1.5f + .9f * u(), .40f * (.4f + .6f * m), 2.8f + 2.4f * u(), .55f, {cz, cz, cz * 1.05f}); } }
    }
    void grelha(F3 p, double dt) { if (u() < (float)dt * 18) nasce(p + F3{.5f * (u() - .5f), 0, .3f * (u() - .5f)}, F3{.3f * (u() - .5f), .9f + .5f * u(), .3f * (u() - .5f)}, .07f + .05f * u(), .42f, .20f, 2.6f + 1.6f * u(), 2.2f, {.72f, .74f, .78f}); }      // fumaca de churrasco
    void limpa() { g_.clear(); falta_.clear(); agua_.clear(); }
    static M4 brilho(F3 p, float raio, float a, F3 cor) { M4 m; m.m[0][0] = p.x; m.m[0][1] = p.y; m.m[0][2] = p.z; m.m[0][3] = raio; m.m[1][0] = cor.x; m.m[1][1] = cor.y; m.m[1][2] = cor.z; m.m[1][3] = a; m.m[2][0] = 0; m.m[2][1] = 1; m.m[2][2] = 1; m.m[3][0] = m.m[3][1] = m.m[3][2] = m.m[3][3] = 0; return m; }
    // Quanta nuvem de agua esta batendo no ponto p (0 = ar limpo, 1 = dentro da esteira do carro da frente)
    float banho(F3 p) const { float s = 0; for (const Grao &x : g_) { if (x.cor.x < .99f) continue; const F3 e = x.p - p; const float R = x.r + 1, q = dot(e, e); if (q < R * R) s += x.a * std::min(1.f, x.id * 12) * (1 - x.id / x.vida) * (1 - std::sqrt(q) / R); } return std::min(1.5f, s * .9f); }
    size_t quantos() const { return g_.size(); }
    struct Luz { F3 p; float raio, forca; F3 cor{1, .03f, .015f}; F3 risco{0, 0, 0}; };
    void saida(std::vector<M4> &o, F3 olho, const std::vector<Luz> &luzes) {         // de longe para perto
        h_ = g_; for (const Luz &l : luzes) h_.push_back({l.p, {}, l.raio, 0, l.forca, 1, 0, 1, 0, l.cor, l.risco}); std::sort(h_.begin(), h_.end(), [&](const Grao &a, const Grao &b) { const F3 x = a.p - olho, y = b.p - olho; return dot(x, x) > dot(y, y); }); o.clear();
        for (const Grao &x : h_) { M4 m; const bool luz = x.vida <= 0; const float k = luz ? 0 : x.id / x.vida; m.m[2][2] = luz ? 1.f : 0.f; m.m[0][0] = x.p.x; m.m[0][1] = x.p.y; m.m[0][2] = x.p.z; m.m[0][3] = x.r; m.m[1][0] = x.cor.x; m.m[1][1] = x.cor.y; m.m[1][2] = x.cor.z; m.m[1][3] = x.a * std::min(1.f, x.id * 12) * (1 - k) * (1 - k * .3f); m.m[2][0] = x.sem; m.m[2][1] = x.id; m.m[3][0] = x.risco.x; m.m[3][1] = x.risco.y; m.m[3][2] = x.risco.z; m.m[3][3] = 0; o.push_back(m); }
    }
private:
    struct Grao { F3 p, v; float r, cresce, a, id, vida, freia, sem; F3 cor; F3 risco{0, 0, 0}; }; std::vector<Grao> g_, h_; std::vector<F3> falta_; std::vector<std::array<std::pair<float, float>, 4>> agua_; std::vector<float> motor_; std::minstd_rand s_{7}; float u() { return (s_() & 0xffff) / 65535.f; }
    void nasce(F3 p, F3 v, float r, float cr, float a, float vida, float fr, F3 cor) { if (g_.size() < 6000) g_.push_back({p, v, r, cr, a, 0, vida, fr, u(), cor}); }
};
