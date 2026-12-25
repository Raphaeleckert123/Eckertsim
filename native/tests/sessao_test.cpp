// Treino e classificacao: todos saem da garagem, marcam tempo e voltam. Uso: sessao_test <trk> <mc40|road> <carros> <minutos> <tipo 1|2> [semente]
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include "../src/race.h"
int main(int a, char **v) {
    Track t; std::string e; if (!t.load(v[1], e)) { puts(e.c_str()); return 1; } Car me; me.c = !std::strcmp(v[2], "mc40") ? mc40_spec() : !std::strcmp(v[2], "road") ? road_spec() : CarSpec(); const int n = atoi(v[3]); Race R; R.tipo = atoi(v[5]); R.prazo = atof(v[4]) * 60; R.setup(t, &me, n, 0, a > 6 ? atoi(v[6]) : 1);
    std::vector<int> hist(8), saiu(n), voltou(n); double diz = 0; int maxb = 0; for (long k = 0; !R.over && R.clock < R.prazo + 400; k++) { R.step(t, nullptr); if (k % 10) continue; for (int i = 0; i < n; i++) { if (R.drv[i].box == 4 || !R.drv[i].box) saiu[i] = 1; if (R.drv[i].box == 5 && saiu[i] == 1) voltou[i]++, saiu[i] = 2; if (saiu[i] == 2 && R.drv[i].box == 4) saiu[i] = 1; }
        for (int i = 0; i < n; i++) { static std::vector<char> ja(64); if (!ja[i] && R.car[i]->avaria() > .3) { ja[i] = 1; std::printf("bate %d t %.0f box %d s %.0f lat %.1f v %.0f giros %d fin %.0f |", i, R.clock, R.drv[i].box, R.car[i]->s, R.car[i]->lat, R.car[i]->speed() * 3.6, R.drv[i].giros, R.drv[i].fin); for (int j = 0; j < n; j++) if (j != i && std::fabs(R.dist(R.car[i]->s, R.car[j]->s)) < 40 && R.car[j]->lat < 27) std::printf(" [%d box %d s %.0f lat %.1f v %.0f]", j, R.drv[j].box, R.car[j]->s, R.car[j]->lat, R.car[j]->speed() * 3.6); puts(""); } }
        if (std::getenv("DIZ") && R.clock >= diz) { diz += atof(std::getenv("DIZ")); std::printf("t %.0f:", R.clock); for (int i = 0; i < n; i++) std::printf(" %d%s:%d/%.0f/%.0f", i, R.drv[i].crash ? "X" : "", R.drv[i].box, R.car[i]->s, R.car[i]->lat); puts(""); } }
    int sai = 0, vol = 0, tempo = 0, bat = 0, fora = 0, den = 0; double mi = 1e9, ma = 0; for (int i = 0; i < n; i++) { sai += saiu[i] > 0; vol += voltou[i] > 0; const double m = R.drv[i].melhor; if (m > 0) { tempo++; mi = std::min(mi, m); ma = std::max(ma, m); } bat += R.car[i]->avaria() > .3; fora += R.drv[i].out; den += R.drv[i].box == 5; }
    std::printf("%s %s tipo %s, %d carros: sairam %d, voltaram a garagem %d, com tempo %d (%.2f a %.2f), batidos %d, fora %d, na garagem no fim %d, toques %d, acabou em %.0f s (prazo %.0f)\n", v[1], v[2], v[5], n, sai, vol, tempo, mi, ma, bat, fora, den, R.touches, R.clock, R.prazo); return 0;
}
