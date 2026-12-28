// Testes da direcao do vento e do clima aleatorio. Rodar: compilar com -I native/src.
#include <cassert>
#include <cmath>
#include <cstdio>
#include <cstring>
#include "clima.h"
int main() {
    // Direcao escolhida: vento de norte empurra o ar para o sul (vy < 0), de leste para oeste (vx < 0)
    Clima c; c.comeca(Clima::LIMPO, 24, 5, 10, -30, true, 7, Clima::rumo(1));
    assert(std::strcmp(c.rosa(), "N") == 0 && c.vy() < -4 && std::fabs(c.vx()) < .5);
    c.comeca(Clima::LIMPO, 24, 5, 10, -30, true, 7, Clima::rumo(3));
    assert(std::strcmp(c.rosa(), "L") == 0 && c.vx() < -4 && std::fabs(c.vy()) < .5);
    // Sem direcao pedida, sorteia (sementes diferentes, rumos diferentes)
    double vistos[8] = {}; for (unsigned s = 1; s <= 200; s++) { Clima a; a.comeca(Clima::LIMPO, 24, 5, 10, -30, true, s); vistos[(int)(a.vdir / .7854) % 8] = 1; }
    int rumos = 0; for (double x : vistos) rumos += (int)x; assert(rumos >= 6);
    // Aleatorio resolve para um tipo de verdade, com temperatura e vento nas faixas; oval fica seco
    int tipos[8] = {}; for (unsigned s = 1; s <= 400; s++) { Clima a; a.comeca(Clima::ALEATORIO, 24, 2, 10, -30, true, s); assert(a.tipo >= 0 && a.tipo <= Clima::PANCADAS); assert(a.base >= 14 && a.base <= 32 && a.vbase >= 0 && a.vbase <= 13); tipos[a.tipo]++; }
    assert(tipos[Clima::LIMPO] > 40 && tipos[Clima::CHUVA] > 10 && tipos[Clima::TORRENCIAL] < 30);
    for (unsigned s = 1; s <= 200; s++) { Clima a; a.comeca(Clima::ALEATORIO, 24, 2, 10, 39.8, false, s); assert(a.tipo <= Clima::NUBLADO); }
    // A direcao media roda devagar: em uma hora nao vira o rumo do avesso
    c.comeca(Clima::LIMPO, 24, 5, 10, -30, true, 42, Clima::rumo(1)); const double antes = c.vdir;
    for (int i = 0; i < 36000; i++) c.passo(.1);
    assert(std::fabs(c.vdir - antes) < .8);
    std::printf("clima ok\n");
}
