// Numero do carro: uma placa por cima da pintura, igual para todos na sala. Cabe em 24 bits e viaja inteira num numero so.
#pragma once
#include <algorithm>
#include <cstdint>
#include <cstdlib>
#include <string>
#include <vector>
namespace numero {
static constexpr int CORES = 12, FORMAS = 3;      // forma: 0 retangulo, 1 redonda, 2 so o numero, sem fundo
static constexpr uint32_t SEM = 0;
struct Placa { int n = 0, casas = 1, forma = 0, fundo = 0, cor = 1; };      // casas: 07 e 7 sao numeros diferentes, como na pista
inline uint32_t junta(const Placa &p) { return (uint32_t)p.n | (uint32_t)p.casas << 10 | (uint32_t)p.forma << 12 | (uint32_t)p.fundo << 14 | (uint32_t)p.cor << 18; }
inline Placa abre(uint32_t v) { return {(int)(v & 1023), (int)(v >> 10 & 3), (int)(v >> 12 & 3), (int)(v >> 14 & 15), (int)(v >> 18 & 15)}; }
inline uint32_t conserta(uint32_t v) {      // o que vem de fora nunca passa cru; numero da mesma cor do fundo ninguem le
    if (v == SEM) return SEM; Placa p = abre(v); p.casas = std::clamp(p.casas, 1, 3); static const int LIM[4] = {1, 10, 100, 1000}; if (p.n >= LIM[p.casas]) p.n %= LIM[p.casas]; if (p.forma >= FORMAS) p.forma = 0; if (p.fundo >= CORES) p.fundo = 0; if (p.cor >= CORES) p.cor = 1; if (p.forma < 2 && p.cor == p.fundo) p.cor = p.fundo == 1 ? 0 : 1; return junta(p);
}
inline uint32_t chave(uint32_t v) { return v & 4095; }      // numero e casas: o que nao pode repetir
inline std::string texto(uint32_t v) { if (v == SEM) return ""; const Placa p = abre(v); std::string s = std::to_string(p.n); while ((int)s.size() < p.casas) s = "0" + s; return s; }
inline uint32_t de_texto(const std::string &t, int forma, int fundo, int cor) { std::string s; for (char c : t) if (c >= '0' && c <= '9' && s.size() < 3) s += c; if (s.empty()) return SEM; return conserta(junta({std::atoi(s.c_str()), (int)s.size(), std::clamp(forma, 0, FORMAS - 1), std::clamp(fundo, 0, CORES - 1), std::clamp(cor, 0, CORES - 1)})); }
// O mais perto do pedido que ninguem usa: 28 ocupado vira 29, depois 27. Quem chegou antes fica com o dele
inline uint32_t livre(uint32_t quer, const std::vector<uint32_t> &uso) {
    quer = conserta(quer); if (quer == SEM) return SEM; auto usado = [&](uint32_t v) { for (uint32_t u : uso) if (u != SEM && chave(u) == chave(v)) return true; return false; }; if (!usado(quer)) return quer; const Placa o = abre(quer);
    for (int d = 1; d < 1000; d++) for (int s : {1, -1}) { Placa p = o; p.n = o.n + s * d; if (p.n < 0 || p.n > 999) continue; const int c = p.n < 10 ? 1 : p.n < 100 ? 2 : 3; const bool zero = o.casas > 1 && o.n < (o.casas == 2 ? 10 : 100); p.casas = zero ? std::max(c, o.casas) : c; if (!usado(junta(p))) return junta(p); } return SEM;
}
}
