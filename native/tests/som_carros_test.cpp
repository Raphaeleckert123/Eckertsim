// Teste do som separado por carro (so o que mudou).
#include <cassert>
#include <cstdio>
#include <cstring>
#include "../src/som/motores/perfis.h"
int main() {
    assert(som_motor(SOM_SIGMA).turbo && !som_motor(SOM_VETTORE).turbo && !som_motor(SOM_SPYDER).turbo);
    assert(som_motor(SOM_SIGMA).grave > som_motor(SOM_VETTORE).grave);
    assert(som_motor(SOM_VETTORE_HAYABUSA).grito > som_motor(SOM_MRX).grito);
    assert(&som_motor(SOM_MC40) == &som_mc40() && &som_motor(99) == &som_ir18());
    std::printf("som_carros_test OK\n"); return 0;
}
