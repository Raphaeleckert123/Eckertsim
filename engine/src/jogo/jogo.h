// O jogo: junta simulacao, cena, som, painel e menus.
#pragma once
#include "pastas.h"
#include <functional>
#include "fogos.h"
#include "obras.h"
#include "vagas.h"
#include "fumo.h"
#include "config.h"
#include "desenho.h"
#include "entrada.h"
#include "hud.h"
#include "menu.h"
#include "painel.h"
#include "som.h"
#include "meteo_real.h"
#include "telemetria.h"
#include "replay.h"
#include "analise.h"
#include "telas.h"
class Jogo {
public:
    struct Opcoes { std::string dir = "game", foto, video, pista, carro, pontos, limite; double mede = 0, hora = -1, fixo = 0; int qualidade = -1; int tempo = -1; double temp = -99, adianta = 0; int vista = -1, w = 1600, h = 900, carros = 0; std::string entra; double dura = 130; bool lapso = false, limpa = false, menus = false, cortes = false, misto = false, online = false, trailer = false, som_novo = false, eco_antigo = false; double derrapa = 0, ritmo = 0, campo = 0; int camp = -1; double minutos = 0; bool radial = false; bool _r = false, mans = false, depura = false, so4k = false, velhas = false, mudo = false, sem_pre = false, boxes = false; };
    explicit Jogo(const Opcoes &o); int joga(); int fotos_boxes(); int fotos(); int mede(); int telas(); int prova(); int grava(); int trailer(); int lapso(); std::string rotulo_, rotulo2_; F3 ouvinte(F3 cam) const; Mic microfone() const { return vista_ == 1 ? MIC_COCKPIT : vista_ == 2 ? MIC_TCAM : vista_ == 0 ? MIC_REAR : MIC_TRACK; } int demo_menus();
private:
    enum Estado { MENU, PISTA, PAUSA, FIM }; void carrega(int camp = -1, const std::vector<std::string> &gente = {}); void rivais(int n); void rivais_mistos(); void escala_corpos(const std::vector<std::string> &ids, int lugar); int campeonato_do_jogo(); std::map<std::string, int> corpos_do_grid(int camp, int n, const std::vector<std::string> &gente) const; std::map<std::string, int> corpos_; std::vector<std::string> tipo_riv_, grade_; std::vector<Inscrito> tinta_; std::vector<int> corpo_; std::vector<CarroInfo> info_;      /* corpos_: quantos de cada modelo a cena tem num grid misto; corpo_ e info_: corpo e carro de cada um na pista */ void larga(); void quadro(double dt, bool vsync); void poe(double dt); void dirige(double dt); void teclas(); void graficos(); bool volta_ao_box(); bool encerra_ = false; int etapa_ = 0, foco_tv_ = 0; struct CamTV { double s, lat, h, as, alat, ah; float fov; int segue; }; std::vector<CamTV> tvs_; std::vector<int> tv_gente_; std::string tv_pista_; int tv_ = -1; double tv_t_ = 0; int tv_corte_ = 0, tv_lider_ = 0, tv_briga_ = 0; bool tv_voa_ = false; F3 tv_drone_{0, 0, 0}; F3 tv_olha_{0, 0, 0}; bool tv(double dt, Camera &k); bool transmissao() const { return !op_.video.empty() && op_.vista == 3 && op_.carros > 0; } float tv_zoom_ = 30; bool segue_ = false; std::vector<int> grid_; double t_sessao_ = 0; void proxima(); double prox_aviso_ = 0; Camera camera(double dt); void ordem(Ordem o); void rede_quadro(double dt); void capa(Tela2D &t); void progresso(float f, const char *oque); std::function<void()> ao_progresso_; std::unique_ptr<Cena> vazia_; int fundo_[5] = {-1, -1, -1, -1, -1}; bool sem_hud_ = false; void larga_online(const rede::Largada &l); bool online_ = false, sem_sinal_ = false; std::vector<Inscrito> gente0_; int lugar_ = 0, falsa_ = 0; void ensaio_online(std::function<void(double)> roda, std::function<void(const char *, bool)> ve, std::vector<int> &fila); void neutro_re(); void abre_boxes(); bool no_treino(); void muda_parada(int linha, int d); void bordo_monta(); void bordo_ajusta(int d); std::vector<int> bordo_ids_;   /* ids dos itens do painel a bordo */ void manda_pedido(); bool boxes_auto_ = false, rodou_ = false; static double relogio();
    struct Corpo { Modelo *m = nullptr; int roda[4], vol = -1; M4 base[4], bvol; struct Braco { int m, a, p, l; F3 om, v1, v2; }; std::vector<Braco> bracos; struct Susp { int no, roda; M4 base; }; std::vector<Susp> susp; };   // susp: braco/amortecedor do modelo, segue o curso da roda
    static void move_bracos(Corpo &c); Corpo corpo(Modelo *m) const; void poe_carro(Corpo &c, const CarroTela &t, float ester, double cg);
    Opcoes op_; std::string dir_; Janela jan_; Gpu gpu_; Sim sim_; Config cfg_; Entrada ent_; std::unique_ptr<Cena> cena_; Desenho des_; Tela2D ui_, telas_; Painel painel_; Hud hud_; Menu menu_; Entorno entorno_; std::unique_ptr<Som> som_; int marco_ = 0; std::string pista_, carro_id_; CarroInfo ci_; Corpo eu_; std::vector<Corpo> riv_; std::vector<Inscrito> gente_; Bipes bipes_; void bipa(); Estado estado_ = MENU; Tela t_; int vista_ = 1; bool robo_ = false, ao_vivo_ = false; double hora_ = 10;  void ilumina(double dt); bool suporte_ = false; const LuzCarro &luz_de(size_t i) const { return (i < info_.size() ? info_[i] : ci_).luz; } bool rack(size_t i) const { const LuzCarro &l = luz_de(i); return l.suporte.ha() && (suporte_ || (!l.tem() && noturna_)); } bool noturna_ = false; bool de_noite() const { for (const CarroInfo &x : info_) if (!anda_de_noite(x, suporte_)) return false; return anda_de_noite(ci_, suporte_); } void acende(double dt); std::vector<float> freou_;      /* suporte_: farois montados no bico; freou_: segundos que a luz de freio de cada carro ainda fica acesa */ double ester_ = 0, tremor_ = 0, t_vista_ = 0, t_fim_ = 0, t_piso_ = 0; int piso_de_ = -1; F3 atras_{0, 0, -1}; bool livre_ = false; Camera solta_{}; M4 cam_;
    MeteoReal meteo_; Telemetria tele_; Replay rep_; double rep_t_ = 0; bool analise_on_ = false; int analise_volta_ = 0; void replay_quadro(double dt); void replay_teclas(); void replay_poe(); void replay_desenha(); void analise_desenha(); void compartilha(); Camera replay_camera(); double tele_t_ = 0; int tele_voltas_ = 0; void tele_quadro(double dt); void tele_exporta(); Obras obras_; Vagas vagas_; Fogos fogos_; bool foguete_ = false; std::vector<Fumo::Luz> brilho_; std::vector<Lampada> claroes_;
    std::vector<Lampada> refletores_; Modelo *quadri_ = nullptr; std::vector<Corpo> serv_[3]; double t_quadri_ = 0;
    Fumo fumo_; void limpador(int apertos) { while (apertos-- > 0) { limpa_modo_ = ((limpa_modo_ >= 0 ? limpa_modo_ : cfg_["limpador"] > .5 ? limpa_auto_ : 0) + 1) % 3; hud_.aviso(limpa_modo_ == 2 ? "Limpador: rápido" : limpa_modo_ ? "Limpador: lento" : "Limpador: desligado"); } } double pisca_t_ = 0; int limpa_modo_ = -1, limpa_auto_ = 0; float limpa_P_ = 1.45f; float limpa_ = 0, vidro_ = 0, corre_ = 0, vcorre_ = 0, banho_ = 0, bafo_ = 0, vagua_ = 0; std::function<Camera()> filme_; F3 vlivre_{0, 0, 0}; bool sem_painel_ = false; double t_luz_ = .07; std::vector<std::pair<float, float>> traco_;
};
