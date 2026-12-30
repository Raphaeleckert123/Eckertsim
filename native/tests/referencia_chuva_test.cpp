// Fisica de referencia + chuva em veios + emborrachado perceptivel.
// Nominal = calibracao antiga; fora dele o efeito aparece e limitado.
// Rodar: g++ -std=c++20 -I native/src este arquivo.
#include <cassert>
#include <cmath>
#include <cstdio>
#include "fisica/referencia.h"
#include "pista/piso.h"
static bool perto(double a, double b, double tol = 1e-9) { return std::fabs(a - b) < tol; }
int main() {
    const double parelho[3] = {100, 100, 100}, ombro[3] = {70, 100, 145};
    assert(perto(contato_fator(1, 1, parelho), 1));
    assert(contato_fator(1.25, 1, parelho) < .98);                 // pressao alta abaula o patch
    assert(contato_fator(.8, 1, parelho) < .99);                   // murcho tambem perde
    assert(contato_fator(1, 1, ombro) < .985);                     // setor cozido perde
    assert(perto(contato_comprimento(1, 1), 1));
    assert(contato_comprimento(.85, 1.6) > 1.2);                   // carregado e murcho: patch longo
    assert(aro_calor_w(650, 90, 0, true) > 500);                   // disco quente cozinha a carcaca
    assert(aro_calor_w(650, 90, 1, true) < aro_calor_w(650, 90, 0, true) * .6);
    assert(perto(rolamento_fator(1, 100, 100, 1), 1));
    assert(rolamento_fator(.85, 100, 100, 1) > 1.1);               // murcho rola pesado
    assert(rolamento_fator(1, 30, 100, 1) > 1.15);                 // frio rola pesado
    assert(perto(batente_forca(.04, 200e3), 0));                   // curso normal nao encosta
    assert(batente_forca(.075, 200e3) > 4000);                      // fundo de curso segura
    assert(diferencial_fator(800) > 1.1 && diferencial_fator(-800) < .8);
    assert(perto(migracao_bias(1, 1), 0));
    assert(migracao_bias(.65, 1) < -.02);                           // frente em fade: bias migra pra tras
    CicloPneu ci; assert(perto(ci.fator(), 1));
    ci.passo(105, 100); ci.passo(40, 100); assert(ci.ciclos == 1 && ci.fator() < .995);
    std::printf("referencia: contato ombro %.3f, aro %.0f W, batente %.0f N, migracao %.3f\n",
                contato_fator(1, 1, ombro), aro_calor_w(650, 90, 0, true),
                batente_forca(.075, 200e3), migracao_bias(.65, 1));

    // Emborrachado: seco ganha no tracado e perde nas bolinhas; molhado o
    // tracado vira sabao e fora dele e melhor. Neutro em b=.5 seco.
    Piso p(3000);
    for (int i = 0; i < Piso::N; i++) for (int j = 0; j < Piso::M; j++) {
        if (j == 32) p.b[i * Piso::M + j] = .95f;                   // tracado
        if (j == 40) { p.b[i * Piso::M + j] = .1f; p.m[i * Piso::M + j] = .8f; }   // bolinhas
        if (j == 24) p.b[i * Piso::M + j] = .1f;                    // fora, limpo
        if (j == 28) p.b[i * Piso::M + j] = .5f;                    // referencia
    }
    auto ad = [&](int j, double agua) { return p.adere(100, (j + .5) * .5 - 16, agua); };
    std::printf("borracha seco: tracado %.3f limpo %.3f bolinhas %.3f | molhado: tracado %.3f limpo %.3f\n",
                ad(32, 0), ad(24, 0), ad(40, 0), ad(32, 1), ad(24, 1));
    assert(perto(ad(28, 0), 1, .01));
    assert(ad(32, 0) > 1.035 && ad(24, 0) < .97 && ad(40, 0) < .88);
    assert(ad(32, 1) < .62 && ad(24, 1) > ad(32, 1) + .25);         // molhado manda sair da linha
    std::puts("REFERENCIA_CHUVA_OK");
    return 0;
}
