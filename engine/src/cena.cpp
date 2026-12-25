#include "cena.h"
#include <algorithm>
#include <array>
#include <cstring>
std::vector<M4> Modelo::mundo() const {
    std::vector<M4> r(nos.size()); std::vector<char> ok(nos.size(), 0);
    auto f = [&](auto &&eu, int i, int fundo) -> void { if (ok[i]) return; if (fundo > 64) throw std::runtime_error("hierarquia em ciclo"); const int p = nos[i].pai; if (p >= 0) eu(eu, p, fundo + 1); r[i] = nos[i].local * (p >= 0 ? r[p] : raiz); ok[i] = 1; };
    for (size_t i = 0; i < nos.size(); i++) f(f, (int)i, 0); return r;
}
Malha Cena::poe(const Parte &p, int m) {
    Malha r{(uint32_t)i_.size(), (uint32_t)p.i.size(), (int32_t)v_.size(), m, {1e9f, 1e9f, 1e9f}, {-1e9f, -1e9f, -1e9f}};
    for (const Vertice &x : p.v) { r.mi = {std::min(r.mi.x, x.p.x), std::min(r.mi.y, x.p.y), std::min(r.mi.z, x.p.z)}; r.ma = {std::max(r.ma.x, x.p.x), std::max(r.ma.y, x.p.y), std::max(r.ma.z, x.p.z)}; }
    v_.insert(v_.end(), p.v.begin(), p.v.end()); i_.insert(i_.end(), p.i.begin(), p.i.end()); return r;
}
// troca: textura do jogo no lugar da que veio no modelo, pelo nome do material
Modelo *Cena::modelo(const std::string &arq, bool pista, const std::map<std::string, int> &troca) {
    Glb g = Glb::le(arq); auto m = std::make_unique<Modelo>(); const int b = (int)mats.size(); std::vector<int> t; for (const Imagem &i : g.imagens) t.push_back(gpu.textura(i, true));
    for (const MaterialGlb &x : g.mats) {
        std::string nome = x.nome; if (nome.size() > 4 && nome[nome.size() - 4] == '.') nome.resize(nome.size() - 4); Material r{}; std::memcpy(r.cor, x.cor, 16); r.metal = x.metal; r.aspero = x.aspero; r.verniz = x.verniz; std::memcpy(r.brilho, x.brilho, 12); r.tex = x.imagem >= 0 ? t[x.imagem] : -1; r.normal = -1; if (auto q = troca.find(nome); q != troca.end()) { r.tex = q->second; r.cor[0] = r.cor[1] = r.cor[2] = 1; } Passe p = x.alfa == MaterialGlb::MISTURA ? Passe::MISTURA : x.alfa == MaterialGlb::RECORTE ? Passe::RECORTE : Passe::OPACO;
        if (pista) { const std::string &n = nome; if (n == "asphalt" && (!troca.empty() || arq.find("ims") == std::string::npos) || n == "asphalt2" || (n == "apron" && arq.find("ims") == std::string::npos) || n == "asf_escuro" || n == "concreto_rua") { r.tipo = 1; r.corte = n == "asphalt" && arq.find("taruma") != std::string::npos; r.tex = -1; } else if (n == "grass" || n == "earth" || n == "dirtroad") { r.tipo = 2; r.corte = n == "earth"; r.tex = -1; } if (n == "agua") { r.aspero = .08f; r.cor[0] = .02f; r.cor[1] = .06f; r.cor[2] = .07f; r.metal = 0; r.verniz = 1; } if (n == "fence" || n == "copa" || n == "leaf") p = Passe::RECORTE; }
        else if (nome == "livery" || nome == "paint" || nome == "accent") { r.verniz = 1; r.aspero = .42f; }
        mats.push_back(r); passe.push_back(p); nomes.resize(mats.size()); nomes.back() = nome;
    }
    for (const auto &l : g.malhas) { std::vector<Malha> q; for (const Parte &p : l) q.push_back(poe(p, b + p.material)); m->malhas.push_back(std::move(q)); }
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
bool Cena::arvores_reais(const std::string &pasta, const std::string &lugares) {
    // porte medido na pista -> plantas do mesmo porte
    static const char *N[6][2] = {{"euc_a", "euc_d"}, {"euc_b", "euc_c"}, {"pinus", "pinus_b"}, {"copa_a", "euc_b"}, {"copa_b", "copa_a"}, {"arbusto", "arbusto"}}; static const char *F[5] = {"_cor.png", "_nor.png", "_icor.png", "_inor.png", "_casca.png"}; std::map<std::string, Planta> feita;
    for (auto &l : N) for (const char *n : l) { if (GetFileAttributesA((pasta + "/" + n + ".arv").c_str()) == INVALID_FILE_ATTRIBUTES) return false; for (const char *f : F) if (GetFileAttributesA((pasta + "/" + n + f).c_str()) == INVALID_FILE_ATTRIBUTES) return false; }
    for (auto &l : N) for (const char *n : l) if (!feita.count(n)) {
        const auto d = le_arquivo(pasta + "/" + n + ".arv"); size_t o = 12; float cab[2]; if (d.size() < 28 || std::memcmp(d.data(), "ARV1", 4)) throw std::runtime_error(std::string("arvore invalida: ") + n); std::memcpy(cab, &d[4], 8); const std::string b = pasta + "/" + n; const int m0 = (int)mats.size();
        auto mat = [&](int tex, int nor, int tipo, Passe p) { Material m{{1, 1, 1, 1}, 0, tipo ? .62f : .9f, 0, 0, {0, 0, 0}, tex, tipo, nor, {}}; mats.push_back(m); passe.push_back(p); nomes.resize(mats.size()); };
        mat(gpu.textura_grande(b + "_casca.png", 1), -1, 0, Passe::OPACO); mat(gpu.textura_grande(b + "_cor.png", 2), gpu.textura_grande(b + "_nor.png", 3), 5, Passe::RECORTE); mat(gpu.textura_grande(b + "_icor.png", 2), gpu.textura_grande(b + "_inor.png", 3), 4, Passe::RECORTE); Planta &p = feita[n];
        for (int k = 0; k < 2; k++) { uint32_t c[2]; if (o + 8 > d.size()) throw std::runtime_error("arvore cortada"); std::memcpy(c, &d[o], 8); o += 8; const size_t bv = (size_t)c[0] * sizeof(Vertice), bi = (size_t)c[1] * 4; if (o + bv + bi > d.size()) throw std::runtime_error("arvore cortada"); Parte q; q.v.resize(c[0]); q.i.resize(c[1]); std::memcpy(q.v.data(), &d[o], bv); std::memcpy(q.i.data(), &d[o + bv], bi); o += bv + bi; for (uint32_t i : q.i) if (i >= c[0]) throw std::runtime_error("arvore com indice errado"); p.nivel[0].push_back(poe(q, m0 + k)); }
        const float L = cab[1]; Parte q; q.v = {{{-L / 2, 0, 0}, {0, 0, 1}, 0, 1}, {{L / 2, 0, 0}, {0, 0, 1}, 1, 1}, {{L / 2, L, 0}, {0, 0, 1}, 1, 0}, {{-L / 2, L, 0}, {0, 0, 1}, 0, 0}}; q.i = {0, 1, 2, 0, 2, 3}; p.nivel[1] = {poe(q, m0 + 2)}; p.nivel[2] = p.nivel[1]; p.troca[0] = 25 + cab[0] * 4.2f; p.troca[1] = 1e9f; p.raio = L / 2; p.alto = L;
    }
    const auto d = le_arquivo(lugares); std::vector<float> f(d.size() / 4); std::memcpy(f.data(), d.data(), f.size() * 4); const size_t b0 = plantas.size(); for (auto &l : N) for (const char *n : l) plantas.push_back(feita[n]);
    for (size_t i = 0; i + 5 < f.size(); i += 6) { const int e = (int)f[i + 5]; if (e < 0 || e > 5) continue; M4 m = M4::gira({0, 1, 0}, f[i + 3]); for (int a = 0; a < 3; a++) for (int c = 0; c < 3; c++) m.m[a][c] *= f[i + 4]; m.m[3][0] = f[i]; m.m[3][1] = f[i + 1]; m.m[3][2] = f[i + 2]; plantas[b0 + e * 2 + (i / 6 * 7 / 3) % 2].lugar.push_back(m); }
    return true;
}
Modelo *Cena::copia(const Modelo &o, const std::map<std::string, std::function<void(Material &)>> &muda) {
    auto m = std::make_unique<Modelo>(o); std::map<int, int> novo; auto troca = [&](std::vector<std::vector<Malha>> &l) { for (auto &a : l) for (Malha &p : a) { auto q = muda.find(nomes[p.mat]); if (q == muda.end()) continue; auto it = novo.find(p.mat); if (it == novo.end()) { Material x = mats[p.mat]; q->second(x); mats.push_back(x); passe.push_back(passe[p.mat]); nomes.push_back(nomes[p.mat]); it = novo.emplace(p.mat, (int)mats.size() - 1).first; } p.mat = it->second; } };
    troca(m->malhas); troca(m->leves); modelos.push_back(std::move(m)); return modelos.back().get();
}
std::vector<Parte> Cena::solta(const Modelo &m, const std::vector<int> &ns, const std::vector<M4> &w) {      // uma parte por material, ja no lugar
    std::map<int, Parte> r; for (int k : ns) for (const Malha &p : m.malhas[m.nos[k].malha]) { Parte &q = r[p.mat]; q.material = p.mat; std::map<uint32_t, uint32_t> v; for (uint32_t i = 0; i < p.n; i++) { const uint32_t a = i_[p.ini + i]; auto it = v.find(a); if (it == v.end()) { Vertice x = v_[p.base + a]; const F3 n = x.n; x.p = w[k].ponto(x.p); x.n = unit(w[k].linha(0) * n.x + w[k].linha(1) * n.y + w[k].linha(2) * n.z); it = v.emplace(a, (uint32_t)q.v.size()).first; q.v.push_back(x); } q.i.push_back(it->second); } }
    std::vector<Parte> s; for (auto &x : r) s.push_back(std::move(x.second)); return s;
}
void Cena::junta(Modelo &m, const std::vector<std::string> &moveis, float casa) {
    const M4 guarda = m.raiz; m.raiz = M4(); const auto w = m.mundo(); m.raiz = guarda; std::vector<char> mexe(m.nos.size(), 0); for (size_t i = 0; i < m.nos.size(); i++) for (int k = (int)i, f = 0; k >= 0 && f < 64; k = m.nos[k].pai, f++) for (const auto &n : moveis) if (m.nos[k].nome == n) mexe[i] = 1;
    std::vector<int> fixo; std::map<int, std::vector<int>> roda; for (size_t i = 0; i < m.nos.size(); i++) if (m.nos[i].malha >= 0) { if (!mexe[i]) { fixo.push_back((int)i); continue; } int k = (int)i; while (std::find(moveis.begin(), moveis.end(), m.nos[k].nome) == moveis.end()) k = m.nos[k].pai; roda[k].push_back((int)i); }
    Modelo n; auto no = [&](const std::string &nome, const std::vector<int> &l, const M4 &base, bool local) { std::vector<M4> u(w); if (local) for (int k : l) u[k] = w[k] * base.rigida_inv(); std::vector<Malha> q; for (const Parte &p : solta(m, l, u)) q.push_back(poe(p, p.material)); NoGlb x; x.nome = nome; x.malha = (int)n.malhas.size(); if (local) x.local = base; n.malhas.push_back(q); n.nos.push_back(x); };
    no("corpo", fixo, M4(), false); for (auto &x : roda) no(m.nos[x.first].nome, x.second, w[x.first], true); m.nos = n.nos; m.malhas = n.malhas; m.some.assign(m.nos.size(), 0); if (casa > 0) leve(m, casa);
}
void Cena::leve(Modelo &m, float casa) {                 // junta pontos vizinhos numa casa so
    m.leves.clear(); for (const auto &l : m.malhas) { std::vector<Malha> q; for (const Malha &p : l) { Parte s; std::map<std::array<int, 5>, uint32_t> c; std::vector<uint32_t> id; id.reserve(p.n); for (uint32_t i = 0; i < p.n; i++) { const Vertice &x = v_[p.base + i_[p.ini + i]]; const int nd = std::fabs(x.n.x) > std::fabs(x.n.y) ? std::fabs(x.n.x) > std::fabs(x.n.z) ? x.n.x > 0 : 2 + (x.n.z > 0) : std::fabs(x.n.y) > std::fabs(x.n.z) ? 4 + (x.n.y > 0) : 2 + (x.n.z > 0); const std::array<int, 5> k{(int)std::floor(x.p.x / casa), (int)std::floor(x.p.y / casa), (int)std::floor(x.p.z / casa), nd, (int)std::floor(x.u * 4) * 64 + (int)std::floor(x.v * 4)}; auto it = c.find(k); if (it == c.end()) { it = c.emplace(k, (uint32_t)s.v.size()).first; s.v.push_back(x); } id.push_back(it->second); }
            for (size_t i = 0; i + 2 < id.size(); i += 3) if (id[i] != id[i + 1] && id[i + 1] != id[i + 2] && id[i] != id[i + 2]) s.i.insert(s.i.end(), {id[i], id[i + 1], id[i + 2]}); if (!s.i.empty()) q.push_back(poe(s, p.mat)); } m.leves.push_back(q); }
}
void Cena::fecha() { nomes.resize(mats.size());  nv = (uint32_t)v_.size(); ni = (uint32_t)i_.size(); vert = gpu.estatico(v_.data(), v_.size() * sizeof(Vertice)); ind = gpu.estatico(i_.data(), i_.size() * 4); mat = gpu.estatico(mats.data(), mats.size() * sizeof(Material)); v_ = {}; i_ = {}; }
