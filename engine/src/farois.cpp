// Luz de freio e suporte de farois: as pecas que acendem viram nos proprios, um por estado, e o jogo so escolhe qual aparece.
#include "cena.h"
#include <algorithm>
#include <cmath>
static void tubo(Parte &q, F3 a, F3 b, const std::vector<std::pair<float, float>> &pf, int n) {      // perfil (posicao de a ate b, raio) girado em volta do eixo a-b
    const F3 d = b - a, e = unit(d), x = unit(cross(e, std::fabs(e.y) < .8f ? F3{0, 1, 0} : F3{1, 0, 0})), y = cross(e, x); const float L = std::sqrt(dot(d, d));
    for (size_t j = 0; j + 1 < pf.size(); j++) { const float dz = (pf[j + 1].first - pf[j].first) * L, dr = pf[j + 1].second - pf[j].second, m = std::max(1e-6f, std::sqrt(dz * dz + dr * dr)); const uint32_t k0 = (uint32_t)q.v.size();
        for (int i = 0; i <= n; i++) { const float t = 6.2831853f * i / n; const F3 r = x * std::cos(t) + y * std::sin(t); for (int k = 0; k < 2; k++) q.v.push_back({a + d * pf[j + k].first + r * pf[j + k].second, unit(r * (dz / m) - e * (dr / m))}); }
        for (int i = 0; i < n; i++) for (uint32_t k : {0u, 1u, 3u, 0u, 3u, 2u}) q.i.push_back(k0 + 2 * i + k); }
}
static int tinta(Cena &c, const char *nome, F3 cor, float metal, float aspero, F3 brilho = {}) {
    Material m{}; m.cor[0] = cor.x; m.cor[1] = cor.y; m.cor[2] = cor.z; m.cor[3] = 1; m.metal = metal; m.aspero = aspero; m.brilho[0] = brilho.x; m.brilho[1] = brilho.y; m.brilho[2] = brilho.z; m.tex = m.normal = -1; c.mats.push_back(m); c.passe.push_back(Passe::OPACO); c.nomes.resize(c.mats.size()); c.nomes.back() = nome; return (int)c.mats.size() - 1;
}
// Quatro farois redondos numa travessa no bico, como os Aldee Spyder das provas longas; a travessa fica atras dos farois, como manda o regulamento gaucho
static void suporte(Cena &c, Modelo &m, const Suporte &s, std::vector<std::vector<std::vector<Malha>> *> &nv) {
    const int preto = tinta(c, "farol_corpo", {.014f, .014f, .015f}, 0, .42f), cromo = tinta(c, "farol_aro", {.62f, .63f, .65f}, 1, .22f), apaga = tinta(c, "farol_lente", {.30f, .32f, .34f}, .3f, .10f), acende = tinta(c, "farol_aceso", {.9f, .9f, .86f}, 0, .2f, {.7f, .68f, .61f}); const float R = Suporte::RAIO;
    for (int k = 0; k < 3; k++) { NoGlb n; n.nome = k == 0 ? "suporte" : k == 1 ? "suporte_apagado" : "suporte_aceso"; n.malha = (int)m.malhas.size() + k; m.nos.push_back(n); m.some.push_back(3); m.suporte[k] = (int)m.nos.size() - 1; }
    for (size_t j = 0; j < nv.size(); j++) { const int n = j < 2 ? 28 : j == 2 ? 14 : 8; Parte corpo, aro, lente; const float yb = s.y - R * .55f, zb = s.z + .062f, lg = 1.5f * s.passo;
        for (int k = 0; k < 4; k++) { const F3 p{(k - 1.5f) * s.passo, s.y, s.z}; tubo(corpo, p + F3{0, 0, .006f}, p + F3{0, 0, .096f}, {{0, R}, {.30f, R * .97f}, {.62f, R * .78f}, {.88f, R * .46f}, {1, R * .30f}, {1, 0}}, n); tubo(aro, p + F3{0, 0, -.006f}, p + F3{0, 0, .012f}, {{.6f, R * .90f}, {0, R * .94f}, {0, R * 1.02f}, {.35f, R * 1.05f}, {1, R * 1.03f}}, n); tubo(lente, p + F3{0, 0, -.012f}, p + F3{0, 0, .004f}, {{0, 0}, {.08f, R * .40f}, {.35f, R * .72f}, {.8f, R * .92f}}, n); if (j < 3) tubo(corpo, {p.x, yb, zb}, {p.x, s.y - R * .2f, s.z + .055f}, {{0, .011f}, {1, .011f}}, 8); }
        const float pt = s.ponta > 0 ? s.ponta : lg + .05f; tubo(corpo, {-pt, yb, zb}, {pt, yb, zb}, {{0, 0}, {0, .0125f}, {1, .0125f}, {1, 0}}, j < 2 ? 12 : 6); for (float x : {-s.pex, s.pex}) tubo(corpo, {x, yb, zb}, {x, s.pe - .015f, zb + s.recuo}, {{0, .0095f}, {1, .0095f}}, j < 2 ? 10 : 5);
        nv[j]->push_back({c.poe(corpo, preto), c.poe(aro, cromo)}); nv[j]->push_back({c.poe(lente, apaga)}); nv[j]->push_back({c.poe(lente, acende)}); }
}
// Separa as lanternas do resto do carro. A luz do meio e a de chuva e nao acende com o freio, a nao ser no carro que so tem ela (IR-18)
void Cena::luzes(Modelo &m, const Suporte &s) {
    std::vector<std::vector<std::vector<Malha>> *> nv{&m.malhas}; for (auto &l : m.leves) if (!l.empty()) nv.push_back(&l); m.some.resize(m.nos.size(), 0);
    auto luz = [&](int mat) { return nomes[mat] == "red_light" || nomes[mat] == "lanterna"; }; const M4 guarda = m.raiz; m.raiz = M4(); const auto w = m.mundo(); m.raiz = guarda; const size_t n = m.nos.size(); std::vector<int> dono(m.malhas.size(), -1);
    float largo = 0; for (size_t i = 0; i < n; i++) if (const int a = m.nos[i].malha; a >= 0) for (const Malha &p : m.malhas[a]) if (luz(p.mat)) { if (dono[a] < 0) dono[a] = (int)i; for (uint32_t k = 0; k < p.n; k++) largo = std::max(largo, std::fabs(w[i].ponto(v_[p.base + i_[p.ini + k]].p).x)); }
    const bool meio = largo < .12f; F3 soma{}; float area = 0, fundo = -1e9f; std::map<std::pair<int, int>, int> cor; static const float B[4] = {0, .4f, 1.9f, 1.1f};      // brilho: apagada, lanterna, freio de dia, freio de noite (de noite o desenho multiplica por ate 25)
    auto tinge = [&](int mat, int k) { auto it = cor.find({mat, k}); if (it != cor.end()) return it->second; Material x = mats[mat]; x.brilho[0] = std::max(k == 1 ? x.brilho[0] : 0.f, B[k]); x.brilho[1] = x.brilho[0] * .008f; x.brilho[2] = x.brilho[0] * .006f; if (k != 1) { const float g = k ? .15f : .45f; x.cor[0] *= .45f; x.cor[1] *= g; x.cor[2] *= g; } /* apagada fica escura, para a de freio aparecer de dia */ mats.push_back(x); passe.push_back(passe[mat]); nomes.resize(mats.size()); nomes.back() = "lanterna_acesa"; return cor[{mat, k}] = (int)mats.size() - 1; };
    std::vector<int> novo(dono.size(), -1); for (size_t a = 0; a < dono.size(); a++) if (dono[a] >= 0) { novo[a] = (int)m.malhas.size(); const M4 &wa = w[dono[a]]; for (size_t j = 0; j < nv.size(); j++) { std::vector<Malha> fica, sai; for (const Malha &p : (*nv[j])[a]) { if (!luz(p.mat)) { fica.push_back(p); continue; }
            Malha q[2]; for (int lado = 0; lado < 2; lado++) { q[lado] = {(uint32_t)i_.size(), 0, p.base, p.mat, {1e9f, 1e9f, 1e9f}, {-1e9f, -1e9f, -1e9f}}; for (uint32_t k = 0; k + 2 < p.n; k += 3) { F3 v[3]; uint32_t id[3]; float x = 0; for (int e = 0; e < 3; e++) { id[e] = i_[p.ini + k + e]; v[e] = v_[p.base + id[e]].p; x += wa.ponto(v[e]).x / 3; } if ((meio || std::fabs(x) > .12f) != (lado == 1)) continue;
                    for (int e = 0; e < 3; e++) { i_.push_back(id[e]); q[lado].mi = {std::min(q[lado].mi.x, v[e].x), std::min(q[lado].mi.y, v[e].y), std::min(q[lado].mi.z, v[e].z)}; q[lado].ma = {std::max(q[lado].ma.x, v[e].x), std::max(q[lado].ma.y, v[e].y), std::max(q[lado].ma.z, v[e].z)}; } if (lado && !j && (meio || x > 0)) { const F3 a0 = wa.ponto(v[0]), a1 = wa.ponto(v[1]), a2 = wa.ponto(v[2]), nn = cross(a1 - a0, a2 - a0); const float ar = std::fabs(nn.z); soma = soma + (a0 + a1 + a2) * (ar / 3); area += ar; fundo = std::max({fundo, a0.z, a1.z, a2.z}); } }
                q[lado].n = (uint32_t)i_.size() - q[lado].ini; } if (q[0].n) fica.push_back(q[0]); if (q[1].n) sai.push_back(q[1]); }
        (*nv[j])[a] = std::move(fica); for (int k = 0; k < 4; k++) { std::vector<Malha> t = sai; for (Malha &x : t) x.mat = tinge(x.mat, k); nv[j]->push_back(std::move(t)); } } }
    for (size_t i = 0; i < n; i++) if (const int a = m.nos[i].malha; a >= 0 && novo[a] >= 0) for (int k = 0; k < 4; k++) { NoGlb x = m.nos[i]; x.nome = "luz_" + std::to_string(k); x.malha = novo[a] + k; m.nos.push_back(x); m.some.push_back(k ? 3 : 2); m.lanterna[k].push_back((int)m.nos.size() - 1); }
    if (area > 0) m.freio = {meio ? 0 : soma.x / area, soma.y / area, fundo + .03f};      /* meio da lente vista de tras */ if (s.ha()) suporte(*this, m, s, nv);
}
void Modelo::acende(bool freia, bool noite, bool rack, bool farol) {      // some: 1 fora da imagem, 2 fora da sombra
    const int q = freia ? noite ? 3 : 2 : farol ? 1 : 0; for (int k = 0; k < 4; k++) for (int i : lanterna[k]) some[i] = k == q ? 2 : 3; if (suporte[0] < 0) return; some[suporte[0]] = rack ? 0 : 3; some[suporte[1]] = rack && !farol ? 2 : 3; some[suporte[2]] = rack && farol ? 2 : 3;
}
