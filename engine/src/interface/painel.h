// Telas do carro: a do volante da IndyCar e o painel do MC40. Desenha numa imagem; o modelo mostra essa imagem.
#pragma once
#include "sim.h"
#include "tela2d.h"
class Painel {
public:
    static constexpr int LARG = 1066, ALT = 860; void desenha(Tela2D &t, const Tela &e, bool ir18, bool kmh, double dt);
private:
    void indy(Tela2D &t, const Tela &e, bool kmh); void ft(Tela2D &t, const Tela &e, bool kmh); void caixa(Tela2D &t, float x, float y, const char *n, const std::string &v, Cor c, Cor fundo); void bloco(Tela2D &t, float x, float y, float w, const std::string &n, const std::string &v, Cor c, float tam);
    double t_ = 0, bat_ = -1, fluxo_ = 0, delta_ = 0, lento_ = 0; bool tem_ = false; int volta_ = -1, rpm_ = 0; std::vector<double> agora_, melhor_;
};
