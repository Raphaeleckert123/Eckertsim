// Teste do som separado por carro (so o que mudou).
#include <cassert>
#include <cstdio>
#include <cstring>
#include "../src/som/motores/perfis.h"
#include "../src/som/motores/onda.h"
int main() {
    assert(som_motor(SOM_SIGMA).turbo && !som_motor(SOM_VETTORE).turbo && !som_motor(SOM_SPYDER).turbo);
    assert(som_motor(SOM_SIGMA).grave > som_motor(SOM_VETTORE).grave);
    assert(som_motor(SOM_VETTORE_HAYABUSA).grito > som_motor(SOM_MRX).grito);
    assert(&som_motor(SOM_MC40) == &som_mc40() && &som_motor(99) == &som_ir18());
    // onda propria: cada carro tem a sua, e quem ja foi aprovado ou e do Claude Code nao tem
    const int proprias[] = {SOM_SIGMA, SOM_MRX_TURBO, SOM_MRX, SOM_AJR, SOM_SIGMA_V8, SOM_VETTORE, SOM_ALDEE, SOM_SPYDER, SOM_MINELLI, SOM_TECHSPEED, SOM_T14, SOM_MBR, SOM_TNBR, SOM_MCR, SOM_DTR01, SOM_PALIO};
    for (int a : proprias) { assert(onda_de(a)); for (int b : proprias) if (a != b) { double d = 0; for (int i = 0; i < 512; i++) { const double q = onda_de(a)->le(0, onda_de(a)->em(6000), i / 512.) - onda_de(b)->le(0, onda_de(b)->em(6000), i / 512.); d += q * q; } assert(d / 512 > 1e-3); } }
    for (int a : {SOM_IR18, SOM_MC40, SOM_MR18, SOM_GT40_P2, SOM_VETTORE_HAYABUSA}) assert(!onda_de(a));
    assert(som_motor(SOM_MRX_TURBO).turbo && !som_motor(SOM_T14).turbo && !som_motor(SOM_TNBR).turbo && !som_motor(SOM_PALIO).turbo);
    std::printf("som_carros_test OK\n"); return 0;
}
