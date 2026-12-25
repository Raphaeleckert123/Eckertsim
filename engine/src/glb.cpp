#include "glb.h"
#include <cstdlib>
#include <cstring>
#include <thread>
std::vector<uint8_t> le_arquivo(const std::string &a) { FILE *f = std::fopen(a.c_str(), "rb"); if (!f) throw std::runtime_error("nao abriu " + a); std::fseek(f, 0, SEEK_END); std::vector<uint8_t> b(std::ftell(f)); std::fseek(f, 0, SEEK_SET); const size_t n = std::fread(b.data(), 1, b.size(), f); std::fclose(f); if (n != b.size()) throw std::runtime_error("leitura curta: " + a); return b; }
const Json &Json::operator[](const char *k) const { auto x = o.find(k); return x == o.end() ? vazio() : x->second; }
static void pula(const char *&p, const char *f) { while (p < f && (*p == ' ' || *p == '\n' || *p == '\r' || *p == '\t')) p++; }
std::string Json::texto(const char *&p, const char *f) { std::string s; for (p++; p < f && *p != '"'; p++) { if (*p == '\\' && p + 1 < f) { p++; if (*p == 'u') { s += '?'; p += 4; } else s += *p == 'n' ? '\n' : *p == 't' ? '\t' : *p; } else s += *p; } p++; return s; }
Json Json::valor(const char *&p, const char *f) {
    Json r; pula(p, f); if (p >= f) return r;
    if (*p == '{') { r.tipo = OBJ; for (p++;;) { pula(p, f); if (p >= f || *p == '}') { p++; break; } if (*p == ',') { p++; continue; } std::string k = texto(p, f); pula(p, f); p++; r.o[k] = valor(p, f); } }
    else if (*p == '[') { r.tipo = LISTA; for (p++;;) { pula(p, f); if (p >= f || *p == ']') { p++; break; } if (*p == ',') { p++; continue; } r.l.push_back(valor(p, f)); } }
    else if (*p == '"') { r.tipo = TEXTO; r.t = texto(p, f); }
    else if (*p == 't' || *p == 'f') { r.tipo = NUM; r.n = *p == 't'; while (p < f && *p >= 'a' && *p <= 'z') p++; }
    else if (*p == 'n') p += 4;
    else { char *e; r.tipo = NUM; r.n = std::strtod(p, &e); if (e == p) throw std::runtime_error("json invalido"); p = e; }
    return r;
}
Json Json::le(const char *p, const char *f) { return valor(p, f); }
int Glb::no(const std::string &n) const { for (size_t i = 0; i < nos.size(); i++) if (nos[i].nome == n) return (int)i; return -1; }
Glb Glb::le(const std::string &arq, bool medida) {
    const auto b = le_arquivo(arq); uint32_t nj; if (b.size() < 28 || std::memcmp(b.data(), "glTF", 4)) throw std::runtime_error("nao e glb: " + arq); std::memcpy(&nj, &b[12], 4); if (28 + (size_t)nj > b.size()) throw std::runtime_error("glb cortado: " + arq);
    const Json j = Json::le((const char *)&b[20], (const char *)&b[20] + nj); const uint8_t *bin = &b[28 + nj]; const size_t nb = b.size() - 28 - nj; Glb g;
    auto vista = [&](int v, size_t extra, size_t precisa) { const size_t o = (size_t)j["bufferViews"][v]["byteOffset"].num() + extra; if (o + precisa > nb) throw std::runtime_error("glb com posicao fora do arquivo: " + arq); return bin + o; };
    auto acesso = [&](int a, size_t elem, size_t &n, size_t &passo) { const Json &x = j["accessors"][a]; n = (size_t)x["count"].num(); const int v = x["bufferView"].i(); passo = (size_t)j["bufferViews"][v]["byteStride"].num((double)elem); return vista(v, (size_t)x["byteOffset"].num(), n ? (n - 1) * passo + elem : 0); };
    for (const Json &m : j["materials"].l) { MaterialGlb r; r.nome = m["name"].t; const Json &p = m["pbrMetallicRoughness"]; for (int k = 0; k < 4; k++) r.cor[k] = (float)p["baseColorFactor"][k].num(1); r.metal = (float)p["metallicFactor"].num(1); r.aspero = (float)p["roughnessFactor"].num(1);
        for (int k = 0; k < 3; k++) r.brilho[k] = (float)(m["emissiveFactor"][k].num() * m["extensions"]["KHR_materials_emissive_strength"]["emissiveStrength"].num(1));
        r.verniz = (float)m["extensions"]["KHR_materials_clearcoat"]["clearcoatFactor"].num(); const int t = p["baseColorTexture"]["index"].i(); if (t >= 0) r.imagem = j["textures"][t]["source"].i(); r.alfa = m["alphaMode"].t == "BLEND" ? MaterialGlb::MISTURA : m["alphaMode"].t == "MASK" ? MaterialGlb::RECORTE : MaterialGlb::OPACO; g.mats.push_back(r); }
    if (g.mats.empty()) g.mats.push_back({});
    for (const Json &m : j["meshes"].l) { std::vector<Parte> ps; for (const Json &p : m["primitives"].l) { Parte r; r.material = std::max(0, p["material"].i(0)); size_t n, s, c; const Json &a = p["attributes"];
            const uint8_t *q = acesso(a["POSITION"].i(), 12, n, s); r.v.resize(n); for (size_t k = 0; k < n; k++) std::memcpy(&r.v[k].p, q + k * s, 12);
            if (a["NORMAL"].ha()) { q = acesso(a["NORMAL"].i(), 12, c, s); for (size_t k = 0; k < std::min(n, c); k++) std::memcpy(&r.v[k].n, q + k * s, 12); }
            const char *uv = medida && a["TEXCOORD_1"].ha() && (g.mats[r.material].nome == "asphalt" || g.mats[r.material].nome == "faixa") ? "TEXCOORD_1" : "TEXCOORD_0"; if (a[uv].ha()) { q = acesso(a[uv].i(), 8, c, s); for (size_t k = 0; k < std::min(n, c); k++) std::memcpy(&r.v[k].u, q + k * s, 8); }
            else if (a["COLOR_0"].ha()) { q = acesso(a["COLOR_0"].i(), 8, c, s); for (size_t k = 0; k < std::min(n, c); k++) { uint16_t z; std::memcpy(&z, q + k * s, 2); r.v[k].u = z / 65535.f; } }      // publico: a cor do ponto diz a peca da roupa
            const int ia = p["indices"].i(); const int ct = j["accessors"][ia]["componentType"].i(); const size_t e = ct == 5125 ? 4 : ct == 5123 ? 2 : 1; q = acesso(ia, e, c, s); r.i.resize(c); for (size_t k = 0; k < c; k++) { uint32_t x = 0; std::memcpy(&x, q + k * s, e); if (x >= n) throw std::runtime_error("indice fora da malha: " + arq); r.i[k] = x; }
            ps.push_back(std::move(r)); } g.malhas.push_back(std::move(ps)); }
    for (const Json &x : j["nodes"].l) { NoGlb r; r.nome = x["name"].t; r.malha = x["mesh"].i(); if (x["matrix"].ha()) { for (int k = 0; k < 16; k++) r.local.m[k / 4][k % 4] = (float)x["matrix"][k].num(); }
        else { float q[4]; for (int k = 0; k < 4; k++) q[k] = (float)x["rotation"][k].num(k == 3); const float X = q[0], Y = q[1], Z = q[2], W = q[3]; F3 e; e.x = (float)x["scale"][0].num(1); e.y = (float)x["scale"][1].num(1); e.z = (float)x["scale"][2].num(1); F3 t{(float)x["translation"][0].num(), (float)x["translation"][1].num(), (float)x["translation"][2].num()};
            r.local = M4::de(F3{1 - 2 * (Y * Y + Z * Z), 2 * (X * Y + Z * W), 2 * (X * Z - Y * W)} * e.x, F3{2 * (X * Y - Z * W), 1 - 2 * (X * X + Z * Z), 2 * (Y * Z + X * W)} * e.y, F3{2 * (X * Z + Y * W), 2 * (Y * Z - X * W), 1 - 2 * (X * X + Y * Y)} * e.z, t); }
        g.nos.push_back(r); }
    for (size_t k = 0; k < g.nos.size(); k++) for (const Json &c : j["nodes"][k]["children"].l) if (c.i() >= 0 && c.i() < (int)g.nos.size()) g.nos[c.i()].pai = (int)k;
    for (const Json &m : j["images"].l) { const int v = m["bufferView"].i(); const size_t n = (size_t)j["bufferViews"][v]["byteLength"].num(); g.imagens.push_back(le_imagem(vista(v, 0, n), n)); }
    return g;
}
