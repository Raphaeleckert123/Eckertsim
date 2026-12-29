#include "sim.h"
#include <fstream>
#include <algorithm>
#include <chrono>
#include <windows.h>
using Trava = std::lock_guard<std::mutex>;
static double lim(double x, double a, double b) { return std::min(b, std::max(a, x)); }
void Sim::fecha() { vivo_ = false; if (fio_.joinable()) fio_.join(); vol_.close(); }
void Sim::carrega(const std::string &trk, int m) {
    Trava s(mxs_); Trava l(mx_); std::string e; prova_.stop(); prova_.dest.limpa(); prova_.barr.p.clear(); esquece(); pronto_ = false; pista_ = Track(); if (!pista_.load(trk, e)) throw std::runtime_error(e); som_.reset();
    carro_ = Car(); carro_.c = m == 1 ? mc40_spec() : m == 2 ? short_spec() : m == 3 ? road_spec() : m == 4 ? mrx_spec() : m == 5 ? sigma_spec() : m == 6 ? aldee_spyder_spec() : m == 7 ? vettore_spec() : m == 8 ? aldee118_spec() : m == 9 ? mrx_p3_spec() : m == 10 ? vettore_hayabusa_spec() : CarSpec(); base_ = fabrica_ = carro_.c; ap_ = Autopilot(); ap_.prepare(pista_, base_); ap_.race = true; vaga_ = (int)pista_.box["vagas"] / 2; aj_.cabs = base_.abs; aj_.ctc = base_.tc; aj_.propria = base_.abs > 0 || base_.tc > 0; prova_.barr.monta(pista_); carro_.reset(pista_, 0, 0, 0); for (size_t i = 0; i < std::size(ACERTOS); i++) acerto_[i] = ACERTOS[i].fabrica; { double t = 0; const double L = pista_.length(); if (pista_.has_line()) for (double s = 0; s < L; s += 5) t += 5 / std::max(8., ap_.planned(s)); else t = L / 96; volta0_l_ = base_.queima * base_.power * t * (!pista_.has_line() ? .80 : pista_.via ? .45 : .58); } pronto_ = true;
    if (!vivo_) { vivo_ = true; fio_ = std::thread(&Sim::linha, this); }
}
void Sim::volante_abre(void *h) { std::string e; if (!vol_.open(h, e)) std::fprintf(stderr, "volante: %s\n", e.c_str()); }
void Sim::eixo(int p, int ap, int ax, double a, double b) { Trava l(mx_); if (p >= 0 && p < 4 && ax >= 0 && ax < 8) ex_[p] = {ap, ax, a, b}; }
void Sim::botao(int p, int ap, int b) { Trava l(mx_); if (p >= 0 && p < 4 && b >= 0 && b < 128) bt_[p] = {ap, b}; }
std::string Sim::ffb_liga(int ap) { std::string e; return vol_.start_ffb(ap, e) ? "" : e; }
void Sim::ffb(double k, double t, double a, bool inv, double det) { Trava l(mx_); ganho_ = lim(k, 0, 2); teto_ = lim(t, 0, 1); amort_ = lim(a, 0, 2); inv_ = inv; det_ = lim(det, 0, 3); vol_.set_limit((float)teto_); }
void Sim::ffb_testa(double t) { Trava l(mx_); teste_ = lim(t, -.12, .12); }
void Sim::curso(double g) { Trava l(mx_); curso_ = lim(g, 90, 2520); }
void Sim::teclado(double e, double a, double f, bool h) { Trava l(mx_); if (pad_) aj_.zera(); pad_ = false; tec_.steer = e; tec_.throttle = a; tec_.brake = f; tec_.boost = h; }
void Sim::controle(bool on, double x, double a, double f, bool h) { Trava l(mx_); if (on != pad_) aj_.zera(); pad_ = on; if (on) { padx_ = lim(x, -1, 1); tec_.throttle = a; tec_.brake = f; tec_.boost = h; } }
void Sim::marcha(int d) { Trava l(mx_); (d > 0 ? ks_ : kd_) = 8; }
bool Sim::engata(int m) { Trava l(mx_); return carro_.engata(m); }
void Sim::ajudas(double a, double t, double e, double f, bool re, bool c) { Trava l(mx_); aj_.abs = lim(a, 0, 1); aj_.tc = lim(t, 0, 1); aj_.est = lim(e, 0, 1); aj_.freio = lim(f, 0, 1); aj_.re_auto = re; cambio_ = c; }
void Sim::eletronica(double a, double t) { Trava l(mx_); aj_.cabs = base_.abs > 0 ? lim(a, 0, 1) : 0; aj_.ctc = base_.tc > 0 ? lim(t, 0, 1) : 0; carro_.elet_abs = lim(a, 0, 1); carro_.elet_tc = lim(t, 0, 1); }
void Sim::acerto(double af, double ar, double mf, double mt, double am, double mar, double fr) {
    Trava l(mx_); auto poe = [&](const char *n, double x) { for (size_t i = 0; i < std::size(ACERTOS); i++) if (!std::strcmp(n, ACERTOS[i].nome)) acerto_[i] = lim(x, ACERTOS[i].min, ACERTOS[i].max); }; for (size_t i = 0; i < std::size(ACERTOS); i++) acerto_[i] = ACERTOS[i].fabrica;
    poe("asa_f", af); poe("asa_t", ar); poe("mola_f", mf); poe("mola_t", mt); poe("amort", am); poe("marchas", mar); poe("freio", fr); monta_acerto();      // a mesma conta que o servidor confere
}
void Sim::acerto_valores(const double *v, int n) { Trava l(mx_); for (int i = 0; i < (int)std::size(ACERTOS); i++) acerto_[i] = i < n && std::isfinite(v[i]) ? lim(v[i], ACERTOS[i].min, ACERTOS[i].max) : ACERTOS[i].fabrica; monta_acerto(); }
void Sim::robo(bool on, double r) { Trava l(mx_); robo_ = on; ap_.target = 110; ap_.lane = 0; ap_.pace = lim(r, .5, 1.1); }
// O carro de quem joga com o peso que a prova pede; o acerto escolhido e refeito por cima
void Sim::veste(const CarSpec &c) { if (c.mass == base_.mass && c.tanque == base_.tanque && c.power == base_.power) return; base_ = carro_.c = c;      /* monta_acerto so refaz o que o acerto muda: peso, inercia e torque vem daqui */ const double p = ap_.pace; ap_ = Autopilot(); ap_.prepare(pista_, base_); ap_.race = true; ap_.pace = p; monta_acerto(); }
std::vector<std::string> Sim::grade(int camp, int n, const std::string &eu, int lugar) { Trava l(mx_); return rede::monta_grade(camp, pista_, n, {eu}, lugar); }
void Sim::solo(double s, double lat, double v) { Trava l(mx_); if (!pronto_) return; esquece(); prova_.stop(); prova_.camp = 0; prova_.inscritos.clear(); veste(fabrica_); prova_.dest.limpa(); prova_.barr.refaz(); carro_.reset(pista_, s, lat, v); carro_.tanque = uso_[0] < 0 ? carro_.c.tanque : lim(uso_[0], 1, carro_.c.tanque); carro_.pneus_novos((int)uso_[1]); carro_.consumo = uso_[2]; carro_.desgaste = uso_[3]; carro_.danos = danos_; zera_parada(); }
int Sim::vaga_do_carro(int i) const { Trava l(mx_); return i == 0 ? vaga_ : prova_.on() && pista_.box.ok() && i < (int)prova_.car.size() ? prova_.vaga_de(i) : -1; }
void Sim::solo_box() { solo(0, 0, 0); Trava l(mx_); const Box &b = pista_.box; if (!pronto_ || !b.ok()) return; vaga_ = (int)b["vagas"] / 2; const double t = carro_.tanque, cs = carro_.consumo, dg = carro_.desgaste, dn = carro_.danos; carro_.na_vaga(pista_, vaga_); carro_.tanque = t; carro_.pneus_novos((int)uso_[1]); carro_.consumo = cs; carro_.desgaste = dg; carro_.danos = dn; servico_ = -1; feito_ = true; multado_ = false; excesso_ = 0; esquece(); }
void Sim::corrida(int n, int lug, unsigned sem, int voltas, bool regra, double azar, double nivel, double mans) {
    Trava l(mx_); if (!pronto_) return; esquece(); prova_.stop(); prova_.tipo = s_tipo_; prova_.prazo = s_prazo_; if ((int)s_grid_.size() == n) prova_.grid = s_grid_; s_tipo_ = 0; s_prazo_ = 0; s_grid_.clear(); const bool cp = s_camp_ > 0 && (int)s_grade_.size() == n; prova_.camp = cp ? s_camp_ : 0; prova_.inscritos = cp ? rede::inscreve(s_camp_, s_grade_) : std::vector<Inscricao>(); prova_.tempo_prova = cp && !prova_.tipo ? s_min_ * 60 : 0; prova_.janelas = cp && !prova_.tipo && pista_.box.ok() ? s_jan_ : 0; veste(cp ? prova_.inscritos[lug].c : fabrica_); if (prova_.tempo_prova > 0) voltas = 0; if (cp) mans = 0; s_camp_ = 0; if (prova_.tipo) mans = 0; prova_.pessoa_ = !robo_; prova_.laps = voltas; prova_.rule = regra; prova_.full = regra; prova_.azar = azar; prova_.nivel = lim(nivel, .85, 1.05); prova_.mans = mans > 0; if (mans > 0) prova_.sinal = mans; carro_.reset(pista_, 0, 0, 0); const CarSpec meu = carro_.c; carro_.c = base_; prova_.setup(pista_, &carro_, n, lug, sem); carro_.c = meu;
    for (Car *c : prova_.car) { c->danos = danos_; c->consumo = uso_[2]; c->desgaste = uso_[3]; if (c != &carro_ && pista_.has_line() && (pista_.clima ? pista_.clima->chuva > .8 : pista_.agua > .35)) c->pneus_novos(2, 55); } carro_.tanque = uso_[0] < 0 ? carro_.c.tanque : lim(uso_[0], 1, carro_.c.tanque); carro_.pneus_novos((int)uso_[1]); if (!prova_.tipo) prova_.abastece_robos(carro_.tanque); if (pista_.box.ok()) vaga_ = prova_.vaga_de(0); zera_parada();
}
void Sim::arruma(int eu, double s, double vao) {      // para filmar: pista limpa e o pelotao inteiro em fila, andando, com o jogador na posicao eu
    quebra(0, 6); Trava l(mx_); prova_.arruma(pista_, eu, s, vao);
}
void Sim::escapa(int i, double s, double lat, double v, double graus) {      // para filmar: o carro i sai da pista neste ponto; dali em diante e so a fisica
    Trava l(mx_); if (i < 1 || i >= (int)prova_.drv.size()) return; Car &c = *prova_.car[i]; c.reset(pista_, s, lat, v); const double a = graus * .0174533; M3 r = c.q.m(); const V3 f = r.x * std::cos(a) + r.y * std::sin(a); r.y = cross(r.z, f); r.x = f; c.q = Quat::from(r); c.vel = f * v; prova_.drv[i].crash = 1;
}
int Sim::obras(std::vector<PilhaTela> &a, std::vector<SoltoTela> &b, std::vector<PecaTela> &c, long &vp, long &vs) {      // copia so o que mudou desde as versoes vp e vs; devolve 1 = pilhas, 2 = pneus soltos e pecas
    Trava l(mx_); const Barreira &q = prova_.barr; const long s = q.vs + prova_.dest.versao; int m = 0;
    if (q.vp != vp) { vp = q.vp; m |= 1; a.clear(); for (const Pilha &x : q.p) a.push_back({g(x.pos), x.inteira, x.cinta}); }
    if (s != vs) { vs = s; m |= 2; b.clear(); c.clear(); for (const PneuSolto &x : q.solto) b.push_back({g(x.pos), g(x.eixo), (float)std::fmod(x.giro, 6.283185307)}); for (const Peca &x : prova_.dest.p) c.push_back({x.tipo, g(x.pos), {(float)x.ang[0], (float)x.ang[1], (float)x.ang[2]}}); }
    return m;
}
void Sim::quebra(int i, int como, double onde) { Trava l(mx_); if (como == 5) { prova_.rule = true; return; }
    if (como == 6) { Race &r = prova_; r.rule = false; r.phase = Race::GREEN; r.green = r.clock; r.barr.refaz(); r.dest.limpa(); for (int k = 1; k < (int)r.drv.size(); k++) if (r.drv[k].crash && !r.drv[k].out) { r.drv[k].out = true; r.car[k]->pos.z -= 60; } for (Official &o : r.crew) { o.s = o.home; o.lat = o.vl; o.v = o.rumo = 0; o.mode = 0; o.lights = false; o.sai = pista_.box["posto_s"] > 0 && !o.agulha ? 1 : -1; } return; }
    if (i > 0 && i < (int)prova_.drv.size()) { prova_.drv[i].crash = como; prova_.drv[i].bate = onde; prova_.drv[i].pass = -1; if (como == 2) prova_.rule = true; } }      // para filmar: 3 perde o motor e anda devagar, 2 encosta, 4 roda na curva, 5 liga a amarela, 6 pista limpa e bandeira verde
