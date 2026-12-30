#include <cstdio>
#include "ia.h"
int main() {
    auto p = ia::personalidade(42), q = ia::personalidade(42);
    if (p.agressividade != q.agressividade) { std::printf("FALHA determinismo\n"); return 1; }
    if (ia::compromete_ataque(p, .1, .2)) { std::printf("FALHA divebomb\n"); return 1; }
    if (!ia::pode_defender(p, 0, 10) || ia::pode_defender(p, 1, 10)) { std::printf("FALHA defesa unica\n"); return 1; }
    if (ia::bandeira_azul(ia::Padrao::BrasilEuropa, ia::Formato::Sprint) != ia::Azul::CedeLinha) return 1;
    if (ia::bandeira_azul(ia::Padrao::BrasilEuropa, ia::Formato::Endurance) != ia::Azul::MantemLinha) return 1;
    if (ia::bandeira_azul(ia::Padrao::EUA, ia::Formato::Sprint) != ia::Azul::MantemLinha) return 1;
    if (ia::decide_azul(ia::Formato::Sprint, 30, 5, true, false) != 1) return 1;
    if (ia::decide_azul(ia::Formato::Endurance, 30, 5, false, true) != 2) return 1;
    if (ia::decide_azul(ia::Formato::Sprint, 30, 5, false, false) != 0) return 1;
    if (ia::decide_azul(ia::Formato::Sprint, 90, 5, true, false) != 0) return 1;
    std::printf("IA_OK\n"); return 0;
}
