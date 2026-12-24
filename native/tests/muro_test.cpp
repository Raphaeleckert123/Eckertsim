// O que segura o carro em cada ponto: muro_test pista s0 s1 lado(1 esq, 0 dir) -> distancia do muro, pneus, softwall
#include <cstdio>
#include <cstdlib>
#include "race.h"
int main(int n, char **v) { Track t; std::string e; if (n < 5 || !t.load(v[1], e)) return 1; const int l = atoi(v[4]);
    for (double s = atof(v[2]); s <= atof(v[3]); s += 4) { double r, w; t.walls(s, r, w); std::printf("%.0f:%.1f/p%d/s%.1f ", s, l ? w : r, t.pneus(s), t.soft(s)); } std::puts(""); }
