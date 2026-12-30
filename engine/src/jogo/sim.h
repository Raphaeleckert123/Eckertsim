// Simulacao: fisica a 2 kHz em linha propria, volante com FFB, ajudas e corrida. Nao conhece o desenho.
#pragma once
#include <atomic>
#include <mutex>
#include <thread>
#undef near
#undef far
#undef small
#include "ajudas.h"
#include "autopilot.h"
#include "race.h"
#include "assoalho.h"
#include "rodagem.h"
#include "spray.h"
#include "sound.h"
#include "wheel_input.h"
#include "cliente.h"
#include "grade.h"
#include "base.h"
inline F3 g(V3 v) { return {(float)v.x, (float)v.z, (float)-v.y}; }      // mundo da fisica -> mundo do desenho
struct CarroTela { bool fantasma = false;      /* ghost no pit ativo contra nos: desenhar translucido */ M4 m; float u[4], giro[4], ester, pneu[4][3], disco[4] = {}, cam[4] = {}, toe[4] = {};   // u/cam/toe: curso, cambagem e convergencia efetivos da fisica      // disco: temperatura do freio por roda (C)
    double s, lat, v, andou, melhor = 0; int lugar; bool dentro = false; float cg = .3f; float dano[4] = {}; int classe = -1, lugar_classe = 0; float agua = 0, fumaca = 0, terra = 0, motor = 0, jato[4] = {}, leque[4] = {}, sobe = 0, arrasta = .3f, eixo[2] = {1.4f, -1.4f}; bool aberta = false, freia = false, box = false; int paradas = 0; };
