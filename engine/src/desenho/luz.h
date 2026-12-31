// Luz: hora do dia -> sol, ceu e luz ambiente; farois e lampadas; e a passagem final (oclusao, brilho, exposicao).
#pragma once
#include <vector>
#include "gpu.h"
struct Lampada { F3 p, d; float cor[3]; float alcance = 60, cone = -1; };      // cone: cosseno da borda; -1 ilumina para todo lado
struct Ceu {
    F3 sol; float cor[3], zenite[3], horizonte[3], amb_c[3], amb_b[3], noite = 0;      // noite: 0 de dia, 1 escuro
    static Ceu da_hora(double hora, double latitude); void fecha(float nuvem, float chuva);      // ceu encoberto: sol some, tudo fica cinza
};
// Imagens intermediarias da passagem final. Tudo em ponto flutuante; as de brilho sao cada uma metade da anterior.
class Pos {
public:
    static constexpr int NB = 6; explicit Pos(Gpu &g) : gpu_(g) {} void refaz(int w, int h);
    struct Alvo { Com<ID3D12Resource> r; int v = -1, rtv = 0, w = 0, h = 0; }; Alvo brilho[NB], oc[2], expo, cena, hist[2], fumo, fumoz, vol[2], fundo;      // cena: o quadro anterior em meia resolucao, para o reflexo das pocas; hist: historico do TAA (cor resolvida + distancia no alfa), dois quadros alternando; fumo/fumoz: spray em meia resolucao (cor premultiplicada e distancia da nuvem mais perto); vol: luz espalhada no ar em meia resolucao (cor premultiplicada e quanto tapa), crua e alisada; fundo: a cena deste quadro antes do vidro, para a refracao
    bool nova = true;
    void em(ID3D12GraphicsCommandList *l, Alvo &a) const; void fora(ID3D12GraphicsCommandList *l, Alvo &a) const;      // comeca e termina de desenhar em um alvo
private:
    void cria(Alvo &a, int rtv, int w, int h); Gpu &gpu_;
};
