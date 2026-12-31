// Regra dos numeros: 07 e 7 sao diferentes, ninguem repete, quem chegou antes fica, e a placa viaja na largada.
#include <cstdio>
#include "sala.h"
using namespace numero;
static int ruim = 0; static void ve(const char *n, bool ok) { std::printf("%s %s\n", ok ? "ok   " : "FALHA", n); ruim += !ok; }
int main() {
    const uint32_t a = de_texto("07", 1, 2, 3), b = de_texto("7", 1, 2, 3); ve("07 e 7 sao outros", chave(a) != chave(b) && texto(a) == "07" && texto(b) == "7"); ve("007", texto(de_texto("007", 0, 0, 1)) == "007"); ve("sem numero", de_texto("ab", 0, 0, 1) == SEM);
    ve("cabe em 24 bits", junta({999, 3, 2, 11, 11}) < (1u << 24)); ve("cor igual ao fundo e trocada", abre(de_texto("5", 0, 1, 1)).cor == 0); ve("lixo vira placa valida", [] { for (uint32_t v = 1; v < 50000000; v += 7919) { const uint32_t c = conserta(v); const Placa p = abre(c); if (p.casas < 1 || p.casas > 3 || p.forma > 2 || p.fundo > 11 || p.cor > 11 || (int)texto(c).size() != p.casas || conserta(c) != c) return false; } return true; }());
    const uint32_t v28 = de_texto("28", 0, 0, 1); ve("livre fica", livre(v28, {}) == v28); ve("28 ocupado vira 29", texto(livre(v28, {v28})) == "29"); ve("28 e 29 ocupados vira 27", texto(livre(v28, {v28, de_texto("29", 2, 5, 3)})) == "27"); ve("cores nao liberam repetido", texto(livre(v28, {de_texto("28", 2, 5, 3)})) == "29"); ve("999 desce", texto(livre(de_texto("999", 0, 0, 1), {de_texto("999", 0, 0, 1)})) == "998"); ve("07 vira 08", texto(livre(a, {a})) == "08");
    std::vector<uint32_t> u; for (int i = 0; i < 1000; i++) u.push_back(livre(v28, u)); std::sort(u.begin(), u.end(), [](uint32_t x, uint32_t y) { return chave(x) < chave(y); }); bool so = true; for (size_t i = 1; i < u.size(); i++) so &= u[i] != SEM && chave(u[i]) != chave(u[i - 1]); ve("mil pedidos iguais, mil numeros", so);
    rede::Largada l; l.pista = "taruma"; l.carro = "mc40"; l.n = 3; l.nomes = {"a", "b", "c"}; l.placas = {a, b, v28}; const auto x = rede::escreve(l); rede::Leitor q(x.data() + 1, x.size() - 1); rede::Largada m; ve("largada leva as placas", rede::le(q, m) && m.placas == l.placas); std::printf(ruim ? "NUMERO COM FALHA\n" : "NUMERO OK\n"); return ruim;
}
