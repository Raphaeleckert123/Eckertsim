// Leitor de modelo .glb: nos, malhas, materiais e imagens embutidas.
#pragma once
#include <map>
#include "gpu.h"
class Json {                                            // so o que o glTF precisa
public:
    enum Tipo { NADA, NUM, TEXTO, LISTA, OBJ } tipo = NADA; double n = 0; std::string t; std::vector<Json> l; std::map<std::string, Json> o;
    static Json le(const char *p, const char *fim); const Json &operator[](const char *k) const; const Json &operator[](size_t i) const { return i < l.size() ? l[i] : vazio(); } const Json &operator[](int i) const { return (*this)[(size_t)i]; }
    bool ha() const { return tipo != NADA; } double num(double d = 0) const { return tipo == NUM ? n : d; } int i(int d = -1) const { return tipo == NUM ? (int)n : d; }
private:
    static const Json &vazio() { static const Json v; return v; } static Json valor(const char *&p, const char *f); static std::string texto(const char *&p, const char *f);
};
struct Vertice { F3 p, n; float u = 0, v = 0; };
struct MaterialGlb { std::string nome; float cor[4] = {1, 1, 1, 1}, metal = 1, aspero = 1, verniz = 0, brilho[3] = {0, 0, 0}; int imagem = -1; enum { OPACO, RECORTE, MISTURA } alfa = OPACO; };
struct Parte { std::vector<Vertice> v; std::vector<uint32_t> i; int material = 0; };
struct NoGlb { std::string nome; int pai = -1, malha = -1; M4 local; };
struct Glb { std::vector<NoGlb> nos; std::vector<std::vector<Parte>> malhas; std::vector<MaterialGlb> mats; std::vector<Imagem> imagens; static Glb le(const std::string &arquivo, bool medida = false);      // medida: asfalto e faixa interna usam a segunda coordenada (volta, afastamento)
    int no(const std::string &nome) const; };
std::vector<uint8_t> le_arquivo(const std::string &a);
