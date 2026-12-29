// Parada no box de cada modelo de carro, com pouco transito. Uso: parada_test <pasta/pista> <id do carro> [carros] [campeonato] [rastro do carro i]
#include <cstdio>
#include <cstdlib>
#include "../src/grade.h"
int main(int a, char **v) {
    Track t; std::string e; if (a < 3 || !t.load(std::string(v[1]) + ".trk", e)) return 2; const int n = a > 3 ? atoi(v[3]) : 1, camp = a > 4 ? atoi(v[4]) : 0, ras = a > 5 ? atoi(v[5]) : -1; if (!rede::modelo(v[2])) return 2;
    Race R; R.inscritos = rede::inscreve(camp, std::vector<std::string>(n, v[2])); Car me; me.c = R.inscritos[0].c; R.rule = 0; R.setup(t, &me, n, 0, 5); std::vector<int> v0(n, 0); double pior = 0, prox = 0; int feitas = 0;
    for (; R.clock < 330;) { R.step(t, nullptr); if (R.clock > 100 && R.clock < 100.002) for (int i = 0; i < n; i++) R.drv[i].box = 1; for (int i = 0; i < n; i++) { pior = std::max(pior, R.car[i]->avaria()); feitas = 0; for (auto &d : R.drv) feitas += d.paradas > 0; }
        if (ras >= 0 && R.clock > 100 && (R.drv[ras].box || R.clock > 140) && R.clock > prox || ras >= 0 && R.clock > 140 && R.clock > prox) { prox = R.clock + .25; const Car &c = *R.car[ras]; std::printf("%.1f box %d s %.0f lat %.1f v %.1f gas %.2f fr %.2f vol %.2f slip %.2f %.2f %.2f %.2f tb %.0f %.0f gr %d dano %.2f q %.3f\n", R.clock, R.drv[ras].box, c.s, c.lat, c.speed(), R.drv[ras].u.throttle, R.drv[ras].u.brake, c.steer, c.wh[0].slip, c.wh[1].slip, c.wh[2].slip, c.wh[3].slip, c.tb[0], c.tb[2], c.wh[0].grass + c.wh[1].grass + c.wh[2].grass + c.wh[3].grass, c.avaria(), c.quente_); } }
    int fora = 0; for (int i = 0; i < n; i++) fora += R.drv[i].out || R.drv[i].crash; std::printf("%s x%d: pararam %d, pior dano %.2f, toques %d, fora %d, voltas do 1o %.2f\n", v[2], n, feitas, pior, R.touches, fora, R.progress(0) / t.length()); return fora || pior > .3;
}
