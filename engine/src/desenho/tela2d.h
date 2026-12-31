// Desenho 2D por cima da cena: texto, placas e barras, tudo numa chamada so. Medidas em pontos de uma tela de 1080 de altura.
#pragma once
#include "gpu.h"
struct Cor { float r = 1, g = 1, b = 1, a = 1; Cor com(float x) const { return {r, g, b, x}; } };
struct V2D { float x, y, u, v; Cor c; int tex; float sobra[3]; };
enum class Lado { ESQ, MEIO, DIR };
class Tela2D {
public:
    static constexpr int MAX = 90000; explicit Tela2D(Gpu &g); void comeca(int w, int h); void fixo(int w, int h) { v.clear(); k_ = 1; larg = (float)w; alt = (float)h; } std::vector<V2D> v; float larg = 1920, alt = 1080;      // tamanho em pontos
    void ret(float x, float y, float w, float h, Cor c); void placa(float x, float y, float w, float h, Cor c, float inclina = 8); void imagem(float x, float y, float w, float h, int tex, Cor c); void escurece(float x, float y, float w, float h, Cor a, Cor b, bool deitado); void barra(float x, float y, float w, float h, double f, Cor c); void tri(float ax, float ay, float bx, float by, float cx, float cy, Cor c); void linha(float ax, float ay, float bx, float by, float g, Cor c);
    float texto(float x, float y, const std::string &s, float tam, Cor c, bool forte = false, Lado l = Lado::ESQ); float mede(const std::string &s, float tam, bool forte) const;      // y: linha de base
private:
    struct Letra { float u0, v0, u1, v1, w, h, dx, anda; }; struct Corpo { int px; float sobe; Letra l[256]; }; const Corpo &corpo(float tam, bool forte) const; std::vector<Corpo> f_[2]; int tex_ = -1; float k_ = 1;
public:
    int digitos = -1;      // os dez algarismos da placa do carro, um por celula, no vermelho
};
