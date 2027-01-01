#include "cena.h"
#include "pneu_radial.h"
#include "reduz.h"
#include <algorithm>
#include <array>
#include <cstring>
#include <atomic>
#include <set>
#include <thread>
#include <unordered_map>
void Modelo::mundo(std::vector<M4> &r) const {
    static thread_local std::vector<char> ok; r.resize(nos.size()); ok.assign(nos.size(), 0);
    auto f = [&](auto &&eu, int i, int fundo) -> void { if (ok[i]) return; if (fundo > 64) throw std::runtime_error("hierarquia em ciclo"); const int p = nos[i].pai; if (p >= 0) eu(eu, p, fundo + 1); r[i] = nos[i].local * (p >= 0 ? r[p] : raiz); ok[i] = 1; };
    for (size_t i = 0; i < nos.size(); i++) f(f, (int)i, 0);
}
Malha Cena::poe(const Parte &p, int m) {
    Malha r{(uint32_t)i_.size(), (uint32_t)p.i.size(), (int32_t)v_.size(), m, {1e9f, 1e9f, 1e9f}, {-1e9f, -1e9f, -1e9f}};
    for (const Vertice &x : p.v) { r.mi = {std::min(r.mi.x, x.p.x), std::min(r.mi.y, x.p.y), std::min(r.mi.z, x.p.z)}; r.ma = {std::max(r.ma.x, x.p.x), std::max(r.ma.y, x.p.y), std::max(r.ma.z, x.p.z)}; }
    v_.insert(v_.end(), p.v.begin(), p.v.end()); i_.insert(i_.end(), p.i.begin(), p.i.end()); return r;
}
// troca: textura do jogo no lugar da que veio no modelo, pelo nome do material
Modelo *Cena::modelo(const std::string &arq, bool pista, const std::map<std::string, int> &troca, const std::map<std::string, int> &medidas) {      // medidas: mapa do laser por material (Indianapolis)
    Glb g = Glb::le(arq, !medidas.empty()); if (!pista && ajusta_carro) ajusta_carro(g); auto m = std::make_unique<Modelo>(); if (!pista) { for (const char *q : {"ir18", "minelli", "techspeed"}) m->aberto |= arq.find(q) != std::string::npos; m->dianteiro = arq.find("turismo_") != std::string::npos; const size_t a_ = arq.find_last_of("/\\") + 1; m->onde = lugar_placa(arq.substr(a_, arq.rfind('.') - a_)); } const int b = (int)mats.size(); std::vector<int> t; for (const Imagem &i : g.imagens) t.push_back(gpu.textura(i, true));
    for (const MaterialGlb &x : g.mats) {
        std::string nome = x.nome; if (nome.size() > 4 && nome[nome.size() - 4] == '.') nome.resize(nome.size() - 4); Material r{}; std::memcpy(r.cor, x.cor, 16); r.metal = x.metal; r.aspero = x.aspero; r.verniz = x.verniz; std::memcpy(r.brilho, x.brilho, 12); r.tex = x.imagem >= 0 ? t[x.imagem] : -1; r.normal = -1; if (auto q = troca.find(nome); q != troca.end()) { r.tex = q->second; r.cor[0] = r.cor[1] = r.cor[2] = 1; } Passe p = x.alfa == MaterialGlb::MISTURA ? Passe::MISTURA : x.alfa == MaterialGlb::RECORTE ? Passe::RECORTE : Passe::OPACO;
        if (pista) { const std::string &n = nome; if (n == "asphalt" && (!troca.empty() || arq.find("ims") == std::string::npos) || n == "asphalt2" || (n == "apron" && arq.find("ims") == std::string::npos) || n == "asf_escuro" || n == "concreto_rua") { r.tipo = 1; r.sobra[0] = n == "asphalt" ? 2.f : 0.f;      /* pista: a agua vem do mapa do piso, com o trilho; o resto usa a media */
            r.corte = n == "asphalt" && arq.find("taruma") != std::string::npos; r.tex = -1; if (arq.find("guapore") != std::string::npos) r.sobra[0] += 1; if (arq.find("santacruz") != std::string::npos) r.sobra[0] += 4;      /* santacruz: asfalto novo de 2025, sem trinca nem remendo; guapore: asfalto velho e continuo, sem os remendos genericos */ } else if (n == "grass" || n == "earth" || n == "dirtroad") { r.tipo = 2; r.corte = n == "earth"; r.tex = -1; } if (n == "brita" || n == "gravel") { r.tipo = 18; r.tex = r.normal = -1; r.corte = 0; } if (n == "espelho" && arq.find("guapore") != std::string::npos) { r.brilho[0] = .013f; r.brilho[1] = .0088f; r.brilho[2] = .0042f; }      /* vidraca da torre: sala acesa, so se nota a noite */
            if (n == "agua") { r.aspero = .08f; r.cor[0] = .02f; r.cor[1] = .06f; r.cor[2] = .07f; r.metal = 0; r.verniz = 1; } if (n == "fence" || n == "fence_sol" || n == "copa" || n == "leaf") p = Passe::RECORTE; }
        if (!pista && nome == "disc") r.tipo = 17;      // disco de freio: brilho termico no shader
        if (pista && nome == "foto") r.tipo = 15; if (pista && nome == "agua") r.tipo = 16; if (pista && nome.rfind("zebra", 0) == 0) { r.tipo = 11; r.tex = -1; r.verniz = 0; }
        if (auto q = medidas.find(nome); q != medidas.end()) { r.tipo = nome == "ortho" ? 8 : nome == "faixa" ? 9 : 10; r.normal = q->second; if (r.tipo != 8) r.tex = -1; }
        if (pista) {} else if (nome == "display") { r.tipo = 6; r.tex = -1; r.sobra[0] = 1; } else if (nome == "espelho") { r.tipo = 7; r.tex = -1; r.verniz = 0; } else if (nome == "livery" || nome == "paint" || nome == "accent") { r.verniz = 1; r.aspero = .42f; r.sobra[0] = arq.find("turismo_") != std::string::npos ? 0.f : 1.f; }      // sobra[0]: 1 fibra de vidro pintada, 2 carbono a vista, 5 fibra preta com carbono so na asa
        else if (nome.rfind("carbon", 0) == 0) { const auto tem = [&](const char *q) { return arq.find(q) != std::string::npos; }; const bool todo = tem("sigma") || tem("ir18"), asa = tem("mc40") || tem("mrx");      // quais usam carbono so na asa: ESTIMADO, falta o Raphael confirmar
            r.verniz = todo ? .85f : .45f; r.aspero = std::min(r.aspero, .5f); if (r.tex < 0) r.sobra[0] = todo ? 2.f : asa ? 5.f : 1.f; }
        mats.push_back(r); passe.push_back(p); nomes.resize(mats.size()); nomes.back() = nome;
    }
    const float FATIAS = 40;      // paisagem de varios km em pedacos de 90 m dava 10 mil desenhos por quadro
    for (const auto &l : g.malhas) { std::vector<Malha> q; for (const Parte &p : l) if (pista && p.i.size() > 9000) { F3 lo{1e9f, 0, 1e9f}, hi{-1e9f, 0, -1e9f}; for (const Vertice &v : p.v) { lo.x = std::min(lo.x, v.p.x); lo.z = std::min(lo.z, v.p.z); hi.x = std::max(hi.x, v.p.x); hi.z = std::max(hi.z, v.p.z); } fatia(p, b + p.material, std::max(hi.x - lo.x, hi.z - lo.z) > 4000 ? std::max(hi.x - lo.x, hi.z - lo.z) / FATIAS : 90.f, q); } else q.push_back(poe(p, b + p.material)); m->malhas.push_back(std::move(q)); }
    if (!pista) for (const NoGlb &x : g.nos) { if (x.malha < 0) continue; const bool vidro = x.nome.rfind("mirror_glass", 0) == 0, led = x.nome == "wheel_leds" || x.nome == "cockpit_leds"; auto &l = m->malhas[x.malha];
        for (size_t k = 0; k < l.size(); k++) { if (vidro || (led && mats[l[k].mat].tipo == 6)) { Material q = mats[l[k].mat]; if (vidro) { q = Material{}; q.tipo = 7; q.tex = q.normal = -1; q.aspero = .08f; } else q.sobra[0] = 2.2f; const std::string nm = vidro ? "espelho" : "display"; mats.push_back(q); passe.push_back(Passe::OPACO); nomes.push_back(nm); l[k].mat = (int)mats.size() - 1; }
            Material &q = mats[l[k].mat]; if (q.tipo != 7) continue; q.cor[0] = q.cor[2] = 1e9f; q.cor[1] = q.cor[3] = -1e9f; for (const Vertice &v : g.malhas[x.malha][k].v) { const float a = std::fabs(v.p.x); q.cor[0] = std::min(q.cor[0], a); q.cor[1] = std::max(q.cor[1], a); q.cor[2] = std::min(q.cor[2], v.p.y); q.cor[3] = std::max(q.cor[3], v.p.y); } } }      // espelho: de onde a onde vai o vidro, para os dois lados
    m->nos = std::move(g.nos); m->some.assign(m->nos.size(), 0); modelos.push_back(std::move(m)); return modelos.back().get();
}
void Cena::fatia(const Parte &p, int mat, float L, std::vector<Malha> &s) {
    std::map<std::pair<int, int>, std::vector<uint32_t>> g; for (size_t i = 0; i + 2 < p.i.size(); i += 3) { const F3 c = (p.v[p.i[i]].p + p.v[p.i[i + 1]].p + p.v[p.i[i + 2]].p) * (1 / 3.f); auto &q = g[{(int)std::floor(c.x / L), (int)std::floor(c.z / L)}]; q.insert(q.end(), {p.i[i], p.i[i + 1], p.i[i + 2]}); }
    // pedaco com poucos triangulos custa um desenho inteiro: quatro vizinhos viram um enquanto a soma for pequena
    std::vector<std::vector<uint32_t>> pronto; for (int nv = 0; nv < 4 && g.size() > 1; nv++) { std::map<std::pair<int, int>, std::vector<uint32_t>> h; std::map<std::pair<int, int>, size_t> soma; auto pai = [](const std::pair<int, int> &k) { return std::make_pair(k.first >> 1, k.second >> 1); }; for (auto &x : g) soma[pai(x.first)] += x.second.size(); for (auto &x : g) if (soma[pai(x.first)] <= 3 * 1200) { auto &q = h[pai(x.first)]; q.insert(q.end(), x.second.begin(), x.second.end()); } else pronto.push_back(std::move(x.second)); g = std::move(h); } for (auto &x : g) pronto.push_back(std::move(x.second));
    std::vector<uint32_t> novo(p.v.size(), UINT32_MAX); for (auto &x : pronto) { Parte q; q.i.reserve(x.size()); std::vector<uint32_t> usa; for (uint32_t i : x) { if (novo[i] == UINT32_MAX) { novo[i] = (uint32_t)q.v.size(); q.v.push_back(p.v[i]); usa.push_back(i); } q.i.push_back(novo[i]); } for (uint32_t i : usa) novo[i] = UINT32_MAX; ordena(q); s.push_back(poe(q, mat)); }
}
// Copia guardada ao lado do modelo, como as texturas: so vale se a malha de entrada e as tolerancias forem as mesmas
static uint64_t soma_de(const std::vector<Parte> &p, const std::vector<Tolerancia> &t) { uint64_t h = 1469598103934665603ull ^ 1; auto mais = [&](const void *d, size_t n) { const uint8_t *b = (const uint8_t *)d; for (size_t i = 0; i < n; i += 4) { uint32_t x; std::memcpy(&x, b + i, 4); h = (h ^ x) * 1099511628211ull; h ^= h >> 29; } }; for (size_t k = 0; k < p.size(); k++) { mais(&t[k], sizeof t[k]); mais(p[k].v.data(), p[k].v.size() * sizeof(Vertice)); mais(p[k].i.data(), p[k].i.size() * 4); } return h; }
static bool le_malha(const std::string &a, uint64_t soma, std::vector<Parte> &p) {
    if (GetFileAttributesA(a.c_str()) == INVALID_FILE_ATTRIBUTES) return false; const auto d = le_arquivo(a); size_t o = 12; uint64_t s; uint32_t n; if (d.size() < o) return false; std::memcpy(&s, d.data(), 8); std::memcpy(&n, &d[8], 4); if (s != soma || n != p.size()) return false; std::vector<Parte> r(n);
    for (size_t k = 0; k < n; k++) { uint32_t c[2]; if (o + 8 > d.size()) return false; std::memcpy(c, &d[o], 8); o += 8; const size_t bv = (size_t)c[0] * sizeof(Vertice), bi = (size_t)c[1] * 4; if (o + bv + bi > d.size()) return false; r[k].material = p[k].material; r[k].v.resize(c[0]); r[k].i.resize(c[1]); if (bv) std::memcpy(r[k].v.data(), &d[o], bv); if (bi) std::memcpy(r[k].i.data(), &d[o + bv], bi); o += bv + bi; for (uint32_t i : r[k].i) if (i >= c[0]) return false; }
    p = std::move(r); return true;
}
static void guarda_malha(const std::string &a, uint64_t soma, const std::vector<Parte> &p) {
    const std::string t = a + ".novo"; FILE *f = std::fopen(t.c_str(), "wb"); if (!f) return; const uint32_t n = (uint32_t)p.size(); bool ok = std::fwrite(&soma, 8, 1, f) == 1 && std::fwrite(&n, 4, 1, f) == 1; for (const Parte &q : p) { const uint32_t c[2] = {(uint32_t)q.v.size(), (uint32_t)q.i.size()}; ok = ok && std::fwrite(c, 8, 1, f) == 1 && std::fwrite(q.v.data(), sizeof(Vertice), c[0], f) == c[0] && std::fwrite(q.i.data(), 4, c[1], f) == c[1]; }
    ok = !std::fclose(f) && ok; if (!ok || !MoveFileExA(t.c_str(), a.c_str(), MOVEFILE_REPLACE_EXISTING)) std::remove(t.c_str());
}
// Pintura com verniz reflete como espelho: a normal pode desviar menos (0,006 rad no nosso carro), senao o reflexo ondula
// Cada malha reduzida em paralelo; troca: a malha antiga era a ultima coisa da cena e da lugar a nova
std::vector<std::vector<Malha>> Cena::menor(const std::string &g, const std::vector<std::vector<Malha>> &de, const Reducao &r, bool troca) {
    std::vector<Parte> p; std::vector<Tolerancia> t; uint32_t i0 = UINT32_MAX; int32_t v0 = INT32_MAX; for (const auto &l : de) for (const Malha &x : l) {
        Parte q; q.material = x.mat; q.i.assign(i_.begin() + x.ini, i_.begin() + x.ini + x.n); uint32_t n = 0; for (uint32_t k : q.i) n = std::max(n, k + 1); q.v.assign(v_.begin() + x.base, v_.begin() + x.base + n); i0 = std::min(i0, x.ini); v0 = std::min(v0, x.base); const int tx = mats[x.mat].tex; p.push_back(std::move(q)); t.push_back({r.erro, mats[x.mat].verniz > 0 ? std::min(r.giro, r.erro * 30) : r.giro, mats[x.mat].tipo == 6 || mats[x.mat].tipo == 7 ? 0.f : tx >= 0 ? r.pontos / std::max(1, gpu.lado(tx)) : 1e9f}); }
    const uint64_t soma = soma_de(p, t); if (!le_malha(g, soma, p)) {
    std::atomic<size_t> vez{0}; std::vector<std::thread> f; for (unsigned k = 0; k < std::clamp(std::thread::hardware_concurrency(), 1u, 8u); k++) f.emplace_back([&] { for (size_t k; (k = vez++) < p.size();) { p[k] = reduz(p[k], t[k]); ordena(p[k]); } }); for (auto &x : f) x.join(); guarda_malha(g, soma, p); }
    if (troca && !p.empty()) { i_.resize(i0); v_.resize(v0); } std::vector<std::vector<Malha>> s; size_t k = 0; for (const auto &l : de) { std::vector<Malha> q; for (size_t j = 0; j < l.size(); j++, k++) if (!p[k].i.empty()) q.push_back(poe(p[k], p[k].material)); s.push_back(std::move(q)); } return s;
}
void Cena::enxuga(Modelo &m, const Reducao &r, const std::string &guarda) { m.malhas = menor(guarda + ".0.malha", m.malhas, r, true); }
void Cena::niveis(Modelo &m, std::initializer_list<Reducao> rs, const std::string &guarda) { int nv = 0; for (const Reducao &r : rs) { m.leves[nv] = menor(guarda + "." + std::to_string(nv + 1) + ".malha", nv ? m.leves[nv - 1] : m.malhas, r, false); if (++nv == 3) break; } }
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
        const float L = cab[1]; Parte q; q.v = {{{-L / 2, 0, 0}, {0, 0, 1}, 0, 1}, {{L / 2, 0, 0}, {0, 0, 1}, 1, 1}, {{L / 2, L, 0}, {0, 0, 1}, 1, 0}, {{-L / 2, L, 0}, {0, 0, 1}, 0, 0}}; q.i = {0, 1, 2, 0, 2, 3}; p.nivel[1] = {poe(q, m0 + 2)}; p.nivel[2] = p.nivel[1]; p.troca[0] = 25 + cab[0] * 4.2f; p.troca[1] = 1e9f; for (int k = 0; k < 3; k++) { mats[m0 + k].sobra[0] = p.troca[0]; mats[m0 + k].sobra[1] = k < 2 ? 1.f : -1.f; } p.raio = L / 2; p.alto = L;
    }
    const auto d = le_arquivo(lugares); std::vector<float> f(d.size() / 4); std::memcpy(f.data(), d.data(), f.size() * 4); const size_t b0 = plantas.size(); for (auto &l : N) for (const char *n : l) plantas.push_back(feita[n]);
    for (size_t i = 0; i + 5 < f.size(); i += 6) { const int e = (int)f[i + 5]; if (e < 0 || e > 5) continue; M4 m = M4::gira({0, 1, 0}, f[i + 3]); for (int a = 0; a < 3; a++) for (int c = 0; c < 3; c++) m.m[a][c] *= f[i + 4]; m.m[3][0] = f[i]; m.m[3][1] = f[i + 1]; m.m[3][2] = f[i + 2]; plantas[b0 + e * 2 + (i / 6 * 7 / 3) % 2].lugar.push_back(m); }
    return true;
}
void Cena::pneus(Modelo &m, bool com_radial) {
    int liso = -1, rad = -1; for (const char *nome : {"wheel_FL", "wheel_FR", "wheel_RL", "wheel_RR"}) {
        const int no = m.no(nome); if (no < 0 || m.nos[no].malha < 0) continue; const int k = m.nos[no].malha; auto borracha = [&](const Malha &p) { return p.mat < (int)nomes.size() && nomes[p.mat] == "rubber"; };
        PneuRadial q{0, 0, 1e9f, m.nos[no].local.linha(3).x > 0 ? -1.f : 1.f, {}}; int mat = -1; for (const Malha &p : m.malhas[k]) if (borracha(p)) { mat = p.mat; for (uint32_t i = 0; i < p.n; i++) { const F3 v = v_[p.base + i_[p.ini + i]].p; const float r = std::hypot(v.y, v.z); q.R = std::max(q.R, r); q.aro = std::min(q.aro, r); q.h = std::max(q.h, std::fabs(v.x)); } } if (mat < 0) continue; m.meia[no] = q.h * .90f;
        if (rad < 0) for (int tipo : {20, 19}) { Material x = mats[mat]; x.tipo = tipo; if (tipo == 19) { x.tex = x.normal = -1; x.cor[0] = x.cor[1] = x.cor[2] = .026f; x.cor[3] = 1; x.aspero = .86f; x.verniz = 0; } nomes.resize(mats.size()); mats.push_back(x); passe.push_back(Passe::OPACO); nomes.push_back(tipo == 19 ? "radial" : "rubber"); (tipo == 19 ? rad : liso) = (int)mats.size() - 1; }
        if (!com_radial) { for (Malha &p : m.malhas[k]) if (borracha(p)) p.mat = liso; for (auto &l : m.leves) if (k < (int)l.size()) for (Malha &p : l[k]) if (borracha(p)) p.mat = liso; continue; }
        const Malha perto = poe(q.perto(), rad), medio = poe(q.longe(40), rad), longe = poe(q.longe(20), rad); auto troca = [&](std::vector<std::vector<Malha>> &l, const Malha &novo) { if (k >= (int)l.size()) return; for (Malha &p : l[k]) if (borracha(p)) p.mat = liso; l[k].push_back(novo); };
        troca(m.malhas, perto); for (int n = 0; n < 3; n++) troca(m.leves[n], n ? longe : medio);
    }
}
Modelo *Cena::copia(const Modelo &o, const std::map<std::string, std::function<void(Material &)>> &muda) {
    auto m = std::make_unique<Modelo>(o); std::map<int, int> novo; auto troca = [&](std::vector<std::vector<Malha>> &l) { for (auto &a : l) for (Malha &p : a) { auto q = muda.find(nomes[p.mat]); if (q == muda.end()) continue; auto it = novo.find(p.mat); if (it == novo.end()) { Material x = mats[p.mat]; q->second(x); mats.push_back(x); passe.push_back(passe[p.mat]); nomes.push_back(nomes[p.mat]); it = novo.emplace(p.mat, (int)mats.size() - 1).first; } p.mat = it->second; } };
    troca(m->malhas); for (auto &l : m->leves) troca(l); modelos.push_back(std::move(m)); return modelos.back().get();
}
std::vector<Parte> Cena::solta(const Modelo &m, const std::vector<int> &ns, const std::vector<M4> &w) {      // uma parte por material, ja no lugar
    std::map<int, Parte> r; for (int k : ns) for (const Malha &p : m.malhas[m.nos[k].malha]) { Parte &q = r[p.mat]; q.material = p.mat; std::map<uint32_t, uint32_t> v; for (uint32_t i = 0; i < p.n; i++) { const uint32_t a = i_[p.ini + i]; auto it = v.find(a); if (it == v.end()) { Vertice x = v_[p.base + a]; const F3 n = x.n; x.p = w[k].ponto(x.p); x.n = unit(w[k].linha(0) * n.x + w[k].linha(1) * n.y + w[k].linha(2) * n.z); it = v.emplace(a, (uint32_t)q.v.size()).first; q.v.push_back(x); } q.i.push_back(it->second); } }
    std::vector<Parte> s; for (auto &x : r) s.push_back(std::move(x.second)); return s;
}
void Cena::junta(Modelo &m, const std::vector<std::string> &moveis) {
    const M4 guarda = m.raiz; m.raiz = M4(); const auto w = m.mundo(); m.raiz = guarda; std::vector<char> mexe(m.nos.size(), 0); for (size_t i = 0; i < m.nos.size(); i++) for (int k = (int)i, f = 0; k >= 0 && f < 64; k = m.nos[k].pai, f++) for (const auto &n : moveis) if (m.nos[k].nome == n) mexe[i] = 1;
    std::vector<int> fixo; std::map<int, std::vector<int>> roda; for (size_t i = 0; i < m.nos.size(); i++) if (m.nos[i].malha >= 0) { if (!mexe[i]) { fixo.push_back((int)i); continue; } int k = (int)i; while (std::find(moveis.begin(), moveis.end(), m.nos[k].nome) == moveis.end()) k = m.nos[k].pai; roda[k].push_back((int)i); }
    Modelo n; auto no = [&](const std::string &nome, const std::vector<int> &l, const M4 &base, bool local) { std::vector<M4> u(w); if (local) for (int k : l) u[k] = w[k] * base.rigida_inv(); std::vector<Malha> q; auto ps = solta(m, l, u); for (Parte &p : ps) { ordena(p); q.push_back(poe(p, p.material)); } NoGlb x; x.nome = nome; x.malha = (int)n.malhas.size(); if (local) x.local = base; n.malhas.push_back(q); n.nos.push_back(x); };
    no("corpo", fixo, M4(), false); for (auto &x : roda) no(m.nos[x.first].nome, x.second, w[x.first], true); m.nos = n.nos; m.malhas = n.malhas; m.some.assign(m.nos.size(), 0);
}
void Cena::leve(Modelo &m, std::initializer_list<float> casas, int nv) {      // cada nivel sai do anterior
    struct Casa { int k[5]; bool operator==(const Casa &o) const { return !std::memcmp(k, o.k, sizeof k); } }; struct Mistura { size_t operator()(const Casa &c) const { uint64_t h = 1469598103934665603ull; for (int x : c.k) h = (h ^ (uint32_t)x) * 1099511628211ull; return (size_t)(h ^ h >> 29); } };
    for (float casa : casas) { const auto &de = nv ? m.leves[nv - 1] : m.malhas; std::vector<std::vector<Malha>> saida; for (const auto &l : de) { std::vector<Malha> q; for (const Malha &p : l) { const std::string &no = p.mat < (int)nomes.size() ? nomes[p.mat] : std::string(); const bool pintura = no == "paint" || no == "livery" || no == "accent" || no == "pneu"; Parte s; std::set<std::array<uint32_t, 3>> ja; std::unordered_map<Casa, uint32_t, Mistura> c; c.reserve(p.n / 4); std::vector<uint32_t> id; id.reserve(p.n);
            for (uint32_t i = 0; i < p.n; i++) { const Vertice &x = v_[p.base + i_[p.ini + i]]; const float ax = std::fabs(x.n.x), ay = std::fabs(x.n.y), az = std::fabs(x.n.z); const int nd = ax > ay && ax > az ? x.n.x > 0 : ay > az ? 4 + (x.n.y > 0) : 2 + (x.n.z > 0); const Casa k{{(int)std::floor(x.p.x / casa), (int)std::floor(x.p.y / casa), (int)std::floor(x.p.z / casa), nd, pintura ? (int)std::floor(x.u * 4) * 64 + (int)std::floor(x.v * 4) : 0}}; auto it = c.find(k); if (it == c.end()) { it = c.emplace(k, (uint32_t)s.v.size()).first; s.v.push_back(x); } id.push_back(it->second); }
            for (size_t i = 0; i + 2 < id.size(); i += 3) { const uint32_t a = id[i], b = id[i + 1], e = id[i + 2]; if (a == b || b == e || a == e) continue; const F3 n = cross(s.v[b].p - s.v[a].p, s.v[e].p - s.v[a].p); if (dot(n, n) < 1e-16f) continue; std::array<uint32_t, 3> o{a, b, e}; std::sort(o.begin(), o.end()); if (!ja.insert(o).second) continue; s.i.insert(s.i.end(), {a, b, e}); } if (!s.i.empty()) { ordena(s); q.push_back(poe(s, p.mat)); } } saida.push_back(q); } m.leves[nv++] = saida; if (nv == 3) break; }
}
// Sombra de coisa opaca nao usa material: as partes de cada peca viram uma lista de indices so, com os mesmos pontos. Vale para peca de ate 12 m; a pista segue em pedacos
void Cena::sombras() {
    std::map<std::vector<uint32_t>, Malha> feitas; for (auto &m : modelos) { if (!m->sombra || m->chao) continue;
        for (int k = 0; k < 4; k++) { const auto &de = k ? m->leves[k - 1] : m->malhas; if (de.empty() || (!k && !m->leves[0].empty()) || (k == 1 && !m->leves[1].empty())) continue;      // niveis que a sombra nunca usa
            auto &s = m->sombras[k]; s = de; for (auto &l : s) {
                std::vector<Malha> fica; std::vector<uint32_t> chave; std::vector<Malha> une; F3 mi{1e9f, 1e9f, 1e9f}, ma{-1e9f, -1e9f, -1e9f};
                for (const Malha &p : l) { const int t = mats[p.mat].tipo; if (passe[p.mat] != Passe::OPACO || t == 4 || t == 13 || t == 14) { fica.push_back(p); continue; } une.push_back(p); chave.insert(chave.end(), {p.ini, p.n, (uint32_t)p.base}); mi = {std::min(mi.x, p.mi.x), std::min(mi.y, p.mi.y), std::min(mi.z, p.mi.z)}; ma = {std::max(ma.x, p.ma.x), std::max(ma.y, p.ma.y), std::max(ma.z, p.ma.z)}; }
                if (une.size() < 2 || std::max({ma.x - mi.x, ma.y - mi.y, ma.z - mi.z}) > 12) continue; auto it = feitas.find(chave);
                if (it == feitas.end()) { int32_t b = une[0].base; for (const Malha &p : une) b = std::min(b, p.base); Malha r{(uint32_t)i_.size(), 0, b, une[0].mat, mi, ma}; for (const Malha &p : une) for (uint32_t i = 0; i < p.n; i++) i_.push_back(i_[p.ini + i] + (uint32_t)(p.base - b)); r.n = (uint32_t)i_.size() - r.ini; it = feitas.emplace(chave, r).first; }
                fica.push_back(it->second); l = std::move(fica); } } }
}
void Cena::fecha() { nomes.resize(mats.size()); sombras(); nv = (uint32_t)v_.size(); ni = (uint32_t)i_.size(); vert = gpu.estatico(v_.data(), v_.size() * sizeof(Vertice)); ind = gpu.estatico(i_.data(), i_.size() * 4); mat = gpu.estatico(mats.data(), mats.size() * sizeof(Material)); v_ = {}; i_ = {}; }
