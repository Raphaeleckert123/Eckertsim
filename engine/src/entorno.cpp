#include "entorno.h"
#include <algorithm>
#include <array>
#include <cstring>
#include <sys/stat.h>
using Cor = std::array<float, 3>;
static std::vector<float> floats(const std::string &a) { struct stat s; if (stat(a.c_str(), &s)) return {}; const auto d = le_arquivo(a); std::vector<float> f(d.size() / 4); std::memcpy(f.data(), d.data(), f.size() * 4); return f; }
static M4 lugar(const float *f, float escala, Cor c) {      // a quarta coluna nao entra na conta da posicao: leva a cor de cada um
    M4 m = M4::gira({0, 1, 0}, f[3]); for (int a = 0; a < 3; a++) { for (int k = 0; k < 3; k++) m.m[a][k] *= escala; m.m[3][a] = f[a]; m.m[a][3] = c[a]; } return m;
}
Entorno::Entorno(const std::string &dir) : dir_(dir) {
    const char *N[2] = {"publico", "mato"}; for (int k = 0; k < 2; k++) { const auto d = le_arquivo(dir + "/sons/" + N[k] + ".wav"); if (d.size() < 44) continue; uint16_t can, bits; uint32_t taxa; std::memcpy(&can, &d[22], 2); std::memcpy(&taxa, &d[24], 4); std::memcpy(&bits, &d[34], 2); if (bits != 16 || !can) continue; size_t o = 12; uint32_t n = 0;
        while (o + 8 <= d.size()) { std::memcpy(&n, &d[o + 4], 4); o += 8; if (!std::memcmp(&d[o - 8], "data", 4)) break; o += n + (n & 1); } n = (uint32_t)std::min<size_t>(n, d.size() > o ? d.size() - o : 0); const auto *s = (const int16_t *)(d.data() + o); const size_t q = n / 2 / can; const double r = taxa / 48000.; som_[k].resize((size_t)(q / r)); for (size_t i = 0; i < som_[k].size(); i++) som_[k][i] = s[(size_t)(i * r) * can] / 32768.f; }
}
void Entorno::monta(Cena &c, const Track &t, const std::string &pista, const std::vector<float> &fiscais) {
    const std::string s = pista == "taruma" ? "tar" : pista == "stpete" ? "stp" : pista == "longbeach" ? "lbc" : ""; if (!s.empty()) { coisas(c, dir_ + "/data/ambiente_" + s + ".bin"); publico(c, floats(dir_ + "/data/publico_" + s + ".bin"), false); publico(c, floats(dir_ + "/data/fiscais_" + s + ".bin"), true); publico(c, fiscais, true); }
    std::vector<Fonte> f; auto em = [&](double x, double lat, float g_, float al, int k) { const double L = t.length(); f.push_back({g(t.at(std::fmod(x + L, L), lat)) + F3{0, 4, 0}, g_, al, k, x * .37}); };
    if (s == "tar") { em(20, -23, 1, 34, 0); em(1760, 40, .7f, 28, 0); em(2950, -24, .8f, 30, 0); for (double x : {420., 1220., 1560., 2060., 2400., 2640.}) em(x, -34, .32f, 30, 1); }
    else if (s == "stp") for (auto a : {std::pair<double, double>{2600, 20}, {2850, 20}, {620, -20}, {1690, -20}, {1500, -20}}) em(a.first, a.second, 1, 34, 0);
    else if (s == "lbc") for (auto a : {std::pair<double, double>{3000, 20}, {120, 20}, {1040, 20}, {2380, -20}, {2620, 20}}) em(a.first, a.second, 1, 34, 0);
    else for (double x = -600; x <= 600; x += 200) em(x, -32, 1, 46, 0);
    std::lock_guard<std::mutex> l(mx_); fontes_ = f;
}
// Modelos de tools/blender/ambiente.py; posicoes escritas pelos geradores das pistas: x, y, z, giro, tipo, sorteio
void Entorno::coisas(Cena &c, const std::string &arq) {
    static const char *T[11] = {"hatch", "seda", "picape", "barraca", "churrasqueira", "mesa", "mastro", "barco", "veleiro", "aviao", "tenda"};
    static const std::vector<Cor> CARROS = {{.80f, .80f, .80f}, {.05f, .05f, .055f}, {.42f, .43f, .45f}, {.45f, .03f, .03f}, {.05f, .10f, .28f}, {.62f, .63f, .64f}, {.20f, .21f, .23f}, {.80f, .80f, .80f}}, CASCOS = {{.82f, .83f, .83f}, {.78f, .78f, .74f}, {.80f, .81f, .82f}, {.82f, .83f, .83f}, {.76f, .77f, .78f}, {.82f, .83f, .83f}, {.05f, .10f, .24f}}, TENDAS = {{.86f, .86f, .84f}, {.86f, .86f, .84f}, {.86f, .86f, .84f}, {.10f, .24f, .50f}}, LONAS = {{.85f, .85f, .82f}, {.10f, .22f, .55f}, {.60f, .07f, .06f}, {.05f, .32f, .14f}, {.80f, .55f, .05f}}, PANOS = {{.02f, .35f, .12f}, {.65f, .05f, .04f}, {.80f, .62f, .04f}, {.85f, .85f, .85f}};
    const auto d = floats(arq); if (d.empty()) return; Modelo *m = c.modelo(dir_ + "/models/ambiente.glb", false); m->fora = true; for (auto &l : m->malhas) for (Malha &p : l) { Material &q = c.mats[p.mat]; if (c.nomes[p.mat] == "tinta" || c.nomes[p.mat] == "lona") { q.tipo = 12; q.cor[0] = q.cor[1] = q.cor[2] = 1; if (c.nomes[p.mat] == "tinta") q.verniz = .8f; } } c.leve(*m, {.09f, .28f});
    std::array<Planta, 11> pl; for (int k = 0; k < 11; k++) { const int no = m->no(T[k]); if (no < 0) continue; const int a = m->nos[no].malha; pl[k].nivel[0] = m->malhas[a]; pl[k].nivel[1] = m->leves[0][a]; pl[k].nivel[2] = m->leves[1][a]; pl[k].troca[0] = 40; pl[k].troca[1] = 130; pl[k].longe = k == 7 || k == 8 ? 1500.f : k == 4 || k == 5 ? 350.f : 1100.f; }
    Planta pano; { Material q{{.8f, .8f, .8f, 1}, 0, .9f, 0, 0, {0, 0, 0}, -1, 14, -1, {}}; c.mats.push_back(q); c.passe.push_back(Passe::OPACO); c.nomes.push_back("pano"); Parte p; for (int j = 0; j <= 4; j++) for (int i = 0; i <= 10; i++) p.v.push_back({{1.8f * i / 10, 1.2f * (j / 4.f - .5f), 0}, {0, 0, 1}, i / 10.f, j / 4.f}); for (int j = 0; j < 4; j++) for (int i = 0; i < 10; i++) { const uint32_t a = j * 11 + i; for (uint32_t x : {a, a + 1, a + 12, a, a + 12, a + 11}) p.i.push_back(x); } const Malha ma = c.poe(p, (int)c.mats.size() - 1); for (auto &n : pano.nivel) n = {ma}; pano.longe = 700; }
    int np = 0; for (size_t i = 0; i + 5 < d.size(); i += 6) { const int k = (int)d[i + 4]; if (k < 0 || k > 10) continue; const auto &cs = k < 3 ? CARROS : k >= 7 && k <= 9 ? CASCOS : k == 10 ? TENDAS : LONAS; const float r = d[i + 5]; const double z = r * 13.; pl[k].lugar.push_back(lugar(&d[i], k == 7 || k == 8 ? .78f + .5f * (float)(z - std::floor(z)) : 1, cs[std::min(cs.size() - 1, (size_t)(std::max(0.f, r) * cs.size()))])); if (k == 6) { const float f[4] = {d[i], d[i + 1] + 5.3f, d[i + 2], .6f}; pano.lugar.push_back(lugar(f, 1, PANOS[np++ % PANOS.size()])); } }
    for (auto &p : pl) if (!p.lugar.empty()) c.plantas.push_back(std::move(p)); if (!pano.lugar.empty()) c.plantas.push_back(std::move(pano));
}
void Entorno::publico(Cena &c, const std::vector<float> &d, bool equipe) {      // equipe: fiscais, de macacao branco ou laranja
    static const char *P[5] = {"em_pe", "filma", "torce", "sentado", "sentada"}; if (d.empty()) return; const float L0 = 55; Modelo *m = c.modelo(dir_ + "/models/publico.glb", false); m->fora = true; int mt[2]; for (int k = 0; k < 2; k++) { Material q{{1, 1, 1, 1}, 0, .88f, equipe ? 1.f : 0.f, 0, {0, 0, 0}, -1, 13, -1, {L0, k ? -1.f : 1.f}}; mt[k] = (int)c.mats.size(); c.mats.push_back(q); c.passe.push_back(Passe::OPACO); c.nomes.push_back("publico"); }
    std::array<Planta, 5> pl; for (int k = 0; k < 5; k++) { for (int n = 0; n < 2; n++) { const int no = m->no(std::string(P[k]) + "_" + std::to_string(n)); if (no < 0) continue; pl[k].nivel[n] = m->malhas[m->nos[no].malha]; for (Malha &x : pl[k].nivel[n]) x.mat = mt[n]; } pl[k].nivel[2] = pl[k].nivel[1]; pl[k].troca[0] = L0; pl[k].troca[1] = 1e9f; pl[k].raio = .6f; pl[k].alto = 2.1f; pl[k].longe = 650; }
    auto fr = [](double x) { return (float)(x - std::floor(x)); }; for (size_t i = 0; i + 5 < d.size(); i += 6) { const int k = (int)d[i + 4]; if (k < 0 || k > 4) continue; const double r = d[i + 5]; pl[k].lugar.push_back(lugar(&d[i], .93f + .12f * fr(r * 31.7), {fr(r), fr(r * 7.3), fr(r * 53.1) + (k == 2 ? 2 : 0)})); } for (auto &p : pl) if (!p.lugar.empty()) c.plantas.push_back(std::move(p));
}
void Entorno::estouros(float *x, int n, F3 o, F3 dir, float ganho) {      // chamado com a tranca fechada
    for (Tiro &q : tiros_) { const F3 d = q.p - o; const float D = std::max(20.f, std::sqrt(dot(d, d))), la = std::clamp(dot(d, dir) / D, -1.f, 1.f) * .55f, g = ganho * q.forca * std::min(1.f, 90 / D) * .62f, ar = std::clamp(70 / D, .10f, .6f); if (q.atraso < 0) q.atraso = D / 340.;
        for (int i = 0; i < n; i++) { q.t += 1 / 48000.; const float t = (float)(q.t - q.atraso); if (t < 0) continue; if (t > 3) break; rn_ ^= rn_ << 13; rn_ ^= rn_ >> 17; rn_ ^= rn_ << 5; const float w = (rn_ & 0xffffff) / 8388608.f - 1; q.a += (w - q.a) * ar; q.b += (q.a - q.b) * .035f; q.c += (q.b - q.c) * .02f;
            float v = std::min(1.f, t * 900) * (q.a * .55f * std::exp(-t * 26) + q.b * 5.5f * std::exp(-t * 7.5f) + q.c * 9 * std::exp(-t * 2.6f) * .5f + .45f * std::sin(6.2831853f * (62 * t - 26 * t * t)) * std::exp(-t * 9)); if (q.estala && t > .7f && t < 2.4f) { if ((rn_ >> 8) % 1300 == 0) q.e = 1; q.e *= .996f; v += w * q.e * .20f * (1 - (t - .7f) / 1.7f); }
            v *= g; x[2 * i] += v * (1 - la); x[2 * i + 1] += v * (1 + la); } }
    tiros_.erase(std::remove_if(tiros_.begin(), tiros_.end(), [](const Tiro &q) { return q.atraso >= 0 && q.t > q.atraso + 3; }), tiros_.end());
}
void Entorno::mistura(float *x, int n, F3 o, F3 dir, float ganho) {
    std::lock_guard<std::mutex> l(mx_); for (Fonte &f : fontes_) { const auto &s = som_[f.som]; if (s.empty()) continue; const F3 d = f.p - o; const float D = std::sqrt(dot(d, d)); const float g = D > 420 ? 0 : ganho * f.ganho * .20f * std::min(1.f, f.alcance / std::max(D, 1.f)) * (1 - D / 420), la = std::clamp(dot(d, dir) / std::max(D, 1.f), -1.f, 1.f) * .7f; f.fase += 0; size_t i0 = (size_t)(f.fase * 48000) % s.size(); if (g <= 0 && f.g < 1e-5f) { f.fase += n / 48000.; continue; }
        for (int i = 0; i < n; i++) { f.g += (g - f.g) * .0008f; f.lado += (la - f.lado) * .0008f; const float v = s[i0] * f.g; x[2 * i] += v * (1 - f.lado); x[2 * i + 1] += v * (1 + f.lado); if (++i0 >= s.size()) i0 = 0; } f.fase = i0 / 48000.; }
    if (!tiros_.empty()) estouros(x, n, o, dir, ganho); const float c = ch_, ro = ro_; if (c <= 0 && ro <= 0 && gc_ < 1e-4f && gr_ < 1e-4f) return; const bool de = de_; const float ac = std::sqrt(std::min(1.f, c / 40)), pr = std::min(.03f, c * .00032f);      // chuva: chiado do ar, gotas batendo no carro e agua jogada pelos pneus
    for (int i = 0; i < n; i++) { gc_ += (ac - gc_) * .0002f; gr_ += (ro - gr_) * .0004f; for (int k = 0; k < 2; k++) { auto u = [&] { rn_ ^= rn_ << 13; rn_ ^= rn_ >> 17; rn_ ^= rn_ << 5; return (rn_ & 0xffffff) / 8388608.f - 1; }; float *a = a_[k]; const float w = u(); a[0] += (w - a[0]) * .55f; a[1] += (a[0] - a[1]) * .10f; const float ch = a[0] - a[1];
        const float go = std::fabs(u()) < pr ? u() : 0; a[2] = a[2] * .985f + go; a[3] += (a[2] - a[3]) * (de ? .16f : .5f); a[4] += (u() - a[4]) * .22f; a[5] += (a[4] - a[5]) * .03f; x[2 * i + k] += gc_ * (ch * (de ? .030f : .075f) + a[3] * (de ? .085f : .035f)) + gr_ * (a[4] - a[5]) * (de ? .10f : .16f); } }
}