void Sim::ultima_volta() { Trava l(mx_); prova_.laps = (int)std::floor(prova_.progress(prova_.leader()) / pista_.length()) + 1; }
std::vector<int> Sim::encerra_sessao() { Trava l(mx_); prova_.encerra_sessao(); return prova_.ordem(); }
bool Sim::volta_garagem() { Trava l(mx_); if (!prova_.on() || !prova_.tipo) return false; if (prova_.papel == 2 && carro_.speed() > 1.5) return false; prova_.para_garagem(0); prova_.drv[0].box = 0; carro_.tanque = uso_[0] < 0 ? carro_.c.tanque : lim(uso_[0], 1, carro_.c.tanque); carro_.pneus_novos(pista_.has_line() && pista_.clima && pista_.clima->chuva > .8 ? 2 : (int)uso_[1]); carro_.rpm = carro_.c.rpm_idle; servico_ = -1; feito_ = true; multado_ = false; excesso_ = 0; esquece(); return true; }
void Sim::encerra() { Trava l(mx_); esquece(); prova_.stop(); }
void Sim::volta_pista() { { Trava l(mx_); if (prova_.on() && prova_.papel == 2) { if (carro_.speed() > 1.5) return; const auto b = Race::faz_mala(carro_); prova_.rejoin(pista_); Race::abre_mala(carro_, b.data(), b.size()); return; } } bool em; double s; { Trava l(mx_); em = prova_.on(); s = carro_.s; if (em) prova_.rejoin(pista_); } if (!em) solo(s, 0, 0); }
void Sim::tanque(double li, int p, double c, double d) { Trava l(mx_); uso_[0] = li; uso_[1] = p == 3 && !base_.pneu_rua ? 0 : p; /* rua so onde a ficha libera */ uso_[2] = c; uso_[3] = d; }
void Sim::danos(double x) { Trava l(mx_); danos_ = carro_.danos = lim(x, 0, 1);      // fracao do seletor 0-100%: 0 sem dano, 1 dano total como antes
    for (Car *c : prova_.car) c->danos = danos_; }