struct OficialTela { int tipo; M4 m; float giro; bool luz; };
struct PilhaTela { F3 p; bool inteira, cinta; }; struct SoltoTela { F3 p, eixo; float giro; }; struct PecaTela { int tipo; F3 p; float ang[3]; };
struct Prova { bool on = false, fim = false, lider = false, zona = false; int fase = 0, passo = 0, voltas = 0, segue = -1; double relogio = 0, verde = -1, ate_mao = 0, assume = 0, chegada = 0, pena = 0; bool mans = false; double sinal = 0; int aquecimento = 0; bool ghost_box = false; int azul = 0; int tipo = 0; double falta = 0, ultima = 0, melhor = 0; bool garagem = false; int camp = 0, janela = 0, desconto = 0; double resta = -1, abre = 0, fecha = 0, parada = -1; };      // camp: campeonato; resta: tempo de prova que falta (-1: por voltas); janela: parada obrigatoria: 0 nenhuma pela frente, 1 vai abrir, 2 aberta e ainda nao cumprida; abre, fecha: segundos ate la; parada: segundos que faltam da parada minima, com o carro no box; desconto: voltas perdidas
struct Chegada { int carro, voltas; double tempo, pena; bool fora; int camp = 0, classe = -1, lugar_classe = 0, pontos = 0, desconto = 0; std::string modelo; };
// O que a equipe faz na proxima parada. litros: ate onde encher (negativo: o que falta ate o fim, mais uma volta de folga); pneu: 0 duro, 1 macio, 2 chuva, 3 rua, 4 nao troca
struct Pedido { double litros = -1; int pneu = 0; bool conserta = true; bool discos = false; };   // discos: trocar os discos de freio (10 min, so endurance)
struct Parada { bool perto = false, na_vaga = false, feita = false, ocupada = false; double falta = 0, lado = 0, total = 0, prevista = 0, alvo = 0, por_volta = 0; int feitas = 0; Pedido p; };      // perto: esta no box com vaga; falta: metros ate a vaga; lado: metros a esquerda (negativo: direita)
struct Tela { Parada parada; bool contra = false; int contras = 0; Car eu; Controls u, pedido; double abs_corte = 0, tc_corte = 0, abs_luz = 0, tc_luz = 0; double ffb = 0, gasto_ms = 0; bool satura = false, abs = false, tc = false; int box = 0, multas = 0; double limite = 0, servico = -1; bool limitador = false; std::vector<CarroTela> c; std::vector<OficialTela> of; Prova p; Clima clima; double agua = 0, entorno = 0, charco = 0, asfalto = 37; };      // tudo que um quadro precisa, do mesmo instante
class Sim : public rede::Ponte {
public:
    ~Sim() { fecha(); } void fecha();
    void carrega(const std::string &trk, int modelo); void volante_abre(void *janela); std::vector<DeviceInfo> aparelhos() const { return vol_.devices(); } DeviceState aparelho(int i) const { return vol_.state(i); }
    void eixo(int papel, int ap, int eixo, double solto, double fundo); void botao(int papel, int ap, int b);
    std::string ffb_liga(int ap); void ffb_desliga() { vol_.stop_ffb(); } bool ffb_ligado() const { return vol_.ffb_active(); } void ffb(double ganho, double teto, double amort, bool inverte, double detalhe, double zebra = 1, double textura = 1, double curva = 1, double minimo = 0); void ffb_testa(double t); void curso(double graus);
    void teclado(double ester, double ace, double fre, bool hib); void controle(bool on, double x, double ace, double fre, bool hib); void marcha(int d); bool engata(int m);
    void ajudas_troca(int embreagem, bool blip, bool lift);      // carro de cambio em H; embreagem: 0 so sem pedal nem botao, 1 sempre, 2 nunca
    void ajudas(double abs, double tc, double est, double freio, bool re, bool cambio); void eletronica(double abs, double tc); void acerto(double asa_f, double asa_t, double mola_f, double mola_t, double amort, double marchas, double freio); void acerto_valores(const double *v, int n);   // ordem de ACERTOS (fiscal.h)
    void robo(bool on, double ritmo = 1); bool limite(const std::string &arq);      // limite: volta de classificacao aprendida por native/tests/aprende_volta
    void parado(bool p) { parado_ = p; } void manual(bool m) { manual_ = m; } void anda(int ms); void resto(double r) { resto_ = r; }
    void solo(double s, double lat, double v); void solo_box(); void sessao(int tipo, double prazo, std::vector<int> grid) { std::lock_guard<std::mutex> t(mx_); s_tipo_ = tipo; s_prazo_ = prazo; s_grid_ = std::move(grid); } std::vector<int> encerra_sessao(); bool volta_garagem(); void pedido(const Pedido &p) { std::lock_guard<std::mutex> t(mx_); ped_ = p; } bool prepara(double litros, int pneu); void segura(bool on) { segura_ = on; } double litros_volta(); bool vaga_pontos(F3 p[4]);      /* prepara: no treino, com o carro parado no box, troca pneu, combustivel e conserta na hora; segura: tela dos boxes aberta, o carro fica freado */      /* sessao(): vale para a proxima corrida() */
    // Campeonato para a proxima corrida(): grade diz o carro de cada lugar; minutos > 0: prova por tempo. O nosso carro passa a correr com o lastro do regulamento ate a proxima solo() ou corrida comum
    void campeonato(int camp, double minutos, int janelas, std::vector<std::string> grade, std::vector<int> compostos = {}) { std::lock_guard<std::mutex> t(mx_); s_camp_ = camp; s_min_ = minutos; s_jan_ = janelas; s_grade_ = std::move(grade); s_compostos_ = std::move(compostos); } std::vector<std::string> grade(int camp, int n, const std::string &eu, int lugar);
    void ensaia(double atras, double v, bool contra); double tanque_cheio() const { return base_.tanque; }      // ensaia: so para fotos e testes
    void limitador(bool on) { limita_ = on; } void raiva(double r); int apertos_limpador() { return aperto_limpa_.exchange(0); } void aperta_limitador() { liga_ = !liga_; } void solta_limitador() { liga_ = false; } void corrida(int n, int lugar, unsigned semente, int voltas, bool regra, double azar, double nivel, double mans = 0); int obras(std::vector<PilhaTela> &a, std::vector<SoltoTela> &b, std::vector<PecaTela> &c, long &vp, long &vs); void encerra(); void quebra(int i, int como, double onde = 0); void arruma(int eu, double s, double vao); void escapa(int i, double s, double lat, double v, double graus); void ultima_volta(); void volta_pista(); void tanque(double litros, int pneu, double consumo, double desgaste); void cobertor(bool on, double amb) { std::lock_guard<std::mutex> t(mx_); carro_.cobertor = on; carro_.ambiente = amb; for (Car *c : prova_.car) { c->cobertor = on; c->ambiente = amb; } } void categoria_rua(bool r) { std::lock_guard<std::mutex> t(mx_); cat_rua_ = r; }      // Spyder/Vettore: rua = P4, slick = P3; trava na corrida
    void regras_box(int carros_por_box, double tempo_min_parada, bool ghost_box, int voltas_aquecimento, bool troca_disco = false) { std::lock_guard<std::mutex> t(mx_); s_box_ = carros_por_box; s_min_parada_ = tempo_min_parada; s_ghost_ = ghost_box; s_aquecimento_ = voltas_aquecimento; s_disco_ = troca_disco; }      // pitbox compartilhado, parada minima, ghost no pit, aquecimento (proxima corrida)
void danos(double x); void agua(double x); void piso(double nivel, double ritmo); bool piso_mapa(std::vector<uint8_t> &rgba, int &de, int quantas); double piso_marca(double s, double lat, int qual); void tempo(const Clima &c); Clima clima(); void relogio(double k); void cena(double dist, double r, double pico, double encharca, bool pneu); void adianta(double chega); void abre_tempo(double u, int para); struct Molhado { double trilho = 0, fora = 0, chuva = 0; int slick = 0, chuvas = 0; }; Molhado molhado();      // adianta: corre o tempo ate a chuva estar a "chega" segundos da pista
   
