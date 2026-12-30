// Transporte de rede proprio sobre UDP, em IPv6 e IPv4 pela mesma porta (Windows e Linux). Nenhum programa ou servico de fora.
// Dois caminhos: certo (em ordem, com repeticao, para sala, regras e recados) e solto (o mais novo vale, para posicoes).
#pragma once
#ifdef _WIN32
#include <winsock2.h>
#include <ws2tcpip.h>
#include <iphlpapi.h>
#include <windows.h>
extern "C" __declspec(dllimport) unsigned int __stdcall timeBeginPeriod(unsigned int); extern "C" __declspec(dllimport) unsigned int __stdcall timeEndPeriod(unsigned int);
#undef near
#undef far
#undef small
#else
#include <arpa/inet.h>
#include <fcntl.h>
#include <ifaddrs.h>
#include <netdb.h>
#include <netinet/in.h>
#include <sys/socket.h>
#include <unistd.h>
#endif
#include <algorithm>
#include <bitset>
#include <chrono>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <deque>
#include <map>
#include <random>
#include <string>
#include <vector>
#include "selo.h"
namespace rede {
using Bytes = std::vector<uint8_t>;
inline double agora() { static const auto t0 = std::chrono::steady_clock::now(); return std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count(); }
inline uint64_t sorteia() { static thread_local std::random_device r; return (uint64_t)r() << 32 | r(); }

// Monta e le recados. A leitura nunca passa do fim: um pacote cortado ou forjado so deixa ok falso.
struct Escreve {
    Bytes b; Escreve() {} explicit Escreve(char tipo) { u8((uint8_t)tipo); }
    Escreve &u8(int v) { b.push_back((uint8_t)v); return *this; } Escreve &u16(int v) { return u8(v & 255).u8(v >> 8 & 255); } Escreve &u32(uint32_t v) { for (int i = 0; i < 4; i++) u8(v >> (8 * i) & 255); return *this; } Escreve &u64(uint64_t v) { return u32((uint32_t)v).u32((uint32_t)(v >> 32)); }
    Escreve &f(double d) { uint64_t x; std::memcpy(&x, &d, 8); return u64(x); } Escreve &s(const std::string &x) { const size_t n = std::min<size_t>(x.size(), 65535); u8(n & 255).u8((int)(n >> 8)); b.insert(b.end(), x.begin(), x.begin() + n); return *this; } Escreve &bs(const Bytes &x) { u32((uint32_t)x.size()); b.insert(b.end(), x.begin(), x.end()); return *this; }
};
struct Leitor {
    const uint8_t *d; size_t n, i = 0; bool ok = true; Leitor(const uint8_t *p, size_t q) : d(p), n(q) {} explicit Leitor(const Bytes &x) : d(x.data()), n(x.size()) {}
    int u8() { if (i >= n) { ok = false; return 0; } return d[i++]; } int u16() { return u8() | u8() << 8; } uint32_t u32() { uint32_t v = 0; for (int k = 0; k < 4; k++) v |= (uint32_t)u8() << (8 * k); return v; } uint64_t u64() { const uint64_t a = u32(); return a | (uint64_t)u32() << 32; }
    double f() { const uint64_t x = u64(); double r; std::memcpy(&r, &x, 8); if (!std::isfinite(r)) { ok = false; return 0; } return r; } std::string s(size_t max = 4096) { size_t q = u8(); q |= (size_t)u8() << 8; if (!ok || q > n - i || q > max) { ok = false; return ""; } std::string r((const char *)d + i, q); i += q; return r; }
    Bytes bs(size_t max = 1 << 20) { const size_t q = u32(); if (!ok || q > n - i || q > max) { ok = false; return {}; } Bytes r(d + i, d + i + q); i += q; return r; }
};
struct Lugar {      // endereco de uma maquina; IPv4 anda dentro do formato IPv6
    sockaddr_in6 a{}; bool operator==(const Lugar &o) const { return a.sin6_port == o.a.sin6_port && !std::memcmp(&a.sin6_addr, &o.a.sin6_addr, 16); }
    std::string texto() const { char s[64] = ""; const uint8_t *q = (const uint8_t *)&a.sin6_addr; if (IN6_IS_ADDR_V4MAPPED(&a.sin6_addr)) std::snprintf(s, sizeof s, "%d.%d.%d.%d", q[12], q[13], q[14], q[15]); else inet_ntop(AF_INET6, (void *)&a.sin6_addr, s, sizeof s); return s; }
};
inline void acorda_rede() {
#ifdef _WIN32
    static const int r = [] { WSADATA w; return WSAStartup(MAKEWORD(2, 2), &w); }(); (void)r;
#endif
}
inline bool acha(const std::string &nome, int porta, Lugar &l) {
    acorda_rede(); addrinfo h{}, *r = nullptr; h.ai_family = AF_UNSPEC; h.ai_socktype = SOCK_DGRAM; if (getaddrinfo(nome.c_str(), std::to_string(porta).c_str(), &h, &r) || !r) return false; bool ok = false;
    for (int f : {AF_INET6, AF_INET}) for (addrinfo *p = r; p && !ok; p = p->ai_next) if (p->ai_family == f) { l = Lugar(); l.a.sin6_family = AF_INET6; if (f == AF_INET6) std::memcpy(&l.a, p->ai_addr, sizeof l.a); else { const sockaddr_in *q = (const sockaddr_in *)p->ai_addr; uint8_t *d = (uint8_t *)&l.a.sin6_addr; d[10] = d[11] = 255; std::memcpy(d + 12, &q->sin_addr, 4); l.a.sin6_port = q->sin_port; } ok = true; }
    freeaddrinfo(r); return ok;
}
class Tomada {
public:
    double perda = 0, atraso = 0;      // para ensaio: parte dos pacotes que somem e demora extra na saida (s)
    ~Tomada() { fecha(); } bool aberta() const { return s_ != RUIM; }
    bool abre(int porta, bool so_aqui) {      // so_aqui: aceita apenas este computador (ensaio), sem pedir licenca ao firewall
        acorda_rede(); fecha(); s_ = ::socket(AF_INET6, SOCK_DGRAM, IPPROTO_UDP); if (s_ == RUIM) return false; int z = 0, g = 1 << 20; setsockopt(s_, IPPROTO_IPV6, IPV6_V6ONLY, (const char *)&z, sizeof z); setsockopt(s_, SOL_SOCKET, SO_RCVBUF, (const char *)&g, sizeof g); setsockopt(s_, SOL_SOCKET, SO_SNDBUF, (const char *)&g, sizeof g);
#ifdef _WIN32
        u_long um = 1; ioctlsocket(s_, FIONBIO, &um); BOOL nao = FALSE; DWORD q = 0; WSAIoctl(s_, _WSAIOW(IOC_VENDOR, 12), &nao, sizeof nao, nullptr, 0, &q, nullptr, nullptr);      // vizinho que sumiu nao derruba a tomada
#else
        fcntl(s_, F_SETFL, O_NONBLOCK);
#endif
        sockaddr_in6 a{}; a.sin6_family = AF_INET6; a.sin6_port = htons((uint16_t)porta); if (so_aqui) ((uint8_t *)&a.sin6_addr)[15] = 1; if (::bind(s_, (const sockaddr *)&a, sizeof a)) { fecha(); return false; } return true;
    }
    void fecha() { if (s_ == RUIM) return;
#ifdef _WIN32
        closesocket(s_);
#else
        ::close(s_);
#endif
        s_ = RUIM; }
    void manda(const Lugar &l, const Bytes &b) { if (perda > 0 && sorteia() % 100000 < perda * 1e5) return; if (atraso > 0) { fila_.push_back({agora() + atraso * (.8 + .4 * (sorteia() % 1000) * .001), l, b}); return; } vai(l, b); }
    int recebe(Lugar &l, uint8_t *b, int max) {
        for (size_t i = 0; i < fila_.size();) if (fila_[i].t <= agora()) { vai(fila_[i].l, fila_[i].b); fila_.erase(fila_.begin() + i); } else i++;
        if (s_ == RUIM) return -1; for (int k = 0; k < 8; k++) { socklen_t n = sizeof l.a; const int r = (int)::recvfrom(s_, (char *)b, max, 0, (sockaddr *)&l.a, &n); if (r >= 0) return r;
#ifdef _WIN32
            if (WSAGetLastError() == WSAEWOULDBLOCK) return -1;
#else
            if (errno == EAGAIN || errno == EWOULDBLOCK) return -1;
#endif
        } return -1;
    }
private:
#ifdef _WIN32
    using S = SOCKET; static constexpr S RUIM = INVALID_SOCKET;
#else
    using S = int; static constexpr S RUIM = -1;
#endif
    struct At { double t; Lugar l; Bytes b; }; std::vector<At> fila_; S s_ = RUIM; void vai(const Lugar &l, const Bytes &b) { if (s_ != RUIM) ::sendto(s_, (const char *)b.data(), (int)b.size(), 0, (const sockaddr *)&l.a, sizeof l.a); }
};
enum Tipo : uint8_t { OLA = 1, BISCOITO, ABRE, ABERTO, CERTO, RECIBO, SOLTO, PING, PONG, TCHAU, RECUSA };
static constexpr uint8_t MARCA_REDE = 0xEC; static constexpr size_t CABE = 1100;      // dados por pacote: cabe sem quebra em qualquer internet
// Aperto de mao: OLA (com a versao) -> BISCOITO -> ABRE (prova de que tem a senha do convite) -> ABERTO (selado: o servidor tambem prova). A senha nunca viaja.
static constexpr size_t PROVA = 16, SELO = 8, EXTRA = 4 + SELO;
inline Bytes base_mao(uint64_t id, uint64_t biscoito, uint64_t versao) { return Escreve().u64(id).u64(biscoito).u64(versao).b; }
inline Selo prova_convite(const std::string &senha, uint64_t id, uint64_t biscoito, uint64_t versao) { const Bytes b = base_mao(id, biscoito, versao); return Hmac(senha).selo("abre", b.data(), b.size()); }
inline Hmac chave_sessao(const std::string &senha, uint64_t id, uint64_t biscoito, uint64_t versao) { const Bytes b = base_mao(id, biscoito, versao); const Selo s = Hmac(senha).selo("sessao", b.data(), b.size()); return Hmac(s.data(), s.size()); }
// Uma ligacao: numera, repete e poe em ordem o que e certo
class Linha {
public:
    Lugar para; uint64_t id = 0; double ouvi = 0, ida_volta = .08; bool abarrotada = false;
    void sela(const Hmac &k, bool servidor) { k_ = k; selado_ = true; eu_ = servidor ? "s" : "c"; ele_ = servidor ? "c" : "s"; }
    // Todo pacote sai com um numero que nunca repete e o selo de tudo que vem antes
    void manda(Tomada &t, Bytes b) { if (selado_) { poe32(b, ++saiu_); const Selo s = k_.selo(eu_, b.data(), b.size()); b.insert(b.end(), s.begin(), s.begin() + SELO); } t.manda(para, b); }
    // Confere o selo e tira ele do tamanho. Falso: forjado, estragado ou repetido. novo: e o mais recente ate aqui
    bool confere(const uint8_t *b, int &n, bool &novo) {
        novo = false; if (!selado_ || n < 10 + (int)EXTRA) return false; const Selo s = k_.selo(ele_, b, n - SELO); if (!iguais(s.data(), b + n - SELO, SELO)) return false;
        const uint32_t q = Leitor(b + n - EXTRA, 4).u32(); if (q > alto_) { const uint32_t d = q - alto_; if (d >= vistos_.size()) vistos_.reset(); else vistos_ <<= d; vistos_[0] = true; alto_ = q; novo = true; } else { const uint32_t d = alto_ - q; if (d >= vistos_.size() || vistos_[d]) return false; vistos_[d] = true; }
        n -= (int)EXTRA; return true;
    }
    void certo(const Bytes &m) { size_t i = 0; do { const size_t q = std::min(CABE, m.size() - i); Env e; e.n = prox_++; e.b = cab(CERTO); poe32(e.b, e.n); e.b.push_back(i + q >= m.size()); e.b.insert(e.b.end(), m.begin() + i, m.begin() + i + q); espera_.push_back(std::move(e)); i += q; } while (i < m.size()); if (espera_.size() > 4000) abarrotada = true; }
    void solto(Tomada &t, const Bytes &m) { Bytes b = cab(SOLTO); b.insert(b.end(), m.begin(), m.end()); manda(t, b); }
    void curto(Tomada &t, Tipo k) { manda(t, cab(k)); }
    void anda(Tomada &t) {
        const double h = agora(); const double rto = std::clamp(ida_volta * 1.6 + .03, .06, 1.); int voo = 0, novos = 0; for (Env &e : espera_) { if (++voo > 96) break; if (e.t < 0 && ++novos > 24) break; if (e.t < 0 || h - e.t > rto * (1 + std::min(e.vezes, 6))) { e.t = h; e.vezes++; manda(t, e.b); } }
        if (deve_) { deve_ = false; Bytes b = cab(RECIBO); poe32(b, quer_); uint32_t m = 0; for (int i = 0; i < 32; i++) if (fora_.count(quer_ + 1 + i)) m |= 1u << i; poe32(b, m); manda(t, b); }
        if (h - tping_ > .5) { tping_ = h; Bytes b = cab(PING); poe32(b, (uint32_t)(int64_t)(h * 1e4)); manda(t, b); }
    }
    // Devolve os recados completos que este pacote liberou
    void chega(Tomada &t, uint8_t k, const uint8_t *d, size_t n, std::vector<Bytes> &certos, std::vector<Bytes> &soltos) {
        ouvi = agora(); Leitor l(d, n);
        if (k == CERTO) { const uint32_t q = l.u32(); const int fim = l.u8(); if (!l.ok || n - 5 > CABE) return; deve_ = true; if ((int32_t)(q - quer_) < 0 || q - quer_ > 256) return; fora_[q] = {fim != 0, Bytes(d + 5, d + n)}; for (auto i = fora_.find(quer_); i != fora_.end(); i = fora_.find(quer_)) { junta_.insert(junta_.end(), i->second.second.begin(), i->second.second.end()); const bool f = i->second.first; fora_.erase(i); quer_++; if (junta_.size() > (1u << 20)) { abarrotada = true; junta_.clear(); } if (f) { certos.push_back(std::move(junta_)); junta_ = {}; } } }
        else if (k == RECIBO) { const uint32_t q = l.u32(), m = l.u32(); if (!l.ok) return; for (size_t i = 0; i < espera_.size();) { const uint32_t x = espera_[i].n; if ((int32_t)(x - q) < 0 || (x - q >= 1 && x - q <= 32 && m >> (x - q - 1) & 1)) espera_.erase(espera_.begin() + i); else if (x - q > 40) break; else i++; } }
        else if (k == SOLTO) { if (n > 0 && n <= 1400) soltos.emplace_back(d, d + n); }
        else if (k == PING) { Bytes b = cab(PONG); b.insert(b.end(), d, d + std::min<size_t>(n, 4)); manda(t, b); }
        else if (k == PONG) { const uint32_t x = l.u32(); if (l.ok) { const double r = (uint32_t)((uint32_t)(int64_t)(agora() * 1e4) - x) * 1e-4; if (r < 5) ida_volta = primeira_ ? r : ida_volta + (std::min(r, ida_volta + .1) - ida_volta) * .2; primeira_ = false; } }
    }
    bool vazia() const { return espera_.empty(); } size_t fila() const { return espera_.size(); }
    Bytes cab(Tipo k) const { Bytes b{MARCA_REDE, (uint8_t)k}; for (int i = 0; i < 8; i++) b.push_back((uint8_t)(id >> (8 * i))); return b; } static void poe32(Bytes &b, uint32_t v) { for (int i = 0; i < 4; i++) b.push_back((uint8_t)(v >> (8 * i))); }
private:
    struct Env { uint32_t n; Bytes b; double t = -1; int vezes = 0; }; std::deque<Env> espera_; std::map<uint32_t, std::pair<bool, Bytes>> fora_; Bytes junta_; uint32_t prox_ = 0, quer_ = 0; bool deve_ = false, primeira_ = true; double tping_ = -1; Hmac k_; bool selado_ = false; const char *eu_ = "c", *ele_ = "s"; uint32_t saiu_ = 0, alto_ = 0; std::bitset<512> vistos_;
};
inline bool cabeca(const uint8_t *b, int n, uint8_t &k, uint64_t &id) { if (n < 10 || b[0] != MARCA_REDE) return false; k = b[1]; id = 0; for (int i = 0; i < 8; i++) id |= (uint64_t)b[2 + i] << (8 * i); return id != 0; }

// Enderecos deste computador, do que serve de fora para o que so serve na rede de casa
inline std::string classe(const std::string &ip) {      // "v6", "v4": alcancavel de fora; "local": rede de casa, VPN ou CGNAT; "": nao serve
    if (ip.find(':') != std::string::npos) { const std::string a = ip.substr(0, 3); if (ip == "::1" || a == "fe8" || a == "fe9" || a == "fea" || a == "feb") return ""; if (a.substr(0, 2) == "fc" || a.substr(0, 2) == "fd") return "local"; return ip[0] == '2' || ip[0] == '3' ? "v6" : ""; }
    int a = 0, b = 0, c = 0, d = 0; if (std::sscanf(ip.c_str(), "%d.%d.%d.%d", &a, &b, &c, &d) != 4 || a == 127 || a == 0 || a >= 224 || (a == 169 && b == 254)) return ""; return a == 10 || (a == 172 && b >= 16 && b < 32) || (a == 192 && b == 168) || (a == 100 && b >= 64 && b < 128) ? "local" : "v4";
}
inline std::vector<std::string> enderecos() {
    acorda_rede(); std::vector<std::string> r; auto poe = [&](const sockaddr *a) { char s[64] = ""; if (a && a->sa_family == AF_INET) inet_ntop(AF_INET, (void *)&((const sockaddr_in *)a)->sin_addr, s, sizeof s); else if (a && a->sa_family == AF_INET6) inet_ntop(AF_INET6, (void *)&((const sockaddr_in6 *)a)->sin6_addr, s, sizeof s); if (*s && std::find(r.begin(), r.end(), s) == r.end()) r.push_back(s); };
#ifdef _WIN32
    ULONG n = 32768; std::vector<uint8_t> b(n); auto *p = (IP_ADAPTER_ADDRESSES *)b.data(); if (GetAdaptersAddresses(AF_UNSPEC, GAA_FLAG_SKIP_ANYCAST | GAA_FLAG_SKIP_MULTICAST | GAA_FLAG_SKIP_DNS_SERVER, nullptr, p, &n)) return r; for (; p; p = p->Next) if (p->OperStatus == IfOperStatusUp) for (auto *u = p->FirstUnicastAddress; u; u = u->Next) if (u->DadState == IpDadStatePreferred) poe(u->Address.lpSockaddr);
#else
    ifaddrs *q = nullptr; if (getifaddrs(&q)) return r; for (ifaddrs *p = q; p; p = p->ifa_next) poe(p->ifa_addr); freeifaddrs(q);
#endif
    return r;
}
// Convite: eckertsim://entrar?k=senha&p=porta&ate=validade&em=endereco,endereco
struct Convite { std::string k; int porta = 24680; long long ate = 0; std::vector<std::string> em; bool ok() const { return !k.empty() && !em.empty(); } };
inline std::string escreve_convite(const Convite &c) { std::string e; for (auto &x : c.em) e += (e.empty() ? "" : ",") + x; return "eckertsim://entrar?k=" + c.k + "&p=" + std::to_string(c.porta) + "&ate=" + std::to_string(c.ate) + "&em=" + e; }
inline Convite le_convite(std::string u) {
    Convite c; while (!u.empty() && (unsigned char)u.back() <= 32) u.pop_back(); const size_t z = u.find("eckertsim://entrar?"); if (z == std::string::npos || u.size() > 2000) return c; u = u.substr(z + 19); for (size_t i = 0; i < u.size();) { size_t f = u.find('&', i); if (f == std::string::npos) f = u.size(); const std::string p = u.substr(i, f - i); i = f + 1; const size_t q = p.find('='); if (q == std::string::npos) continue; const std::string n = p.substr(0, q), v = p.substr(q + 1);
        if (n == "k") c.k = v; else if (n == "p") c.porta = std::clamp(std::atoi(v.c_str()), 1, 65535); else if (n == "ate") c.ate = std::atoll(v.c_str()); else if (n == "em") for (size_t a = 0; a <= v.size() && c.em.size() < 16;) { size_t b = v.find(',', a); if (b == std::string::npos) b = v.size(); if (b - a > 1 && b - a < 254) c.em.push_back(v.substr(a, b - a)); a = b + 1; } } return c;
}
// "host", "host:porta" (tunel) ou "[ipv6]:porta"
inline std::pair<std::string, int> separa(const std::string &e, int porta) { const size_t i = e.rfind(':'); if (e[0] == '[') { const size_t f = e.find(']'); if (f == std::string::npos) return {e, porta}; return {e.substr(1, f - 1), f + 2 < e.size() ? std::clamp(std::atoi(e.c_str() + f + 2), 1, 65535) : porta}; } if (i != std::string::npos && i > 0 && e.find(':') == i) return {e.substr(0, i), std::clamp(std::atoi(e.c_str() + i + 1), 1, 65535)}; return {e, porta}; }
}