void Sim::piso(double n, double r) { Trava l(mx_); if (pronto_) pista_.emborracha(lim(pista_.has_groove() ? std::max(n, .85) : n, 0, 1), lim(r, 0, 100)); }      // oval: sempre bem emborrachado, com duas faixas
bool Sim::limite(const std::string &arq) { std::ifstream f(arq); CarSpec s = base_; std::vector<double> q; if (!(f >> s.freia >> s.traciona)) return false; for (double x; f >> x;) q.push_back(x); if (q.size() < 8) return false; Trava l(mx_); ap_.quanto = q; ap_.prepare(pista_, s); ap_.pace = 1; return true; }
void Sim::tempo(const Clima &c) { Trava l(mx_); if (pronto_) pista_.faz_tempo(c); }
Clima Sim::clima() { Trava l(mx_); return pista_.clima ? *pista_.clima : Clima(); }
// Para filmar: uma formacao so, com a borda a "dist" metros do centro da pista (negativo = ja em cima); encharca: segundos de chuva que a pista ja levou
void Sim::cena(double dist, double r, double pico, double encharca, bool pneu) {
    Trava l(mx_); if (!pista_.clima) return; Clima &c = *pista_.clima; const double u = std::hypot(c.ux(), c.uy()); for (Clima::Pancada &q : c.p) q = {}; c.p[0] = {c.cx - c.ux() / u * (dist + r), c.cy - c.uy() / u * (dist + r), r, pico, 400, 1e9, 2.5};
    if (encharca > 0) { const Clima::Pancada q = c.p[0]; const double t = c.ritmo, h = c.hora; c.ritmo = 20; for (int i = 0; i < encharca * 50; i++) { pista_.tempo(.001); c.p[0] = q; for (int k = 1; k < 6; k++) c.p[k] = {}; } c.ritmo = t; c.hora = h; } if (pneu) for (Car *k : prova_.car) k->pneus_novos(2, 55);
}
void Sim::adianta(double q) { Trava l(mx_); if (!pista_.clima) return; Clima &c = *pista_.clima; const double r = c.ritmo, h = c.hora; c.ritmo = 20; for (int i = 0; i < 900000 && !(c.chuva_em(c.cx, c.cy) < .1 && c.chuva_em(c.cx, c.cy, q) > .5 && c.chuva_em(c.cx, c.cy, q + 70) > 12); i++) pista_.tempo(.001); c.ritmo = r; c.hora = h; if (c.chuva_em(c.cx, c.cy, q + 70) > 3) for (Car *k : prova_.car) k->pneus_novos(2, 55); }      // chuva a vista: todos ja saem com pneu de chuva
void Sim::relogio(double k) { Trava l(mx_); if (pista_.clima) pista_.clima->ritmo = lim(k, 0, 120); }
double Sim::piso_marca(double s, double lat, int q) { Trava l(mx_); return !pista_.piso ? 0 : pista_.piso->le(q ? pista_.piso->m : pista_.piso->b, s, lat); }
bool Sim::piso_mapa(std::vector<uint8_t> &o, int &de, int quantas) {      // converte "quantas" fatias a partir de "de"; verdadeiro quando fecha a volta. Aos poucos: a volta inteira de uma vez dava um pico no quadro
    constexpr int N = Piso::N, M = Piso::M, B = 64; o.resize(N * M * 4); float t[4][B * M]; bool fim = false;
    for (; quantas > 0 && !fim; quantas -= B) {
        const int n = std::min(B, N - de); { Trava l(mx_); if (!pista_.piso) return false; const Piso &p = *pista_.piso; const std::vector<float> *v[4] = {&p.b, &p.m, &p.a, &p.fl}; for (int k = 0; k < 4; k++) std::memcpy(t[k], v[k]->data() + (size_t)de * M, sizeof(float) * n * M); }
        for (int i = 0; i < n; i++) for (int j = 0; j < M; j++) { uint8_t *p = &o[4 * (j * N + de + i)]; const int q = i * M + j; p[0] = (uint8_t)(255 * t[0][q]); p[1] = (uint8_t)(255 * t[1][q]); p[2] = (uint8_t)std::min(255.f, 85 * t[2][q]); p[3] = (uint8_t)std::min(255.f, 255 * 1.6f * t[3][q]); }
        de += n; if (de >= N) { de = 0; fim = true; }
    }
    return fim;
}
// ---- Box de quem joga
double Sim::falta_vaga() const { const Box &b = pista_.box; if (prova_.on()) return prova_.falta_vaga(0); return pista_.via ? b.vaga(vaga_) - carro_.sp : std::remainder(b.vaga(vaga_) - carro_.s, pista_.length()); }
double Sim::alvo_litros() const {      // ate onde encher: o pedido, ou o que falta para acabar a corrida com uma volta de folga
    const double T = carro_.c.tanque; if (ped_.litros >= 0) return lim(ped_.litros, carro_.tanque, T); const double f = prova_.on() ? prova_.voltas_que_faltam(0) : 999; return lim(por_volta() * (f + 1), carro_.tanque, T);
}
double Sim::litros_volta() { Trava l(mx_); return por_volta(); }
void Sim::servico(Controls &u) {      // 1 ms, com o carro dentro do box
    const Box &b = pista_.box; const double f = falta_vaga(), y = pista_.via ? carro_.lp : carro_.lat; const bool na = carro_.speed() < .3 && ((prova_.tipo && prova_.tem_garagem() && y > b["gar_lat"] - 4) || (std::fabs(f) < 3 && std::fabs(y - b["lat_vaga"]) < 2.2));
    if (!na) { if (servico_ > 0) { u.throttle = 0; u.brake = 1; } if (f > 10) feito_ = false; if (servico_ <= 0) return; } if (!prova_.on() || prova_.tipo || prova_.drv[0].fin > 0) return;      // no treino quem cuida e a tela dos boxes
    if (servico_ <= 0) { if (feito_) return; serv_ini_ = carro_.tanque; serv_alvo_ = alvo_litros(); if (ped_.pneu > 2 && serv_alvo_ < carro_.tanque + .5 && !(ped_.conserta && carro_.avaria() > .1)) { feito_ = true; return; } servico_ = serv_total_ = Race::tempo_parada(carro_, serv_alvo_, ped_.pneu < 3, ped_.conserta); paradas_++; }
    u.throttle = 0; u.brake = 1; servico_ -= .001; const double k = lim((serv_total_ - servico_ - .6) / std::max(.5, serv_total_ - 1.2), 0, 1); carro_.tanque = std::max(carro_.tanque, serv_ini_ + (serv_alvo_ - serv_ini_) * k); if (servico_ > 0) return;
    carro_.tanque = std::max(carro_.tanque, serv_alvo_); if (ped_.conserta) carro_.conserta(); if (ped_.pneu < 3) carro_.pneus_novos(ped_.pneu, ped_.pneu == 2 ? 55 : 80); servico_ = -1; feito_ = true; volta_lit_ = -1; prova_.drv[0].lit0 = 0;
}
bool Sim::prepara(double litros, int pneu) {
    Trava l(mx_); if (!pronto_ || (prova_.on() && !prova_.tipo) || carro_.speed() > 1 || !carro_.no_box(pista_)) return false; uso_[0] = lim(litros, 1, carro_.c.tanque); uso_[1] = pneu; carro_.tanque = uso_[0]; carro_.conserta(); carro_.pneus_novos(pneu, pneu == 2 ? 55 : 80); volta_lit_ = -1; feito_ = true; return true;
}
bool Sim::vaga_pontos(F3 p[4]) {      // cantos da vaga de quem joga, para marcar no chao
    Trava l(mx_); const Box &b = pista_.box; if (!pronto_ || !b.ok() || (prova_.on() && prova_.tipo && prova_.tem_garagem())) return false; const Track &t = pista_.via ? *pista_.via : pista_; const double v = b.vaga(vaga_), y = b["lat_vaga"]; for (int i = 0; i < 4; i++) { const double s = v + (i & 1 ? 3.1 : -3.1); p[i] = g(t.at(pista_.via ? s : Autopilot::wrap(s, t.length()), y + (i & 2 ? 1.35 : -1.35))); } return true;
}
void Sim::ensaia(double atras, double v, bool contra) {      // poe o carro a tantos metros da propria vaga, ou de costas na reta
    Trava l(mx_); const Box &b = pista_.box; if (!pronto_ || !b.ok()) return; if (contra) { carro_.reset(pista_, pista_.length() - 300, 0, 0); carro_.leva(pista_, pista_.length() - 300, 0, 3.14159265, v, .001); } else { const auto m = Race::faz_mala(carro_); carro_.na_vaga(pista_, vaga_); Race::abre_mala(carro_, m.data(), m.size()); const double x = b.vaga(vaga_) - atras; carro_.leva(pista_.via ? *pista_.via : pista_, pista_.via ? x : Autopilot::wrap(x, pista_.length()), pista_.via && atras > 8 ? b["lat_via"] : b["lat_vaga"], 0, v, .001, pista_.via != nullptr); }
    if (prova_.on()) prova_.drv[0].sl = carro_.s; servico_ = -1; feito_ = false; esquece();
}
void Sim::agua(double x) { Trava l(mx_); pista_.agua = lim(x, 0, 1); }
void Sim::passo() {                                      // 1 ms
    if (!pronto_ || parado_) { vol_.set_torque((float)teste_); return; }
    Controls u = tec_; carro_.guina = 0;
    if (pad_) u.steer = aj_.volante(carro_, padx_, .001); else {
        DeviceState s[4]; for (int i = 0; i < 4; i++) s[i] = vol_.state(ex_[i].ap); auto le = [&](int i) { const Eixo &a = ex_[i]; return !s[i].connected || std::fabs(a.fundo - a.solto) < .05 ? 0. : lim((s[i].axes[a.ax] - a.solto) / (a.fundo - a.solto), 0, 1); };
        if (s[0].connected) u.steer = -s[0].axes[ex_[0].ax] * curso_ * .5 * 3.14159265 / 180; if (ex_[1].ap >= 0) u.throttle = std::max(u.throttle, le(1)); if (ex_[2].ap >= 0) u.brake = std::max(u.brake, le(2)); if (ex_[3].ap >= 0) u.clutch = le(3);
        bool b[4]; for (int i = 0; i < 4; i++) { const auto d = vol_.state(bt_[i].ap); b[i] = d.connected && d.buttons[bt_[i].b]; } u.up |= b[0]; u.down |= b[1]; u.boost |= b[2]; if (b[3] && !blim_) liga_ = !liga_; blim_ = b[3];
    }
    const bool ia = prova_.on() ? robo_ || !prova_.manual() : robo_;
    if (prova_.on() && ia) {} else if (robo_) { const double pc = ap_.pace; ap_.pace *= std::sqrt(pista_.confia(carro_.s, carro_.lat, carro_.speed(), carro_.composto)); u = ap_.drive(pista_, carro_, .001); ap_.pace = pc; } else if (cambio_ && carro_.gear > 0 && !(u.down && carro_.gear == 1)) { u.up = sobe_ = !sobe_ && giro_troca(carro_) > carro_.c.rpm_max * .98 && carro_.gear < carro_.c.marchas; u.down = desce_ = !desce_ && want_down(carro_); }
    if (ks_ > 0) { u.up = ks_ > 4; ks_--; } if (kd_ > 0) { u.down = kd_ > 4; kd_--; }
    if (!ia && carro_.c.cambio == 1 && (cambio_ || pad_ || ex_[3].ap < 0)) pe_.passo(u.up && !pe_up_, u.down && !pe_dn_, carro_.gear, carro_.speed(), .001, u.clutch, u.throttle); pe_up_ = u.up; pe_dn_ = u.down;      // cambio em H sem pedal de embreagem: o jogo pisa por voce
    if (!ia) aj_.aplica(pista_, carro_, ap_, u, .001); else aj_.zera();
    if (!ia) {                                           // box: limitador corta o motor; passar do limite por meio segundo da multa; na corrida, parar na propria vaga faz o que o piloto pediu
        const int bx = carro_.no_box(pista_); const double v = carro_.speed(), lm = pista_.box["vlim"]; if (lm > 0 && (liga_ || (bx == 2 && limita_))) { u.throttle *= lim(lm - v, 0, 1); u.boost = false; }
        if (!bx) { multado_ = false; excesso_ = 0; servico_ = -1; } else if (bx == 2 && !multado_) { excesso_ = v > lm + 1.4 ? excesso_ + .001 : 0; if (excesso_ > .5) { multado_ = true; multas_++; if (prova_.on()) prova_.drv[0].pen += 10; } }
        if (bx) servico(u); else feito_ = false; if (segura_) { u.throttle = 0; u.brake = 1; u.up = u.down = u.boost = false; }
    }
    if (derrapa > 0 && robo_ && !prova_.on()) { const double d = carro_.s - derrapa; if (d > 0 && d < 45) { u.throttle = 1; u.brake = 0; u.steer = lim(u.steer * 2.2 + (u.steer > 0 ? .35 : -.35), -1, 1); } }      // para gravar: forca o carro a escorregar neste ponto
    if (prova_.on()) { prova_.step(pista_, ia ? nullptr : &u); if (ia) u = prova_.drv[0].u; } else { if (!ia) { const int antes = contra_.n; if (Race::anda_contra(contra_, carro_, pista_, .001) || contra_.aviso || contra_.n != antes) carro_.lap_valid = false; } eu_.assign(1, &carro_); carro_.push = carro_.twist = {}; prova_.barr.passo(pista_, eu_, .001); carro_.step(pista_, u, .0005); carro_.step(pista_, u, .0005); prova_.dest.passo(pista_, eu_, .001); }
    if (carro_.laps != volta_n_) { const double g = volta_lit_ - carro_.tanque; if (volta_lit_ > 0 && carro_.laps == volta_n_ + 1 && g > .05 && carro_.laps > 1) volta_l_ = volta_l_ > 0 ? .5 * (volta_l_ + g) : g; volta_n_ = carro_.laps; volta_lit_ = carro_.tanque; }      // consumo medido volta a volta; abasteceu no meio: aquela nao conta
    pista_.tempo(.001); if (pista_.clima) prova_.molha(pista_.agua); usado_ = u; vel_ += ((u.steer - ue_) * 1000 - vel_) * .06; ue_ = u.steer;
    const double br = carro_.col_torque / carro_.c.ffb_ref; liso_ += (br - liso_) * .049; fx_ = (br + (br - liso_) * det_) * ganho_ - amort_ * vel_ / 6; const double lm = std::max(teto_, .01), a = std::fabs(fx_) / lm, f = lm * (a < .8 ? a : .8 + .2 * std::tanh((a - .8) / .2));
    vol_.set_torque(teste_ != 0 ? (float)teste_ : robo_ || pad_ ? 0.f : (float)((inv_ ? 1 : -1) * std::copysign(f, fx_)));
}
Sim::Pose Sim::de(const Car &c) { Pose a; a.p = c.pos; a.q = c.q; for (int k = 0; k < 4; k++) { a.u[k] = c.wh[k].u; a.giro[k] = c.wh[k].spin; } return a; }
void Sim::guarda() { auto &a = anel_[nq_++ % 64]; a.clear(); if (prova_.on()) for (Car *c : prova_.car) a.push_back(de(*c)); else a.push_back(de(carro_)); }
Sim::Pose Sim::pose(size_t i, const Car &c) const {      // entre dois passos da fisica, no instante do quadro
    if (nq_ < 2) return de(c); const long a = std::clamp((long)std::floor(rt_), std::max(0L, nq_ - 63), nq_ - 1), b = std::min(a + 1, nq_ - 1); const auto &x = anel_[a % 64], &y = anel_[b % 64]; if (i >= x.size() || i >= y.size()) return de(c); const Pose &A = x[i], &B = y[i]; const double f = lim(rt_ - a, 0, 1); if (len(B.p - A.p) > 2) return B;
    Pose r; r.p = A.p + (B.p - A.p) * f; const double *p = &A.q.w; (void)p; const double sg = A.q.w * B.q.w + A.q.x * B.q.x + A.q.y * B.q.y + A.q.z * B.q.z < 0 ? -1 : 1; auto m = [&](double u, double v) { return u + (v * sg - u) * f; }; r.q.w = m(A.q.w, B.q.w); r.q.x = m(A.q.x, B.q.x); r.q.y = m(A.q.y, B.q.y); r.q.z = m(A.q.z, B.q.z);
    const double n = 1 / std::sqrt(r.q.w * r.q.w + r.q.x * r.q.x + r.q.y * r.q.y + r.q.z * r.q.z); r.q.w *= n; r.q.x *= n; r.q.y *= n; r.q.z *= n; for (int k = 0; k < 4; k++) { r.u[k] = A.u[k] + (B.u[k] - A.u[k]) * f; r.giro[k] = A.giro[k] + std::remainder(B.giro[k] - A.giro[k], 6.283185307) * f; } return r;
}
void Sim::linha() {
    using R = std::chrono::steady_clock; timeBeginPeriod(1); auto prox = R::now();
    while (vivo_) { prox += std::chrono::milliseconds(1); const auto t = R::now(); if (prox < t - std::chrono::milliseconds(40)) prox = t; { Trava l(mx_); if (!manual_) { passo(); if (pronto_ && !parado_) guarda(); } ms_ = std::max(ms_ * .999, std::chrono::duration<double, std::milli>(R::now() - t).count()); } std::this_thread::sleep_until(prox); }
    timeEndPeriod(1);
}
void Sim::anda(int ms) { Trava l(mx_); for (int i = 0; i < ms; i++) { passo(); guarda(); } }
const Tela &Sim::tela(double dt) {
    Trava l(mx_); const double u = nq_ - 1.; if (manual_) rt_ = u - 2 + resto_; else if (!parado_) { rt_ += dt * 1000; const double e = u - 7 - rt_; if (std::fabs(e) > 30) rt_ = u - 7; else rt_ += e * std::min(1., dt * 4); } rt_ = lim(rt_, std::max(0., u - 60), std::max(0., u));
    Tela &t = tela_; t.eu = carro_; t.u = usado_; t.ffb = vol_.output(); t.satura = std::fabs(fx_) > teto_; t.abs = aj_.luz_abs > .4; t.tc = aj_.luz_tc > .4; t.gasto_ms = ms_; t.box = carro_.no_box(pista_); t.limite = pista_.box["vlim"]; t.limitador = liga_ || (t.box == 2 && limita_); t.multas = multas_; if (pista_.clima) t.clima = *pista_.clima; t.agua = pista_.piso ? pista_.piso->media : 0; t.asfalto = pista_.piso ? pista_.piso->tmed : 37; t.servico = servico_; t.contra = prova_.on() ? prova_.drv[0].contra.aviso : contra_.aviso; t.contras = prova_.on() ? prova_.drv[0].contra.n : contra_.n;
    { Parada &q = t.parada; q = Parada(); q.p = ped_; q.por_volta = por_volta(); q.alvo = alvo_litros(); q.feitas = paradas_; q.total = serv_total_; q.feita = feito_; q.prevista = ped_.pneu > 2 && q.alvo < carro_.tanque + .5 && !(ped_.conserta && carro_.avaria() > .1) ? 0 : Race::tempo_parada(carro_, q.alvo, ped_.pneu < 3, ped_.conserta);
        if (t.box && pista_.box.ok()) { const Box &b = pista_.box; const double y = pista_.via ? carro_.lp : carro_.lat; q.perto = true; q.falta = falta_vaga(); q.lado = b["lat_vaga"] - y; q.na_vaga = (prova_.tipo && prova_.tem_garagem() && y > b["gar_lat"] - 4) || (std::fabs(q.falta) < 3 && std::fabs(q.lado) < 2.2); } } t.c.clear(); t.of.clear();
    auto poe = [&](size_t i, const Car &c) { const Pose p = pose(i, c); const M3 r = p.q.m(); CarroTela k; k.m = M4::de(g(r.y * -1), g(r.z), g(r.x * -1), g(p.p)); for (int w = 0; w < 4; w++) { k.u[w] = (float)p.u[w]; k.giro[w] = (float)std::fmod(p.giro[w], 6.283185307); k.pneu[w][0] = c.wh[w].fz > 0 ? (float)c.def[w][0] : 0; k.pneu[w][1] = (float)c.def[w][1]; k.pneu[w][2] = (float)((w < 2 ? c.c.rf : c.c.rr) + (w == 3 ? c.c.stagger : 0)); } k.ester = (float)(c.steer / c.c.steer_ratio); k.s = c.s; k.lat = c.lat; k.v = c.speed(); k.freia = i && prova_.on() ? prova_.freando((int)i) : usado_.brake > .02; k.cg = (float)c.c.cg; k.eixo[0] = (float)(c.c.wheelbase * (1 - c.c.front)); k.eixo[1] = (float)(-c.c.wheelbase * c.c.front); if (prova_.on() && prova_.camp) { k.classe = prova_.classe((int)i); k.lugar_classe = prova_.lugar_classe((int)i); } if (pista_.clima && pista_.piso && !c.via) {
            k.agua = (float)pista_.piso->le(pista_.piso->a, c.s, c.lat); const double L = pista_.length(); k.eixo[0] = (float)(c.c.wheelbase * (1 - c.c.front)); k.eixo[1] = (float)(-c.c.wheelbase * c.c.front); k.aberta = c.c.cyl != 4; k.sobe = (float)Spray::sobe(c.c.cla, k.v, c.air.def); k.arrasta = (float)Spray::arrasta(c.c.cda);
            if (k.agua > .001f) for (int w = 0; w < 4; w++) { if (c.wh[w].fz < 50 || c.wh[w].grass || c.wh[w].terra || c.wh[w].brita) continue; const Spray::Jato j = Spray::roda({pista_.piso->le(pista_.piso->a, std::fmod(c.s + k.eixo[w / 2] + L, L), c.lat + (w & 1 ? -.5 : .5) * (w < 2 ? c.c.track_f : c.c.track_r)), k.v, c.wh[w].fz / c.c.fz0, c.gasto[w], c.composto == 2, w > 1}); k.jato[w] = (float)j.nuvem; k.leque[w] = (float)j.leque; } } for (int w = 0; w < 4; w++) { if (c.wh[w].fz < 50) continue; if (c.wh[w].grass) k.terra += pista_.agua > .1 ? 0 : .25f; else if (k.agua < .1f && c.wh[w].slip > 2.2) k.fumaca += .25f * (float)lim((c.wh[w].slip - 2.2) / 4, 0, 1) * (float)lim(c.speed() / 8, 0, 1); } k.lugar = prova_.on() ? prova_.place[i] : 0; k.andou = prova_.on() ? prova_.progress((int)i) : 0; if (prova_.on() && !prova_.tipo) { k.box = prova_.estado_box((int)i) >= 2; k.paradas = i ? prova_.drv[i].paradas : paradas_; } if (prova_.on() && prova_.tipo) { k.melhor = prova_.drv[i].melhor; k.dentro = prova_.drv[i].box >= 5 || prova_.parado_dentro((int)i); } t.c.push_back(k); };
    Prova &p = t.p; p = Prova(); p.on = prova_.on(); if (!p.on) { poe(0, carro_); return t; }
    for (size_t i = 0; i < prova_.car.size(); i++) { poe(i, *prova_.car[i]); const auto &d = prova_.drv[i]; if (d.out) continue; if (d.crash == 3) t.c.back().motor = 1; else if (d.crash == 2) t.c.back().motor = (float)lim(1 - d.still / 40, .15, 1); }      // motor quebrado solta fumaca
    p.tipo = prova_.tipo; if (p.tipo) { p.falta = std::max(0., prova_.prazo - prova_.clock); p.melhor = prova_.drv[0].melhor; p.garagem = prova_.parado_dentro(0); }
    if (prova_.camp) {
        const Driver &d = prova_.drv[0]; p.camp = prova_.camp; p.desconto = d.jvoltas; if (prova_.tempo_prova > 0) p.resta = prova_.resta_prova(); const int nj = prova_.num_janelas();
        for (int k = 0; k < nj && !p.janela; k++) if (!(d.jfeitas >> k & 1)) { p.abre = prova_.janela_abre(k) - prova_.clock; p.fecha = prova_.janela_fecha(k) - prova_.clock; p.janela = p.abre > 0 ? 1 : 2; } if (d.jent >= 0 && d.jk >= 0) p.parada = std::max(0., prova_.parada_minima() - (prova_.clock - d.jent));
    }
    p.mans = prova_.mans; p.sinal = prova_.sinal; p.fim = prova_.over; p.lider = prova_.lead0(); p.zona = prova_.inzone(); p.fase = (int)prova_.phase; p.passo = prova_.step_y; p.voltas = prova_.laps; p.relogio = prova_.clock; p.verde = prova_.green; p.ate_mao = std::max(0., -(prova_.progress(0) + pista_.length() - 2200)); p.assume = std::max(0., prova_.toma - prova_.clock); p.chegada = prova_.drv[0].fin; p.pena = prova_.drv[0].pen; for (size_t k = 1; k < prova_.queue.size(); k++) if (prova_.queue[k] == 0) p.segue = prova_.queue[k - 1];
    for (auto o : prova_.crew) { const double L = pista_.length(), x = o.v * prova_.sub(); o.s = Autopilot::wrap(o.s + x, L); o.spin += x / .36; const V3 a = pista_.at(o.s, o.lat), b = pista_.at(Autopilot::wrap(o.s + 1.5, L), o.lat + 1.5 * std::tan(o.rumo)), e = pista_.at(o.s, o.lat + .8), f = unit(b - a), n = unit(cross(f, e - a)), s = cross(f, n); t.of.push_back({o.kind, M4::de(g(s), g(n), g(f * -1), g(a)), (float)std::fmod(o.spin, 6.283185307), o.lights}); }
    return t;
}
std::vector<Chegada> Sim::resultado() { Trava l(mx_); std::vector<Chegada> r; const int n = (int)prova_.car.size(); for (int p = 0; p < n; p++) for (int i = 0; i < n; i++) if (prova_.place[i] == p) { r.push_back(prova_.tipo ? Chegada{i, prova_.drv[i].giros, prova_.drv[i].melhor, 0, false} : Chegada{i, prova_.drv[i].fin > 0 ? prova_.drv[i].vfim : (int)std::max(0., std::floor(prova_.progress(i) / pista_.length())), prova_.drv[i].fin, prova_.drv[i].pen, prova_.drv[i].out}); if (prova_.camp) { Chegada &c = r.back(); c.camp = prova_.camp; c.classe = prova_.classe(i); c.lugar_classe = prova_.lugar_classe(i); c.modelo = prova_.modelo_de(i); if (!prova_.tipo) { c.pontos = prova_.pontos(i); c.desconto = prova_.drv[i].jvoltas; } } } return r; }
void Sim::mesa(const double *v) { Trava l(mxs_); for (int i = 0; i < MS_N; i++) som_.mesa.alvo[i] = rodas_.mesa.alvo[i] = v[i]; amb_nivel = (float)v[MS_AMBIENTE]; }
void Sim::som(int mic, F3 pos, F3 dir, F3 vel, int n, float *out) {
    Trava s(mxs_); std::vector<SoundCar> cs; std::vector<CarroSom> rs; double chove = 0; const V3 oi{pos.x, -pos.z, pos.y}; cs.reserve(Race::MAX); rs.reserve(Race::MAX); auto add = [&](const Car &c, double thr, bool longe) {      // longe: carro de outra maquina, que aqui nao passa por Car::step
        double sl = 0; for (auto &w : c.wh) sl = std::max(sl, (double)w.slip); SoundCar s; const M3 R = c.q.m(); s.pos = c.pos; s.vel = c.vel; s.fwd = R.x; s.rpm = c.rpm; s.thr = thr; s.gap = c.wall_gap; s.def = c.air.def; s.turb = c.air.turb; s.slip = 0; s.gear = c.gear; s.cyl = c.c.cyl; s.som = c.c.som; s.rmax = c.c.rpm_max * .97;
        if (cs.empty()) { double wr, wl, h = c.s; pista_.walls(c.s, wr, wl); const V3 p = pista_.at(c.s, 0); auto q = pista_.query(p.x, p.y, h); const double dr = c.lat - q.outer + wr, md = pista_.mid(c.s), dl = md > 0 ? md - c.lat : q.inner + wl - c.lat; s.lado = dl < dr ? 1 : -1; s.amb = lim(1.35 - (dr + dl) / 21, 0, 1); const Box &b = pista_.box;
            for (int k = 0; k < 2; k++) if (b[k ? "eco3" : "eco1"] > 0) { const double a = b[k ? "eco2" : "eco0"], e = b[k ? "eco3" : "eco1"], L = pista_.length(), x = std::fmod(c.s - a + 2 * L, L), w = std::fmod(e - a + L, L); if (x < w) s.arq = std::max(s.arq, lim(std::min(x, w - x) / 60, 0, 1)); } }
        cs.push_back(s); CarroSom q; q.pos = c.pos; const V3 lg = c.pos - oi; if (rs.empty() || dot(lg, lg) < 200 * 200) for (int k = 0; k < 4; k++) {      // o que cada roda faz no chao, para os sons de pneu, zebra e agua
            const Wheel &w = c.wh[k]; RodaSom &r = q.r[k]; const double va = std::sqrt(dot(c.vel, c.vel)); r.v = va; r.rho = va > 1 || std::fabs(w.w) > 3 ? w.slip : 0; r.desl = std::max(va, 2.) * std::hypot(w.kappa, w.tan_a); r.carga = w.fz / c.c.fz0; r.chao = w.brita ? 3 : w.terra ? 2 : w.grass ? 1 : 0; r.trava = va > 4 && std::fabs(w.w) * .33 < .15 * va;
            TrackPoint p; if (w.visto && !longe) { p.s = w.s; p.lat = w.lat; p.outer = w.outer; p.inner = w.inner; } else { const V3 h = c.pos + R * V3{c.c.wheelbase * (k < 2 ? 1 - c.c.front : -c.c.front), (k & 1 ? -.5 : .5) * (k < 2 ? c.c.track_f : c.c.track_r), 0}; double hint = c.s; p = pista_.query(h.x, h.y, hint); } r.zebra = pista_.liso(p) == 2 ? std::clamp(.7, 0., 1.) : 0; r.ranhura = r.zebra > 0 ? std::min(1., pista_.rib / .006) : 0; r.filme = pista_.clima && pista_.piso ? pista_.piso->le(pista_.piso->a, p.s, p.lat) : pista_.agua * 1.2; r.joga = (c.composto == 2 ? 1 - .3 * lim(c.gasto[k], 0, 1) : .75) * (k > 1 ? .85 : 1); }
        if (rs.empty() && std::getenv("ECKERT_RODAS")) { static int z = 0; static double mx = 0; mx = std::max(mx, Assoalho::forca(pista_, c)); if (z++ % 6 == 0) { std::printf("RODA s %.0f v %.0f", c.s, q.r[0].v * 3.6); for (auto &r : q.r) std::printf(" | rho %.2f desl %.1f zeb %.1f ch %d agua %.2f%s", r.rho, r.desl, r.zebra, r.chao, r.filme, r.trava ? " TRAVA" : ""); std::printf(" | fundo %.2f muro %.2f", mx > 0 ? std::max(mx, .01) : 0., c.wall_gap); mx = 0; std::printf("\n"); } }
        if (rs.empty() || dot(lg, lg) < 60 * 60) { q.fundo = q.r[0].v > 3 ? Assoalho::forca(pista_, c) : 0; int m = 0; for (auto &r : q.r) m += r.chao > 0; q.mole = m > 2; q.muro = std::clamp((.03 - c.wall_gap) / .05, 0., 1.); q.lado = s.lado > 0 ? 0 : 1; q.hit = c.hit; }
        rs.push_back(q); };
    { Trava l(mx_); if (!pronto_) { std::fill(out, out + 2 * n, 0.f); return; } if (prova_.on()) for (size_t i = 0; i < prova_.car.size(); i++) add(*prova_.car[i], prova_.drv[i].u.throttle, prova_.fora((int)i)); else add(carro_, usado_.throttle, false); if (pista_.clima) chove = pista_.clima->chuva_em(oi.x, oi.y); }
    if (const int a = amostra_; a >= 0 && !cs.empty() && !rs.empty()) {      // jogo pausado no menu de som: o carro "anda" parado e o canal escolhido entra de tempo em tempo
        tam_ += n / 48000.; const double c = std::fmod(tam_, 4.8), rm = cs[0].rmax; const bool sobe = c < 3.6, motor = a <= MS_CARROCERIA || a == MS_VENTO || a == MS_ECO, liga = std::fmod(tam_, 2.) < 1.2; SoundCar &s = cs[0]; CarroSom &r = rs[0]; if (mic <= 1) s.vel = s.fwd * 45;
        if (motor) { const int g = sobe ? (int)(c / 1.2) : 2; const double u = sobe ? std::fmod(c, 1.2) / 1.2 : 1 - (c - 3.6) / 1.2; s.rpm = rm * (.58 + .40 * u); s.thr = sobe; s.gear = 3 + g; } else { s.rpm = rm * .62; s.thr = .5; s.gear = 4; }
        r.fundo = r.muro = 0; r.hit = 0; chove = 0; for (auto &w : r.r) { w = RodaSom(); w.v = 45; } if (a == MS_ZEBRA && liga) for (int w : {1, 3}) r.r[w].zebra = .7, r.r[w].ranhura = std::min(1., pista_.rib / .006); if (a == MS_DERRAPA && liga) for (int w : {2, 3}) r.r[w].rho = 1.7, r.r[w].desl = 5; if (a == MS_FORA) for (auto &w : r.r) w.chao = 1 + (int)(tam_ / 1.6) % 3; if (a == MS_ASSOALHO && liga) r.fundo = .5; if (a == MS_MURO && liga) r.muro = 1; if (a == MS_PANCADA) r.hit = std::fmod(tam_, 1.4) < .05 ? .8 : 0; if (a == MS_AGUA) for (auto &w : r.r) w.filme = 1; if (a == MS_CHUVA) chove = 15;
    }
    auto f = [](F3 v) { return V3{v.x, -v.z, v.y}; }; som_.render(cs, std::clamp(mic, 0, 3), f(pos), f(dir), f(vel), n, out); rodas_.render(rs, std::clamp(mic, 0, 3), oi, f(dir), !cs.empty() && cs[0].cyl == 4, chove, n, out); for (int i = 0; i < 2 * n; i++) { const float x = std::fabs(out[i]); if (x > .8f) out[i] = std::copysign(.8f + .2f * std::tanh((x - .8f) / .2f), out[i]); }
}

