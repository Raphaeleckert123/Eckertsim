// Agua 0.6.1.2: acumulo fora da pista (grama/terra seguram, brita drena) e
// valeta de canto junto a zebra segurando lamina. Rodar:
// g++ -std=c++20 -I native/src este arquivo.
#include <cassert>
#include <cmath>
#include <cstdio>
#include "pista/piso.h"
int main() {
    Clima c; c.comeca(Clima::TEMPORAL, 20, 3, 22, -30, true, 7);   // chuva forte, noite
    Piso p(3000);
    // Faixas: j=20 asfalto, j=10 grama (fora), j=54 brita (fora); valeta em j=26
    for (int i = 0; i < Piso::N; i++) for (int j = 0; j < Piso::M; j++) {
        p.px[i] = i * p.ds; p.py[i] = 0;
        if (j == 10) { p.fora[i * Piso::M + j] = 1; p.solo[i * Piso::M + j] = 1; }
        if (j == 54) { p.fora[i * Piso::M + j] = 1; p.solo[i * Piso::M + j] = 2; }
        if (j == 26) p.z[i * Piso::M + j] = -4.5f;                 // valeta do canto
    }
    p.comeca(c);                                                   // ja vinha chovendo ~10 min
    auto media = [&](int j) { double s = 0; for (int i = 0; i < Piso::N; i++) s += p.a[i * Piso::M + j]; return s / Piso::N; };
    const double asfalto = media(20), grama = media(10), brita = media(54), valeta = media(26);
    std::printf("lamina media (mm): asfalto %.2f grama %.2f brita %.2f valeta %.2f\n", asfalto, grama, brita, valeta);
    assert(grama > .8);                                            // fora da pista acumula de verdade
    assert(brita < grama);                                         // brita drena mais que grama/terra
    assert(valeta > asfalto);                                      // canto junto a zebra segura mais agua
    for (float x : p.a) assert(std::isfinite(x) && x >= 0 && x <= 12);
    std::printf("AGUA_0612_OK\n");
}
