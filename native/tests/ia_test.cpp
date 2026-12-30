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
    std::printf("IA_OK\n"); return 0;
}
