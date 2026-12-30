// Servidor reserva: o principal manda a corrida inteira para um segundo servidor, que assume se o primeiro sumir.
// Os dois dividem uma chave (par). Ela nunca viaja: assina os pacotes entre eles e gera a senha do convite, igual nos dois lados.
#pragma once
#include "sala.h"
namespace rede {
inline std::string deriva(const std::string &par, const char *uso, const std::string &x) { static const char *A = "ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz23456789"; const Selo s = Hmac(par).selo(uso, x.data(), x.size()); std::string r; for (int i = 0; i < 16; i++) r += A[s[i] % 57]; return r; }
// O lado do principal: liga para o reserva como se fosse um jogador, sem nunca parar a corrida para esperar
struct Elo {
    Tomada t; Linha l; Lugar alvo; std::string senha; bool aberto = false, ligado = false; double ini = -99, tent = -1; Bytes ola, abre;
    std::string comeca(const std::string &onde, const std::string &s, bool so_aqui) { senha = s; const auto e = separa(onde, PORTA); if (!acha(e.first, e.second, alvo)) return "Não encontrei o servidor reserva: " + onde; if (!t.abre(0, so_aqui)) return "Não abri a porta para o servidor reserva."; aberto = true; return ""; }
    void nova() { l = Linha(); l.para = alvo; l.id = sorteia() | 1; ola = l.cab(OLA); const Bytes v = Escreve().u64(versao_rede()).b; ola.insert(ola.end(), v.begin(), v.end()); ola.resize(64, 0); abre.clear(); ini = agora(); tent = -1; ligado = false; }
    // Verdadeiro no instante em que a ligacao (re)abre: hora de mandar tudo
    bool anda() {
        if (!aberto) return false; const double h = agora(); bool ja = false; if (ligado ? h - l.ouvi > 3 : h - ini > 2.5) nova(); if (!ligado && h - tent > .25) { tent = h; t.manda(alvo, abre.empty() ? ola : abre); }
        uint8_t b[2048]; Lugar de; int n; for (int q = 0; q < 200 && (n = t.recebe(de, b, sizeof b)) >= 0; q++) { uint8_t k; uint64_t id; if (!cabeca(b, n, k, id) || id != l.id || !(de == alvo)) continue;
            if (!ligado && k == BISCOITO && n >= 18 && abre.empty()) { const uint64_t bi = Leitor(b + 10, 8).u64(); const Selo pr = prova_convite(senha, id, bi, versao_rede()); abre = l.cab(ABRE); abre.insert(abre.end(), b + 10, b + 18); abre.insert(abre.end(), pr.begin(), pr.begin() + PROVA); l.sela(chave_sessao(senha, id, bi, versao_rede()), false); tent = -1; continue; }
            bool novo; if (!l.confere(b, n, novo)) continue; l.ouvi = h; if (k == ABERTO) { if (!ligado) ligado = ja = true; continue; } if (k == TCHAU) { nova(); return false; } std::vector<Bytes> c, s; l.chega(t, k, b + 10, n - 10, c, s); }
        if (ligado) { l.anda(t); if (l.abarrotada) nova(); } return ja && ligado;
    }
};
static_assert(std::is_trivially_copyable<Regras>::value);
// O que muda pouco: regras, grade, lugares guardados. O que muda sempre (carros, clima, piso) vai nos mesmos pacotes que os jogadores recebem.
struct Molde { bool correndo = false; Regras r; std::string pista, carro; int n = 0, etapa = 0; uint32_t semente = 0; uint64_t dados = 0; long long ate = 0, velha = 0; double fim = -1; std::vector<int> grid, compostos; std::vector<std::string> grade; std::vector<std::pair<std::string, int>> vagas; };
inline Bytes escreve(const Molde &m) { Escreve e('D'); Bytes r(sizeof(Regras)); std::memcpy(r.data(), (const void *)&m.r, sizeof(Regras)); e.u8(m.correndo).bs(r).s(m.pista).s(m.carro).u8(m.n).u8(m.etapa).u32(m.semente).u64(m.dados).u64((uint64_t)m.ate).u64((uint64_t)m.velha).f(m.fim); e.u8((int)m.grid.size()); for (int x : m.grid) e.u8(x); e.u8((int)m.compostos.size()); for (int x : m.compostos) e.u8(x + 1); e.u8((int)m.grade.size()); for (auto &x : m.grade) e.s(x); e.u8((int)m.vagas.size()); for (auto &x : m.vagas) e.s(x.first).u8(x.second); return e.b; }
inline bool le(Leitor &q, Molde &m) { m = Molde(); m.correndo = q.u8(); const Bytes r = q.bs(4096); if (!q.ok || r.size() != sizeof(Regras)) return false; std::memcpy((void *)&m.r, r.data(), sizeof(Regras)); m.pista = q.s(32); m.carro = q.s(32); m.n = q.u8(); m.etapa = q.u8(); m.semente = q.u32(); m.dados = q.u64(); m.ate = (long long)q.u64(); m.velha = (long long)q.u64(); m.fim = q.f(); int k = q.u8(); while (k-- > 0 && q.ok) m.grid.push_back(q.u8()); k = q.u8(); while (k-- > 0 && q.ok) m.compostos.push_back(q.u8() - 1); k = q.u8(); while (k-- > 0 && q.ok) m.grade.push_back(q.s(32)); k = q.u8(); while (k-- > 0 && q.ok) { const std::string c = q.s(32); m.vagas.push_back({c, q.u8()}); }
    if (!q.ok || !pista(m.pista) || !modelo(m.carro) || m.n < 2 || m.n > Race::MAX || m.etapa > 2) return false; for (auto &x : m.grade) if (!modelo(x)) return false; for (auto &x : m.vagas) if (x.second >= m.n) return false; for (int x : m.grid) if (x >= m.n) return false; return (m.grid.empty() || (int)m.grid.size() == m.n) && (!m.r.camp || (campeonato(m.r.camp) && (!m.correndo || (int)m.grade.size() == m.n))); }
}
