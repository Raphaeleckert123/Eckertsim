#include "reduz.h"
#include <algorithm>
#include <cstring>
#include <unordered_map>
namespace {
struct Quadrica {                                         // soma dos quadrados da distancia aos planos, com peso de area
    double a[6] = {}, b[3] = {}, c = 0, w = 0;
    void plano(F3 n, F3 p, double k) { const double d = -((double)n.x * p.x + (double)n.y * p.y + (double)n.z * p.z), x = n.x, y = n.y, z = n.z; a[0] += k * x * x; a[1] += k * x * y; a[2] += k * x * z; a[3] += k * y * y; a[4] += k * y * z; a[5] += k * z * z; b[0] += k * x * d; b[1] += k * y * d; b[2] += k * z * d; c += k * d * d; w += k; }
    void soma(const Quadrica &q) { for (int i = 0; i < 6; i++) a[i] += q.a[i]; for (int i = 0; i < 3; i++) b[i] += q.b[i]; c += q.c; w += q.w; }
    double em(F3 p) const { const double x = p.x, y = p.y, z = p.z; return x * (a[0] * x + 2 * (a[1] * y + a[2] * z + b[0])) + y * (a[3] * y + 2 * (a[4] * z + b[1])) + z * (a[5] * z + 2 * b[2]) + c; }
};
struct Chave { uint32_t k[8]; int n; bool operator==(const Chave &o) const { return !std::memcmp(k, o.k, 4 * n); } };
struct Mistura { size_t operator()(const Chave &c) const { uint64_t h = 1469598103934665603ull; for (int i = 0; i < c.n; i++) h = (h ^ c.k[i]) * 1099511628211ull; return (size_t)(h ^ h >> 31); } };
F3 perto(F3 p, F3 a, F3 b, F3 c) {                        // pesos do ponto do triangulo mais perto de p
    const F3 ab = b - a, ac = c - a, ap = p - a; const float d1 = dot(ab, ap), d2 = dot(ac, ap); if (d1 <= 0 && d2 <= 0) return {1, 0, 0};
    const F3 bp = p - b; const float d3 = dot(ab, bp), d4 = dot(ac, bp); if (d3 >= 0 && d4 <= d3) return {0, 1, 0};
    const float vc = d1 * d4 - d3 * d2; if (vc <= 0 && d1 >= 0 && d3 <= 0) { const float v = d1 / (d1 - d3); return {1 - v, v, 0}; }
    const F3 cp = p - c; const float d5 = dot(ab, cp), d6 = dot(ac, cp); if (d6 >= 0 && d5 <= d6) return {0, 0, 1};
    const float vb = d5 * d2 - d1 * d6; if (vb <= 0 && d2 >= 0 && d6 <= 0) { const float w = d2 / (d2 - d6); return {1 - w, 0, w}; }
    const float va = d3 * d6 - d5 * d4; if (va <= 0 && d4 >= d3 && d5 >= d6) { const float w = (d4 - d3) / ((d4 - d3) + (d5 - d6)); return {0, 1 - w, w}; }
    const float s = 1 / (va + vb + vc), v = vb * s, w = vc * s; return {1 - v - w, v, w};
}
}
Parte reduz(const Parte &p, const Tolerancia &tol) {
    // pontos iguais viram um so; lugar: pontos na mesma posicao, mesmo com normal ou pintura diferente (quina e emenda)
    std::vector<Vertice> v; std::vector<uint32_t> id(p.v.size()), lug; std::vector<F3> pos; uint32_t nl = 0;
    { std::unordered_map<Chave, uint32_t, Mistura> tudo, so; tudo.reserve(p.v.size()); so.reserve(p.v.size());
      for (size_t i = 0; i < p.v.size(); i++) { Vertice x = p.v[i]; float *f = &x.p.x; for (int k = 0; k < 8; k++) if (f[k] == 0) f[k] = 0; Chave c; c.n = 8; std::memcpy(c.k, &x, 32); auto a = tudo.emplace(c, (uint32_t)v.size()); id[i] = a.first->second; if (!a.second) continue; v.push_back(x); c.n = 3; auto b = so.emplace(c, nl); if (b.second) { nl++; pos.push_back(x.p); } lug.push_back(b.first->second); } }
    struct Tri { uint32_t v[3]; }; std::vector<Tri> t; t.reserve(p.i.size() / 3);
    for (size_t i = 0; i + 2 < p.i.size(); i += 3) { const Tri q{{id[p.i[i]], id[p.i[i + 1]], id[p.i[i + 2]]}}; const uint32_t a = lug[q.v[0]], b = lug[q.v[1]], c = lug[q.v[2]]; if (a != b && b != c && a != c) t.push_back(q); }
    std::vector<Quadrica> Q(nl); std::vector<float> ae(nl, 0), an(v.size(), 0), au(v.size(), 0); std::vector<uint32_t> ini, lista; std::vector<char> suja(nl, 1), toca(nl);
    auto P = [&](const Tri &q, int k) { return pos[lug[q.v[k]]]; }; auto tem = [&](const Tri &q, uint32_t l) { for (int k = 0; k < 3; k++) if (lug[q.v[k]] == l) return k; return -1; };
    struct Viz { uint32_t l; int n; }; struct Troca { double custo; uint32_t de, para; }; auto vizinhos = [&](uint32_t u, std::vector<Viz> &z) { z.clear(); for (uint32_t i = ini[u]; i < ini[u + 1]; i++) for (uint32_t x : t[lista[i]].v) { const uint32_t l = lug[x]; if (l == u) continue; auto a = std::find_if(z.begin(), z.end(), [&](const Viz &y) { return y.l == l; }); if (a == z.end()) z.push_back({l, 1}); else a->n++; } };
    std::vector<Viz> zu, zp; std::vector<std::pair<uint32_t, uint32_t>> mapa; std::vector<Troca> fila; std::vector<std::pair<double, uint32_t>> cand;
    for (int volta = 0; volta < 60; volta++) {
        ini.assign(nl + 1, 0); for (const Tri &q : t) for (uint32_t x : q.v) ini[lug[x] + 1]++; for (uint32_t i = 0; i < nl; i++) ini[i + 1] += ini[i]; lista.resize(t.size() * 3); { std::vector<uint32_t> o(ini.begin(), ini.end() - 1); for (uint32_t i = 0; i < t.size(); i++) for (uint32_t x : t[i].v) lista[o[lug[x]]++] = i; }
        if (!volta) for (const Tri &q : t) {
            const F3 a = P(q, 0), b = P(q, 1), c = P(q, 2), n = cross(b - a, c - a); const float A = std::sqrt(dot(n, n)); if (A < 1e-20f) continue; const F3 u = n * (1 / A); for (uint32_t x : q.v) Q[lug[x]].plano(u, a, A);
            for (int k = 0; k < 3; k++) { const uint32_t x = lug[q.v[k]], y = lug[q.v[(k + 1) % 3]]; int m = 0; for (uint32_t i = ini[x]; i < ini[x + 1]; i++) m += tem(t[lista[i]], y) >= 0; if (m != 1) continue; const F3 e = pos[y] - pos[x]; const float E = dot(e, e); if (E <= 0) continue; const F3 l = unit(cross(e, u)); for (uint32_t w : {x, y}) Q[w].plano(l, pos[x], E * 4); } }      // borda aberta: um plano em pe segura a linha
        // pode u ir para n? confere quina, borda, dobra e tolerancia
        auto cabe = [&](uint32_t u, uint32_t n, bool borda, float *erro, bool aplica) {
            vizinhos(n, zp); int comum = 0; for (const Viz &a : zu) for (const Viz &b : zp) comum += a.l == b.l; if (comum != (borda ? 1 : 2)) return false;
            mapa.clear(); for (uint32_t i = ini[u]; i < ini[u + 1]; i++) { const Tri &q = t[lista[i]]; const int a = tem(q, u), b = tem(q, n); if (b < 0) continue; for (auto &m : mapa) if (m.first == q.v[a] && m.second != q.v[b]) return false; if (std::find(mapa.begin(), mapa.end(), std::make_pair(q.v[a], q.v[b])) == mapa.end()) mapa.push_back({q.v[a], q.v[b]}); }
            auto vai = [&](uint32_t x) { for (auto &m : mapa) if (m.first == x) return (int64_t)m.second; return (int64_t)-1; };
            const F3 pu = pos[u], pn = pos[n]; float md = 1e30f; for (uint32_t i = ini[u]; i < ini[u + 1]; i++) { const Tri &q = t[lista[i]]; const int a = tem(q, u); if (vai(q.v[a]) < 0) return false; if (tem(q, n) >= 0) continue; const F3 b = P(q, (a + 1) % 3), c = P(q, (a + 2) % 3), n0 = cross(b - pu, c - pu), n1 = cross(b - pn, c - pn); const float d0 = dot(n0, n0), d1 = dot(n1, n1), g = dot(n0, n1); if (d1 < 1e-24f || g <= 0 || g * g < .06f * d0 * d1) return false; const F3 l1 = b - pn, l2 = c - pn, l3 = c - b; if (d1 < 1e-4f * std::pow(std::max({dot(l1, l1), dot(l2, l2), dot(l3, l3)}), 2.f) && d1 / std::max(1e-30f, std::pow(std::max({dot(l1, l1), dot(l2, l2), dot(l3, l3)}), 2.f)) < d0 / std::max(1e-30f, std::pow(std::max({dot(b - pu, b - pu), dot(c - pu, c - pu), dot(l3, l3)}), 2.f))) return false; }
            // o ponto que some continua a menos da tolerancia da malha nova, com quase a mesma normal e pintura
            float gn[8], gu[8]; if (mapa.size() > 8) return false; for (size_t m = 0; m < mapa.size(); m++) { float d = 1e30f; F3 w{}; const Tri *tr = nullptr; int ka = 0; for (uint32_t i = ini[u]; i < ini[u + 1]; i++) { const Tri &q = t[lista[i]]; const int a = tem(q, u); if (q.v[a] != mapa[m].first || tem(q, n) >= 0) continue; const F3 b = P(q, (a + 1) % 3), c = P(q, (a + 2) % 3), k = perto(pu, pn, b, c), e = pn * k.x + b * k.y + c * k.z - pu; const float d2 = dot(e, e); if (d2 < d) { d = d2; w = k; tr = &q; ka = a; } }
                const Vertice &x = v[mapa[m].first], &z = v[mapa[m].second]; F3 no; float U, V; if (tr) { const Vertice &b = v[tr->v[(ka + 1) % 3]], &c = v[tr->v[(ka + 2) % 3]]; no = z.n * w.x + b.n * w.y + c.n * w.z; U = z.u * w.x + b.u * w.y + c.u * w.z; V = z.v * w.x + b.v * w.y + c.v * w.z; md = std::min(md, d); } else { no = z.n; U = z.u; V = z.v; }
                gn[m] = an[mapa[m].first] + std::acos(std::clamp(dot(unit(no), unit(x.n)), -1.f, 1.f)); gu[m] = au[mapa[m].first] + std::max(std::fabs(U - x.u), std::fabs(V - x.v)); if (gn[m] > tol.giro || gu[m] > tol.uv) return false; }
            if (md > 1e29f) return false;
            // e o contrario: a malha nova nao pode sair da antiga. Na borda, a linha nova passa perto do ponto que some; dentro, o meio de cada aresta nova fica perto dos triangulos antigos
            if (borda) for (const Viz &x : zu) if (x.n == 1 && x.l != n) { const F3 o = pos[x.l], l = pn - o; const F3 d = o + l * std::clamp(dot(pu - o, l) / std::max(dot(l, l), 1e-20f), 0.f, 1.f) - pu; md = std::max(md, dot(d, d)); }
            const float resta = tol.erro - ae[u]; if (resta <= 0 || md > resta * resta) return false;
            float pior = 0, pinta = 0; for (uint32_t i = ini[u]; i < ini[u + 1]; i++) { const Tri &q = t[lista[i]]; if (tem(q, n) >= 0) continue; const int a = tem(q, u); const Vertice &z = v[(uint32_t)vai(q.v[a])], &b = v[q.v[(a + 1) % 3]], &c = v[q.v[(a + 2) % 3]];
                for (int k = 0; k < 2; k++) { const float pz = k ? 1 / 3.f : .5f, pc = k ? 1 / 3.f : 0; const F3 m = pn * pz + b.p * (1 - pz - pc) + c.p * pc; float d = 1e30f, U = 0, V = 0; F3 no{}; for (uint32_t w = ini[u]; w < ini[u + 1]; w++) { const Tri &o = t[lista[w]]; const F3 A = P(o, 0), B = P(o, 1), C = P(o, 2), g = perto(m, A, B, C), e = A * g.x + B * g.y + C * g.z - m; const float d2 = dot(e, e); if (d2 >= d) continue; d = d2; const Vertice &x = v[o.v[0]], &y = v[o.v[1]], &h = v[o.v[2]]; no = x.n * g.x + y.n * g.y + h.n * g.z; U = x.u * g.x + y.u * g.y + h.u * g.z; V = x.v * g.x + y.v * g.y + h.v * g.z; }
                    md = std::max(md, d); if (md > resta * resta) return false; pior = std::max(pior, std::acos(std::clamp(dot(unit(no), unit(z.n * pz + b.n * (1 - pz - pc) + c.n * pc)), -1.f, 1.f))); pinta = std::max({pinta, std::fabs(z.u * pz + b.u * (1 - pz - pc) + c.u * pc - U), std::fabs(z.v * pz + b.v * (1 - pz - pc) + c.v * pc - V)}); if (pior > tol.giro || pinta > tol.uv) return false; } }
            for (size_t m = 0; m < mapa.size(); m++) { gn[m] = std::max(gn[m], an[mapa[m].first] + pior); gu[m] = std::max(gu[m], au[mapa[m].first] + pinta); if (gn[m] > tol.giro || gu[m] > tol.uv) return false; }
            const float e = ae[u] + std::sqrt(md); if (e > tol.erro) return false; if (erro) *erro = e;
            if (aplica) { ae[n] = std::max(ae[n], e); for (size_t m = 0; m < mapa.size(); m++) { an[mapa[m].second] = std::max(an[mapa[m].second], gn[m]); au[mapa[m].second] = std::max(au[mapa[m].second], gu[m]); } }
            return true; };
        fila.clear(); for (uint32_t u = 0; u < nl; u++) {
            if (!suja[u] || ini[u] == ini[u + 1]) continue; suja[u] = 0; vizinhos(u, zu); int b = 0; bool ruim = false; for (const Viz &x : zu) { b += x.n == 1; ruim |= x.n > 2; } if (ruim || (b != 0 && b != 2)) continue; cand.clear();
            for (const Viz &x : zu) { if (b && x.n != 1) continue; Quadrica q = Q[u]; q.soma(Q[x.l]); cand.push_back({std::max(0., q.em(pos[x.l])), x.l}); } std::sort(cand.begin(), cand.end()); for (const auto &c : cand) if (cabe(u, c.second, b != 0, nullptr, false)) { fila.push_back({c.first, u, c.second}); break; } }
        if (fila.empty()) break; std::sort(fila.begin(), fila.end(), [](const Troca &a, const Troca &b) { return a.custo != b.custo ? a.custo < b.custo : a.de < b.de; }); std::fill(toca.begin(), toca.end(), 0); size_t feitas = 0;
        const double teto = fila[std::min(fila.size() - 1, fila.size() * 2 / 3)].custo; std::vector<char> morta(t.size(), 0);
        for (const Troca &c : fila) {
            if (c.custo > teto && feitas > 16) { suja[c.de] = 1; continue; } if (toca[c.de] || toca[c.para]) { suja[c.de] = 1; continue; } vizinhos(c.de, zu); int b = 0; for (const Viz &x : zu) b += x.n == 1; bool livre = true; for (const Viz &x : zu) livre &= !toca[x.l]; if (!livre || !cabe(c.de, c.para, b != 0, nullptr, true)) { suja[c.de] = 1; continue; }
            for (uint32_t i = ini[c.de]; i < ini[c.de + 1]; i++) { Tri &q = t[lista[i]]; if (tem(q, c.para) >= 0) { morta[lista[i]] = 1; continue; } const int a = tem(q, c.de); for (auto &m : mapa) if (m.first == q.v[a]) { q.v[a] = m.second; break; } }
            Q[c.para].soma(Q[c.de]); toca[c.de] = 1; for (const Viz &x : zu) toca[x.l] = 1; feitas++; }
        size_t n = 0; for (size_t i = 0; i < t.size(); i++) if (!morta[i]) t[n++] = t[i]; t.resize(n); if (!feitas) break; for (const Tri &q : t) { bool m = false; for (uint32_t x : q.v) m |= toca[lug[x]] != 0; if (m) for (uint32_t x : q.v) suja[lug[x]] = 1; }
    }
    Parte r; r.material = p.material; std::vector<uint32_t> novo(v.size(), UINT32_MAX); r.i.reserve(t.size() * 3); for (const Tri &q : t) for (uint32_t x : q.v) { if (novo[x] == UINT32_MAX) { novo[x] = (uint32_t)r.v.size(); r.v.push_back(v[x]); } r.i.push_back(novo[x]); } return r;
}
void ordena(Parte &p) {                                  // sempre o triangulo vizinho cujos pontos ainda estao na memoria curta da placa
    const uint32_t n = (uint32_t)p.v.size(), nt = (uint32_t)p.i.size() / 3; if (nt < 2) return; std::vector<uint32_t> ini(n + 1, 0), l(nt * 3), vivo(n, 0), hora(n, 0), pilha, novo; std::vector<char> foi(nt, 0); for (uint32_t x : p.i) vivo[x]++; for (uint32_t i = 0; i < n; i++) ini[i + 1] = ini[i] + vivo[i]; { std::vector<uint32_t> o(ini.begin(), ini.end() - 1); for (uint32_t i = 0; i < nt * 3; i++) l[o[p.i[i]]++] = i / 3; }
    novo.reserve(nt * 3); const uint32_t C = 16; uint32_t t = C + 1, cursor = 0; int64_t f = p.i[0]; std::vector<uint32_t> perto;
    while (f >= 0) { perto.clear(); for (uint32_t i = ini[f]; i < ini[f + 1]; i++) { const uint32_t q = l[i]; if (foi[q]) continue; foi[q] = 1; for (int k = 0; k < 3; k++) { const uint32_t x = p.i[q * 3 + k]; novo.push_back(x); pilha.push_back(x); perto.push_back(x); vivo[x]--; if (t - hora[x] > C) hora[x] = t++; } }
        f = -1; int64_t melhor = -1; for (uint32_t x : perto) if (vivo[x]) { const int64_t c = t - hora[x] + 2 * vivo[x] <= C ? t - hora[x] : 0; if (c > melhor) { melhor = c; f = x; } } while (f < 0 && !pilha.empty()) { if (vivo[pilha.back()]) f = pilha.back(); pilha.pop_back(); } while (f < 0 && cursor < n) { if (vivo[cursor]) f = cursor; cursor++; } }
    std::vector<uint32_t> para(n, UINT32_MAX); std::vector<Vertice> v; v.reserve(n); for (uint32_t &x : novo) { if (para[x] == UINT32_MAX) { para[x] = (uint32_t)v.size(); v.push_back(p.v[x]); } x = para[x]; } p.v = std::move(v); p.i = std::move(novo);
}
