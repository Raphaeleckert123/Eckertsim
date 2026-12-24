// Sai reto na curva 1 de Taruma a 180 km/h, freando: quanto anda na brita e na grama.
#include <cstdio>
#include "car.h"
int main(int, char **v) { Track t; std::string e; if (!t.load(v[1], e)) return 1;
    for (int m = 0; m < 2; m++) { Car k; k.c = mc40_spec(); k.reset(t, m ? 700 : 176, m ? -11 : -11, 35); const V3 p0 = k.pos; Controls u; u.brake = .4; u.clutch = 1; double tm = 0; int nb = 0, ng = 0, n = 0; while (k.speed() > 1 && tm < 15) { k.step(t, u, .0005); tm += .0005; n++; nb += k.wh[0].brita; ng += k.wh[0].grass; } std::printf("%s: de 126 km/h a 0 em %.0f m, %.1f s (brita %d%%, fora do asfalto %d%%), avaria %.2f\n", m ? "grama" : "brita", len(k.pos - p0), tm, 100 * nb / n, 100 * ng / n, k.avaria()); } }
