// Silhueta de contato: o contorno do carro visto de cima, medido no modelo 3D (tools/silhueta.py). Carro com carro, muro e pneus usam a mesma.
#pragma once
#include <algorithm>
#include <cmath>
#include <cstring>
#include <vector>
#include "silhueta_dados.h"
#include "../base/vec.h"
struct Silhueta {
    double frente = 2.5, tras = 2.2, meia = .95; std::vector<V3> borda; V3 cantos[8];      // borda: contorno fechado, anti-horario (x a frente, y a esquerda); cantos: os que tocam primeiro num muro
    explicit Silhueta(const SilhuetaDados &d) {
        frente = d.frente; tras = -d.tras; meia = 0; std::vector<double> x, w; for (int i = 0; i < d.n; i++) { x.push_back(d.tras + .1 * i); w.push_back(d.w[i] * .01); meia = std::max(meia, w.back()); } x.push_back(d.frente);
        std::vector<V3> dir{{x[0], -w[0], 0}}; double u = w[0];      // centro de cada fatia, ligado em linha; degrau (roda de fora, asa) vira face reta
        for (int i = 1; i < d.n; i++) { if (std::fabs(w[i] - w[i - 1]) > .12) { dir.push_back({x[i], -w[i - 1], 0}); dir.push_back({x[i], -w[i], 0}); u = w[i]; } else if (std::fabs(w[i] - u) > .02) { dir.push_back({x[i] + .05, -w[i], 0}); u = w[i]; } } dir.push_back({x[d.n], -w[d.n - 1], 0});
        borda = dir; for (size_t i = dir.size(); i-- > 0;) borda.push_back({dir[i].x, -dir[i].y, 0});
        // muro: bico, o mais largo da metade da frente, o mais largo da metade de tras e a traseira
        auto largo = [&](double a, double b, bool ultimo) { double m = 0, q = a; for (int i = 0; i < d.n; i++) { const double c = ultimo ? x[i + 1] : x[i]; if (x[i + 1] > a && x[i] < b && (ultimo ? w[i] >= m - .01 : w[i] > m + .01)) { m = std::max(m, w[i]); q = std::clamp(c, a, b); } } return V3{q, m, 0}; };
        const V3 k[4] = {largo(frente - .35, frente, true), largo(.3 * frente, frente - .35, true), largo(.35 - tras, -.3 * tras, false), largo(-tras, .35 - tras, false)}; for (int i = 0; i < 4; i++) { cantos[2 * i] = k[i]; cantos[2 * i + 1] = {k[i].x, -k[i].y, 0}; }
    }
    // Quanto o ponto (x, y no carro) esta dentro do contorno; n: para fora, pela face mais perto. Roda contra roda empurra para tras, nao para o lado
    double dentro(double px, double py, V3 &n) const {
        if (px >= frente || px <= -tras || std::fabs(py) >= meia) return 0; bool in = false; double m = 1e9; for (size_t i = 0, j = borda.size() - 1; i < borda.size(); j = i++) { const V3 &a = borda[j], &b = borda[i]; if ((a.y > py) != (b.y > py) && px < (b.x - a.x) * (py - a.y) / (b.y - a.y) + a.x) in = !in; const V3 e = b - a; const double ee = dot(e, e); if (ee < 1e-12) continue; const double u = std::clamp(((px - a.x) * e.x + (py - a.y) * e.y) / ee, 0., 1.), dx = a.x + e.x * u - px, dy = a.y + e.y * u - py, q = dx * dx + dy * dy; if (q < m) { m = q; const double k = 1 / std::sqrt(ee); n = {e.y * k, -e.x * k, 0}; } }
        return in ? std::sqrt(m) : 0;
    }
};
inline const Silhueta &silhueta(const char *id) {
    static const std::vector<Silhueta> S = [] { std::vector<Silhueta> v; for (const SilhuetaDados &d : SILHUETAS) v.emplace_back(d); return v; }(); size_t i = 0; for (const SilhuetaDados &d : SILHUETAS) { if (!std::strcmp(d.id, id)) return S[i]; i++; } return silhueta("ir18_road");
}
