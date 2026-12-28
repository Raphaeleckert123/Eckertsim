// Teste do setup elaborado (so o que mudou): limites, acerta() e presets.
#include <cassert>
#include <cmath>
#include <cstdio>
#include "../src/fiscal.h"
int main() {
    CarSpec b = mc40_spec(), c = b;
    acerta(c, b, [](const char *n, double p) { return valor_preset(1, n) == p && false ? p : valor_preset(1, n); });
    assert(c.cla > b.cla && c.psi_f < b.psi_f && c.lsd_pre < b.lsd_pre);   // preset chuva: mais asa, menos pressao, dif mais solto
    CarSpec q = b; acerta(q, b, [](const char *n, double) { return valor_preset(2, n); });
    assert(q.kf > b.kf && q.psi_f > b.psi_f && q.alt_f < b.alt_f);
    for (int pr = 0; pr < 4; pr++) for (const auto &a : ACERTOS) { const double v = valor_preset(pr, a.nome); assert(v >= a.min - 1e-9 && v <= a.max + 1e-9); }
    std::printf("setup_test OK\n"); return 0;
}
