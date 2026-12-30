// Patch em 5 pontos + recuperacao de traseirada: nominal identico ao modelo
// de um ponto (calibracao MC40 1:07,13 preservada), fora do nominal o efeito
// aparece na direcao certa. Rodar: g++ -std=c++20 -I native/src este arquivo.
#include <cassert>
#include <cmath>
#include <cstdio>
#include "fisica/patch5.h"
static bool perto(double a, double b, double tol = 1e-9) { return std::fabs(a - b) < tol; }
int main() {
    const Pacejka pj; const double D = 4200, fz = 3000;
    const double tb[3] = {92, 92, 92}, sup[5] = {1, 1, 1, 1, 1};
    auto roda = [&](double sx, double sy, double pr, double carga, double cam, const double t[3], const double sp[5]) {
        return patch5(D, fz, pj, sx, sy, 0, 0, pr, carga, cam, -1, t, 92, 92, 14, 35, sp, .14, .11);
    };
    // Nominal: identico ao um-ponto, Mz zero, carga repartida igual
    for (double sy : {0., .5, 1., 1.6}) {
        const Patch5 p = roda(0, sy, 1, 1, 0, tb, sup);
        assert(perto(p.fy, D * pacejka_k(pj, 0, sy) * sy, 1e-6) && perto(p.fx, 0, 1e-9));
        assert(perto(p.mz, 0, 1e-9) && perto(p.fator, 1, 1e-12));
        for (int i = 0; i < 5; i++) assert(perto(p.fz_ponto[i], fz / 5, 1e-9));
    }
    const Patch5 base = roda(0, 1, 1, 1, 0, tb, sup);
    // Cambagem negativa: interno carrega, concentracao custa um pouco, Mz aparece
    const Patch5 cam = roda(0, 1, 1, 1.4, -.052, tb, sup);
    assert(cam.fz_ponto[2] > cam.fz_ponto[1]);            // roda direita: interno = +y
    assert(cam.fator < 1 && cam.fator > .97);
    // Pressao fora: cheio abaula centro, murcho apoia ombros, os dois perdem
    const Patch5 cheio = roda(0, 1, 1.25, 1, 0, tb, sup), murcho = roda(0, 1, .78, 1, 0, tb, sup);
    assert(cheio.pressao[0] > cheio.pressao[1] && murcho.pressao[1] > murcho.pressao[0]);
    assert(cheio.fator < .99 && murcho.fator < .99 && cheio.fy < base.fy && murcho.fy < base.fy);
    // Setor cozido: interno a 150 C rende menos que a media escondia
    const double coz[3] = {150, 100, 92};
    const Patch5 cozido = roda(0, 1, 1, 1, 0, coz, sup);
    assert(cozido.aderencia[2] < cozido.aderencia[1] && cozido.fator < 1);
    // Zebra parcial: so o ombro externo na zebra molhada (sup .28), resto asfalto
    const double zebra[5] = {1, .28, 1, 1, 1};
    const Patch5 parcial = roda(0, 1, 1, 1, 0, tb, zebra);
    const double zebra_toda[5] = {.28, .28, .28, .28, .28};
    const Patch5 toda = roda(0, 1, 1, 1, 0, tb, zebra_toda);
    assert(parcial.fy < base.fy && parcial.fy > toda.fy);
    assert(perto(parcial.fator, .856, .01));              // 1 ponto de 5 derrubado: -14,4%, nao -72%
    // Guinada: frente/tras do patch derivam diferente, gera Mz de amortecimento
    const Patch5 guina = patch5(D, fz, pj, 0, .6, 0, -.8, 1, 1, 0, -1, tb, 92, 92, 14, 35, sup, .14, .11);
    assert(std::fabs(guina.mz) > 1);
    std::printf("patch5: nominal fy=%.1f camber fator=%.4f cheio=%.4f murcho=%.4f cozido=%.4f zebra parcial=%.3f Mz guinada=%.1f\n",
                base.fy, cam.fator, cheio.fator, murcho.fator, cozido.fator, parcial.fator, guina.mz);

    // Traseirada: pico intacto, pos-pico mais suave, volta em rampa ao aliviar
    assert(perto(traseira_sy_suave(1), 1) && perto(traseira_sy_suave(.5), .5));
    assert(traseira_sy_suave(2) < 2 && traseira_sy_suave(2) > 1.7);
    const double fy_velho = D * pacejka_k(pj, 0, 2) * 2;
    const double fy_novo = D * pacejka_k(pj, 0, traseira_sy_suave(2)) * traseira_sy_suave(2);
    assert(fy_novo > fy_velho);
    RecuperaTraseira rec; double mult = 1;
    for (int i = 0; i < 200; i++) mult = rec.passo(.30, 2.2, .0005);          // escorregando estavel: sem bonus
    assert(perto(mult, 1, .01));
    for (int i = 0; i < 600; i++) mult = rec.passo(.30 - i * .0003, 1.8, .0005);  // contraestercando: volta em rampa
    assert(mult > 1.03 && mult <= 1.10);
    std::printf("traseirada: fy pos-pico %.0f -> %.0f N, multiplicador de recuperacao %.3f\n", fy_velho, fy_novo, mult);
    std::printf("PATCH5_OK\n");
}
