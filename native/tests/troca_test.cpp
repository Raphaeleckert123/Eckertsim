// Cambio em H sem pisar na embreagem: cada ajuda sozinha e as duas. Sobe ate a ultima e reduz; conta raspadas, tempo e solavanco. E o conserto zera o dano.
#include <cstdio>
#include <cstdlib>
#include "car.h"
int main(int, char **a) { Track t; std::string e; if (!t.load(a[1], e)) { puts(e.c_str()); return 1; } int ruim = 0;
    for (int aj = 0; aj < 4; aj++) for (const CarSpec &sp : {techspeed_spec(), vettore_spec(), aldee_spyder_spec()}) for (bool emb : {false, true}) {
        Car c; c.c = sp; c.reset(t, 30, 0, 14); PeEsquerdo p; p.pisa = emb; p.blip = aj & 1; p.lift = aj & 2; double pior = 0, tempo = 0; int trocas = 0, marchas = 0; bool sobe = true;
        for (int k = 0; k < 60000; k++) { Controls u; u.throttle = sobe ? 1 : 0; u.brake = sobe ? 0 : .05; u.steer = 0; const double v0 = c.speed();
            if (sobe && c.gear == sp.marchas && c.rpm > sp.rpm_max * .8) sobe = false; if (!sobe && c.gear == 2) break; if (c.speed() < 9 && k > 2000) break;
            const double rr = .5 * (c.wh[RL].w + c.wh[RR].w) * 30 / 3.14159265; u.up = sobe && c.gear > 0 && c.gear < sp.marchas && c.rpm > sp.rpm_max * .93 && k % 40 < 20; u.down = !sobe && c.gear > 2 && rr * relacao(sp, c.gear - 1) < sp.rpm_max * .85 && k % 40 < 20; static bool pu, pd; const int g0 = c.gear;
            p.passo(u.up && !pu, u.down && !pd, c.gear, c.speed(), .0005, u.clutch, u.throttle, c.rpm, p.alvo > 0 ? rr * relacao(sp, p.alvo) : 0); pu = u.up; pd = u.down; c.pos.z += 0; c.step(t, u, .0005); if (g0 == 0) tempo += .0005; if (getenv("VER") && aj == 3 && !emb) { static int er = 0; if (c.cambio_erros != er) { if (c.cambio_erros > er) std::printf("  raspou: marcha %d->%d, giro %.0f, alvo %.0f, pe %.2f, %.0f km/h\n", g0, c.gear, c.rpm, rr * relacao(sp, std::max(1, c.gear)), u.throttle, c.speed() * 3.6); er = c.cambio_erros; } } if (g0 == 0 && c.gear > 0) { trocas++; marchas = std::max(marchas, c.gear); } if (k > 400) pior = std::max(pior, std::fabs(c.speed() - v0) / .0005 / 9.81); }
        std::printf("autoblip %d autolift %d embreagem auto %d, %d marchas: %2d trocas de %.2f s, raspou %d, dano %.2f, ate a %da\n", aj & 1, aj >> 1, emb, sp.marchas, trocas, tempo / std::max(1, trocas), c.cambio_erros, c.cambio_dano, marchas); if (aj == 3 && (c.cambio_erros > 1 || trocas < sp.marchas)) ruim++;
        c.cambio_dano = 1; c.gear = 0; c.conserta(); if (c.cambio_dano > 0 || c.conserto() > .9) { puts("conserto NAO arrumou o cambio"); ruim++; } }
    puts(ruim ? "FALHOU" : "tudo certo"); return ruim; }
