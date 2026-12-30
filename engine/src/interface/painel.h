// Desenho do cockpit: a engine so desenha. Qual painel e de quem e conteudo
// (conteudo/carros/<id>/cockpit.h, registro em conteudo/carros/registro.h).
#pragma once
#include "sim.h"
#include "tela2d.h"
#include "../../conteudo/cockpit.h"
class Painel {
public:
    static constexpr int LARG = 1066, ALT = 860; void desenha(Tela2D &t, const Tela &e, const Cockpit &c, bool kmh, double dt);
    void desenha(Tela2D &t, const Tela &e, const char *carro_id, bool kmh, double dt);   // resolve pelo registro de conteudo
    void desenha(Tela2D &t, const Tela &e, bool ir18, bool kmh, double dt);              // ponte antiga: ir18/mc40
private:
    void indy(Tela2D &t, const Tela &e, bool kmh); void ft(Tela2D &t, const Tela &e, bool kmh); void simples(Tela2D &t, const Tela &e, const Cockpit &c, bool kmh); void caixa(Tela2D &t, float x, float y, const char *n, const std::string &v, Cor c, Cor fundo); void bloco(Tela2D &t, float x, float y, float w, const std::string &n, const std::string &v, Cor c, float tam);
    void cantos(Tela2D &t, float x, float y, float w, float h, const char *nome, const double *temp, const double *gasto, double frio, double bom, double quente);      // quatro rodas: temperatura e vida
    Cor tema_{1, .42f, .05f}; float alt_ = 80;      // cor da borda e altura do bloco no painel em desenho
    double t_ = 0, bat_ = -1, fluxo_ = 0, delta_ = 0, lento_ = 0; bool tem_ = false; int volta_ = -1, rpm_ = 0; std::vector<double> agora_, melhor_;
};
