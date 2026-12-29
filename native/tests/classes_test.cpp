// Prova com carros diferentes. Uso: classes_test <pasta/pista> <campeonato 1|2> [carros] [minutos] [semente] [lugar] [janelas]
#include <algorithm>
#include <cstdio>
#include <cstdlib>
#include "../src/grade.h"
int main(int a, char **v) {
    if (a < 3) return 2; Track t; std::string e; if (!t.load(std::string(v[1]) + ".trk", e)) { std::printf("%s\n", e.c_str()); return 1; } const int camp = atoi(v[2]), n = a > 3 ? atoi(v[3]) : 20; const double mi = a > 4 ? atof(v[4]) : 10; const unsigned sem = a > 5 ? atoi(v[5]) : 3; const int lug = a > 6 ? atoi(v[6]) : n / 2;
    const auto ok = rede::aceitos(camp); if (ok.empty()) return 1; const auto ids = rede::monta_grade(camp, t, n, {ok[0]}, lug); Race R; R.camp = camp; R.inscritos = rede::inscreve(camp, ids); R.tempo_prova = mi * 60; R.janelas = a > 7 ? atoi(v[7]) : 2; R.laps = 0; R.azar = 0;
    Car me; me.c = rede::spec_prova(camp, ok[0]); R.setup(t, &me, n, lug, sem); const double L = t.length(); const Campeonato &cp = *campeonato(camp); for (auto &id : ok) std::printf("%s: classe %s, volta prevista %.2f\n", id.c_str(), cp.classes[classe_de(camp, id)], rede::volta_prevista(t, rede::spec_prova(camp, id)));
    std::vector<std::vector<double>> tv(n); std::vector<double> t0(n, -1), am(1, 0); std::vector<int> vl(n, -99), pit(n, 0); std::vector<int> antes(n * n, 0); int troca = 0, mist = 0; double fim = -1; double fase = 0;
    for (int k = 0; R.clock < mi * 60 + 900 && (fim < 0 || R.clock < fim + 110); k++) {
        R.step(t, nullptr); if (R.over && fim < 0) fim = R.clock; am[0] += R.phase == Race::YELLOW ? .001 : 0; if (std::getenv("FASE") && R.phase != fase) { fase = R.phase; std::printf("t %.0f fase %d s %.0f lat %.1f\n", R.clock, (int)R.phase, R.inc_s, R.inc_lat); if (R.phase == Race::YELLOW) { for (int i = 0; i < n; i++) if (R.drv[i].crash || R.car[i]->speed() < 8) std::printf("   [%d %s s %.0f lat %.1f v %.0f crash %d box %d danos %.2f]\n", i, R.modelo_de(i).c_str(), R.car[i]->s, R.car[i]->lat, R.car[i]->speed(), R.drv[i].crash, R.drv[i].box, R.car[i]->avaria()); size_t h0 = R.hits.size() > 6 ? R.hits.size() - 6 : 0; for (size_t h = h0; h < R.hits.size(); h++) std::printf("   toque t %.1f s %.0f f %.0f %d %d\n", R.hits[h].t, R.hits[h].s, R.hits[h].f, R.hits[h].a, R.hits[h].b); } }
        if (k % 10) continue; for (int i = 0; i < n; i++) { if (R.drv[i].box >= 2) pit[i] = 1; const int q = (int)std::floor(R.progress(i) / L); if (q > vl[i]) { if (t0[i] > 0 && q >= 2 && !pit[i] && R.phase == Race::GREEN) tv[i].push_back(R.clock - t0[i]); t0[i] = R.clock; vl[i] = q; pit[i] = R.drv[i].box >= 2; } }
        if (k % 1000 == 0 && R.phase == Race::GREEN) for (int i = 0; i < n; i++) for (int j = 0; j < i; j++) { const double d = R.progress(i) - R.progress(j); const int s = d > 6 ? 1 : d < -6 ? -1 : 0; int &w = antes[i * n + j]; if (s && w && s != w) { troca++; mist += R.classe(i) != R.classe(j); } if (s) w = s; }
    }
    std::printf("%s, %d carros, %.0f min: amarela %.0f s, toques %d (pior %.0f N), ultrapassagens %d, entre classes %d\n", cp.curto, n, mi, am[0], R.touches, R.worst, troca, mist); std::vector<int> o(n); for (int i = 0; i < n; i++) o[R.place[i]] = i; int fora = 0;
    for (int i : o) { auto y = tv[i]; std::sort(y.begin(), y.end()); const Driver &d = R.drv[i]; const int c = R.classe(i); fora += d.out || d.crash; std::printf("%2d  #%-2d %-13s %-4s %dº  %3d voltas (-%d)  pontos %3d  melhor %.2f  tipica %.2f  paradas %d janelas %d pena %.0f%s\n", R.place[i] + 1, i, R.modelo_de(i).c_str(), c < 0 ? "conv" : cp.classes[c], R.lugar_classe(i) + 1, R.voltas_validas(i), d.jvoltas, R.pontos(i), y.empty() ? 0 : y[0], y.empty() ? 0 : y[y.size() / 2], d.paradas, d.jfeitas, d.pen, d.out ? " FORA" : d.crash ? " batido" : ""); }
    return fora > n / 4;
}
