// Dimensoes do pneu na ficha/fisica/termodinamica.
#include <cmath>
#include <cstdio>
#include "car.h"
#include "fisica/termo_pneu.h"
static int falha(const char *m) { std::printf("FALHA %s\n", m); return 1; }
int main() {
    // Fichas carregam dimensoes plausiveis e distintas
    const CarSpec mc = mc40_spec(), sp = aldee_spyder_spec(), ir = road_spec(), sg = sigma_spec();
    if (!(sp.larg_f < mc.larg_f && mc.larg_f < sg.larg_f && ir.larg_r > .35)) return falha("larguras por carro");
    if (!(sp.perfil_f > mc.perfil_f)) return falha("perfil rua maior que slick");
    // Termo: pneu maior (escala>1) esquenta mais devagar com o mesmo calor
    TermoPneu a, b; a.inicia(40); b.inicia(40); const double rep[3] = {1. / 3, 1. / 3, 1. / 3};
    for (int i = 0; i < 20000; i++) { a.passo(.001, 9000, 3000, 40, 15, 35, rep, 1); b.passo(.001, 9000, 3000, 40, 15, 35, rep, 1.6); }
    if (!(b.media_b() < a.media_b() - 2)) return falha("massa termica pela dimensao");
    std::puts("DIMENSOES_PNEU_OK");
    return 0;
}
