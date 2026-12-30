// Um carro sozinho no limite: volta, quanto do pneu usa, quanto escapa. Uso: solo_test <trk> <carro> <voltas> <limite>  (limite 1 = o que a escola aprendeu; 0 = o jeito da corrida)
#include <cstdio>
#include <cstdlib>
#include <algorithm>
#include "race.h"
#include "grade.h"
#include "../src/rede/sala.h"
int main(int a, char **v) {
    Track t; std::string e; if (a < 5 || !t.load(v[1], e)) return 1; Autopilot::escola() = true; Car me; me.c = rede::modelo(v[2])->faz(); t.emborracha(.5, 1); Clima cl; cl.comeca(Clima::LIMPO, 24, 2, 15, -30, true, 1007); t.faz_tempo(cl); t.clima->dinamico = false;
    Race R; R.raiva = 1; R.nivel = 1.05; R.laps = 99; R.rule = 0; R.sozinho = atof(v[4]); R.setup(t, &me, 1, 7, 0); const double L = t.length(); int q0 = -99; double t0 = -1, best = 1e9, soma = 0; int nb = 0, saidas = 0; bool g = false; double fr = 0, tr = 0, tc = 0, passa = 0, anda = 0, pe = 0; std::printf("lim %.3f:", R.sozinho);
    for (int k = 0; R.clock < 80. * (atoi(v[3]) + 1); k++) {
        R.step(t, nullptr); const Car &c = *R.car[0]; if (k % 20) { if (k % 20 == 7) t.tempo(.02); continue; } const int q = (int)std::floor(R.progress(0) / L);
        if (q > q0) { if (t0 > 0 && q >= 2) { const double x = R.clock - t0; std::printf(" %.2f", x); best = std::min(best, x); soma += x; nb++; } t0 = R.clock; q0 = q; if (nb >= atoi(v[3])) break; }
        const bool w = (c.wh[0].grass && c.wh[2].grass) || (c.wh[1].grass && c.wh[3].grass); if (w && !g) saidas++; g = w; if (q < 1) continue; const double f = std::max(c.wh[0].slip, c.wh[1].slip), r = std::max(c.wh[2].slip, c.wh[3].slip); anda += .02; pe += .02 * (R.drv[0].u.throttle > .95);
        if (getenv("TR") && nb == 2) { static int z = -1; if ((int)(c.s / 70) != z) { z = (int)(c.s / 70); std::printf("\n s %4.0f v %5.1f plano %5.1f ideal %5.1f lat %5.1f linha %5.1f thr %.2f br %.2f sl %.2f/%.2f tb %.0f gasto %.2f massa %.0f rpm %.0f m%d", c.s, 3.6 * c.speed(), 3.6 * R.na_faixa(0, c.s), 3.6 * R.ideal(0, c.s), c.lat, R.onde(0, c.s), R.drv[0].u.throttle, R.drv[0].u.brake, f, r, c.tb[0], c.gasto[0], c.c.mass, giro_troca(c), c.gear); } }
        if (c.speed() > 14 && R.curva_em(c.s) * c.speed() * c.speed() > 5) { tc += .02; fr += .02 * f; tr += .02 * r; passa += .02 * (std::max(f, r) > 1); }
    }
    std::printf(" | melhor %.2f media %.2f | curva: frente %.2f tras %.2f do pico, alem do pico %.0f%% | pe no fundo %.0f%% | saidas %d avaria %.2f\n", best, nb ? soma / nb : 0., fr / tc, tr / tc, 100 * passa / tc, 100 * pe / anda, saidas, R.car[0]->avaria());
}
