// Dano visual contido: empacotamento e teto de deformacao por regiao.
#include <cmath>
#include <cstdio>
#include "dano_visual.h"
int main() {
    double d[4] = {1, .5, 0, .25}, e[4]; dano_visual::desempacota(dano_visual::empacota(d), e);
    for (int i = 0; i < 4; i++) if (std::fabs(e[i] - d[i]) > .04) { std::printf("FALHA volta %d\n", i); return 1; }
    double dx, dy, dz; dano_visual::desloca(0, .4, -2.2, d, dx, dy, dz);
    if (std::fabs(dz - .18) > 1e-9) { std::printf("FALHA bico %.3f\n", dz); return 1; }
    dano_visual::desloca(-.9, .4, 0, d, dx, dy, dz);
    if (std::fabs(dx - .06) > 1e-9) { std::printf("FALHA lateral %.3f\n", dx); return 1; }
    double z[4] = {0, 0, 0, 0}; dano_visual::desloca(0, .4, -2.2, z, dx, dy, dz);
    if (dx || dy || dz) { std::printf("FALHA sem dano mexeu\n"); return 1; }
    std::printf("DANO_VISUAL_OK\n"); return 0;
}
