// Entorno: o que vive em volta da pista (publico, carros, barracas, barcos, bandeiras) e o som de gente e de mato.
#pragma once
#include "pastas.h"
#include <atomic>
#include <mutex>
#include "cena.h"
#include "sim.h"
class Entorno {
public:
    std::vector<F3> grelhas;      // churrasqueiras acesas: o jogo solta a fumaca das que estao perto da camera
    explicit Entorno(const std::string &dir); void monta(Cena &c, const Track &t, const std::string &pista, const std::vector<float> &fiscais);
    std::atomic<float> nivel{1};      // ajuste do jogador (menu Som)
    void mistura(float *x, int n, F3 ouvido, F3 direita, float ganho); void tempo(float chuva, float roda, bool dentro) { ch_ = chuva; ro_ = roda; de_ = dentro; }      // chuva (mm/h) e agua nos pneus (0 a 1); soma o ambiente ao som ja pronto (48 kHz, dois canais)
    void estouro(F3 p, float forca, bool estala) { std::lock_guard<std::mutex> l(mx_); if (tiros_.size() < 40) tiros_.push_back({p, forca, estala}); }
private:
    struct Tiro { F3 p; float forca; bool estala; double t = 0, atraso = -1; float a = 0, b = 0, c = 0, e = 0; }; std::vector<Tiro> tiros_; void estouros(float *x, int n, F3 o, F3 dir, float ganho);
   
    struct Fonte { F3 p; float ganho, alcance; int som; double fase; float g = 0, lado = 0; }; void coisas(Cena &c, const std::string &a); void publico(Cena &c, const std::vector<float> &d, bool equipe); std::string dir_; std::vector<float> som_[2]; std::vector<Fonte> fontes_; std::mutex mx_; std::atomic<float> ch_{0}, ro_{0}; std::atomic<bool> de_{false}; float a_[2][6] = {}, gc_ = 0, gr_ = 0; uint32_t rn_ = 77;
};
