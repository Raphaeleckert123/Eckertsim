// O que servidor e jogador combinam: versao, recados, clima e piso iguais para todos.
#pragma once
#include <type_traits>
#include "fiscal.h"
#include "race.h"
#include "udp.h"
#if __has_include("assinatura.h")
#include "assinatura.h"
#endif
#ifndef FISICA
#define FISICA "ensaio"
#endif
static constexpr const char *VERSAO_JOGO = "0.6.1-beta";      // versao do jogo online: a mesma da etiqueta publicada
namespace rede {
static constexpr int PROTOCOLO = 4, PORTA = 24680;
// Recados certos. Jogador: O oi, P pronto, G entrei na pista, F ficha, M mala, E encerrei. Servidor: N nao, S sala, L largada, Z fim, I piso. Soltos: e meu carro; t todos, p prova, c clima, i piso.
struct ModeloRede { const char *id; CarSpec (*faz)(); }; inline const ModeloRede *modelo(const std::string &id) { static const ModeloRede M[] = {{"ir18", [] { return CarSpec(); }}, {"ir18_short", short_spec}, {"ir18_road", road_spec}, {"mc40", mc40_spec}, {"mc40_2022", mc40_spec}, {"mrx", mrx_spec}, {"sigma", sigma_spec}, {"aldee_spyder", aldee_spyder_spec}, {"vettore", vettore_spec}, {"aldee118", aldee118_spec}}; for (auto &m : M) if (id == m.id) return &m; return nullptr; }
struct PistaRede { const char *id; int max; const char *carro; double lat; bool oval; }; inline const PistaRede *pista(const std::string &id) { static const PistaRede P[] = {{"taruma", 40, "mc40", -30, false}, {"stpete", 27, "ir18_road", 27.8, false}, {"longbeach", 27, "ir18_road", 33.8, false}, {"ims", 33, "ir18", 39.8, true}}; for (auto &p : P) if (id == p.id) return &p; return nullptr; }
inline uint64_t soma_arquivos(const std::string &base) {      // assinatura dos dados da pista
    uint64_t h = 14695981039346656037ull; for (const char *e : {".trk", ".box", "_box.trk"}) { if (FILE *f = std::fopen((base + e).c_str(), "rb")) { uint8_t b[65536]; size_t n; while ((n = std::fread(b, 1, sizeof b, f)) > 0) for (size_t i = 0; i < n; i++) h = (h ^ b[i]) * 1099511628211ull; std::fclose(f); } h = (h ^ 0x5a) * 1099511628211ull; } return h;
}
struct Regras { int voltas = 10; bool regra = true, mans = false, farois = false; double nivel = 1, azar = 1, danos = 1, consumo = 1, desgaste = 1, litros = 100, borracha = .5, evolui = 1, treino = 0, classifica = 0; };      // litros: % do tanque; treino e classifica: minutos (0: nao tem); farois: suporte de farois em todos os carros que o tem
struct Largada { std::string pista, carro; int n = 0, lugar = 0; uint32_t semente = 0; uint64_t dados = 0; double sinal = 0; int tipo = 0; double prazo = 0; Bytes grid; Regras r; std::vector<std::string> nomes; Bytes clima, mala; };
inline Bytes escreve(const Largada &l) { Escreve e('L'); e.s(l.pista).s(l.carro).u8(l.n).u8(l.lugar).u32(l.semente).u64(l.dados).f(l.sinal).u32(l.r.voltas).u8(l.r.regra | l.r.mans << 1 | l.r.farois << 2); for (double x : {l.r.nivel, l.r.azar, l.r.danos, l.r.consumo, l.r.desgaste, l.r.litros, l.r.borracha, l.r.evolui, l.r.treino, l.r.classifica, l.prazo}) e.f(x); e.u8(l.tipo).bs(l.grid); for (int i = 0; i < l.n; i++) e.s(l.nomes[i]); return e.bs(l.clima).bs(l.mala).b; }
inline bool le(Leitor &q, Largada &l) { l.pista = q.s(32); l.carro = q.s(32); l.n = q.u8(); l.lugar = q.u8(); l.semente = q.u32(); l.dados = q.u64(); l.sinal = q.f(); l.r.voltas = (int)q.u32(); const int f = q.u8(); l.r.regra = f & 1; l.r.mans = f & 2; l.r.farois = f & 4; for (double *x : {&l.r.nivel, &l.r.azar, &l.r.danos, &l.r.consumo, &l.r.desgaste, &l.r.litros, &l.r.borracha, &l.r.evolui, &l.r.treino, &l.r.classifica, &l.prazo}) *x = q.f(); l.tipo = q.u8(); l.grid = q.bs(64); if (!q.ok || l.tipo > 2 || (!l.grid.empty() && (int)l.grid.size() != l.n) || l.n < 1 || l.n > Race::MAX || l.lugar >= l.n || !pista(l.pista) || !modelo(l.carro)) return false; for (int i = 0; i < l.n; i++) l.nomes.push_back(q.s(64)); l.clima = q.bs(4096); l.mala = q.bs(4096); return q.ok; }
struct GenteSala { std::string nome; bool pronto = false; }; struct Sala { std::string pista, carro; int voltas = 0, n = 0, falta = 0, treino = 0, classifica = 0; bool mans = false; std::vector<GenteSala> gente; };
struct FimRede { int lugar = 0, voltas = 0; double tempo = 0, pena = 0; bool fora = false; };

// Clima: a conta e a mesma em todo lugar; o servidor manda o estado inteiro e cada um segue sozinho dali
static_assert(std::is_trivially_copyable<Clima>::value);
inline Bytes faz_clima(const Clima &c) { Bytes b(sizeof(Clima)); std::memcpy(b.data(), (const void *)&c, sizeof c); return b; }
inline bool abre_clima(const uint8_t *d, size_t n, Clima &o) { if (n != sizeof(Clima)) return false; Clima c; std::memcpy((void *)&c, d, n); if (c.tipo < 0 || c.tipo > Clima::PANCADAS) return false; for (double x : {c.base, c.vbase, c.hora, c.lat, c.ritmo, c.ar, c.umid, c.vento, c.vdir, c.nuvem, c.chuva, c.press, c.t, c.cx, c.cy, c.raio}) if (!std::isfinite(x)) return false; for (auto &p : c.p) for (double x : {p.x, p.y, p.r, p.pico, p.id, p.vida, p.larga}) if (!std::isfinite(x)) return false; o = c; return true; }
// Piso: borracha, bolinhas, agua e temperatura, em fatias da volta
static constexpr int FATIAS = 3;
inline void poe_piso(Bytes &b, const Piso &p, int i0) { Linha::poe32(b, (uint32_t)i0); for (int i = i0 * Piso::M; i < std::min(i0 + FATIAS, Piso::N) * Piso::M; i++) { auto u = [&](double x, double k) { b.push_back((uint8_t)std::lround(std::clamp(x * k, 0., 255.))); }; u(p.b[i], 255); u(p.m[i], 255); const int a = (int)std::lround(std::clamp((double)p.a[i] * 500, 0., 65535.)); b.push_back(a & 255); b.push_back((uint8_t)(a >> 8)); u(p.T[i] + 25, 2.5); } }
inline bool tira_piso(const uint8_t *d, size_t n, Piso &p) { Leitor l(d, n); const uint32_t i0 = l.u32(); if (!l.ok || i0 >= (uint32_t)Piso::N) return false; const int fim = std::min((int)i0 + FATIAS, (int)Piso::N) * Piso::M; if (n != 4 + (size_t)(fim - (int)i0 * Piso::M) * 5) return false; for (int i = (int)i0 * Piso::M; i < fim; i++) { const float b = l.u8() / 255.f, m = l.u8() / 255.f; const int a = l.u8(); const float w = (a | l.u8() << 8) / 500.f, T = l.u8() / 2.5f - 25; auto acerta = [](float &x, float y, float e) { if (std::fabs(x - y) > e) x = y; }; acerta(p.b[i], b, .003f); acerta(p.m[i], m, .003f); acerta(p.a[i], w, .0015f); acerta(p.T[i], T, .3f); } return true; }      // so mexe no que passa do arredondamento
inline std::string limpa_nome(const std::string &x) { std::string r; int letras = 0; for (size_t i = 0; i < x.size() && letras < 14; letras++) { const unsigned char c = x[i]; const int n = c < 128 ? 1 : c >> 5 == 6 ? 2 : c >> 4 == 14 ? 3 : c >> 3 == 30 ? 4 : 0; bool ok = n > 0 && i + n <= x.size() && c >= 32 && c != 127; for (int k = 1; ok && k < n; k++) ok = ((unsigned char)x[i + k] >> 6) == 2; if (!ok) { i++; continue; } r += x.substr(i, n); i += n; } while (!r.empty() && r.back() == ' ') r.pop_back(); while (!r.empty() && r[0] == ' ') r.erase(0, 1); return r.empty() ? "Piloto" : r; }
}
