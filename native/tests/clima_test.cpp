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
    // Dinamico: em 6 h de sessao o tempo muda de tipo varias vezes, sem salto de chuva/nuvem, e oval so muda entre secos
    for (unsigned s = 1; s <= 20; s++) {
        Clima a; a.comeca(Clima::ALEATORIO, 24, 2, 10, -30, true, 1000 + s); a.onde(0, 0, 600); assert(a.dinamico);
        int mudancas = 0, antes = a.tipo; double ch0 = a.chuva, nu0 = a.nuvem;
        for (int i = 0; i < 21600; i++) { a.passo(1); if (a.tipo != antes) { mudancas++; antes = a.tipo; } assert(std::fabs(a.chuva - ch0) < 50 && std::fabs(a.nuvem - nu0) < .35); ch0 = a.chuva; nu0 = a.nuvem; assert(a.base >= 12 && a.base <= 34 && a.vbase >= 0 && a.vbase <= 13.5); }
        assert(mudancas >= 2);
    }
    { Clima a; a.comeca(Clima::ALEATORIO, 24, 2, 10, 39.8, false, 7); a.onde(0, 0, 600); for (int i = 0; i < 21600; i++) { a.passo(1); assert(a.tipo <= Clima::NUBLADO && a.destino <= Clima::NUBLADO && a.chuva == 0); } }
    // Tempo fixo nao muda
    { Clima a; a.comeca(Clima::CHUVA, 24, 2, 10, -30, true, 7); a.onde(0, 0, 600); for (int i = 0; i < 3600; i++) a.passo(1); assert(!a.dinamico && a.tipo == Clima::CHUVA); }
    std::printf("clima ok\n");
}
