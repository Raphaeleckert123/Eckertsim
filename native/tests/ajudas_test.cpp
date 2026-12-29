// Ajudas e cambio: re, neutro, ABS, tracao e uma volta com o controle dirigido "no dedo" (tudo ou nada nos gatilhos).
#include <cstdio>
#include <cstring>
#include "track.h"
#include "ajudas.h"
int ruim = 0; void diz(bool ok, const char *n, double a, double b) { printf("%s %-46s %.2f %.2f\n", ok ? "ok   " : "FALHA", n, a, b); ruim += !ok; }
static void anda(const Track &t, Car &c, Controls u) { c.step(t, u, .0005); c.step(t, u, .0005); }
int main(int n, char **a) {
    Track t; { std::string er; if (!t.load(a[1], er)) return 1; } CarSpec esp[2] = {mc40_spec(), road_spec()};
    for (int m = 0; m < 2; m++) {
        printf("--- %s\n", m ? "IR-18 misto" : "MC40"); Car c; c.c = esp[m]; Autopilot ap; ap.prepare(t, c.c); const double s0 = 60; auto vx = [&] { return c.q.m().t(c.vel).x; };
        c.reset(t, s0, 0, 0); Controls u; for (int i = 0; i < 1000; i++) anda(t, c, u);
        u.down = true; anda(t, c, u); u.down = false; for (int i = 0; i < 300; i++) anda(t, c, u); diz(c.gear == 0, "reduz parado: neutro", c.gear, vx());
        u.throttle = 1; for (int i = 0; i < 1500; i++) anda(t, c, u); diz(std::fabs(vx()) < 1 && c.rpm > .8 * c.c.rpm_max, "acelera em neutro: gira e nao anda", c.rpm, vx()); u.throttle = 0; for (int i = 0; i < 1500; i++) { u.brake = 1; anda(t, c, u); } u.brake = 0;
        u.down = true; anda(t, c, u); u.down = false; u.throttle = .5; for (int i = 0; i < 3000; i++) anda(t, c, u); diz(c.gear == -1 && vx() < -3, "re anda para tras", c.gear, vx());
        u.throttle = 0; u.brake = 1; for (int i = 0; i < 4000; i++) anda(t, c, u); diz(std::fabs(vx()) < .3, "freia em re", c.gear, vx());
        c.reset(t, s0, 0, 50); diz(!c.engata(-1), "re negada a 180 km/h", c.gear, vx());
        if (!m) diz(c.c.abs == 0 && c.c.tc == 0, "MC40 sem ABS e sem tracao de fabrica", c.c.abs, c.c.tc);      // ficha do Raphael, 2026-12-28
        if (!m) { const CarSpec era = c.c; c.c = sigma_spec(); Ajudas j; j.propria = true; j.cabs = c.c.abs; j.ctc = c.c.tc; c.reset(t, t.length() - 420, 0, 50); double tr = 0; for (int i = 0; i < 9000 && vx() > 3; i++) { Controls f; f.brake = 1; j.aplica(t, c, ap, f, .001); anda(t, c, f); if (vx() > 6 && c.wh[FL].w < 1) tr += .001; } diz(tr < .15, "Sigma com ajudas em Real: ABS do carro age", tr, 0);
            for (int liga = 1; liga >= 0; liga--) { c.elet_abs = liga; c.reset(t, t.length() - 420, 0, 50); tr = 0; for (int i = 0; i < 9000 && vx() > 3; i++) { Controls f; f.brake = 1; anda(t, c, f); if (vx() > 6 && c.wh[FL].w < 1) tr += .001; } diz(liga ? tr < .15 : tr > .3, liga ? "robo no Sigma: o ABS das rodas nao deixa travar" : "ABS desligado no menu: a roda trava", tr, 0); } c.elet_abs = 1; c.c = era; }
        double dist[2], roda[2];                                   // freada em linha reta com e sem ABS
        for (int k = 0; k < 2; k++) { Ajudas j; j.abs = k; c.reset(t, t.length() - 420, 0, 50); double x = 0, tr = 0; for (int i = 0; i < 9000 && vx() > 3; i++) { Controls f; f.brake = 1; j.aplica(t, c, ap, f, .001); anda(t, c, f); x += vx() * .001; if (vx() > 6 && c.wh[FL].w < 1) tr++; } dist[k] = x; roda[k] = tr / 1000; }
        diz(roda[1] < .15 && dist[1] < dist[0] + 1, "ABS: metros com / sem", dist[1], dist[0]); printf("      roda travada: %.2f s com, %.2f s sem\n", roda[1], roda[0]);
        double pat[2]; for (int k = 0; k < 2; k++) { Ajudas j; j.tc = k; c.reset(t, t.length() - 420, 0, 8); double p = 0; for (int i = 0; i < 4000; i++) { Controls f; f.throttle = 1; f.up = c.rpm > c.c.rpm_max * .97 && i % 100 < 50; j.aplica(t, c, ap, f, .001); anda(t, c, f); p = std::max(p, c.wh[RL].kappa); } pat[k] = p; dist[k] = vx(); }
        diz(pat[1] <= pat[0] + .01 && dist[1] > dist[0] - 1.5, "tracao: km/h apos 4 s com / sem", dist[1] * 3.6, dist[0] * 3.6); printf("      patinada maxima: %.2f com, %.2f sem\n", pat[1], pat[0]);
        for (int k = 0; k < 3; k++) {                              // volta: polegar aponta para a linha, gatilhos tudo ou nada
            Ajudas j; const char *nome[3] = {"controle, aliviado", "controle, intermediario", "controle, sem ajuda"}; j.abs = j.tc = k == 0 ? 1 : k == 1 ? .8 : 0; j.est = k == 0 ? .8 : k == 1 ? .65 : 0; j.freio = k == 0 ? 1 : 0; j.propria = !m; j.cabs = c.c.abs; j.ctc = c.c.tc;
            c.reset(t, t.length() - 60, 0, 35); double fora = 0, roda_ = 0, tt = 0, xx = 0, bat = 0; bool dn = false, up = false;
            for (int i = 0; i < 300000 && c.laps < 2; i++, tt += .001) {
                const double v = std::max(4., vx()), la = 8 + v * .45; double al, b; t.racing(c.s + la, al, b); const V3 g = c.q.m().t(t.at(c.s + la, al) - c.pos); if (i % 80 == 0) xx = std::clamp(std::round(std::atan2(g.y, g.x) * 11 * 4) / 4, -1., 1.);      // 80 ms de reacao, alavanca em degraus de 25%
                Controls f; const double e = v - ap.planned(c.s + v * .15) * .92; f.throttle = e < 0; f.brake = k == 0 ? 0 : e > 1.5; f.steer = j.volante(c, xx, .001); dn = !dn && want_down(c.c, c.rpm, c.gear); up = !up && c.rpm > c.c.rpm_max * .98 && c.gear < 6; f.up = up; f.down = dn;
                c.guina = 0; j.aplica(t, c, ap, f, .001); anda(t, c, f); fora += c.wh[0].grass && c.wh[1].grass ? .001 : 0; roda_ = std::max(roda_, std::fabs(std::atan2(c.q.m().t(c.vel).y, v))); bat = std::max(bat, c.hit);
                if (vx() < 1 && tt > 5) break;
            }
            const bool ok = c.laps >= 2; if (k < 2) diz(ok && fora < 3, nome[k], c.last_lap, fora); else printf("info  %-46s %.2f %.2f\n", nome[k], ok ? c.last_lap : -1., fora); printf("      maior derrapagem %.0f graus, batida %.2f, parou em s %.0f\n", roda_ * 57.3, bat, ok ? 0 : c.s); c.guina = 0;
        }
    }
    printf("AJUDAS %s\n", ruim ? "COM FALHA" : "OK"); return ruim;
}
