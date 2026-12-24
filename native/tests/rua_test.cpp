// Corrida em circuito misto ou de rua, sem tela. Uso: rua_test pista.trk carros voltas semente
#include <cstdio>
#include <cstdlib>
#include "race.h"
int main(int a, char **v) {
    Track t; std::string e; if (!t.load(v[1], e)) { std::printf("%s\n", e.c_str()); return 1; } const int n = atoi(v[2]), nv = atoi(v[3]); Car me; me.c = road_spec(); Race R; R.laps = nv; R.setup(t, &me, n, std::min(10, n - 1), atoi(v[4])); R.laps = nv;
    double prox = 0, tl = 0; int fin = 0; std::vector<int> g0(R.place); int muro = 0; std::vector<int> mu(n, 0);
    while (R.clock < 60 + 95 * nv && fin < n) { R.step(t, nullptr); if ((int)(R.clock * 1000 + .5) % 20) continue; fin = 0; for (int i = 0; i < n; i++) { fin += R.drv[i].fin > 0 || R.drv[i].out; if (R.car[i]->wall_gap < 0 && !mu[i]) { mu[i] = 1; muro++; } }
        if (R.clock > prox) { prox += 20; int l = 0; double u = 1e9; for (int i = 0; i < n; i++) { if (!R.place[i]) l = i; if (!R.drv[i].out) u = std::min(u, R.progress(i)); } int par = 0; for (Car *c : R.car) par += c->speed() < 6; std::printf("t %4.0f lider %d s %.0f v %.0f km/h, ultimo a %.0f m, parados %d, toques %d\n", R.clock, l, R.car[l]->s, R.car[l]->speed() * 3.6, R.progress(l) - u, par, R.touches); } }
    int out = 0, vp = 0, tr = 0, ps = 0; for (int i = 0; i < n; i++) { out += R.drv[i].out; vp += R.volta_pista_n(i); ps += R.drv[i].passes; tr += R.place[i] != g0[i]; if (!R.place[i]) tl = R.drv[i].fin; }
    std::printf("%s semente %s: terminaram %d de %d, fora %d, voltas a linha %d, muro %d, toques %d (max %.0f kN), passagens tentadas %d, posicoes trocadas %d, tempo do vencedor %.1f s\n", fin - out >= n - 3 ? "ok" : "FALHA", v[4], fin - out, n, out, vp, muro, R.touches, R.worst / 1000, ps, tr, tl - R.green); return 0;
}
