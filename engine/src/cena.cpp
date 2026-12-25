#include "cena.h"
#include <algorithm>
#include <cstring>
std::vector<M4> Modelo::mundo() const {
    std::vector<M4> r(nos.size()); std::vector<char> ok(nos.size(), 0);
    auto f = [&](auto &&eu, int i, int fundo) -> void { if (ok[i]) return; if (fundo > 64) throw std::runtime_error("hierarquia em ciclo"); const int p = nos[i].pai; if (p >= 0) eu(eu, p, fundo + 1); r[i] = nos[i].local * (p >= 0 ? r[p] : raiz); ok[i] = 1; };
    for (size_t i = 0; i < nos.size(); i++) f(f, (int)i, 0); return r;
}
Peca Cena::poe(const Parte &p, int m) {
    Peca r{(uint32_t)i_.size(), (uint32_t)p.i.size(), (int32_t)v_.size(), m, {1e9f, 1e9f, 1e9f}, {-1e9f, -1e9f, -1e9f}};
    for (const Vertice &x : p.v) { r.mi = {std::min(r.mi.x, x.p.x), std::min(r.mi.y, x.p.y), std::min(r.mi.z, x.p.z)}; r.ma = {std::max(r.ma.x, x.p.x), std::max(r.ma.y, x.p.y), std::max(r.ma.z, x.p.z)}; }
    v_.insert(v_.end(), p.v.begin(), p.v.end()); i_.insert(i_.end(), p.i.begin(), p.i.end()); return r;
}
// troca: textura do jogo no lugar da que veio no modelo, pelo nome do material
Modelo *Cena::modelo(const std::string &arq, bool pista, const std::map<std::string, int> &troca) {
    Glb g = Glb::le(arq); auto m = std::make_unique<Modelo>(); const int b = (int)mats.size(); std::vector<int> t; for (const Imagem &i : g.imagens) t.push_back(gpu.textura(i, true));
    for (const MaterialGlb &x : g.mats) {
        Material r{}; std::memcpy(r.cor, x.cor, 16); r.metal = x.metal; r.aspero = x.aspero; r.verniz = x.verniz; std::memcpy(r.brilho, x.brilho, 12); r.tex = x.imagem >= 0 ? t[x.imagem] : -1; r.normal = -1; if (auto q = troca.find(x.nome); q != troca.end()) { r.tex = q->second; r.cor[0] = r.cor[1] = r.cor[2] = 1; } Passe p = x.alfa == MaterialGlb::MISTURA ? Passe::MISTURA : x.alfa == MaterialGlb::RECORTE ? Passe::RECORTE : Passe::OPACO;
        if (pista) { const std::string &n = x.nome; if (n == "asphalt" || n == "asphalt2" || n == "apron") { r.tipo = 1; r.corte = n == "asphalt"; r.tex = -1; } else if (n == "grass" || n == "earth" || n == "dirtroad") { r.tipo = 2; r.corte = n == "earth"; r.tex = -1; } if (n == "fence" || n == "copa") p = Passe::RECORTE; }
        else if (x.nome == "livery" || x.nome == "paint") { r.verniz = 1; r.aspero = .42f; }
        mats.push_back(r); passe.push_back(p);
    }
    for (const auto &l : g.malhas) { std::vector<Peca> q; for (const Parte &p : l) q.push_back(poe(p, b + p.material)); m->malhas.push_back(std::move(q)); }
    m->nos = std::move(g.nos); m->some.assign(m->nos.size(), 0); modelos.push_back(std::move(m)); return modelos.back().get();
}
void Cena::arvores(const std::string &arq, const std::string &lugares, const std::string &tex) {
    static const char *N[6][2] = {{"euc_a", "euc_c"}, {"euc_b", "euc_d"}, {"pinus", "pinus_b"}, {"copa_a", "copa_c"}, {"copa_b", "copa_d"}, {"arbusto", "arbusto_b"}};
    Glb g = Glb::le(arq); const auto d = le_arquivo(lugares); std::vector<float> f(d.size() / 4); std::memcpy(f.data(), d.data(), f.size() * 4); const int b = (int)mats.size();
    Material fo{{1, 1, 1, 1}, 0, .75f, 0, 0, {0, 0, 0}, textura(tex + "/tar_folhas.png", true), 3, -1, {}}, ca{{1, 1, 1, 1}, 0, .9f, 0, 0, {0, 0, 0}, textura(tex + "/tar_casca.png", true), 0, -1, {}};
    mats.push_back(fo); passe.push_back(Passe::RECORTE); mats.push_back(ca); passe.push_back(Passe::OPACO); plantas.resize(12);
    for (int e = 0; e < 6; e++) for (int p = 0; p < 2; p++) for (int nv = 0; nv < 3; nv++) for (int c = 0; c < 2; c++) { const int k = g.no(std::string(N[e][p]) + "_" + std::to_string(nv) + (c ? "_c" : "_f")); if (k >= 0) for (const Parte &q : g.malhas[g.nos[k].malha]) plantas[e * 2 + p].nivel[nv].push_back(poe(q, b + c)); }
    for (size_t i = 0; i + 5 < f.size(); i += 6) { const int e = (int)f[i + 5]; if (e < 0 || e > 5) continue; M4 m = M4::gira({0, 1, 0}, f[i + 3]); for (int a = 0; a < 3; a++) for (int c = 0; c < 3; c++) m.m[a][c] *= f[i + 4]; m.m[3][0] = f[i]; m.m[3][1] = f[i + 1]; m.m[3][2] = f[i + 2]; plantas[e * 2 + (i / 6) % 2].lugar.push_back(m); }
}
void Cena::fecha() { nv = (uint32_t)v_.size(); ni = (uint32_t)i_.size(); vert = gpu.estatico(v_.data(), v_.size() * sizeof(Vertice)); ind = gpu.estatico(i_.data(), i_.size() * 4); mat = gpu.estatico(mats.data(), mats.size() * sizeof(Material)); v_ = {}; i_ = {}; }
