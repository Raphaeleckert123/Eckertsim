// Testes do que mudou: cambio manual/embreagem (Vettore Duratec, Spyder),
// composto de rua dos P4 e ABS/TC do Sigma. So o necessario (Raphael).
#include <cassert>
#include <cmath>
#include <cstdio>
#include <algorithm>
#include "car.h"
#include "piso.h"
static bool perto(double a, double b, double tol = 1e-9) { return std::fabs(a - b) < tol; }
int main() {
    // Embreagem: aberta no fundo, fechada solta, ponto de acoplamento no meio
    assert(perto(embreagem_acoplamento(1, .45, .18), 0));
    assert(perto(embreagem_acoplamento(0, .45, .18), 1));
    assert(perto(embreagem_acoplamento(.45, .45, .18), .5, 1e-9));
    assert(embreagem_acoplamento(.3, .45, .18) > embreagem_acoplamento(.6, .45, .18));
    // Engate: com embreagem sempre; sem, so tirando carga (subida) ou casando giro
    assert(cambio_pode_engatar(1, 1, true, .5));
    assert(cambio_pode_engatar(0, .05, true, .1));
    assert(!cambio_pode_engatar(0, .9, true, .1));
    assert(cambio_pode_engatar(0, 0, false, .03));
    assert(!cambio_pode_engatar(0, 0, false, .2));
    assert(cambio_tempo_troca(true) > .15 && cambio_tempo_troca(false) > cambio_tempo_troca(true));
    assert(cambio_dano_erro(1) > cambio_dano_erro(0));
    // Ajudas de troca, cada uma sozinha: embreagem automatica, autoblip e autolift
    for (int k = 0; k < 8; k++) for (bool desce : {false, true}) { PeEsquerdo p; p.pisa = k & 1; p.blip = k & 2; p.lift = k & 4; double e = 0, a = .5; p.passo(!desce, desce, 4, 40, .001, e, a, 3000, 5000); assert(e == ((k & 1) ? 1 : 0)); assert(a == (desce ? ((k & 2) ? 1 : .5) : ((k & 4) ? .15 : .5))); a = .5; p.passo(false, false, 0, 40, .001, e, a, 5400, 5000); if (desce) assert(a == ((k & 2) ? 0 : .5)); }
    // Fichas: Vettore Duratec e Spyder manuais; Hayabusa sequencial de moto
    assert(vettore_spec().cambio == 1 && vettore_spec().marchas == 6);
    assert(aldee_spyder_spec().cambio == 1 && aldee_spyder_spec().marchas == 5);
    assert(vettore_hayabusa_spec().cambio == 0 && vettore_hayabusa_spec().marchas == 6);
    // Pneu de rua dos P4: menos aderencia que slick, pico mais largo, janela baixa
    const PneuRua r = pneu_rua_fatores();
    assert(r.mu < 1 && r.pico_lat > 1 && r.pico_lon > 1 && r.relax > 1);
    assert(r.t_bom < vettore_spec().t_bom && r.gasta < 1 && r.molhado < .5);
    assert(vettore_spec().pneu_rua && aldee_spyder_spec().pneu_rua && aldee118_spec().pneu_rua && !mrx_p3_spec().pneu_rua);   // MRX e P3 de slick, nao P4 de rua
    assert(!sigma_spec().pneu_rua);
    // Sigma tem ABS e TC; desligado nao muda nada, ligado atua so no limite
    assert(sigma_spec().abs > 0 && sigma_spec().tc > 0);
    assert(perto(abs_fator(-.5, .08, 30, 0), 1) && perto(tc_corte(.5, .08, 30, 0), 0));
    assert(abs_fator(-.5, .08, 30, .8) < .5 && perto(abs_fator(-.08, .08, 30, .8), 1));
    assert(tc_corte(.5, .08, 30, .7) > .4 && perto(tc_corte(.08, .08, 30, .7), 0));
    // Tinta/borracha na chuva: emborrachado molhado e sabao, fora dele adere mais
    Piso piso(3000);
    std::fill(piso.b.begin(), piso.b.end(), 1.f); std::fill(piso.m.begin(), piso.m.end(), 0.f);
    assert(piso.adere(100, 0, 0) > 1);                    // seco: emborrachado ajuda
    assert(perto(piso.adere(100, 0, .15), .70, 1e-6));    // molhado: -30% contra o asfalto ao lado
    std::fill(piso.b.begin(), piso.b.end(), 0.f); std::fill(piso.m.begin(), piso.m.end(), 1.f);
    assert(perto(piso.adere(100, 0, .15), .90, 1e-6));    // bolinha molhada tambem escorrega, menos
    assert(piso.adere(100, 0, .15) > .70);                // fora do emborrachado e a linha da chuva
    std::puts("CAMBIO_RUA_OK");
    return 0;
}
