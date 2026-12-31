// Suspensao a vista: bandejas, terminal de direcao, semieixo, amortecedor e mola presos no chassi de um lado e no cubo do outro.
// Tudo sai da fisica: curso, cambagem, convergencia e esterco de cada roda (CarroTela). O amortecedor encurta como telescopio e a mola comprime junto.
// Pontos de fixacao ESTIMADOS por regra (nao ha desenho publico da suspensao destes carros); quem tiver medida troca em Medida.
#pragma once
#include "obras.h"
struct MedidaSusp { float chassi = .30f, baixa = -.095f, alta = .095f, abre = .19f, topo = .23f; bool dianteira = false; };      // meia largura do chassi; pivos de baixo e de cima em relacao ao cubo; metade da abertura da bandeja; alto do amortecedor
class SuspVis {
public:
    void monta(Cena &c) {
        base_ = c.plantas.size(); const int br = Obras::mat(c, "susp_braco", {.030f, .031f, .034f}, .42f), ac = Obras::mat(c, "susp_aco", {.42f, .42f, .43f}, .30f), mo = Obras::mat(c, "susp_mola", {.50f, .035f, .025f}, .38f), pr = Obras::mat(c, "susp_corpo", {.055f, .055f, .06f}, .34f); c.mats[ac].metal = .9f;
        for (int k : {br, ac, pr}) { Planta p; Parte q; Obras::roda(q, {{0, 0}, {1, 0}, {1, 1}, {0, 1}}, 10, 0); const Malha m = c.poe(q, k); for (auto &n : p.nivel) n = {m}; p.raio = 1; p.longe = 60; c.plantas.push_back(p); }
        { Planta p; Parte q; const int V = 6, N = 14, S = 6; const float R = 1, r = .16f; for (int i = 0; i <= V * N; i++) { const float a = 6.2831853f * i / N, y = (float)i / (V * N); const F3 e{std::cos(a), 0, std::sin(a)}; for (int j = 0; j <= S; j++) { const float b = 6.2831853f * j / S; const F3 n = e * std::cos(b) + F3{0, std::sin(b), 0}; q.v.push_back({e * R + F3{0, y, 0} + F3{n.x * r, n.y * .035f, n.z * r}, n}); } } for (int i = 0; i < V * N; i++) for (int j = 0; j < S; j++) { const uint32_t o = i * (S + 1) + j; for (uint32_t k : {o, o + 1, o + S + 2, o, o + S + 2, o + S + 1}) q.i.push_back(k); }
          const Malha m = c.poe(q, mo); for (auto &n : p.nivel) n = {m}; p.raio = 1; p.longe = 45; c.plantas.push_back(p); }
        ok_ = true;
    }
    void limpa(Cena &c) { if (ok_) for (int k = 0; k < 4; k++) c.plantas[base_ + k].lugar.clear(); }
    // cubo: base da roda no modelo; t: o que a fisica mandou; pronto: o modelo ja tem amortecedor e semieixo proprios
    void poe(Cena &c, const M4 &raiz, const M4 (&cubo)[4], const CarroTela &t, bool pronto, const MedidaSusp &d = {}) {
        if (!ok_) return; Planta *P = &c.plantas[base_];
        for (int i = 0; i < 4; i++) {
            const F3 h0 = cubo[i].linha(3); const float s = h0.x > 0 ? 1.f : -1.f, vira = (i < 2 ? t.ester : 0.f) + t.toe[i]; const F3 h = h0 + F3{0, t.u[i], 0}; const M4 g = M4::gira({0, 0, 1}, t.cam[i] * (i % 2 ? -1.f : 1.f)) * M4::gira({0, 1, 0}, vira) * M4::move(h);      // manga: gira com a roda
            const F3 lo = g.ponto({-s * .115f, d.baixa, 0}), hi = g.ponto({-s * .135f, d.alta, 0}), dir = g.ponto({-s * .13f, .02f, i < 2 ? .11f : -.12f});
            const float cx = s * std::min(d.chassi, std::fabs(h0.x) - .30f); const F3 b0{cx, h0.y + d.baixa + .012f, h0.z - d.abre}, b1{cx, h0.y + d.baixa + .012f, h0.z + d.abre}, a0{cx * 1.12f, h0.y + d.alta - .012f, h0.z - d.abre * .8f}, a1{cx * 1.12f, h0.y + d.alta - .012f, h0.z + d.abre * .8f};
            tubo(P[0], raiz, b0, lo, .0105f); tubo(P[0], raiz, b1, lo, .0105f); tubo(P[0], raiz, a0, hi, .0085f); tubo(P[0], raiz, a1, hi, .0085f); tubo(P[0], raiz, lo, hi, .019f); tubo(P[1], raiz, F3{cx, h0.y + .02f, h0.z + (i < 2 ? .11f : -.12f)}, dir, .0075f);
            if (pronto) continue; if ((i < 2) == d.dianteira) tubo(P[1], raiz, F3{s * .10f, h0.y + .01f, h0.z}, g.ponto({-s * .10f, 0, 0}), .0155f);
            const F3 pe = lo * .72f + (b0 + b1) * .14f, to{cx + s * .035f, h0.y + d.topo, h0.z + .035f}, e = to - pe; const float L = std::sqrt(dot(e, e)); const F3 u = e * (1 / L); const float corpo = .150f;      // corpo preso em cima, haste entrando nele: so a haste muda de comprimento
            tubo(P[2], raiz, to - u * corpo, to, .0195f); tubo(P[1], raiz, pe, to - u * (corpo - .01f), .0065f); tubo(P[2], raiz, pe + u * .030f, pe + u * .038f, .031f); mola(P[3], raiz, pe + u * .038f, to - u * .030f, .027f);
        }
    }
private:
    size_t base_ = 0; bool ok_ = false;
    static M4 entre(const M4 &raiz, F3 a, F3 b, float r) { const F3 A = raiz.ponto(a), y = raiz.ponto(b) - A; const float L = std::max(1e-4f, std::sqrt(dot(y, y))); const F3 v = y * (1 / L), x = unit(cross(v, std::fabs(v.x) < .8f ? F3{1, 0, 0} : F3{0, 0, 1})), z = cross(x, v); return M4::de(x * r, y, z * r, A); }
    static void tubo(Planta &p, const M4 &raiz, F3 a, F3 b, float r) { p.lugar.push_back(entre(raiz, a, b, r)); }
    static void mola(Planta &p, const M4 &raiz, F3 a, F3 b, float r) { p.lugar.push_back(entre(raiz, a, b, r)); }
};
