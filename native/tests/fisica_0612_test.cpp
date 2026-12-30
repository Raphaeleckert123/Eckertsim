// Testes da fisica 0.6.1.2: freio termico, amortecedor por curva, graining/
// blistering/desgaste por setor, motor/turbo termico e stall aero com histerese.
// Nominal = calibracao antiga (fator 1); fora do nominal o efeito aparece na
// direcao certa e limitado. Rodar: g++ -std=c++20 -I native/src este arquivo.
#include <cassert>
#include <cmath>
#include <cstdio>
#include "fisica/freio_termico.h"
#include "fisica/amortecedor.h"
#include "fisica/pneu_dano.h"
#include "fisica/motor_termico.h"
#include "fisica/aero_mapa.h"
static bool perto(double a, double b, double tol = 1e-9) { return std::fabs(a - b) < tol; }
int main() {
    // Freio: frio morde menos, faixa cheia, quente da fade
    FreioTermico fr; fr.t = 60; assert(fr.fator() < .85);
    fr.t = 400; assert(perto(fr.fator(), 1));
    fr.t = 850; assert(fr.fator() < .70 && fr.fator() >= .58);
    // Freada forte esquenta; reta sem freio esfria, e mais rapido com ar limpo e velocidade
    FreioTermico a; a.reinicia(true);
    for (int i = 0; i < 6000; i++) a.passo(2600, 150, 45, 22, 0, 0, true, .0005);   // 3 s de freada
    assert(a.t > 450 && a.t < 800);
    FreioTermico limpo = a, sujo = a, lento = a;
    for (int i = 0; i < 20000; i++) { limpo.passo(0, 150, 50, 22, 0, 0, true, .0005);
                                      sujo.passo(0, 150, 50, 22, .27, 0, true, .0005);
                                      lento.passo(0, 60, 15, 22, 0, 0, true, .0005); }
    assert(limpo.t < sujo.t && limpo.t < lento.t);                                  // duto: velocidade e ar limpo esfriam
    std::printf("freio: apos freada %.0f C, 10 s depois limpo %.0f / atras %.0f / lento %.0f\n", a.t, limpo.t, sujo.t, lento.t);

    // Amortecedor: media baixa = c da ficha, rebound mais firme, alta digressiva
    const double c = 6000;
    assert(perto(amortecedor_forca(c, 0), 0));
    assert(perto(.5 * (amortecedor_forca(c, .05) - amortecedor_forca(c, -.05)), c * .05, 1e-6));
    assert(-amortecedor_forca(c, -.05) > amortecedor_forca(c, .05));                // rebound > bump
    assert(amortecedor_forca(c, .6) < c * .6 && amortecedor_forca(c, .6) > amortecedor_forca(c, .3));
    assert(-amortecedor_forca(c, -.6) < c * .6);
    std::printf("amortecedor c=%.0f: bump .05=%.0f rebound .05=%.0f bump .6=%.0f (linear %.0f)\n",
                c, amortecedor_forca(c, .05), -amortecedor_forca(c, -.05), amortecedor_forca(c, .6), c * .6);

    // Pneu: setor carregado gasta mais, media preservada; frio forcado enrola, quente limpa
    DanoPneu d; const double rep[3] = {.5, .3, .2};
    for (int i = 0; i < 2000; i++) d.passo(1e-5, rep, 100, 95, 100, 22, 10000, 30, 0, .0005);
    assert(perto(d.medio(), 2000 * 1e-5, 1e-9) && d.setor[0] > d.setor[1] && d.setor[1] > d.setor[2]);
    assert(d.grao == 0 && d.bolha == 0 && perto(d.fator(), 1));
    DanoPneu frio; const double ru[3] = {1. / 3, 1. / 3, 1. / 3};
    for (int i = 0; i < 60000; i++) frio.passo(0, ru, 55, 50, 100, 22, 30000, 25, 0, .0005);   // 30 s frio forcando
    assert(frio.grao > .2 && frio.bolha == 0 && frio.fator() < .98);
    const double grao0 = frio.grao;
    for (int i = 0; i < 60000; i++) frio.passo(0, ru, 105, 100, 100, 22, 10000, 35, 0, .0005);
    assert(frio.grao < grao0);                                                      // quente rodando limpa o graining
    DanoPneu quente;
    for (int i = 0; i < 120000; i++) quente.passo(0, ru, 150, 145, 100, 22, 30000, 30, 0, .0005);   // 60 s cozido
    assert(quente.bolha > .15 && quente.grao == 0 && quente.fator() < .98);
    std::printf("pneu: setores %.3f/%.3f/%.3f, grao %.2f->%.2f, bolha %.2f\n",
                d.setor[0], d.setor[1], d.setor[2], grao0, frio.grao, quente.bolha);

    // Turbo: regime cheio = 1; tirou o pe e pisou, demora a encher; aspirado sem lag
    MotorTermico m; double f = 0;
    for (int i = 0; i < 4000; i++) f = m.passo(1, .9, 45, 22, 0, true, .0005);
    assert(f > .97 && f <= 1);
    for (int i = 0; i < 2000; i++) m.passo(0, .7, 30, 22, 0, true, .0005);          // 1 s sem pe
    const double f0 = m.passo(1, .75, 30, 22, 0, true, .0005);
    for (int i = 0; i < 400; i++) f = m.passo(1, .75, 30, 22, 0, true, .0005);     // .2 s depois
    assert(f0 < .93 && f > f0);
    MotorTermico na; na.passo(0, .7, 30, 22, 0, false, .0005);
    assert(na.passo(1, .75, 30, 22, 0, false, .0005) > .97);                       // aspirado responde na hora
    // Atras de outro carro: agua e admissao sobem e a central corta
    MotorTermico limpo_m, atras_m; double fl = 0, fa = 0;
    for (int i = 0; i < 240000; i++) { fl = limpo_m.passo(.85, .85, 32, 22, 0, true, .0005);
                                       fa = atras_m.passo(.85, .85, 32, 22, .27, true, .0005); }   // 120 s
    assert(atras_m.t_agua > limpo_m.t_agua + 8 && atras_m.t_adm > limpo_m.t_adm + 8 && fa < fl);
    std::printf("motor: lag %.3f->%.3f em .2 s; agua limpo %.0f C atras %.0f C, fator %.3f/%.3f\n",
                f0, f, limpo_m.t_agua, atras_m.t_agua, fl, fa);

    // Stall aero: nominal colado; nariz no chao descola e so recola bem abaixo (histerese)
    AeroStall st; AeroFatores sf;
    for (int i = 0; i < 2000; i++) sf = st.passo(0, 0, 0, .0005);
    assert(perto(sf.frente, 1) && perto(sf.tras, 1) && perto(sf.arrasto, 1));
    for (int i = 0; i < 2000; i++) sf = st.passo(.06, 0, 0, .0005);
    assert(sf.frente < .80 && sf.arrasto > 1.1);
    for (int i = 0; i < 2000; i++) sf = st.passo(.036, 0, 0, .0005);               // entre os limiares: continua estolado
    assert(sf.frente < .80);
    for (int i = 0; i < 4000; i++) sf = st.passo(.01, 0, 0, .0005);                // abaixo do limiar de saida: recola
    assert(sf.frente > .97);
    AeroStall guin;
    for (int i = 0; i < 2000; i++) sf = guin.passo(0, 0, .4, .0005);               // guinada grande estola os dois eixos
    assert(sf.frente < .85 && sf.tras < .85);
    std::puts("FISICA_0612_OK");
    return 0;
}