// --- Online ---
void Sim::monta_acerto() { acerta(carro_.c, base_, [&](const char *n, double p) { for (size_t i = 0; i < std::size(ACERTOS); i++) if (!std::strcmp(n, ACERTOS[i].nome)) return acerto_[i]; return p; }); }
void Sim::corrida_online(const rede::Largada &g) {
    danos(g.r.danos); piso(g.r.borracha, g.r.evolui); Clima c; if (rede::abre_clima(g.clima.data(), g.clima.size(), c)) tempo(c); tanque(std::max(3., g.r.litros * .01 * base_.tanque), 0, g.r.consumo, g.r.desgaste); { std::vector<int> gr; for (int i = 0; i < (int)g.grid.size(); i++) gr.push_back(g.grid[i == 0 ? g.lugar : i - 1 < g.lugar ? i - 1 : i]); sessao(g.tipo, g.prazo, gr); } if (g.r.camp) campeonato(g.r.camp, g.r.minutos, g.r.janelas, g.carros); corrida(g.n, g.lugar, g.semente, g.r.voltas, g.r.regra, 0, g.r.nivel, g.r.mans ? g.sinal : 0);
    Trava l(mx_); if (pista_.has_line() && pista_.clima && pista_.clima->chuva > .8) carro_.pneus_novos(2, 55); if (!g.mala.empty()) Race::abre_mala(carro_, g.mala.data(), g.mala.size()); prova_.rede(2, g.lugar); if (pista_.box.ok()) vaga_ = prova_.vaga_de(0); servico_ = -1; multado_ = false; excesso_ = 0;
}
bool Sim::box_online() {      // so com o carro parado: vai para a propria vaga com o combustivel, o pneu e o dano que tem
    { bool s; { Trava l(mx_); s = prova_.on() && prova_.tipo && prova_.entrei; } if (s) return volta_garagem(); }
    Trava l(mx_); if (!prova_.on() || prova_.papel != 2 || !prova_.entrei || carro_.speed() > 1.5 || !pista_.box.ok()) return false; const auto b = Race::faz_mala(carro_); const double s0 = carro_.s; carro_.na_vaga(pista_, vaga_); Race::abre_mala(carro_, b.data(), b.size()); Driver &d = prova_.drv[0]; if (carro_.s > s0 + 1 && d.turns >= 0) d.turns--; d.sl = carro_.s; d.crash = 0; d.still = 0; servico_ = -1; multado_ = false; excesso_ = 0; esquece(); return true;
}
rede::Bytes Sim::meu_estado() { Trava l(mx_); return prova_.on() ? prova_.manda_estado() : rede::Bytes(); }
void Sim::chegou_todos(const uint8_t *d, size_t n, double a) { Trava l(mx_); if (prova_.on()) { const bool antes = prova_.entrei; prova_.recebe_todos(d, n, lim(a, 0, .5)); if (!antes && prova_.entrei) esquece(); } }
void Sim::chegou_prova(const uint8_t *d, size_t n) { Trava l(mx_); if (prova_.on()) prova_.recebe_prova(d, n); }
void Sim::chegou_clima(const uint8_t *d, size_t n) { Trava l(mx_); if (prova_.on() && pista_.clima) rede::abre_clima(d, n, *pista_.clima); }
void Sim::chegou_piso(const uint8_t *d, size_t n) { Trava l(mx_); if (prova_.on() && pista_.piso) rede::tira_piso(d, n, *pista_.piso); }
void Sim::religou(const rede::Bytes &b) { Trava l(mx_); if (!prova_.on() || prova_.papel != 2) return; prova_.entrei = false; prova_.rem[0].on = true; if (!b.empty()) Race::abre_mala(carro_, b.data(), b.size()); }
void Sim::ficha_rede(std::vector<double> &c, std::vector<double> &a, double *r) { Trava l(mx_); if (!prova_.on() || prova_.papel != 2) return; c = ficha(carro_.c); a.assign(acerto_, acerto_ + std::size(ACERTOS)); r[0] = carro_.danos; r[1] = carro_.consumo; r[2] = carro_.desgaste; }
rede::Bytes Sim::mala(bool &bx) { Trava l(mx_); bx = carro_.no_box(pista_) == 2 && carro_.speed() < 1; return prova_.on() && prova_.papel == 2 && prova_.entrei ? Race::faz_mala(carro_) : rede::Bytes(); }
