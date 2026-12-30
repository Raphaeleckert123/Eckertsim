// Teste do registro de conteudo/cockpit por carro (so o que mudou).
#include <cassert>
#include <cstdio>
#include <cstring>
#include "../../conteudo/carros/registro.h"
#include "../../conteudo/pistas/registro.h"
int main() {
    int n; const CarroConteudo *c = carros_conteudo(n); assert(n == 10);
    for (int i = 0; i < n; i++) { assert(c[i].cockpit && !std::strncmp(c[i].cockpit->carro, c[i].id, std::strlen(c[i].cockpit->carro))); assert(c[i].ficha && c[i].som); }
    assert(cockpit_do_carro("ir18_road")->tipo == 0); assert(cockpit_do_carro("mc40_2022")->tipo == 1);
    assert(cockpit_sigma().abs && cockpit_sigma().tc);
    assert(!cockpit_mrx().abs && !cockpit_aldee().tc && !cockpit_spyder().abs && !cockpit_mc40().tc);
    assert(cockpit_mc40().piloto == 0);   // boneco generico fixo: esconder de dentro ate o modelo ter bracos animados
    assert(cockpit_do_carro("desconhecido") == nullptr);
    int np; const PistaConteudo *p = pistas_conteudo(np); assert(np == 4 && p[0].max_carros == 40);
    std::printf("cockpit_test OK\n"); return 0;
}