    const Tela &tela(double dt); std::vector<Chegada> resultado(); void som(int mic, F3 pos, F3 dir, F3 vel, int n, float *saida); Rodagem rodas_; double derrapa = 0; void som_novo(bool v) { som_.motor_novo = v; } void eco_novo(bool v) { som_.eco_novo = v; } void amostra(int canal) { amostra_ = canal; } void mesa(const double *v); std::atomic<float> amb_nivel{1}; void microfones(const double *v) { for (int i = 0; i < CM_N; i++) som_.user[i] = v[i]; }
    const Track &pista() const { return pista_; } int vaga_do_carro(int i) const;
    // Online: larga como o servidor mandou; o resto chega pelo fio da rede
    void corrida_online(const rede::Largada &l); bool online() { std::lock_guard<std::mutex> t(mx_); return prova_.on() && prova_.papel == 2; } bool entrou() { std::lock_guard<std::mutex> t(mx_); return prova_.papel == 2 && prova_.entrei; } int carro_do_lugar(int k) { std::lock_guard<std::mutex> t(mx_); return prova_.de_lugar(k); } bool box_online();
    rede::Bytes meu_estado() override; void chegou_todos(const uint8_t *, size_t, double) override; void chegou_prova(const uint8_t *, size_t) override; void chegou_clima(const uint8_t *, size_t) override; void chegou_piso(const uint8_t *, size_t) override; void religou(const rede::Bytes &) override; void ficha_rede(std::vector<double> &, std::vector<double> &, double *) override; rede::Bytes mala(bool &) override;
private:
    void veste(const CarSpec &c); CarSpec fabrica_; int s_camp_ = 0, s_jan_ = 0; double s_min_ = 0; int s_box_ = 2, s_aquecimento_ = 0; double s_min_parada_ = 0; bool s_ghost_ = false, s_disco_ = false; std::vector<std::string> s_grade_; std::vector<int> s_compostos_;
    void monta_acerto(); struct Eixo { int ap = -1, ax = 0; double solto = -1, fundo = 1; }; struct Botao { int ap = -1, b = 0; }; struct Pose { V3 p; Quat q; double u[4], giro[4], cam[4] = {}, toe[4] = {}; };
    void passo(); void linha(); void guarda(); static Pose de(const Car &c); Pose pose(size_t i, const Car &c) const; void esquece() { nq_ = 0; rt_ = 0; }
    std::atomic<int> amostra_{-1}; double tam_ = 0;      // menu de som: canal tocado como exemplo com o jogo parado
    double acerto_[std::size(ACERTOS)]; WheelInput vol_; Track pista_; Car carro_; CarSpec base_; Autopilot ap_; Controls tec_, usado_, pedido_; Race prova_; RaceSound som_; Ajudas aj_; Eixo ex_[4]; Botao bt_[6]; bool blim_ = false, blip_ = false; std::atomic<int> aperto_limpa_{0}; double emb_b_ = 0; int a_emb_ = 0; bool a_blip_ = true, a_lift_ = true; std::atomic<bool> liga_{false}; std::vector<Car *> eu_; Tela tela_;
    std::thread fio_; mutable std::mutex mx_; std::mutex mxs_; std::atomic<bool> vivo_{false}, parado_{true}, manual_{false}; PeEsquerdo pe_; bool pe_up_ = false, pe_dn_ = false; bool pronto_ = false, robo_ = false, cambio_ = false, pad_ = false, inv_ = false, sobe_ = false, desce_ = false; int s_tipo_ = 0; double s_prazo_ = 0; std::vector<int> s_grid_; int ks_ = 0, kd_ = 0, vaga_ = 0, multas_ = 0; bool limita_ = true, multado_ = false; double servico_ = -1, excesso_ = 0; Pedido ped_; bool feito_ = false; std::atomic<bool> segura_{false}; double serv_total_ = 0, serv_alvo_ = 0, serv_ini_ = 0, volta_l_ = 0, volta0_l_ = 0, volta_lit_ = -1; int volta_n_ = -1, paradas_ = 0; Contramao contra_; void servico(Controls &u); double falta_vaga() const; double alvo_litros() const; double por_volta() const { return volta_l_ > 0 ? volta_l_ : volta0_l_ * uso_[2]; } void zera_parada() { servico_ = -1; feito_ = false; volta_l_ = 0; volta_lit_ = -1; volta_n_ = -1; paradas_ = 0; contra_ = {}; }
    bool cat_rua_ = false; double padx_ = 0, curso_ = 540, teto_ = .3, ganho_ = .5, amort_ = .15, det_ = 1, g_zebra_ = 1, g_textura_ = 1, curva_ = 1, minimo_ = 0, teste_ = 0, liso_ = 0, fx_ = 0, ue_ = 0, vel_ = 0, danos_ = 1, ms_ = 0, uso_[4] = {-1, 0, 1, 1}, resto_ = 1; std::vector<Pose> anel_[64]; long nq_ = 0; double rt_ = 0;
};
