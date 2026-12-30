// Ataques conhecidos contra o servidor e contra o jogador; todos tem de falhar. Uso: ataque_test dados pista
#include "servidor.h"
#include "cliente.h"
#include "analise.h"
using namespace rede;
static int ruins = 0; static void ve(const char *n, bool ok) { std::printf("%s %s\n", ok ? "ok   " : "FALHA", n); std::fflush(stdout); ruins += !ok; }
static std::string h(const std::string &s) { return em_hex(Sha256().poe(s.data(), s.size()).fim()); }
int main(int a, char **v) {
    if (a < 3) return 1; timeBeginPeriod(1);
    ve("SHA-256 confere com o padrao", h("abc") == "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad" && h("") == "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855" && h("abcdbcdecdefdefgefghfghighijhijkijkljklmklmnlmnomnopnopq") == "248d6a61d20638b8e5c026930c3e6039a33ce45964ff2167f6ecedd419db06c1");
    { const std::string d = "what do ya want for nothing?"; ve("HMAC confere com o padrao", em_hex(Hmac(std::string("Jefe")).selo("", d.data(), d.size())) == "5bdcc146bf60754e6a042426089575c75a003f089d2739839dec58b964ec3843"); }
    OpServidor o; o.dados = v[1]; o.pista = v[2]; o.carros = 6; o.so_aqui = true; o.porta = 25400 + (int)(sorteia() % 200); o.espera = 60; Servidor s; const std::string e = s.abre(o); if (!e.empty()) { std::printf("FALHA %s\n", e.c_str()); return 1; }
    const std::string sen = le_convite(s.convite()).k; Lugar l; acha("::1", o.porta, l); Tomada t; t.abre(0, true);
    struct Resp { int k = 0, motivo = 0; uint64_t bi = 0; }; auto espera = [&](Linha &q, double seg, bool selado) { Resp r; uint8_t b[2048]; Lugar de; const double t0 = agora(); while (agora() - t0 < seg) { int n; while ((n = t.recebe(de, b, sizeof b)) >= 0) { uint8_t k; uint64_t id; if (!cabeca(b, n, k, id) || id != q.id) continue; bool novo; if (selado && !q.confere(b, n, novo)) continue; r.k = k; if (n > 10) r.motivo = b[10]; if (n >= 18) r.bi = Leitor(b + 10, 8).u64(); return r; } std::this_thread::sleep_for(std::chrono::milliseconds(1)); } return r; };
    auto ola = [&](Linha &q, uint64_t ver) { q = Linha(); q.para = l; q.id = sorteia() | 1; Bytes b = q.cab(OLA); const Bytes w = Escreve().u64(ver).b; b.insert(b.end(), w.begin(), w.end()); b.resize(64); t.manda(l, b); return espera(q, .5, false); };
    auto abre = [&](Linha &q, uint64_t bi, const std::string &senha) { const Selo p = prova_convite(senha, q.id, bi, versao_rede()); Bytes c = q.cab(ABRE); const Bytes w = Escreve().u64(bi).b; c.insert(c.end(), w.begin(), w.end()); c.insert(c.end(), p.begin(), p.begin() + PROVA); return c; };
    Linha q; Resp r = ola(q, versao_rede() ^ 1); ve("outra versao: recusada no primeiro pacote", r.k == RECUSA && r.motivo == 1);
    r = ola(q, versao_rede()); t.manda(l, abre(q, r.bi, "senha-errada")); r = espera(q, .5, false); ve("sem o convite certo: recusado", r.k == RECUSA && r.motivo == 2);
    r = ola(q, versao_rede()); t.manda(l, abre(q, r.bi ^ 1, sen)); r = espera(q, .3, false); ve("endereco falso (biscoito errado): ignorado", r.k == 0);
    r = ola(q, versao_rede()); const Bytes pa = abre(q, r.bi, sen); q.sela(chave_sessao(sen, q.id, r.bi, versao_rede()), false); t.manda(l, pa); r = espera(q, .5, true); ve("convite certo: aberto, e o servidor prova que e ele", r.k == ABERTO);
    // Entra de verdade e confere pela contagem de gente
    auto gente = [&] { std::this_thread::sleep_for(std::chrono::milliseconds(1300)); return s.resumo().gente; }; Linha fals = q; Bytes oi = Escreve('O').u8(PROTOCOLO).s(VERSAO_JOGO).s(FISICA).s("Bom").s("chave-de-ensaio-0001").u64(0).s("").u8(0).s("").u8(0).b;
    { Bytes b = q.cab(CERTO); Linha::poe32(b, 0); b.push_back(1); b.insert(b.end(), oi.begin(), oi.end()); t.manda(l, b); } ve("pacote sem selo numa ligacao aberta: ignorado", gente() == 0);
    { fals.sela(chave_sessao("outra", q.id, 1, versao_rede()), false); fals.certo(oi); fals.anda(t); } ve("pacote com selo falso: ignorado", gente() == 0);
    q.certo(oi); q.anda(t); ve("pacote legitimo: entra", gente() == 1);
    { Linha x = q; bool novo; Linha rx; rx.sela(chave_sessao("s", 1, 2, 3), true); Linha tx; tx.id = 5; tx.sela(chave_sessao("s", 1, 2, 3), false); Tomada r1; r1.abre(0, true); Tomada r2; const int porta = 25700 + (int)(sorteia() % 200); r2.abre(porta, true); acha("::1", porta, tx.para); tx.curto(r1, PING); uint8_t b[2048]; Lugar de; int n = -1; const double t0 = agora(); while (n < 0 && agora() - t0 < .5) n = r2.recebe(de, b, sizeof b); int m = n; Bytes c(b, b + std::max(n, 0)); const bool um = rx.confere(b, m, novo); m = n; const bool dois = rx.confere(b, m, novo); tx.curto(r1, PONG); n = -1; while (n < 0 && agora() - t0 < 1) n = r2.recebe(de, b, sizeof b); b[1] ^= 1; m = n; const bool tres = rx.confere(b, m, novo); b[1] ^= 1; m = n; const bool quatro = rx.confere(b, m, novo); ve("repetido e alterado: so o original passa", um && !dois && !tres && quatro); }
    { Tomada outra; outra.abre(0, true); for (int i = 0; i < 20; i++) { Bytes b = q.cab(TCHAU); outra.manda(l, b); b.resize(22); outra.manda(l, b); } } ve("terceiro nao derruba nem toma a ligacao", gente() == 1);
    for (int i = 0; i < 3000; i++) { Linha z; z.id = sorteia() | 1; Bytes b = abre(z, sorteia(), "x"); t.manda(l, b); } q.anda(t); ve("3000 ligacoes falsas: quem esta dentro continua", gente() == 1);
    q.certo(Bytes{'M'}); q.anda(t); ve("recado M de 1 byte: servidor segue vivo", gente() >= 0);
    // Telemetria vinda de outra pessoa
    { auto pc = [](uint32_t i, uint32_t tot, uint32_t by, size_t n) { Bytes b = Escreve().u32(i).u32(tot).u32(by).b; b.resize(12 + n, 0x41); return b; }; RecebeCompartilha x; Bytes p = pc(99999, 100000, 8, 1100); ve("telemetria que escreve fora da memoria: recusada", !x.poe(p.data(), p.size())); p = pc(0, 2, 2000, 1100); const bool um = x.poe(p.data(), p.size()); p = pc(5, 9, 2000, 10); const bool dois = x.poe(p.data(), p.size()); p = pc(1, 2, 2000, 900); ve("telemetria: pedacos certos passam, total trocado nao", um && !dois && x.poe(p.data(), p.size())); }
    { const std::string n = nome_de_arquivo(std::string("\\..\\..\\version.dll\0", 19)); ve("nome de arquivo vindo da rede: sem sair da pasta", n.find_first_of("\\/.:") == std::string::npos && n.find('\0') == std::string::npos); }
    s.fecha(); std::printf("%s: %d falhas\n", ruins ? "FALHA" : "TUDO OK", ruins); return ruins != 0;
}
