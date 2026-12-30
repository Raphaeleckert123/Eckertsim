// Pneu frio de verdade + cobertores (Raphael, 2026-12-29)
#include <cassert>
#include <cstdio>
#include "car.h"
int main() {
    Car quente; quente.cobertor = true; quente.pneus_novos(0, 80);
    Car frio; frio.cobertor = false; frio.ambiente = 24; frio.pneus_novos(0, 80);
    Car rua_fria; rua_fria.cobertor = false; rua_fria.ambiente = 24; rua_fria.pneus_novos(3, 50);
    for (int i = 0; i < 4; i++) { assert(quente.tb[i] == 80); assert(frio.tb[i] <= 28); assert(rua_fria.tb[i] <= 28); }
    std::printf("COBERTOR_OK quente %.0f frio %.0f rua_fria %.0f\n", quente.tb[0], frio.tb[0], rua_fria.tb[0]);
}
