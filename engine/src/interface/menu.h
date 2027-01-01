// Menus: inicio, pausa, ajustes e resultado. Teclado, mouse e controle; o volante nunca navega.
#pragma once
#include "cena.h"
#include "config.h"
#include "entrada.h"
#include "hud.h"
#include "servidor.h"
struct PistaInfo { const char *id, *nome, *onde, *glb; int max; std::vector<const char *> carros; }; // Luzes do carro, em metros: x para o lado, y do chao, z atras do eixo dianteiro. farol e lanterna valem para os dois lados; cabine: por onde a claridade do vidro entra.
struct LuzCarro { bool noite = false; F3 farol{.52f, .52f, -1.02f}, lanterna{.6f, .55f, 2.75f}, chuva{0, .388f, 3.84f}, cabine{.42f, 1.02f, .75f}; Suporte suporte{}; bool proprio = false; bool tem() const { return noite || proprio; } };      // proprio: farol do carro, achado no modelo 3D (Modelo::farol); suporte: extra, ou o unico de quem nao tem farol
struct CarroInfo { const char *id, *nome, *glb; int spec; F3 olho, alto; float inclina; bool kmh; double ritmo; LuzCarro luz; };
extern const std::vector<PistaInfo> PISTAS; extern const std::vector<CarroInfo> CARROS; const PistaInfo &pista_info(const std::string &id); const CarroInfo &carro_info(const std::string &id); inline bool anda_de_noite(const CarroInfo &c, bool suporte) { (void)suporte; return c.luz.tem() || c.luz.suporte.ha(); }
enum class Ordem { NADA, IR, CONTINUA, REINICIA, BOX, SAI_PISTA, FECHA, TROCA, PROXIMA, PRONTO };      // o que o menu pede ao jogo
class Menu {
public: void aplica_carro();
    enum Pagina { PRINCIPAL, INICIO, PAUSA, VOLANTE, AJUDAS, SOM, IMAGEM, ACERTO, SETUPS, NUMERO, CONFIG, RESULTADO, ONLINE, SALA, BOXES, ASSISTIR, GARAGEM }; Menu(Config &c, Sim &s, Janela &j, Entrada &e) : cli(s), cfg_(c), sim_(s), jan_(j), ent_(e) {}
    rede::Cliente cli; std::unique_ptr<rede::Servidor> srv; std::string dados = "game/pistas", setups = "config/setups"; bool so_aqui = false; std::string minha_chave(); uint32_t minha_placa(); void pag_numero(); void deixa_sala(); std::string cria_sala();
    Ordem quadro(Tela2D &t, double dt, bool em_pista); Pagina pagina = PRINCIPAL; void abre(Pagina p) { pagina = p; sel_ = 0; rola_ = 0; } void aplica(); void vigia(double dt, Hud &h); void liga_ffb(); void reset_ffb(); std::string ffb_auto(); int campeonato_ativo(); int toque = 0; bool tem8k = false; void qualidade(int q); void abre_setups(bool som, bool salvando); bool salva_setup(const std::string &n); bool carrega_setup(const std::string &n); std::string chave(bool som, const char *k); bool usa_pad = false, ffb_pode = true; std::vector<Chegada> chegada; int etapa = 0; std::string depois;      /* etapa: 1 treino, 2 classificacao; depois: nome da proxima */
    std::map<std::string, int> fotos; int foco = 1, cam_foco = 0; std::string troca_carro_;      /* fotos: textura de cada modelo; foco e cam_foco: carro e camera de quem assiste da garagem; troca_carro_: carro apontado nos boxes, ainda nao pedido */
    std::vector<Inscrito> gente; std::string estado; const Tela *tela = nullptr; void pag_boxes(Ordem &o);      // boxes do treino: combustivel e pneu antes de sair
    std::string vitrine; float cortina = 1, gira = .6f, sobe = .13f; bool pegou = false; void abre_garagem(bool rede);      // garagem: carro apontado, quanto a cena esta tapada (o jogo troca o modelo atras dela), e de onde a camera olha; pegou: o mouse esta girando o carro
private:
    void pag_garagem(double dt); bool gar_rede_ = false, toque_gar_ = false; Pagina gar_volta_ = INICIO; float gar_x_ = 0;
    bool linha(const std::string &nome, const std::string &valor, double fr, int &d); void regua(const std::string &n, const std::string &k, double a, double b, double p, double escala = 100, const char *un = "%"); void escolha(const std::string &n, const std::string &k, const std::vector<std::string> &o); void escolha_pneu(const std::string &k, const std::string &carro, int camp);      // camp: campeonato ativo (sem macio no Gaucho/CGST)
bool botao(const std::string &n, bool forte = false); void titulo(const std::string &s, const std::string &sub); void separa(const std::string &s); void navega(double dt);
    void garante();  void fabrica(bool som); bool botoes_setup(bool som); void pag_som(bool em_pista); void pag_acerto(); void pag_imagem(bool em_pista); void pag_setups(); void lista_setups(); bool setup_som_ = true, salvando_ = true; std::string nome_, troca_; std::vector<std::string> lista_; int canal_ = -1; static constexpr float X_ = 90, W_ = 760;
    bool escolhe_carro(std::string &c, bool rede); void mostra_carro(const std::string &id); void pag_assistir(); void pag_principal(Ordem &o); void linhas_pista(); void linhas_campeonato(bool online); void pag_inicio(Ordem &o); void pag_online(); void pag_sala(); void digita(std::string &s, size_t max); bool copiado_ = false; void pag_volante(double dt); void pag_ajudas(); void mapeia(double dt); int acha(const std::string &id) const; void comeca(const std::string &nome, bool eixo); std::string onde(const std::string &nome, bool eixo);
    Config &cfg_; Sim &sim_; Janela &jan_; Entrada &ent_; Tela2D *t_ = nullptr; Pagina volta_ = PRINCIPAL; float H = 46; int sel_ = 0, selv_ = 0, i_ = 0, n_ = 0, dx_ = 0; bool ok_ = false, sai_ = false, mudou_ = false, prende_ = false; float y_ = 0, rola_ = 0, ymax_ = 0; double rep_ = 0; int dir_ = 0; int arrasta_ = -1;
    struct Espera { std::string nome; bool eixo = true; std::vector<DeviceState> base; double resta = 0, melhor = 0, firme = 0; int ap = 0, ax = 0; double a = 0, b = 0; } esp_; int teste_ = 0; double tt_ = 0, sumiu_ = 0; float ang_ = 0; bool tinha_ = false;
};
