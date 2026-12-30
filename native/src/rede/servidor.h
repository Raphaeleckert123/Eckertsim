// Servidor da corrida, sem tela: simula os bots, as bandeiras, o resgate, o clima e o piso. Quem entra assume um carro; quem cai deixa o carro com o bot e pode voltar a ele.
#pragma once
#include <atomic>
#include <ctime>
#include <memory>
#include <mutex>
#include <set>
#include <thread>
#include "grade.h"
namespace rede {
struct OpServidor { std::string dados = "game/pistas", pista = "taruma", carro, endereco; int carros = 20, porta = PORTA; double espera = 60, horas = 30; Regras r; int tempo = 1; double temp = 24, vento = 2, vdir = -1, hora = 10, passa = 1; bool so_aqui = false; bool cobertor = true; int cobertor_classe[8] = {1,1,1,1,1,1,1,1}; double perda = 0, atraso = 0; };   // cobertores por classe do campeonato
class Servidor {
public:
    ~Servidor() { fecha(); }
    // Vazio se abriu; senao, o motivo
    std::string abre(const OpServidor &o) {
        op_ = o; pi_ = pista(o.pista); if (!pi_) return "Pista desconhecida."; if (op_.carro.empty()) op_.carro = pi_->carro; const ModeloRede *m = modelo(op_.carro); if (!m) return "Carro desconhecido."; if (op_.pista != "taruma") op_.r.mans = false;      if (op_.r.camp && (!campeonato(op_.r.camp) || aceitos(op_.r.camp).empty())) return "Campeonato desconhecido."; op_.r.minutos = std::clamp(op_.r.minutos, 0., 1440.); op_.r.janelas = std::clamp(op_.r.janelas, 0, 8); n_ = std::clamp(o.carros, 2, std::min((int)Race::MAX, op_.r.mans ? Race::MANS_N : pi_->max)); op_.r.treino = std::clamp(op_.r.treino, 0., 120.); op_.r.classifica = std::clamp(op_.r.classifica, 0., 60.); spec_ = m->faz(); std::string e; const std::string base = o.dados + "/" + o.pista + "/" + o.pista;
        if (!t_.load(base + ".trk", e)) return "Não consegui ler a pista: " + e; dados_ = soma_arquivos(base); if (!to_.abre(o.porta, o.so_aqui)) return "Não consegui abrir a porta UDP " + std::to_string(o.porta) + ". Já existe um servidor aberto?"; to_.perda = o.perda; to_.atraso = o.atraso; segredo_[0] = sorteia(); segredo_[1] = sorteia(); eu_.c = spec_; conta_ = o.espera; convida(); vivo_ = true; fio_ = std::thread([this] { roda(); }); return "";
    }
    void fecha() { if (fio_.joinable()) { vivo_ = false; fio_.join(); } to_.fecha(); }
    std::string convite() { std::lock_guard<std::mutex> l(m_); return url_; } std::string alcance() { std::lock_guard<std::mutex> l(m_); return alcance_; }
    struct Resumo { bool correndo = false; int gente = 0, na_pista = 0, fase = 0, toques = 0, voltas = 0; double relogio = 0, carga = 0, kbits = 0; int removidos = 0; std::string ultimo; double agua = 0; int bots = 0; }; Resumo resumo() { std::lock_guard<std::mutex> l(m_); return re_; } bool diz = false;
private:
    struct Gente { Linha l; bool ok = false, pronto = false, na_pista = false, novo = true, esc = false, no_box = false; std::string nome, chave, carro, equipe; int lugar = -1, composto = 0, papel = 0; double ouve = 0, ficha = 0, sai = -1, nasceu = 0; int piso = -1; Movimento mov; double ms = 0; V3 mp; long pacotes = 0; double tpac = 0; };
    OpServidor op_; const PistaRede *pi_ = nullptr; CarSpec spec_; Track t_; Car eu_; Race r_; Tomada to_; uint64_t dados_ = 0, segredo_[2] = {}; std::map<uint64_t, std::unique_ptr<Gente>> g_; std::map<std::string, int> vaga_; std::map<int, std::string> equipe_carro_; int n_ = 0; std::string senha_, velha_; long long ate_ = 0; double conta_ = 60, tsala_ = 0, t0_ = 0, fim_ = -1, vazio_ = 0, ttodos_ = 0, tprova_ = 0, tclima_ = 0, ultimo_ = 0; long feitos_ = 0; uint32_t semente_ = 1; bool correndo_ = false; int fatia_ = 0, etapa_ = 0; std::vector<int> grid_;      /* etapa_: 0 corrida, 1 treino, 2 classificacao; grid_: lugar de cada carro na largada */
    double sinal_ = 0, gasto_ = 0, tres_ = 0; size_t saiu_ = 0; int removidos_ = 0;
    std::thread fio_; std::atomic<bool> vivo_{false}; std::mutex m_; std::string url_, alcance_, dito_; Resumo re_;
    void fala(const std::string &s) { dito_ = s; if (diz) { std::printf("%s\n", s.c_str()); std::fflush(stdout); } }
    void convida() {      // senha sorteada que vence; quem ja entrou continua
        static const char *A = "ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz23456789"; velha_ = senha_; senha_.clear(); for (int i = 0; i < 16; i++) senha_ += A[sorteia() % 57]; ate_ = (long long)std::time(nullptr) + (long long)(op_.horas * 3600); Convite c; c.k = senha_; c.porta = op_.porta; c.ate = ate_; std::string al;
        if (op_.so_aqui) { c.em = {"[::1]"}; al = "Só neste computador (ensaio)."; } else if (!op_.endereco.empty()) { for (size_t a = 0; a <= op_.endereco.size();) { size_t b = op_.endereco.find(',', a); if (b == std::string::npos) b = op_.endereco.size(); if (b > a) c.em.push_back(op_.endereco.substr(a, b - a)); a = b + 1; } al = "Endereço informado: " + op_.endereco; }
        else { const auto ips = enderecos(); bool v6 = false, v4 = false; for (const char *q : {"v6", "v4", "local"}) for (auto &ip : ips) if (classe(ip) == q && c.em.size() < 8) { c.em.push_back(ip.find(':') != std::string::npos ? "[" + ip + "]" : ip); v6 |= std::string(q) == "v6"; v4 |= std::string(q) == "v4"; }
            al = v6 || v4 ? std::string("Tem endereço público em ") + (v6 && v4 ? "IPv6 e IPv4" : v6 ? "IPv6" : "IPv4") + ". A porta UDP " + std::to_string(op_.porta) + " precisa estar liberada no roteador e no firewall." : "Sem endereço público: só entra quem está na mesma rede ou na mesma VPN. Para abrir para fora, use um túnel UDP."; if (c.em.empty()) c.em = {"[::1]"}; }
        std::lock_guard<std::mutex> l(m_); url_ = escreve_convite(c); alcance_ = al;
    }
    uint64_t biscoito(const Lugar &a, uint64_t id) const { uint64_t h = segredo_[0] ^ id; const uint8_t *p = (const uint8_t *)&a.a.sin6_addr; for (int i = 0; i < 18; i++) { h = (h ^ (i < 16 ? p[i] : ((const uint8_t *)&a.a.sin6_port)[i - 16])) * 0x9E3779B97F4A7C15ull; h ^= h >> 29; h += segredo_[1]; h = (h << 23) | (h >> 41); } h ^= h >> 33; return h * 0xff51afd7ed558ccdull ^ segredo_[1]; }
    void nega(Gente &g, const std::string &p) { if (g.sai >= 0) return; g.l.certo(Escreve('N').s(p).b); g.sai = agora() + 1.5; g.ok = false; solta(g); }
    void solta(Gente &g) { if (correndo_ && g.lugar >= 0) r_.humano(g.lugar, false); g.na_pista = false; }
    void remove(Gente &g, const std::string &p) { if (g.sai >= 0) return; removidos_++; fala("REMOVIDO " + g.nome + ": " + p); nega(g, "Removido do servidor. " + p); }
    std::vector<Gente *> todos() { std::vector<Gente *> v; for (auto &x : g_) if (x.second->ok) v.push_back(x.second.get()); return v; }
    // Campeonato: cada lugar tem o seu carro
    std::vector<std::string> grade_; std::vector<int> compostos_; std::string carro_de(int k) const { return op_.r.camp && k >= 0 && k < (int)grade_.size() ? grade_[k] : op_.carro; } CarSpec spec_de(int k) const { return op_.r.camp && k >= 0 && k < (int)grade_.size() ? spec_prova(op_.r.camp, grade_[k]) : spec_; } std::string quer(const Gente &g) const { for (const std::string &c : {g.carro, op_.carro}) if (modelo(c)) return c; return aceitos(op_.r.camp)[0]; }
    int livre(const Gente &g) { std::set<int> u; for (auto &x : g_) if (x.second->ok && x.second->lugar >= 0) u.insert(x.second->lugar); std::vector<int> l, so; for (int k = 0; k < n_; k++) if (!u.count(k) && !(correndo_ && r_.drv[k].out)) { bool preso = false; for (auto &v : vaga_) preso |= v.second == k; l.push_back(k); if (!preso) so.push_back(k); } auto q = so.empty() ? l : so; if (op_.r.camp) { std::vector<int> i; for (int k : q) if (carro_de(k) == quer(g)) i.push_back(k); if (!i.empty()) q = i; } return q.empty() ? -1 : q[sorteia() % q.size()]; }      // primeiro as vagas que ninguem guardou
    std::vector<std::string> nomes() { std::vector<std::string> r; for (int k = 0; k < n_; k++) r.push_back(std::to_string(k + 1)); for (Gente *g : todos()) if (g->lugar >= 0) r[g->lugar] = g->nome; return r; }
    void larga(Gente &g) { vaga_[g.chave] = g.lugar; if (!g.equipe.empty()) equipe_carro_[g.lugar] = g.equipe; g.na_pista = false; g.novo = true; g.esc = false; g.piso = -1; Largada l; l.pista = op_.pista; l.carro = carro_de(g.lugar); if (op_.r.camp) { l.carros = grade_; for (auto &ins : r_.inscritos) l.compostos.push_back((uint8_t)ins.composto); } l.n = n_; l.lugar = g.lugar; l.semente = semente_; l.dados = dados_; l.sinal = sinal_; l.r = op_.r; l.tipo = etapa_; l.prazo = r_.prazo; if (!etapa_) for (int x : grid_) l.grid.push_back((uint8_t)x); l.nomes = nomes(); if (t_.clima) l.clima = faz_clima(*t_.clima); if (r_.clock > 2) l.mala = Race::faz_mala(*r_.car[g.lugar]); g.l.certo(escreve(l)); }
    void comeca() { grid_.clear(); etapa_ = op_.r.treino > 0 ? 1 : op_.r.classifica > 0 ? 2 : 0; inicia(true); }
    // Fim de semana: treino, classificacao, corrida. Cada pessoa fica com o mesmo carro; a pista e o tempo continuam de onde estavam
    void proxima() { grid_ = r_.ordem(); etapa_ = etapa_ == 1 && op_.r.classifica > 0 ? 2 : 0; inicia(false); }
    void inicia(bool nova) {
        semente_ = (uint32_t)(sorteia() % 100000); const Regras &q = op_.r; if (nova) { t_.emborracha(t_.has_groove() ? std::max(q.borracha, .85) : q.borracha, q.evolui); Clima c; c.comeca(op_.tempo, op_.temp, op_.vento, op_.hora, pi_->lat, true, (unsigned)sorteia(), op_.vdir); t_.faz_tempo(c); if (t_.clima) t_.clima->ritmo = op_.passa; }
        if (nova) { for (Gente *g : todos()) g->lugar = -1; vaga_.clear(); } correndo_ = false; std::set<int> uso; if (nova && q.camp) { std::vector<std::string> ids; for (Gente *g : todos()) ids.push_back(quer(*g)); grade_ = monta_grade(q.camp, t_, n_, ids); for (Gente *g : todos()) { std::vector<int> v; for (int k = 0; k < n_; k++) if (!uso.count(k) && grade_[k] == quer(*g)) v.push_back(k); if (!v.empty()) uso.insert(g->lugar = v[sorteia() % v.size()]); } } for (Gente *g : todos()) { g->pronto = false; if (g->lugar >= 0) uso.insert(g->lugar); } std::vector<int> ks; for (int k = 0; k < n_; k++) if (!uso.count(k)) ks.push_back(k); for (int i = (int)ks.size() - 1; i > 0; i--) std::swap(ks[i], ks[sorteia() % (i + 1)]); int i = 0; for (Gente *g : todos()) if (!g->papel && g->lugar < 0 && i < (int)ks.size()) g->lugar = ks[i++];
        sinal_ = q.mans && !etapa_ ? 20 : 0; r_.stop(); r_.tipo = etapa_; r_.prazo = etapa_ == 1 ? q.treino * 60 : etapa_ == 2 ? q.classifica * 60 : 0; if (!etapa_) r_.grid = grid_; else { r_.reserva.assign(n_, 0); for (Gente *g : todos()) if (g->lugar >= 0) r_.reserva[g->lugar] = 1; } r_.camp = q.camp; compostos_.assign(n_, -1); if (q.camp) for (Gente *g : todos()) if (g->lugar >= 0) compostos_[g->lugar] = g->composto;   // categoria pelo pneu de cada pessoa
        r_.inscritos = q.camp ? inscreve_compostos(q.camp, grade_, compostos_) : std::vector<Inscricao>(); r_.tempo_prova = q.camp && !etapa_ ? q.minutos * 60 : 0; r_.janelas = q.camp && !etapa_ && t_.box.ok() ? q.janelas : 0; r_.laps = r_.tempo_prova > 0 ? 0 : q.voltas; r_.rule = q.regra; r_.full = q.regra; r_.azar = q.azar; r_.nivel = q.nivel; r_.mans = q.mans && !etapa_; if (r_.mans) r_.sinal = sinal_; r_.carros_por_box = q.carros_por_box; r_.tempo_min_parada = etapa_ ? 0 : q.tempo_min_parada; r_.ghost_box = q.ghost_box; r_.troca_disco = etapa_ ? false : q.troca_disco; r_.voltas_aquecimento = etapa_ ? 0 : q.voltas_aquecimento; eu_.reset(t_, 0, 0, 0); eu_.c = spec_de(0); r_.setup(t_, &eu_, n_, 0, semente_);
        const bool mol = t_.has_line() && (t_.clima ? t_.clima->chuva > .8 : t_.agua > .35); for (int i = 0; i < n_; i++) { Car *k = r_.car[i]; const int lug = i == 0 ? 0 : i; const int seco = q.camp && lug < (int)r_.inscritos.size() ? r_.inscritos[lug].composto : 0; k->danos = q.danos; k->consumo = q.consumo; k->desgaste = q.desgaste; k->tanque = std::clamp(q.litros * .01, .05, 1.) * k->c.tanque; k->cobertor = op_.cobertor && (lug < (int)r_.inscritos.size() && r_.inscritos[lug].classe >= 0 && r_.inscritos[lug].classe < 8 ? op_.cobertor_classe[r_.inscritos[lug].classe] : 1); k->ambiente = op_.temp; k->pneus_novos(mol ? 2 : seco, mol ? 55 : seco == 3 ? 50 : 80); }   // robo de rua larga de rua, na categoria dele
r_.rede(1, 0); if (!etapa_) r_.abastece_robos(q.litros * .01 * spec_.tanque); correndo_ = true; fim_ = -1; vazio_ = 0; t0_ = agora(); feitos_ = 0; for (Gente *g : todos()) if (!g->papel) larga(*g); fala(std::string(etapa_ == 1 ? "TREINO" : etapa_ == 2 ? "CLASSIFICAÇÃO" : "LARGADA") + " com " + std::to_string(todos().size()) + " pessoas");
    }
    void termina() {
        Escreve e('Z'); e.u8(n_).u8(r_.camp); for (int p = 0; p < n_; p++) for (int i = 0; i < n_; i++) if (r_.place[i] == p) { const Driver &d = r_.drv[i]; e.u8(i).u32((uint32_t)(d.fin > 0 ? d.vfim : (int)std::max(0., std::floor(r_.progress(i) / t_.length())))).f(d.fin).f(d.pen).u8(d.out); if (r_.camp) e.u8(r_.classe(i) + 1).u8(r_.lugar_classe(i)).u8(r_.pontos(i)).u8(std::min(255, d.jvoltas)).s(r_.modelo_de(i)); } const auto nm = nomes(); for (auto &x : nm) e.s(x);
        for (Gente *g : todos()) { g->l.certo(e.b); g->lugar = -1; g->pronto = false; g->na_pista = false; g->esc = false; } r_.stop(); vaga_.clear(); correndo_ = false; conta_ = op_.espera; fala("FIM");
    }
    void roda() {
#ifdef _WIN32
        timeBeginPeriod(1);
#endif
        ultimo_ = agora(); while (vivo_) {
            const double h = agora(), dt = std::min(.25, h - ultimo_); ultimo_ = h; recebe(); for (auto i = g_.begin(); i != g_.end();) { Gente &g = *i->second; g.ouve += dt; if ((g.sai >= 0 && (h > g.sai || g.l.vazia() && h > g.sai - 1)) || h - g.l.ouvi > 10 || g.l.abarrotada || (!g.ok && g.sai < 0 && h - g.nasceu > 8)) { if (g.ok) { fala("SAIU " + g.nome); solta(g); } g.l.curto(to_, TCHAU); i = g_.erase(i); } else ++i; }
            if ((long long)std::time(nullptr) > ate_) convida(); if (correndo_) corrida(h, dt); else sala(dt); for (auto &x : g_) x.second->l.anda(to_); gasto_ += agora() - h; if (correndo_) { std::lock_guard<std::mutex> l(m_); re_.relogio = r_.clock; re_.fase = r_.phase; re_.agua = t_.agua; re_.toques = r_.touches; }
            if (h - tres_ > 1) { std::lock_guard<std::mutex> l(m_); re_ = {correndo_, (int)todos().size(), 0, correndo_ ? (int)r_.phase : 0, r_.touches, 0, r_.clock, gasto_ / (h - tres_), saiu_ * .008 / (h - tres_), removidos_, dito_, t_.agua, 0}; for (Gente *g : todos()) re_.na_pista += g->na_pista; gasto_ = 0; saiu_ = 0; tres_ = h; } std::this_thread::sleep_for(std::chrono::milliseconds(1)); }
        for (auto &x : g_) x.second->l.curto(to_, TCHAU);
#ifdef _WIN32
        timeEndPeriod(1);
#endif
    }
    void sala(double dt) {
        const auto v = todos(); if (v.empty()) { conta_ = op_.espera; return; } conta_ -= dt; bool p = true; for (Gente *g : v) if (!g->papel) p &= g->pronto; if (p) conta_ = std::min(conta_, 3.); if ((tsala_ -= dt) <= 0) { tsala_ = .5; Escreve e('S'); e.s(op_.pista).s(op_.carro).u32(op_.r.voltas).u8(n_).u32((uint32_t)std::max(0., std::ceil(conta_))).u8(op_.r.mans).u8((int)std::lround(op_.r.treino)).u8((int)std::lround(op_.r.classifica)).u16((int)v.size()); for (Gente *g : v) e.s(g->nome).u8(g->pronto).s(op_.r.camp ? quer(*g) : "").s(g->equipe).u8(g->papel); e.u8(op_.r.camp).u8(op_.r.janelas).f(op_.r.minutos).u8(op_.r.carros_por_box).u8(op_.r.ghost_box).u8(op_.r.voltas_aquecimento).f(op_.r.tempo_min_parada).u8(op_.r.troca_disco); for (Gente *g : v) g->l.certo(e.b); } if (conta_ <= 0) comeca();
    }
    void corrida(double h, double dt) {
        long alvo = (long)((h - t0_) * 1000); if (alvo - feitos_ > 1000) { t0_ += (alvo - feitos_ - 1000) * .001; alvo = feitos_ + 1000; } for (int k = 0; k < 40 && feitos_ < alvo; k++, feitos_++) { r_.step(t_, nullptr); t_.tempo(.001); if (t_.clima) r_.molha(t_.agua); }
        const auto v = todos(); auto manda = [&](Gente *g, const Bytes &b) { g->l.solto(to_, b); saiu_ += b.size() + 58; };
        if ((ttodos_ += dt) >= .033) { ttodos_ = std::fmod(ttodos_, .033); const long tick = (long)std::llround(r_.clock * 30);
            for (Gente *g : v) if (g->piso >= 0) {   // interesse por distancia: 100 carros sem mandar tudo a 30 Hz pra todos
                const bool esp = g->lugar < 0; const Car *eu = esp ? nullptr : r_.car[g->lugar];
                std::vector<int> lista;
                for (int i = 0; i < n_; i++) { const double d = eu ? len(r_.car[i]->pos - eu->pos) : 1200; const double hz = net::taxa_hz(net::faixa(d), esp);   // espectador: faixa longe
                    const long passo = std::max(1L, std::lround(30 / hz)); if (i == g->lugar || tick % passo == i % passo) lista.push_back(i); }
                for (size_t i = 0; i < lista.size(); i += Race::POR_PACOTE) { std::vector<int> parte(lista.begin() + i, lista.begin() + std::min(lista.size(), i + Race::POR_PACOTE));
                    Bytes b{'t'}; const Bytes q = r_.manda_lista(parte); b.insert(b.end(), q.begin(), q.end()); manda(g, b); } } }
        if ((tprova_ += dt) >= .1) { tprova_ = std::fmod(tprova_, .1); Bytes b{'p'}; const Bytes q = r_.manda_prova(); b.insert(b.end(), q.begin(), q.end()); for (Gente *g : v) if (g->piso >= 0) manda(g, b); }
        for (Gente *g : v) while (t_.piso && g->piso >= 0 && g->piso < Piso::N && g->l.fila() < 48) { Bytes b{'I'}; poe_piso(b, *t_.piso, g->piso); g->l.certo(b); g->piso += FATIAS; }      // quem entra recebe a pista inteira
        if ((tclima_ += dt) >= .5) { tclima_ = 0; if (t_.clima) { Bytes b{'c'}; const Bytes q = faz_clima(*t_.clima); b.insert(b.end(), q.begin(), q.end()); for (Gente *g : v) if (g->piso >= 0) manda(g, b); } for (int k = 0; k < 2 && t_.piso; k++) { Bytes b{'i'}; poe_piso(b, *t_.piso, fatia_); fatia_ += FATIAS; if (fatia_ >= Piso::N) fatia_ = 0; for (Gente *g : v) if (g->piso >= Piso::N) manda(g, b); } }
        for (Gente *g : v) if (g->na_pista) { if (g->ouve > 1.5) solta(*g); else if ((g->ficha += dt) > 12) remove(*g, "O jogo parou de mandar os dados do carro."); }
        // Bandeirada: cada um leva o carro ao box; pelo menos 3 minutos depois do ultimo chegar, salvo se todos derem Esc
        vazio_ = v.empty() ? vazio_ + dt : 0; if (etapa_) { bool pula = !v.empty(); for (Gente *g : v) pula &= g->pronto; if (pula) r_.encerra_sessao(); if (r_.over && fim_ < 0) fim_ = r_.clock; if (vazio_ > (vaga_.empty() ? 20 : 120)) termina(); else if (fim_ >= 0 && r_.clock - fim_ > 8) proxima(); return; }      /* todos pediram para pular, ou o tempo acabou */
        if (r_.over && fim_ < 0) fim_ = r_.clock; bool acaba = vazio_ > (vaga_.empty() ? 20 : 120); if (fim_ >= 0) { bool algum = false, chegou = true, box = true; double ult = fim_; for (Gente *g : v) if (g->lugar >= 0 && !g->esc) { algum = true; const double f = r_.drv[g->lugar].fin; if (f <= 0 && !r_.drv[g->lugar].out) chegou = false; ult = std::max(ult, f); box &= g->no_box; } const double x = r_.clock - ult; acaba |= (!algum && r_.clock - fim_ > 2) || (chegou && x > 180 && (box || x > 600)) || r_.clock - fim_ > 1200; }
        if (acaba) termina();
    }
    void recebe() {
        uint8_t b[2048]; Lugar de; for (int q = 0; q < 4000; q++) { const int n = to_.recebe(de, b, sizeof b); if (n < 0) break; uint8_t k; uint64_t id; if (!cabeca(b, n, k, id)) continue; auto i = g_.find(id);
            if (i == g_.end()) { Linha l; l.id = id; l.para = de; if (k == OLA && n >= 64) { Bytes r = l.cab(BISCOITO); const uint64_t c = biscoito(de, id); for (int j = 0; j < 8; j++) r.push_back((uint8_t)(c >> (8 * j))); to_.manda(de, r); } else if (k == ABRE && n >= 18) { Leitor le(b + 10, 8); if (le.u64() != biscoito(de, id) || g_.size() >= 1200) continue; auto g = std::make_unique<Gente>(); g->l.id = id; g->l.para = de; g->l.ouvi = g->nasceu = agora(); g->l.curto(to_, ABERTO); g_[id] = std::move(g); } continue; }
            Gente &g = *i->second; if (!(g.l.para == de)) g.l.para = de;      // o roteador do jogador trocou de porta: o numero da ligacao vale
            if (k == ABRE) { g.l.curto(to_, ABERTO); continue; } if (k == TCHAU) { g.l.ouvi = -99; continue; } if (agora() - g.tpac > 1) { g.tpac = agora(); g.pacotes = 0; } if (++g.pacotes > 600) continue; std::vector<Bytes> c, s; g.l.chega(to_, k, b + 10, n - 10, c, s); for (auto &x : c) if (!x.empty()) recado(g, x); for (auto &x : s) if (!x.empty() && x[0] == 'e') estado(g, x); }
    }
    void estado(Gente &g, const Bytes &x) {
        if (!g.ok || !correndo_ || g.lugar < 0 || g.esc || g.piso < 0) return; g.ouve = 0; if (!g.na_pista) { g.na_pista = true; g.novo = true; g.ficha = 0; r_.humano(g.lugar, true); } if (!r_.recebe_estado(g.lugar, x.data() + 1, x.size() - 1)) return; const auto &q = r_.rem[g.lugar]; double h = r_.car[g.lugar]->s; const double s = t_.query(q.p.x, q.p.y, h).s; if (g.novo) { g.novo = false; g.mov.comeca(spec_de(g.lugar), !t_.has_line()); g.ms = s; g.mp = q.p; return; } const double a = r_.dist(g.ms, s), m = len(q.p - g.mp); g.ms = s; g.mp = q.p; if (g.mov.ve(q.t, q.v, a, m)) remove(g, g.mov.motivo());
    }
    void recado(Gente &g, const Bytes &x) {
        if (g.sai >= 0) return; Leitor l(x.data() + 1, x.size() - 1); switch (x[0]) {
        case 'O': { if (g.ok) return; const int v = l.u8(); const std::string jogo = l.s(32), fis = l.s(64), k = l.s(64), nome = l.s(200), chave = l.s(64); const uint64_t da = l.u64(); (void)da; g.carro = v == PROTOCOLO ? l.s(32) : ""; g.composto = v == PROTOCOLO ? std::clamp((int)l.u8(), 0, 3) : 0; g.equipe = v == PROTOCOLO ? limpa_nome(l.s(64)) : ""; g.papel = v == PROTOCOLO ? std::clamp((int)l.u8(), 0, 2) : 0;
            if (!l.ok || v != PROTOCOLO) { nega(g, "O servidor usa outra versão do jogo."); return; } if (jogo != VERSAO_JOGO) { nega(g, std::string("O servidor usa a versão ") + VERSAO_JOGO + " do jogo e a sua é " + limpa_nome(jogo) + "."); return; } if (fis != FISICA) { nega(g, "A física do seu jogo é diferente da do servidor. Baixe a mesma versão."); return; }
            const bool guardada = chave.size() >= 16 && vaga_.count(chave); if (k != senha_ && !(k == velha_ && !k.empty()) && !guardada) { nega(g, "Esse convite venceu ou está errado. Peça um novo."); return; } if (chave.size() < 16) { nega(g, "Identificação inválida."); return; } for (auto &o : g_) if (o.second.get() != &g && o.second->ok && o.second->chave == chave) { nega(*o.second, "Você entrou de novo em outra janela."); o.second->lugar = -1; }      // a ligacao nova vale
            int pilotos = 0; for (Gente *o : todos()) pilotos += !o->papel; if ((int)todos().size() >= 1200 || (!g.papel && pilotos >= n_)) { nega(g, "A corrida está cheia: " + std::to_string(n_) + " de " + std::to_string(n_) + "."); return; } g.nome = limpa_nome(nome); g.chave = chave; g.ok = true; g.ouve = 0; fala("ENTROU " + g.nome);
            if (correndo_ && !g.papel && (fim_ < 0 || etapa_)) { int minha = guardada ? vaga_[chave] : -1; for (Gente *o : todos()) if (o != &g && o->lugar == minha) minha = -1; if (minha >= 0 && r_.drv[minha].out) minha = -1; g.lugar = minha >= 0 ? minha : livre(g); if (g.lugar >= 0) { if (etapa_ && !guardada) { r_.para_garagem(g.lugar); r_.reserva[g.lugar] = 1; } larga(g); } else nega(g, "Não há carro livre nesta corrida."); } break; }
        case 'P': g.pronto = l.u8() != 0; break;
        case 'A': { const int lugar = l.u8(); if (!g.ok || g.papel != 1 || g.equipe.empty() || !correndo_ || lugar < 0 || lugar >= n_) break; if (equipe_carro_[lugar] != g.equipe) { nega(g, "Só carro da própria equipe."); break; } if (r_.car[lugar]->speed() > 1 || r_.drv[lugar].box != 3) { nega(g, "Troca só com o carro parado no box."); break; } for (Gente *o : todos()) if (o != &g && o->lugar == lugar) { o->esc = true; solta(*o); o->lugar = -1; o->papel = 1; } g.papel = 0; g.lugar = lugar; larga(g); fala("TROCA " + g.nome + " assume o carro " + std::to_string(lugar + 1)); break; }
        case 'K': { const std::string c = l.s(32); const int cp = l.u8(); if (l.ok && modelo(c)) { g.carro = c; g.composto = std::clamp(cp, 0, 3); } break; }
        case 'G': if (g.ok && correndo_ && g.lugar >= 0 && l.u32() == semente_) { g.piso = 0; g.ouve = 0; } break;
        case 'E': if (g.ok && correndo_ && g.lugar >= 0) { g.esc = true; solta(g); } break;
        case 'M': { if (!g.na_pista) return; const int bx = l.u8(); if (!Race::abre_mala(*r_.car[g.lugar], x.data() + 2, x.size() - 2)) { remove(g, "Combustível, pneus ou danos com valores impossíveis."); return; } g.no_box = bx != 0; break; }
        case 'F': { if (!g.ok || !correndo_ || g.lugar < 0) return; g.ficha = 0; const std::string carro = l.s(32); const uint64_t da = l.u64(); double r[3]; for (double &y : r) y = l.f(); double a[std::size(ACERTOS)]; for (double &y : a) y = l.f(); std::vector<double> c(std::min<uint32_t>(l.u32(), 400)); for (double &y : c) y = l.f(); if (!l.ok) { remove(g, "Os dados do carro chegaram incompletos."); return; }
            if (da != dados_) { remove(g, "A pista é diferente da do servidor."); return; } if (carro != carro_de(g.lugar)) { remove(g, "O carro é diferente do da corrida."); return; } const double quer[3] = {op_.r.danos, op_.r.consumo, op_.r.desgaste}; static const char *N[3] = {"danos", "consumo", "desgaste"}; for (int i = 0; i < 3; i++) if (std::fabs(r[i] - quer[i]) > 1e-3) { remove(g, std::string("Regra diferente da do servidor: ") + N[i] + "."); return; }
            const std::string m = confere_carro(c, spec_de(g.lugar), [&](const char *k, double pad) { for (size_t i = 0; i < std::size(ACERTOS); i++) if (!std::strcmp(k, ACERTOS[i].nome)) return a[i]; return pad; }); if (!m.empty()) remove(g, m); break; }
        case 'W': {  // relay de telemetria compartilhada: so pro piloto selecionado
            if (!g.ok) return; const std::string para = l.s(64); Bytes pc = l.bs(4096);
            if (!l.ok || para.empty() || para == g.nome) return;
            for (Gente *o : todos()) if (o->ok && o->nome == para) { o->l.certo(Escreve('W').s(g.nome).bs(pc).b); break; }
            break; }
        default: break; }
    }
};
}
