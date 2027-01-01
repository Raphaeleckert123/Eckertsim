// Larga o carro a 120 km/h, sem freio, na brita e na grama ao lado: a brita tem de segurar muito mais. Uso: brita_segura_test pista.trk s lat_brita lat_grama
#include <cstdio>
#include <cstdlib>
#include "car.h"
int main(int n, char **a) { if (n < 5) return 2; Track t; std::string e; if (!t.load(a[1], e)) { puts(e.c_str()); return 1; } double perda[2];
    for (int k = 0; k < 2; k++) { Car c; const double s = atof(a[2]), l = atof(a[3 + k]); c.reset(t, s, l, 33.3); Controls u; const int cl = t.classe(s, l); double v0 = len(c.vel); for (int i = 0; i < 2000; i++) c.step(t, u, .0005); perda[k] = v0 - len(c.vel); std::printf("classe %d: perdeu %.1f m/s em 1 s\n", cl, perda[k]); }
    const bool ok = perda[0] > perda[1] * 1.5; puts(ok ? "ok" : "FALHOU"); return !ok; }
