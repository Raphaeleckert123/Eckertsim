// Cena: modelos na placa e onde cada um esta. O desenho so conhece a Cena; o jogo so mexe nos nos.
#pragma once
#include "glb.h"
struct Material { float cor[4]; float metal, aspero, verniz, corte; float brilho[3]; int tex; int tipo, normal; float sobra[2]; };      // igual ao Mat do shader
struct Peca { uint32_t ini, n; int32_t base; int mat; F3 mi, ma; };      // faixa de indices, material e caixa
enum class Passe { OPACO, RECORTE, MISTURA };
class Modelo {
public:
    std::vector<NoGlb> nos; std::vector<char> some; std::vector<std::vector<Peca>> malhas; M4 raiz; bool sombra = true;
    std::vector<M4> mundo() const; int no(const std::string &n) const { for (size_t i = 0; i < nos.size(); i++) if (nos[i].nome == n) return (int)i; return -1; }
};
struct Planta { std::vector<Peca> nivel[3]; std::vector<M4> lugar; };      // arvores: mesma malha em muitos lugares
class Cena {
public:
    explicit Cena(Gpu &g) : gpu(g) {}
    Modelo *modelo(const std::string &arquivo, bool pista, const std::map<std::string, int> &troca = {}); void arvores(const std::string &modelos, const std::string &lugares, const std::string &texturas); int textura(const std::string &a, bool cor) { return gpu.textura(le_imagem(a), cor); }
    void fecha();                                       // manda tudo para a placa
    Gpu &gpu; std::vector<std::unique_ptr<Modelo>> modelos; std::vector<Planta> plantas; std::vector<Material> mats; std::vector<Passe> passe; Buffer vert, ind, mat; uint32_t nv = 0, ni = 0;
private:
    Peca poe(const Parte &p, int mat); std::vector<Vertice> v_; std::vector<uint32_t> i_;
};
