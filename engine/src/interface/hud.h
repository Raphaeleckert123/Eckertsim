// Painel na tela durante a pilotagem: torre de posicoes, bandeira, tempos, giro, pedais, tanque e pneus.
#pragma once
#include <array>
#include <map>
#include "sim.h"
#include "tela2d.h"
namespace cores { const Cor FUNDO{.035f, .045f, .075f, .86f}, CLARO{.93f, .95f, .98f}, FRACO{.72f, .77f, .86f}, MARCA{.96f, .42f, .06f}, VERDE{.10f, .74f, .32f}, AMARELO{1, .80f, .06f}, VERMELHO{.93f, .16f, .14f}, AZUL{.30f, .55f, 1}, ESCURO{.04f, .04f, .06f}; }
inline Cor cor_classe(int k) { static const Cor C[7] = {{.95f, .30f, .25f}, {.35f, .62f, 1}, {.98f, .80f, .20f}, {.35f, .80f, .42f}, {.80f, .55f, .98f}, {.98f, .58f, .22f}, {.45f, .85f, .88f}}; return C[k < 0 ? 6 : k % 7]; }
struct Inscrito { std::string num; Cor cor; uint32_t placa = 0; };
std::string tempo(double s);
class Hud {
public: static void pneu(Tela2D &t, float x, float y, float h, char p);
    void zera(); void desenha(Tela2D &t, const Tela &e, const std::vector<Inscrito> &gente, double volta_m, bool kmh, bool ffb, double dt); void radar(Tela2D &t, const Tela &e, const std::vector<std::pair<float, float>> &pista); bool tv = false;      /* transmissao: so torre e avisos, sem o painel do piloto */ bool painel = false, pad = false; int linha = 0; bool bordo = false; int linha_bordo = 0; std::vector<std::pair<std::string, std::string>> bordo_itens;      /* ajustes a bordo (V): nome e valor, montados pelo jogo */      /* painel da parada aberto; controle em uso; linha escolhida */ void aviso(const std::string &s) { aviso_ = s; t_aviso_ = 2.6; }
private:
    void torre(Tela2D &t, const Tela &e, const std::vector<Inscrito> &g, double L); void bandeira(Tela2D &t); void quadro(Tela2D &t, const Tela &e, bool kmh, bool ffb); void consumo(Tela2D &t, const Tela &e); void parada(Tela2D &t, const Tela &e); void ajustes_bordo(Tela2D &t); struct Linha { float y = 0; int pos = 0, sinal = 0; double mudou = -9, lider = 0, frente = 0; };
    std::map<int, Linha> l_; std::string aviso_, faixa_, dica_; double t_aviso_ = 0, t_ = 0, t_gap_ = 0, abre_ = 0, litros0_ = -1, por_volta_ = 0; int multas_ = -1, contras_ = -1; int t_radar_ = 0; std::vector<float> mapa_; std::string prev_; bool ativa_ = false; int volta_ = -1, desconto_ = -1, janela_ = 0;
};
