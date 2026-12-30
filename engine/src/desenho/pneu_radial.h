// Pneu radial da Formula RS em malha: gomos de verdade, sulcos com fundo, ombro e flanco. Desenho proprio (sem marca), medido no slick do modelo.
// Eixo do pneu: x da roda. No vertice, u e a altura do gomo (1 em cima, 0 no fundo) e v o quanto aquele ponto gasta mais (ombro de dentro e saida do gomo): o sombreador baixa u * FUNDO * desgaste * v.
#pragma once
#include <cmath>
#include "../base/glb.h"
struct PneuRadial {
    static constexpr float FUNDO = .0065f; static constexpr int GOMOS = 42;      // fundo do sulco (m), igual ao do sombreador; gomos por fileira (E)
    float R, h, aro, dentro;      // raio, meia largura, raio do aro (m); dentro: para que lado de x fica o meio do carro (+1, -1)
    Parte p; static constexpr float PI2 = 6.2831853f;
    float topo(float x) const { const float k = x / h; return R - .0040f * k * k; }      // coroa
    F3 em(float x, float r, float a) const { return {x, r * std::cos(a), r * std::sin(a)}; }
float gasta(float ponta) const { return 1 + .12f * ponta; }      // fim do gomo (+1) gasta mais que o comeco; dentro e fora do pneu vem da fisica, zona por zona
    static float acaso(uint32_t q) { q = (q ^ 61) ^ (q >> 16); q *= 9; q ^= q >> 4; q *= 0x27d4eb2d; q ^= q >> 15; return (q & 1023) / 1023.f; }
    static constexpr int PEDACOS = 5;
    // Gomo inteiro em pedacos, cada ponto com o seu desgaste: ele rasga e se desfaz em vez de baixar por igual. As laterais acompanham a borda rasgada
    template <class F> void gomo(const F3 (&t)[2][2], const F3 (&b)[2][2], F fr, F3 meio) {
        const F3 n = unit(F3{0, meio.y, meio.z}); auto em_ = [&](const F3 (&c)[2][2], float a, float k) { return (c[0][0] * (1 - a) + c[1][0] * a) * (1 - k) + (c[0][1] * (1 - a) + c[1][1] * a) * k; };
        auto cima = [&](float a, float k, F3 nn) { F3 q = em_(t, a, k); const float r = topo(q.x) / std::hypot(q.y, q.z); q.y *= r; q.z *= r; Vertice w; w.p = q; w.n = nn; w.u = 1; w.v = fr(a, k); p.v.push_back(w); };
        const uint32_t o = (uint32_t)p.v.size(); const int N = PEDACOS; for (int i = 0; i <= N; i++) for (int j = 0; j <= N; j++) cima(i / (float)N, j / (float)N, n); for (uint32_t i = 0; i < (uint32_t)N; i++) for (uint32_t j = 0; j < (uint32_t)N; j++) { const uint32_t a = o + i * (N + 1) + j; if ((i + j) & 1) p.i.insert(p.i.end(), {a, a + 1, a + N + 2, a, a + N + 2, a + N + 1}); else p.i.insert(p.i.end(), {a, a + 1, a + N + 1, a + 1, a + N + 2, a + N + 1}); }
        for (int l = 0; l < 4; l++) { const uint32_t c = (uint32_t)p.v.size(); for (int k = 0; k <= N; k++) { const float q = k / (float)N, a = l == 0 ? 0 : l == 1 ? 1 : q, e = l == 2 ? 0 : l == 3 ? 1 : q; const F3 fora = l == 0 ? unit(em_(t, 0, .5f) - meio) : l == 1 ? unit(em_(t, 1, .5f) - meio) : l == 2 ? unit(em_(t, .5f, 0) - meio) : unit(em_(t, .5f, 1) - meio); cima(a, e, fora); Vertice w; w.p = em_(b, a, e); w.n = fora; w.u = 0; w.v = 1; p.v.push_back(w); } for (uint32_t k = 0; k < (uint32_t)N; k++) { const uint32_t d = c + k * 2; p.i.insert(p.i.end(), {d, d + 2, d + 3, d, d + 3, d + 1}); } }
    }
    // Volta inteira de um perfil (x, r), com normal lisa. alt: u de todos os pontos
    void torno(const std::vector<std::pair<float, float>> &f, int n, float alt) {
        const uint32_t b = (uint32_t)p.v.size(), m = (uint32_t)f.size(); for (uint32_t k = 0; k < m; k++) { const auto &a = f[k ? k - 1 : 0], &c = f[k + 1 < m ? k + 1 : k]; float nx = -(c.second - a.second), nr = c.first - a.first; const float l = std::max(1e-6f, std::hypot(nx, nr)); nx /= l; nr /= l; for (int i = 0; i <= n; i++) { const float t = PI2 * i / n; Vertice w; w.p = em(f[k].first, f[k].second, t); w.n = {nx, nr * std::cos(t), nr * std::sin(t)}; w.u = alt < 0 ? alt : alt; w.v = alt < 0 ? (float)k / (m - 1) : 1; p.v.push_back(w); } }
        for (uint32_t k = 0; k + 1 < m; k++) for (int i = 0; i < n; i++) { const uint32_t a = b + k * (n + 1) + i, c = a + n + 1; p.i.insert(p.i.end(), {a, a + 1, c, a + 1, c + 1, c}); }
    }
    void flancos(int n, int aneis) {      // barriga, com friso junto do ombro e protetor de aro
        for (float s : {-1.f, 1.f}) { std::vector<std::pair<float, float>> f; const float r0 = R - .020f; for (int k = 0; k <= aneis; k++) { const float t = (float)k / aneis, fr = aneis > 6 ? .0014f * (std::exp(-std::pow((t - .16f) / .035f, 2.f)) + 1.6f * std::exp(-std::pow((t - .86f) / .05f, 2.f))) : 0; f.push_back({s * (h * (.965f + .050f * std::sin(3.14159f * t) - .035f * t) + fr), r0 + (aro - r0) * t}); } if (s < 0) std::reverse(f.begin(), f.end()); torno(f, n, -1); }
    }
    Parte perto() {
        p = {}; const float ht = .86f * h, passo = PI2 / GOMOS; std::vector<std::pair<float, float>> f{{-.965f * h, R - .020f}}; for (int k = 0; k <= 8; k++) { const float x = ht * (k / 4.f - 1); f.push_back({x, topo(x) - FUNDO - .0009f});      /* mais fundo que o gomo todo gasto: a corda do gomo passa abaixo do arco */ } f.push_back({.965f * h, R - .020f}); torno(f, GOMOS * 2, 0);
        static const float C[5][4] = {{-1, -.60f, .13f, .5f}, {-.53f, -.19f, .12f, 0}, {-.12f, .12f, .045f, .5f}, {.19f, .53f, .12f, 0}, {.60f, 1, .13f, .5f}};      // fileira: de, ate (parte da meia banda), sulco entre gomos (parte do passo), defasagem
        for (const auto &c : C) for (int g = 0; g < GOMOS; g++) {
            const float x0 = c[0] * ht, x1 = c[1] * ht, a0 = (g + c[3]) * passo, a1 = a0 + passo * (1 - c[2]); auto v_ = [&](float x) { return .024f * std::fabs(x) / ht / R; };      // desenho em V: aponta para a frente no meio
            const uint32_t um_ = (uint32_t)(g * 131 + (&c - C) * 7919); const float sorte = .80f + .65f * acaso(um_); auto fr = [&](float a, float b) { const uint32_t q = um_ * 31 + (uint32_t)(a * PEDACOS + .5f) * 17 + (uint32_t)(b * PEDACOS + .5f) * 101; const bool canto = (a < .01f || a > .99f) && (b < .01f || b > .99f), borda = a < .01f || a > .99f || b < .01f || b > .99f; return gasta(b * 2 - 1) * sorte * (.55f + .85f * acaso(q)) + (acaso(q + 11) > .88f ? 1.1f : 0) + (canto ? .55f : borda ? .22f : 0) * acaso(q + 5); };      /* cada gomo some no seu tempo, comido primeiro nos cantos e nas bordas */
            const float xs[2] = {x0, x1}; F3 t[2][2], b[2][2]; for (int i = 0; i < 2; i++) for (int j = 0; j < 2; j++) { const float x = xs[i], a = (j ? a1 : a0) - v_(x), bx = std::fabs(c[i]) > .99f ? (x > 0 ? .962f : -.962f) * h : x; t[i][j] = em(x, topo(x), a); b[i][j] = em(bx, std::fabs(c[i]) > .99f ? R - .0195f : topo(x) - FUNDO - .0014f, a); }
            const F3 meio = (t[0][0] + t[1][1]) * .5f;  gomo(t, b, fr, meio);
        }
        flancos(GOMOS * 2, 14); return std::move(p);
    }
    Parte longe(int n) { p = {}; std::vector<std::pair<float, float>> f{{-.965f * h, R - .020f}}; for (int k = 0; k <= 4; k++) { const float x = .86f * h * (k / 2.f - 1); f.push_back({x, topo(x)}); } f.push_back({.965f * h, R - .020f}); torno(f, n, .8f); flancos(n, 4); return std::move(p); }
};
