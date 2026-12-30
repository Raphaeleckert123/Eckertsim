// Vagas do box (pit stalls): palanque do engenheiro, tanque, pneus, lanca das mangueiras, placa com o numero do carro e equipe, na cor de quem para ali.
// Vale para toda pista com vaga medida; Taruma usa as garagens. Eixos de cada vaga: x para a direita do carro, y para cima, -z no sentido da pista. Medidas do equipamento estimadas.
#pragma once
#include "cena.h"
#include "sim.h"
class Vagas {
public:
    void monta(Cena &c, const Track &t, const std::string &pista, const std::string &dir) {
        q_.clear(); conta_ = 0; chave_.clear(); const Box &b = t.box; if (!b.ok() || pista == "taruma") return; const bool via = b["via"] > 0 && t.via; const Track &p = via ? *t.via : t; const double L = p.length(), lv = b["lat_vaga"]; s_ = lv < b["lat_via"] ? 1.f : -1.f; gar_ = b["garagem"] > 0; dx_ = via || gar_ ? 0 : -1.05f; placa_ = gar_ ? 3.15f : 2.75f;      // na via o muro fica a 4,1 m do meio da vaga; em Indianapolis, a 3,05 m
        for (int k = 0; k < (int)b["vagas"]; k++) { double x = b.vaga(k); if (!via) x = std::fmod(x + L, L); const V3 a = p.at(x, lv), a2 = p.at(via ? x + 1 : std::fmod(x + 1, L), lv), f = p.at(x, lv - s_ * (4.8 + dx_)); const F3 tras = unit(F3{(float)(a.x - a2.x), 0, (float)-(a.y - a2.y)}); q_.push_back(M4::de(cross(F3{0, 1, 0}, tras), {0, 1, 0}, tras, {(float)a.x, (float)f.z, (float)-a.y})); }
        const int fi = mat(c, "vaga_metal", {.30f, .31f, .33f}, .45f, 0), pr = mat(c, "vaga_preto", {.018f, .018f, .02f}, .7f, 0), pn = mat(c, "vaga_pneu", {.02f, .02f, .021f}, .9f, 0), te = mat(c, "vaga_tela", {.02f, .05f, .07f}, .2f, 0), co = mat(c, "vaga_cor", {1, 1, 1}, .4f, 12), br = mat(c, "vaga_branco", {.78f, .78f, .76f}, .5f, 0), nu = mat(c, "vaga_numero", {1, 1, 1}, .5f, 12);
        c.mats[te].brilho[0] = .05f; c.mats[te].brilho[1] = .22f; c.mats[te].brilho[2] = .30f; c.mats[nu].tex = c.textura(dir + "/pistas/comum/texturas/numeros.png", true); c.mats[nu].corte = .5f; c.passe[nu] = Passe::RECORTE;
        Parte F, P, N, T, C, B;
        if (!gar_) {
        // palanque: estrado, pes, mesa, monitores, toldo
        cx(F, 6.35f, .55f, -.7f, .85f, .05f, 1.8f); for (float z : {-2.4f, 1.f}) for (float x : {5.6f, 7.1f}) cx(F, x, 1.375f, z, .03f, 1.375f, .03f); cx(C, 6.35f, 2.78f, -.7f, 1, .035f, 1.95f); cx(C, 5.36f, 2.6f, -.7f, .02f, .21f, 1.95f); cx(C, 5.52f, .95f, -.7f, .025f, .375f, 1.75f); cx(P, 5.8f, 1.36f, -.7f, .25f, .02f, 1.7f);
        for (int k = 0; k < 4; k++) { cx(P, 5.68f, 1.62f, -1.95f + .83f * k, .025f, .18f, .31f); cx(T, 5.71f, 1.62f, -1.95f + .83f * k, .004f, .155f, .28f); }
        // tanque de combustivel em pe, carrinho de ferramentas, garrafas de ar, extintor
        tubo(C, .52f, 5.5f, .78f, 3.1f, 1.35f, 20); tubo(F, .50f, 5.5f, 2.13f, 3.1f, .1f, 20); tubo(F, .54f, 5.5f, 1.4f, 3.1f, .05f, 20); for (float x : {5.15f, 5.85f}) for (float z : {2.75f, 3.45f}) cx(F, x, .4f, z, .035f, .4f, .035f);
        cx(C, 6.f, .55f, 4.6f, .31f, .43f, .62f); cx(P, 6.f, 1.f, 4.6f, .33f, .025f, .645f); for (float y : {.3f, .5f, .7f}) cx(P, 6.f, y, 4.6f, .32f, .008f, .635f); for (float z : {-3.35f, -3.6f}) tubo(F, .11f, 5.05f, 0, z, 1.35f, 10); 
        // lanca com as mangueiras, por cima e a frente do carro, e a placa do numero virada para quem chega
        tubo(F, .045f, 4.62f, 0, -3.95f, 3.1f, 8); { const float a = 1.95f, e = 4.62f + dx_; caixa(F, {s_ * (a + e) / 2, 3.05f, -3.95f}, {(e - a) / 2 + .03f, .03f, .03f}); caixa(P, {s_ * a, 2.2f, -3.95f}, {.018f, .85f, .018f}); caixa(P, {s_ * (a + .12f), 2.3f, -3.95f}, {.018f, .75f, .018f}); caixa(C, {s_ * 2.75f, 2.62f, -3.95f}, {.46f, .36f, .02f}); caixa(F, {s_ * 2.75f, 3.f, -3.95f}, {.02f, .05f, .02f}); }
        // pneus empilhados: dois jogos junto do muro, dois atras; roda clara em cima
        for (auto a : {std::pair<float, float>{5.02f, 5.35f}, {5.72f, 5.6f}, {7.25f, 3.2f}, {7.25f, 3.95f}}) { for (int k = 0; k < 4; k++) pneu(N, a.first, .17f + .345f * k, a.second); tubo(F, .20f, a.first, 1.33f, a.second, .015f, 14); }
        // jogo pronto para a troca, deitado em cima do muro em cada ponta da vaga
        for (float z : {-1.9f, 1.6f}) pneu(N, 4.98f, .17f, z);
        } else {      // com garagem (Guapore): a frente do box fica livre e tudo mora la dentro; so a placa do numero fica pendurada na testeira
            cx(C, 9.9f, .45f, -.4f, .35f, .45f, 1.7f); cx(P, 9.9f, .92f, -.4f, .38f, .02f, 1.75f); for (int k = 0; k < 4; k++) { cx(P, 10.05f, 1.25f, -1.65f + .83f * k, .025f, .18f, .31f); cx(T, 10.02f, 1.25f, -1.65f + .83f * k, .004f, .155f, .28f); }
            tubo(C, .52f, 8.6f, .78f, 3.6f, 1.35f, 20); tubo(F, .50f, 8.6f, 2.13f, 3.6f, .1f, 20); for (float x : {8.25f, 8.95f}) for (float z : {3.25f, 3.95f}) cx(F, x, .4f, z, .035f, .4f, .035f);
            for (float x : {5.4f, 6.4f}) { cx(C, x, .55f, 4.4f, .31f, .43f, .38f); cx(P, x, 1.f, 4.4f, .33f, .025f, .40f); for (float y : {.3f, .5f, .7f}) cx(P, x, y, 4.4f, .32f, .008f, .392f); } for (float z : {-4.35f, -4.6f}) tubo(F, .11f, 5.2f, 0, z, 1.35f, 10);
            for (float x : {6.1f, 6.85f, 7.6f, 8.35f}) { for (int k = 0; k < 4; k++) pneu(N, x, .17f + .345f * k, -4.4f); tubo(F, .20f, x, 1.33f, -4.4f, .015f, 14); }
            caixa(F, {s_ * 3.45f, 4.1f, -.02f}, {.02f, .12f, .02f}); caixa(C, {s_ * placa_, 3.62f, 0}, {.46f, .36f, .02f});
        }
        base_ = c.plantas.size(); Planta e; e.nivel[0] = {c.poe(F, fi), c.poe(P, pr), c.poe(N, pn), c.poe(T, te), c.poe(C, co)}; e.nivel[1] = e.nivel[2] = e.nivel[0]; e.raio = 5; e.alto = 3.2f; e.longe = 1100; c.plantas.push_back(e);
        for (int k = 0; k < 10; k++) { Parte d; const float w = .155f, h = .25f; const F3 o{0, 0, .024f}; for (int i = 0; i < 4; i++) { const float x = i == 1 || i == 2 ? 1.f : 0.f, y = i > 1 ? 1.f : 0.f; d.v.push_back({o + F3{(x * 2 - 1) * w, (y * 2 - 1) * h, 0}, {0, 0, 1}, (k + x) / 10.f, 1 - y}); } for (uint32_t i : {0u, 1u, 2u, 0u, 2u, 3u}) d.i.push_back(i); Planta p; p.nivel[0] = {c.poe(d, nu)}; p.nivel[1] = p.nivel[2] = p.nivel[0]; p.longe = 170; c.plantas.push_back(p); }
        Modelo *m = c.modelo(dir + "/pessoas/publico.glb", false); m->fora = true; int mt[2]; for (int k = 0; k < 2; k++) { c.mats.push_back(Material{{1, 1, 1, 1}, 0, .88f, 2, 0, {0, 0, 0}, -1, 13, -1, {45, k ? -1.f : 1.f}}); mt[k] = (int)c.mats.size() - 1; c.passe.push_back(Passe::OPACO); c.nomes.push_back("equipe"); }
        for (const char *n : {"em_pe", "filma", "sentado"}) { Planta p; for (int k = 0; k < 2; k++) { const int no = m->no(std::string(n) + "_" + std::to_string(k)); if (no < 0) continue; p.nivel[k] = m->malhas[m->nos[no].malha]; for (Malha &x : p.nivel[k]) x.mat = mt[k]; } p.nivel[2] = p.nivel[1]; p.troca[0] = 45; p.troca[1] = 1e9f; p.raio = .6f; p.alto = 2.1f; p.longe = 420; c.plantas.push_back(p); }
    }
    // Cor e numero de cada vaga, do carro que para nela: refaz so quando a lista de carros muda
    void anda(Cena &c, const Sim &s, const std::vector<std::pair<std::string, F3>> &gente, int n) {
        if (q_.empty() || conta_++ % 30) return; std::vector<int> v(q_.size(), -1); for (int i = std::min(n, (int)gente.size()) - 1; i >= 0; i--) { const int k = s.vaga_do_carro(i); if (k >= 0 && k < (int)v.size()) v[k] = i; }
        std::string ch; for (int i : v) ch += (i < 0 ? "-" : gente[i].first) + ","; if (ch == chave_) return; chave_ = ch; Planta *p = &c.plantas[base_]; for (int k = 0; k < 14; k++) p[k].lugar.clear(); uint32_t r = 11; auto u = [&] { r = r * 1664525u + 1013904223u; return (r >> 8) / 16777216.f; };
        for (size_t k = 0; k < q_.size(); k++) { const F3 cor = v[k] < 0 ? F3{.42f, .43f, .44f} : gente[v[k]].second; p[0].lugar.push_back(tinge(q_[k], cor)); const bool claro = cor.x * .21f + cor.y * .72f + cor.z * .07f > .30f; const F3 tinta = claro ? F3{.01f, .01f, .012f} : F3{.85f, .85f, .83f};
            if (v[k] >= 0) { const std::string &t = gente[v[k]].first; const float W = t.size() > 2 ? .26f : .33f; for (size_t j = 0; j < t.size() && j < 3; j++) if (t[j] >= '0' && t[j] <= '9') p[1 + t[j] - '0'].lugar.push_back(tinge(M4::move({s_ * placa_ + W * ((float)j - (std::min<size_t>(t.size(), 3) - 1) / 2.f), gar_ ? 3.62f : 2.62f, gar_ ? 0.f : -3.95f}) * q_[k], tinta)); }
            static const float G[7][3] = {{4.78f, -2.9f, 0}, {4.75f, 2.4f, 0}, {4.95f, -.6f, 0}, {4.85f, 4.3f, 0}, {5.7f, -3.6f, 1}, {6.9f, 1.6f, 0}, {7.6f, -3.1f, 0}}; for (auto &g : G) p[11 + (int)g[2]].lugar.push_back(tinge(gira(s_ * (g[0] + dx_ + (gar_ ? 1.f : 0.f) + u() * .3f), 0, g[1] + (u() - .5f) * .6f, (u() - .5f) * 1.2f) * q_[k], cor)); if (!gar_) for (float z : {-1.7f, -.7f, .3f}) p[13].lugar.push_back(tinge(gira(s_ * (6.35f + dx_), .60f, z, 0) * q_[k], cor)); }
    }
private:
    M4 gira(float x, float y, float z, float a) const { return M4::gira({0, 1, 0}, -s_ * 1.5707963f + a) * M4::move({x, y, z}); }
    static M4 tinge(M4 m, F3 c) { m.m[0][3] = c.x; m.m[1][3] = c.y; m.m[2][3] = c.z; return m; }
    static int mat(Cena &c, const char *n, F3 cor, float asp, int tipo) { c.mats.push_back(Material{{cor.x, cor.y, cor.z, 1}, 0, asp, 0, 0, {0, 0, 0}, -1, tipo, -1, {}}); c.passe.push_back(Passe::OPACO); c.nomes.push_back(n); return (int)c.mats.size() - 1; }
    static void caixa(Parte &q, F3 o, F3 h) { for (int a = 0; a < 3; a++) for (int s = -1; s < 2; s += 2) { const auto e = [](int k, float x) { return F3{k == 0 ? x : 0, k == 1 ? x : 0, k == 2 ? x : 0}; }; const F3 n = e(a, (float)s), u = e((a + 1) % 3, 1), v = e((a + 2) % 3, 1); const uint32_t b = (uint32_t)q.v.size(); auto k = [&](const F3 &d) { return F3{d.x * h.x, d.y * h.y, d.z * h.z}; }; for (int i = 0; i < 4; i++) q.v.push_back({o + k(n) + k(u) * (i == 1 || i == 2 ? 1.f : -1.f) + k(v) * (i > 1 ? 1.f : -1.f), n}); for (uint32_t i : {0u, 1u, 2u, 0u, 2u, 3u}) q.i.push_back(b + i); } }
    void cx(Parte &q, float x, float y, float z, float a, float b, float d) const { caixa(q, {s_ * (x + dx_), y, z}, {a, b, d}); }
    static void torno(Parte &q, F3 o, const std::vector<std::pair<float, float>> &pf, int n) { for (size_t j = 0; j + 1 < pf.size(); j++) { const float dr = pf[j + 1].first - pf[j].first, dy = pf[j + 1].second - pf[j].second, m = std::max(1e-6f, std::sqrt(dr * dr + dy * dy)); const uint32_t b = (uint32_t)q.v.size(); for (int i = 0; i <= n; i++) { const float a = 6.2831853f * i / n, c = std::cos(a), s = std::sin(a); for (int e = 0; e < 2; e++) q.v.push_back({o + F3{c * pf[j + e].first, pf[j + e].second, s * pf[j + e].first}, {c * dy / m, -dr / m, s * dy / m}}); } for (int i = 0; i < n; i++) for (uint32_t k : {0u, 1u, 3u, 0u, 3u, 2u}) q.i.push_back(b + 2 * i + k); } }
    void tubo(Parte &q, float r, float x, float y, float z, float h, int n) const { torno(q, {s_ * (x + dx_), y, z}, {{0, 0}, {r, 0}, {r, h}, {0, h}}, n); }
    void pneu(Parte &q, float x, float y, float z) const { torno(q, {s_ * (x + dx_), y, z}, {{.20f, -.15f}, {.30f, -.165f}, {.335f, -.12f}, {.335f, .12f}, {.30f, .165f}, {.20f, .15f}, {.0f, .12f}}, 16); }
    std::vector<M4> q_; std::string chave_; size_t base_ = 0; int conta_ = 0; float s_ = 1, dx_ = 0, placa_ = 2.75f; bool gar_ = false;
};
