// Obras da pista: barreira de pneus com fita, que se desmancha, pneus e pedacos de carro soltos, postos fiscais com semaforo amarelo e placas de frenagem.
#pragma once
#include "cena.h"
#include "fumo.h"
#include "glb.h"
#include "luz.h"
#include "sim.h"
class Obras {
public:
    void monta(Cena &c, Sim &s, Modelo *pista, const std::string &postos) {
        base_ = c.plantas.size(); postos_.clear(); gente.clear(); fixas_ = false; for (size_t i = 0; i < pista->nos.size(); i++) if (pista->nos[i].nome.rfind("tyres", 0) == 0) pista->some[i] = 1;      // a parede pintada da lugar aos pneus de verdade
        const int ver = mat(c, "pneu_v", {.46f, .05f, .035f}, .82f), bra = mat(c, "pneu_b", {.66f, .65f, .61f}, .82f), fita = mat(c, "fita", {.045f, .045f, .05f}, .55f), carb = mat(c, "caco", {.02f, .02f, .022f}, .35f);
        for (int k = 0; k < 2; k++) c.plantas.push_back(pilha(c, k ? bra : ver, 4)); for (int k = 0; k < 2; k++) c.plantas.push_back(pilha(c, k ? bra : ver, 1));
        { Planta p; Parte q; for (float y : {.30f, .62f}) for (float z : {-.318f, .318f}) caixa(q, {.5f, y, z}, {.5f, .032f, .004f}); const Malha m = c.poe(q, fita); for (auto &n : p.nivel) n = {m}; p.longe = 260; c.plantas.push_back(p); }
        { Planta p; Parte q; for (float y : {.30f, .62f}) roda(q, {{.317f, -.032f}, {.319f, .032f}}, 14, y); const Malha m = c.poe(q, fita); for (auto &n : p.nivel) n = {m}; p.longe = 160; c.plantas.push_back(p); }
        static const F3 T[4] = {{.42f, .018f, .16f}, {.012f, .13f, .22f}, {.72f, .02f, .15f}, {.07f, .005f, .045f}}; for (const F3 &t : T) { Planta p; Parte q; caixa(q, {0, 0, 0}, t); const Malha m = c.poe(q, carb); for (auto &n : p.nivel) n = {m}; p.longe = 400; c.plantas.push_back(p); }
        if (!postos.empty()) fiscais(c, s, postos);
    }
    void anda(Cena &c, Sim &s) {
        const bool mexeu = s.obras(pi_, so_, pe_, !fixas_ || antes_); if (!mexeu && fixas_ && !antes_) return; Planta *p = &c.plantas[base_]; for (int k = 0; k < 10; k++) p[k].lugar.clear(); fixas_ = true; antes_ = mexeu; const F3 up{0, 1, 0};
        for (size_t i = 0; i < pi_.size(); i++) { const PilhaTela &a = pi_[i]; if (!a.inteira) continue; const float g = (float)i * 1.7f, cs = std::cos(g), sn = std::sin(g); p[(i / 3) % 2].lugar.push_back(M4::de({cs, 0, sn}, up, {-sn, 0, cs}, a.p));
            const bool dep = a.cinta && i + 1 < pi_.size() && pi_[i + 1].inteira, ant = i && pi_[i - 1].cinta && pi_[i - 1].inteira; if (dep || ant) p[5].lugar.push_back(M4::de({1, 0, 0}, up, {0, 0, 1}, a.p)); if (dep) { const F3 d = pi_[i + 1].p - a.p; const F3 h{d.x, 0, d.z}; const float m = std::sqrt(dot(h, h)); if (m > .05f) { const F3 z = cross(h * (1 / m), up); p[4].lugar.push_back(M4::de(d, up, z, a.p)); } } }
        for (size_t i = 0; i < so_.size(); i++) { const F3 e = unit(so_[i].eixo), x = unit(cross(e, std::fabs(e.x) < .8f ? F3{1, 0, 0} : F3{0, 0, 1})), z = cross(x, e); const float cs = std::cos(so_[i].giro), sn = std::sin(so_[i].giro); p[2 + (i / 4) % 2].lugar.push_back(M4::de(x * cs + z * sn, e, z * cs - x * sn, so_[i].p)); }
        for (const PecaTela &q : pe_) p[6 + std::clamp(q.tipo, 0, 3)].lugar.push_back(M4::gira({1, 0, 0}, q.ang[0]) * M4::gira({0, 0, 1}, q.ang[1]) * M4::gira({0, 1, 0}, q.ang[2]) * M4::move(q.p));
    }
    // Amarelo piscando nos postos enquanto durar a bandeira amarela
    void luzes(bool amarela, double t, F3 olho, float noite, std::vector<Fumo::Luz> &l, std::vector<Lampada> &lamp) const {
        if (!amarela || std::fmod(t * 1.5, 1.) >= .5) return; for (const M4 &m : postos_) { const F3 p = m.ponto({1.35f, 3.55f, -1.05f}), v = olho - p; const float d = std::sqrt(dot(v, v)), z = dot(v, m.linha(2) * -1) / std::max(d, .1f); if (z > -.1f) { l.push_back({p, .20f + .0016f * d, 1, {9, 5.2f, .5f}}); l.push_back({p, .9f + .006f * d, .4f, {6, 3.3f, .3f}}); }
            if (noite > .15f && d < 320) { Lampada q; q.p = p + m.linha(2) * -.3f; q.d = {0, -1, 0}; q.cor[0] = 2; q.cor[1] = 1.1f; q.cor[2] = .12f; q.alcance = 26; q.cone = -1; lamp.push_back(q); } }
    }
    size_t soltos() const { return so_.size(); }
    std::vector<float> gente;      // fiscal de cada posto, no formato do publico
    const std::vector<M4> &postos() const { return postos_; }
private:
    static int mat(Cena &c, const char *n, F3 cor, float asp) { c.mats.push_back(Material{{cor.x, cor.y, cor.z, 1}, 0, asp, 0, 0, {0, 0, 0}, -1, 0, -1, {}}); c.passe.push_back(Passe::OPACO); c.nomes.push_back(n); return (int)c.mats.size() - 1; }
    static void caixa(Parte &q, F3 o, F3 h) { for (int a = 0; a < 3; a++) for (int s = -1; s < 2; s += 2) { F3 n{}, u{}, v{}; float *N = &n.x, *U = &u.x, *V = &v.x; N[a] = (float)s; U[(a + 1) % 3] = 1; V[(a + 2) % 3] = 1; const uint32_t b = (uint32_t)q.v.size(); auto k = [&](const F3 &d) { return F3{d.x * h.x, d.y * h.y, d.z * h.z}; }; for (int i = 0; i < 4; i++) q.v.push_back({o + k(n) + k(u) * (i == 1 || i == 2 ? 1.f : -1.f) + k(v) * (i > 1 ? 1.f : -1.f), n}); for (uint32_t i : {0u, 1u, 2u, 0u, 2u, 3u}) q.i.push_back(b + i); } }
    static void roda(Parte &q, const std::vector<std::pair<float, float>> &pf, int n, float y) { for (size_t j = 0; j + 1 < pf.size(); j++) { const float dr = pf[j + 1].first - pf[j].first, dy = pf[j + 1].second - pf[j].second, m = std::sqrt(dr * dr + dy * dy); const uint32_t b = (uint32_t)q.v.size(); for (int i = 0; i <= n; i++) { const float a = 6.2831853f * i / n, c = std::cos(a), s = std::sin(a); for (int e = 0; e < 2; e++) q.v.push_back({{c * pf[j + e].first, y + pf[j + e].second, s * pf[j + e].first}, {c * dy / m, -dr / m, s * dy / m}}); } for (int i = 0; i < n; i++) for (uint32_t k : {0u, 1u, 3u, 0u, 3u, 2u}) q.i.push_back(b + 2 * i + k); } }
    static Planta pilha(Cena &c, int m, int quantos) {      // pneu de 62 x 20 cm; de longe a pilha vira um cilindro
        static const std::vector<std::pair<float, float>> P = {{.19f, -.085f}, {.235f, -.10f}, {.285f, -.095f}, {.306f, -.072f}, {.31f, 0}, {.306f, .072f}, {.285f, .095f}, {.235f, .10f}, {.19f, .085f}, {.19f, -.085f}}, B = {{.19f, -.09f}, {.30f, -.09f}, {.31f, 0}, {.30f, .09f}, {.19f, .09f}}, L = {{.31f, 0}, {.31f, .83f}, {.0f, .831f}};
        Planta p; Parte a, b, l; for (int k = 0; k < quantos; k++) { const float y = quantos > 1 ? .105f + .208f * k : 0; roda(a, P, 16, y); roda(b, B, 9, y); } if (quantos > 1) roda(l, L, 8, 0); else l = b; p.nivel[0] = {c.poe(a, m)}; p.nivel[1] = {c.poe(b, m)}; p.nivel[2] = {c.poe(l, m)}; p.troca[0] = 16; p.troca[1] = 60; p.longe = 1400; return p;
    }
    void fiscais(Cena &c, Sim &s, const std::string &arq) {
        const auto d = le_arquivo(arq); if (d.empty()) return; const Json j = Json::le((const char *)d.data(), (const char *)d.data() + d.size()); const Track &t = s.pista(); const int br = mat(c, "posto_b", {.80f, .79f, .75f}, .8f), pr = mat(c, "posto_p", {.02f, .02f, .022f}, .6f), fe = mat(c, "posto_f", {.42f, .43f, .44f}, .5f), te = mat(c, "posto_t", {.50f, .12f, .08f}, .7f);
        auto quadro = [&](const Json &p, float vira) { const double sp = p[0].num(), L = t.length(); const V3 a = t.at(sp, 0), b = t.at(Autopilot::wrap(sp + 1, L), 0); const F3 tras = unit(F3{(float)(a.x - b.x), 0, (float)-(a.y - b.y)}), dir = cross(F3{0, 1, 0}, tras) * (p[1].num() > 0 ? 1.f : -1.f), f = unit(tras * (1 - vira) + dir * vira); return M4::de(cross(F3{0, 1, 0}, f * -1), {0, 1, 0}, f * -1, {(float)p[2].num(), (float)p[3].num(), (float)p[4].num()}); };
        Parte q[4]; for (float x : {-.9f, .9f}) for (float z : {-.9f, .9f}) caixa(q[2], {x, 1.95f, z}, {.045f, 2.0f, .045f});      // cabine escura sobre pernas altas, com poste ao lado, como a da onboard do MC40; medidas estimadas
        caixa(q[1], {0, 1.92f, 0}, {1.0f, .05f, 1.0f}); caixa(q[1], {0, 2.40f, -.96f}, {1.0f, .45f, .03f}); caixa(q[1], {0, 2.92f, .96f}, {1.0f, 1.0f, .03f}); for (float x : {-.97f, .97f}) caixa(q[1], {x, 2.45f, 0}, {.03f, .5f, .96f}); caixa(q[1], {0, 3.98f, 0}, {1.15f, .05f, 1.15f}); for (int k = 0; k < 7; k++) caixa(q[2], {0, .25f + .26f * k, 1.02f}, {.25f, .02f, .02f}); for (float x : {-.25f, .25f}) caixa(q[2], {x, 1.0f, 1.02f}, {.02f, 1.0f, .02f});
        caixa(q[0], {1.75f, 3.2f, .5f}, {.09f, 3.5f, .09f}); Parte cx; caixa(cx, {1.35f, 3.55f, -.88f}, {.26f, .26f, .10f}); caixa(cx, {1.12f, 3.55f, -.88f}, {.16f, .03f, .03f}); Planta farol; farol.nivel[0] = {c.poe(cx, pr)}; farol.nivel[1] = farol.nivel[2] = farol.nivel[0]; farol.raio = 1.7f; farol.alto = 4; farol.longe = 900;
        Planta p; for (int k = 0; k < 4; k++) p.nivel[0].push_back(c.poe(q[k], k == 0 ? br : k == 1 ? pr : k == 2 ? fe : te)); p.nivel[1] = p.nivel[2] = p.nivel[0]; p.raio = 2.4f; p.alto = 6.7f; p.longe = 1500; for (size_t i = 0; i < j["postos"].l.size(); i++) { postos_.push_back(quadro(j["postos"][(int)i], .45f)); farol.lugar.push_back(postos_.back()); if (j["postos"][(int)i].l.size() > 5) continue; p.lugar.push_back(postos_.back()); const M4 &m = postos_.back(); const F3 o = m.ponto({-.3f, 1.97f, -.35f}), f = m.linha(2) * -1; for (float x : {o.x, o.y, o.z, std::atan2(f.x, f.z), 0.f, std::fmod(.37f * (i + 1), 1.f)}) gente.push_back(x); } c.plantas.push_back(p); c.plantas.push_back(farol);
        for (int n : {100, 50}) { Parte a[3]; for (float x : {-.42f, .42f}) caixa(a[0], {x, .9f, .05f}, {.03f, 1, .03f}); caixa(a[1], {0, 1.65f, 0}, {.62f, .42f, .025f}); const std::string tx = std::to_string(n); for (size_t k = 0; k < tx.size(); k++) { const float x0 = -((float)k - (tx.size() - 1) / 2.f) * -.37f; const int m = tx[k] == '1' ? 0x24 : tx[k] == '5' ? 0x6B : 0x77; static const float S[7][4] = {{0, .24f, .13f, .028f}, {-.12f, .12f, .028f, .13f}, {.12f, .12f, .028f, .13f}, {0, 0, .13f, .028f}, {-.12f, -.12f, .028f, .13f}, {.12f, -.12f, .028f, .13f}, {0, -.24f, .13f, .028f}}; for (int g = 0; g < 7; g++) if (m >> g & 1) caixa(a[2], {x0 + S[g][0], 1.65f + S[g][1], -.028f}, {S[g][2], S[g][3], .006f}); }
            Planta b; b.nivel[0] = {c.poe(a[0], fe), c.poe(a[1], br), c.poe(a[2], pr)}; b.nivel[1] = b.nivel[2] = b.nivel[0]; b.raio = 1; b.alto = 2.2f; b.longe = 700; for (size_t i = 0; i < j["placas"].l.size(); i++) if ((int)j["placas"][(int)i][5].num() == n) { M4 m = quadro(j["placas"][(int)i], .12f); b.lugar.push_back(m); } if (!b.lugar.empty()) c.plantas.push_back(b); }
    }
    size_t base_ = 0; bool fixas_ = false, antes_ = false; std::vector<M4> postos_; std::vector<PilhaTela> pi_; std::vector<SoltoTela> so_; std::vector<PecaTela> pe_;
};
