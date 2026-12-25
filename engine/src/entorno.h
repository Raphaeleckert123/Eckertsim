// Entorno: o que vive em volta da pista (publico, carros, barracas, barcos, bandeiras) e o som de gente e de mato.
#pragma once
#include <mutex>
#include "cena.h"
#include "sim.h"
class Entorno {
public:
    explicit Entorno(const std::string &dir); void monta(Cena &c, const Track &t, const std::string &pista);
    void mistura(float *x, int n, F3 ouvido, F3 direita, float ganho);      // soma o ambiente ao som ja pronto (48 kHz, dois canais)
private:
    struct Fonte { F3 p; float ganho, alcance; int som; double fase; float g = 0, lado = 0; }; void coisas(Cena &c, const std::string &a); void publico(Cena &c, const std::string &a, bool equipe); std::string dir_; std::vector<float> som_[2]; std::vector<Fonte> fontes_; std::mutex mx_;
};
