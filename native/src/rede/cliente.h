// Lado do jogador: entra pelo convite, espera na sala, corre e religa sozinho se a internet cair. Tem fio proprio: a ligacao vive enquanto a pista carrega.
#pragma once
#include <atomic>
#include <ctime>
#include <memory>
#include <mutex>
#include <thread>
#include "sala.h"
namespace rede {
// O que a rede precisa da simulacao
struct Ponte { virtual ~Ponte() {} virtual Bytes meu_estado() = 0; virtual void chegou_todos(const uint8_t *, size_t, double atraso) = 0; virtual void chegou_prova(const uint8_t *, size_t) = 0; virtual void chegou_clima(const uint8_t *, size_t) = 0; virtual void chegou_piso(const uint8_t *, size_t) = 0; virtual void religou(const Bytes &mala) = 0; virtual void ficha_rede(std::vector<double> &carro, std::vector<double> &acerto, double regras[3]) = 0; virtual Bytes mala(bool &no_box) = 0; };
class Cliente {
public:
    std::atomic<int> voltas_{0};      // quantas vezes religou na mesma corrida
    enum Fase { LIVRE, LIGANDO, SALA, LARGA, PISTA }; explicit Cliente(Ponte &p) : p_(p) {} ~Cliente() { sai(); } double perda = 0, atraso = 0; uint64_t trapaca = 0;      // para ensaio
    void carro(const std::string &id, int composto = 0) { carro_ = id; composto_ = composto; if (vivo_) poe(Escreve('K').s(id).u8(composto).b); }   // composto seco: define P3/P4 do Spyder/Vettore      // carro que esta pessoa quer num campeonato; antes ou depois de entrar
    std::string entra(const std::string &url, const std::string &nome, const std::string &chave) {
        sai(); const Convite c = le_convite(url); if (!c.ok()) return "Isso não é um convite do Eckert Sim. Copie o endereço inteiro, que começa com eckertsim://"; con_ = c; nome_ = limpa_nome(nome); { std::string onde = std::to_string(c.porta); for (auto &x : c.em) onde += "," + x; chave_ = em_hex(Hmac(chave).selo("sala", onde.data(), onde.size())).substr(0, 48); }      /* uma identidade por sala: o dono de uma nao consegue se passar por voce em outra */ alvo_ = 0; volta_ = false; { std::lock_guard<std::mutex> l(m_); fase_ = LIGANDO; aviso_ = "Procurando o servidor"; sala_ = {}; fim_.clear(); } vivo_ = true; fio_ = std::thread([this] { roda(); }); return "";
    }
    void sai() { if (fio_.joinable()) { vivo_ = false; fio_.join(); } std::lock_guard<std::mutex> l(m_); fase_ = LIVRE; volta_ = false; }
    Fase fase() { std::lock_guard<std::mutex> l(m_); return fase_; } std::string aviso() { std::lock_guard<std::mutex> l(m_); return aviso_; } Sala sala() { std::lock_guard<std::mutex> l(m_); return sala_; } double ida_volta() { std::lock_guard<std::mutex> l(m_); return iv_; } bool religando() { std::lock_guard<std::mutex> l(m_); return volta_; }
    bool pega_largada(Largada &o) { std::lock_guard<std::mutex> l(m_); if (!nova_) return false; nova_ = false; o = lar_; return true; }      // uma vez por largada
    bool pega_fim(std::vector<FimRede> &f, std::vector<std::string> &n) { std::lock_guard<std::mutex> l(m_); if (fim_.empty()) return false; f = fim_; n = fimn_; fim_.clear(); return true; }
    // Compartilhamento opt-in de telemetria: pedacos de 1100 B pro piloto
    // selecionado; o servidor repassa so pra ele (relay 'W').
    bool compartilha(const std::string &para, const Bytes &dados) {
        if (para.empty() || dados.empty() || fase() == LIVRE) return false;
        const size_t tam = 1100, total = (dados.size() + tam - 1) / tam;
        for (size_t i = 0; i < total; i++) {
            Bytes pc; auto w32 = [&](uint32_t v) { for (int k = 0; k < 4; k++) pc.push_back((uint8_t)(v >> 8 * k)); };
            w32((uint32_t)i); w32((uint32_t)total); w32((uint32_t)dados.size());
            const size_t de = i * tam, ate = std::min(dados.size(), de + tam);
            pc.insert(pc.end(), dados.begin() + de, dados.begin() + ate);
            poe(Escreve('W').s(para).bs(pc).b);
        }
        return true;
    }
    std::vector<std::pair<std::string, Bytes>> pega_compartilha() {
        std::lock_guard<std::mutex> l(m_); auto r = std::move(chegou_tele_); chegou_tele_.clear(); return r;
    }
    void equipe(const std::string &eq, int papel) { equipe_ = eq; papel_ = papel; }   // antes de entrar: equipe e papel (0 piloto, 1 espectador inscrito, 2 visitante)
    void placa(uint32_t p) { std::lock_guard<std::mutex> l(m_); if (p == placa_) return; placa_ = p; if (fase_ == SALA) sai_.push_back(Escreve('Y').u32(p).b); }      // numero e cores que eu peco; o servidor diz qual ficou
    bool pega_recado(std::string &s) { std::lock_guard<std::mutex> l(m_); if (recados_.empty()) return false; s = recados_.front(); recados_.erase(recados_.begin()); return true; }
    struct Troca { int lugar = 0, composto = 0; std::string carro, nome; }; bool pega_troca(Troca &t) { std::lock_guard<std::mutex> l(m_); if (trocas_.empty()) return false; t = trocas_.front(); trocas_.erase(trocas_.begin()); return true; }      // outra pessoa entrou com outro carro no treino
    bool pega_placas(std::vector<uint32_t> &p) { std::lock_guard<std::mutex> l(m_); if (!placas_novas_) return false; placas_novas_ = false; p = placas_; return true; }
    void assume(int lugar) { poe(Escreve('A').u8(lugar).b); }   // espectador inscrito assume carro da propria equipe parado no box
    void pronto(bool on) { poe(Escreve('P').u8(on).b); } void na_pista() { std::lock_guard<std::mutex> l(m_); if (fase_ == LARGA) { fase_ = PISTA; sai_.push_back(Escreve('G').u32(lar_.semente).b); } } void encerrei() { poe(Escreve('E').b); std::lock_guard<std::mutex> l(m_); quieto_ = true; } void corta(double s) { mudo_ = agora() + s; }      // corta: internet caida, para ensaio
private:
    Ponte &p_; std::thread fio_; std::atomic<bool> vivo_{false}; std::atomic<double> mudo_{0}; std::mutex m_; Fase fase_ = LIVRE; std::string aviso_, nome_, chave_, carro_, equipe_; int composto_ = 0, papel_ = 0; uint32_t placa_ = 0; std::vector<uint32_t> placas_; std::vector<Troca> trocas_; std::vector<std::string> recados_; bool placas_novas_ = false; Convite con_; Sala sala_; Largada lar_; bool nova_ = false, volta_ = false, quieto_ = false; std::vector<FimRede> fim_; std::vector<std::string> fimn_; std::vector<Bytes> sai_; std::vector<std::pair<std::string, Bytes>> chegou_tele_; double iv_ = 0; size_t alvo_ = 0;
    void poe(Bytes b) { std::lock_guard<std::mutex> l(m_); sai_.push_back(std::move(b)); } void cai(const std::string &s) { std::lock_guard<std::mutex> l(m_); fase_ = LIVRE; volta_ = false; aviso_ = s; vivo_ = false; }
    void roda() {
#ifdef _WIN32
        timeBeginPeriod(1); struct Fim { ~Fim() { timeEndPeriod(1); } } fim;
#endif
        double t_desiste = agora() + 25; Lugar bom; bool tenho = false; const bool varios = con_.em.size() > 1; int volta = 0; if (con_.ate > 0 && (long long)std::time(nullptr) > con_.ate + 86400) { cai("Esse convite já venceu. Peça um novo."); return; }
        while (vivo_) {      // cada volta: uma tentativa de ligacao e o que vier depois dela
            Tomada t; Linha l; if (!t.abre(0, con_.em[0].rfind("[::1]", 0) == 0)) { cai("Este computador não abriu a rede."); return; } t.perda = perda; t.atraso = atraso; if (!tenho) { const auto e = separa(con_.em[alvo_ % con_.em.size()], con_.porta); if (!acha(e.first, e.second, l.para)) { alvo_++; if (agora() > t_desiste) { cai("Não encontrei o servidor em nenhum endereço do convite."); return; } dorme(200); continue; } } else { l.para = bom; if (varios && volta++ % 2) { const auto e = separa(con_.em[++alvo_ % con_.em.size()], con_.porta); Lugar o; if (acha(e.first, e.second, o)) l.para = o; } }      // caiu: tenta o mesmo servidor e, um a um, os outros do convite (o reserva)
            l.id = sorteia() | 1; Bytes ola = l.cab(OLA); { const Bytes v = Escreve().u64(versao_rede()).b; ola.insert(ola.end(), v.begin(), v.end()); } ola.resize(64, 0); Bytes abre; const double t1 = agora(); double tent = -1; bool ligou = false; uint8_t b[2048]; bool pula = false; while (vivo_ && !ligou && !pula && agora() - t1 < (tenho && varios ? .9 : 2.5)) {
                if (agora() - tent > .25) { tent = agora(); if (fora_do_ar()) {} else t.manda(l.para, abre.empty() ? ola : abre); } Lugar de; int n; while ((n = t.recebe(de, b, sizeof b)) >= 0) { uint8_t k; uint64_t id; if (!cabeca(b, n, k, id) || id != l.id || fora_do_ar()) continue; if (k == BISCOITO && n >= 18 && abre.empty()) { const uint64_t bi = Leitor(b + 10, 8).u64(); const Selo pr = prova_convite(con_.k, id, bi, versao_rede()); abre = l.cab(ABRE); abre.insert(abre.end(), b + 10, b + 18); abre.insert(abre.end(), pr.begin(), pr.begin() + PROVA); l.sela(chave_sessao(con_.k, id, bi, versao_rede()), false); tent = -1; }
                    else if (k == RECUSA && n >= 11 && n < 48) { if (b[10] == 1) { const std::string dele = limpa_nome(std::string((const char *)b + 11, n - 11)); cai(dele == VERSAO_JOGO ? "O servidor é da mesma versão, mas de outra montagem do jogo. Baixem o mesmo pacote." : "O servidor usa a versão " + dele + " do jogo e a sua é " + VERSAO_JOGO + "."); } else { if (tenho && varios) { pula = true; break; } cai("Esse convite venceu ou está errado. Peça um novo."); } return; }
                    else if (k == ABERTO) { bool novo; int m = n; if (l.confere(b, m, novo)) { ligou = true; break; } } } dorme(2); }
            if (!vivo_) return; if (!ligou) { if (!tenho) alvo_++; if (agora() > t_desiste) { cai(tenho ? "A ligação com o servidor caiu e não voltou." : "Não consegui chegar ao servidor. Quem abriu a sala precisa liberar a porta UDP " + std::to_string(con_.porta) + " ou usar um túnel."); return; } continue; }
            bom = l.para; l.ouvi = agora(); l.certo(Escreve('O').u8(PROTOCOLO).s(VERSAO_JOGO).s(FISICA).s(nome_).s(chave_).u64(0).s(carro_).u8(composto_).s(equipe_).u8(papel_).u32(placa_).b); { std::lock_guard<std::mutex> g(m_); if (fase_ == LIGANDO) aviso_ = "Ligado, esperando a sala"; }
            const bool fim = conversa(t, l, tenho); if (fim || !vivo_) { l.curto(t, TCHAU); return; } t_desiste = agora() + 90; volta = 0; { std::lock_guard<std::mutex> g(m_); volta_ = true; aviso_ = "Sem sinal do servidor, religando"; sai_.clear(); }
        }
    }
    static void dorme(int ms) { std::this_thread::sleep_for(std::chrono::milliseconds(ms)); } bool fora_do_ar() const { return agora() < mudo_; }
    // Verdadeiro: acabou de vez. Falso: perdeu o sinal, tenta religar
    bool conversa(Tomada &t, Linha &l, bool &tenho) {
        double te = 0, tf = 0, tm = 0; uint8_t b[2048]; while (vivo_) {
            Lugar de; int n; std::vector<Bytes> c, s; while ((n = t.recebe(de, b, sizeof b)) >= 0) { uint8_t k; uint64_t id; if (!cabeca(b, n, k, id) || id != l.id || !(de == l.para) || fora_do_ar()) continue; bool novo; if (!l.confere(b, n, novo)) continue; if (k == TCHAU) { if (tenho && fase() != LIVRE) return false; cai("O servidor fechou."); return true; } l.chega(t, k, b + 10, n - 10, c, s); }
            for (auto &x : c) if (!x.empty()) { if (x[0] == 'N') { Leitor q(x.data() + 1, x.size() - 1); cai(q.s(500)); return true; } tenho |= x[0] == 'S' || x[0] == 'L'; recado(x); }
            const Fase f = fase(); if (f == PISTA) for (auto &x : s) if (x.size() > 1) switch (x[0]) { case 't': p_.chegou_todos(x.data() + 1, x.size() - 1, l.ida_volta * .5); break; case 'p': p_.chegou_prova(x.data() + 1, x.size() - 1); break; case 'c': p_.chegou_clima(x.data() + 1, x.size() - 1); break; case 'i': p_.chegou_piso(x.data() + 1, x.size() - 1); break; default: break; }
            const double h = agora(); if (h - l.ouvi > (tenho && con_.em.size() > 1 ? 1.6 : 3)) return false; if (!fora_do_ar()) { bool q; { std::lock_guard<std::mutex> g(m_); for (auto &x : sai_) l.certo(x); sai_.clear(); iv_ = l.ida_volta; q = quieto_; }
                if (f == PISTA && !q) { if (h - te >= .016) { te = h - te > .1 ? h : te + .016; const Bytes e = p_.meu_estado(); if (!e.empty()) { Bytes x{'e'}; x.insert(x.end(), e.begin(), e.end()); l.solto(t, x); } } if (h - tm > 1) { tm = h; bool bx = false; const Bytes m = p_.mala(bx); if (!m.empty()) { Bytes x{'M', (uint8_t)bx}; x.insert(x.end(), m.begin(), m.end()); l.certo(x); } } if (h - tf > 2) { tf = h; ficha(l); } } l.anda(t); } dorme(1); }
        for (int i = 0; i < 20 && !l.vazia(); i++) { l.anda(t); dorme(5); } return true;
    }
    void ficha(Linha &l) { std::vector<double> c, a; double r[3] = {}; p_.ficha_rede(c, a, r); if (c.empty()) return; Escreve e('F'); { std::lock_guard<std::mutex> g(m_); e.s(lar_.carro).u64(lar_.dados); } if (trapaca == 1) c[offsetof(CarSpec, mu) / 8] *= 1.05; if (trapaca == 2) r[1] = 0; for (double x : r) e.f(x); for (double x : a) e.f(x); e.u32((uint32_t)c.size()); for (double x : c) e.f(x); l.certo(e.b); }
    void recado(const Bytes &x) {
        Leitor q(x.data() + 1, x.size() - 1); switch (x[0]) {
        case 'S': { Sala s; s.pista = q.s(32); s.carro = q.s(32); s.voltas = (int)q.u32(); s.n = q.u8(); s.falta = (int)q.u32(); s.mans = q.u8(); s.treino = q.u8(); s.classifica = q.u8(); const int n = q.u16(); for (int i = 0; i < n && q.ok; i++) { GenteSala g; g.nome = q.s(64); g.pronto = q.u8(); g.carro = q.s(32); g.equipe = q.s(64); g.papel = q.u8(); g.placa = numero::conserta(q.u32()); s.gente.push_back(g); } s.camp = q.u8(); s.janelas = q.u8(); s.minutos = q.f(); s.carros_por_box = q.u8(); s.ghost_box = q.u8(); s.voltas_aquecimento = q.u8(); s.tempo_min_parada = q.f(); s.troca_disco = q.u8(); if (!q.ok) return; std::lock_guard<std::mutex> l(m_); sala_ = s; if (fase_ == LIGANDO || volta_) fase_ = SALA; volta_ = false; aviso_.clear(); break; }
        case 'L': { Largada a; if (!le(q, a)) { cai("O servidor mandou uma largada que este jogo não entende."); return; } bool mesma; { std::lock_guard<std::mutex> l(m_); mesma = volta_ && fase_ == PISTA && a.semente == lar_.semente && a.lugar == lar_.lugar; lar_ = a; trocas_.clear(); quieto_ = false; volta_ = false; aviso_.clear(); if (!mesma) { fase_ = LARGA; nova_ = true; } else sai_.push_back(Escreve('G').u32(a.semente).b); } if (mesma) voltas_++; break; }      // o nosso carro continua de onde esta; o servidor manda V se nao aceitar
        case 'T': { const std::string s = q.s(200); if (!q.ok) return; std::lock_guard<std::mutex> l(m_); if (recados_.size() < 20) recados_.push_back(s); break; }
        case 'X': { Troca a; a.lugar = q.u8(); a.carro = q.s(32); a.composto = std::clamp((int)q.u8(), 0, 3); a.nome = q.s(64); if (!q.ok || !modelo(a.carro)) return; std::lock_guard<std::mutex> l(m_); trocas_.push_back(a); break; }
        case 'D': { std::vector<uint32_t> p; const int n = q.u8(); for (int i = 0; i < n && q.ok; i++) p.push_back(numero::conserta(q.u32())); if (!q.ok) return; std::lock_guard<std::mutex> l(m_); placas_ = p; placas_novas_ = true; break; }
        case 'V': { const Bytes m = q.bs(4096); if (q.ok && fase() == PISTA) p_.religou(m); break; }
        case 'Z': { std::vector<FimRede> f; std::vector<std::string> n; const int m = q.u8(), cp = q.u8(); for (int i = 0; i < m; i++) { FimRede r; r.lugar = q.u8(); r.voltas = (int)q.u32(); r.tempo = q.f(); r.pena = q.f(); r.fora = q.u8(); if ((r.camp = cp)) { r.classe = q.u8() - 1; r.lugar_classe = q.u8(); r.pontos = q.u8(); r.desconto = q.u8(); r.modelo = q.s(32); } f.push_back(r); } for (int i = 0; i < m; i++) n.push_back(q.s(64)); if (!q.ok) return; std::lock_guard<std::mutex> l(m_); fim_ = f; fimn_ = n; fase_ = SALA; volta_ = false; nova_ = false; break; }
        case 'I': if (fase() == PISTA) p_.chegou_piso(x.data() + 1, x.size() - 1); break;
        case 'W': { const std::string de = limpa_nome(q.s(64)); Bytes pc = q.bs(4096); if (q.ok) { std::lock_guard<std::mutex> l(m_); if (chegou_tele_.size() < 8000) chegou_tele_.push_back({de, std::move(pc)}); } break; }
        default: break; }
    }
};
}
