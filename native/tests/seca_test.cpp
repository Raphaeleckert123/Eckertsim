// Corrida mista que comeca no temporal, a chuva para e a pista seca. Mostra agua onde os carros passam e fora, pneus e quem abandona.
// Uso: seca_test pista.trk semente [min de temporal] [min no total] [regra 0/1]
#define private public
#include <cstdio>
#include <cstdlib>
#include "race.h"
#include "sala.h"
#include "grade.h"
int main(int a, char **v) {
    Track t; std::string e; if (a < 3 || !t.load(v[1], e)) return 1; const int sem = atoi(v[2]); const double T0 = (a > 3 ? atof(v[3]) : 3) * 60, fim = (a > 4 ? atof(v[4]) : 30) * 60; const int regra = a > 5 ? atoi(v[5]) : 0, n = 16;
    std::vector<std::string> ids; const char *M[] = {"sigma", "sigma_v8", "mrx", "aldee_spyder", "vettore", "mc40", "minelli_m3", "aldee118"}; for (int i = 0; i < n; i++) ids.push_back(M[i % 8]);
    t.emborracha(.5, 1); Clima c; c.comeca(Clima::TEMPORAL, 26, 3, 13.5, -28.8, true, 1000 + sem); t.faz_tempo(c); if (getenv("P")) std::sscanf(getenv("P"), "%lf,%lf,%d", &t.piso->varre, &t.piso->volta, &t.piso->longe); Clima &k = *t.clima; k.dinamico = false;
    Race r; r.camp = 0; for (auto &id : ids) r.inscritos.push_back(rede::inscreve(0, {id})[0]); Car eu; eu.c = r.inscritos[0].c; r.laps = 200; r.rule = r.full = regra; r.setup(t, &eu, n, 0, sem); for (Car *q : r.car) { q->tanque = q->c.tanque; q->pneus_novos(2, 55); }
    const double L = t.length(); std::vector<double> usa(Piso::N, 0), pesa(Piso::N, 0); std::vector<char> fora(n, 0), caiu(n, 0); double seco_trilho = -1, parou = -1; std::vector<double> troca(n, -1); std::string hist;
    for (long ms = 0; ms < fim * 1000; ms++) {
        const double T = ms * .001; if (T > T0 && ms % 250 == 0) { const double u = (T - T0) / 120; if (u >= 1) { k.tipo = Clima::PARCIAL; k.destino = -1; k.mistura = 1; } else { k.destino = Clima::PARCIAL; k.mistura = u; } }
        r.step(t, nullptr); t.tempo(.001); r.molha(t.agua); if (parou < 0 && T > T0 + 30 && k.chuva < .05) parou = T;
        if (ms % 20 == 0) for (int i = 0; i < n; i++) { const Car &q = *r.car[i]; if (r.drv[i].out || q.speed() < 12 || r.no_box(i)) continue; const int f = t.piso->celula(q.s); const double p = std::exp(-T / 1e9); usa[f] = usa[f] * .9 + q.lat * .1 * p; pesa[f] = pesa[f] * .9 + .1; }
        for (int i = 0; i < n; i++) { const Car &q = *r.car[i]; const Driver &d = r.drv[i]; if (d.crash == 2 && !caiu[i]) { caiu[i] = 1; char z[240]; std::snprintf(z, 240, "  %5.0f s  %-12s s %.0f lat %.1f avaria %.2f rodas %d%d%d%d voltas a pista %d, tombado %d, pneu %d\n", T, ids[i].c_str(), q.s, q.lat, q.avaria(), q.sem_roda[0], q.sem_roda[1], q.sem_roda[2], q.sem_roda[3], r.volta_pista_[i], q.q.m().z.z < .5, q.composto); std::printf("%s", z); std::fflush(stdout); } if (troca[i] < 0 && q.composto != 2) troca[i] = T; }
        if (ms % 120000 == 119999 || (seco_trilho < 0 && parou > 0 && ms % 5000 == 0)) { double tr = 0, fo = 0, li = 0; int m = 0, mo = 0; for (int f = 0; f < Piso::N; f++) if (pesa[f] > .3) { const double s = (f + .5) / Piso::N * L, y = usa[f] / pesa[f]; double la, vv; t.racing(s, la, vv); const auto A = [&](double l) { return (double)t.piso->le(t.piso->a, s, l); }; const double x = (A(y - .7) + A(y + .7)) / 2; tr += x; mo += x > .1; fo += A(y + (y > 0 ? -3.5 : 3.5)); li += (A(la - .7) + A(la + .7)) / 2; m++; }
            if (m) { tr /= m; fo /= m; li /= m; } if (seco_trilho < 0 && parou > 0 && tr < .05) seco_trilho = T; if (ms % 120000 == 119999) { for (int i : {1, 5, 9}) { const Driver &d = r.drv[i]; std::printf("      piloto %d: liso/sulco %.2f, trechos ruins %.0f%%, chuva que vem %.1f, box %d, crash %d, quer chuva %d\n", i, d.sulco > 0 ? d.liso / d.sulco : 0, d.pocas * 100, std::max(k.chuva_em(k.cx, k.cy, 90), k.chuva_em(k.cx, k.cy, 180)), d.box, d.crash, r.de_chuva(2, i)); } int sl = 0, ch = 0; double vm = 0; for (int i = 0; i < n; i++) if (!r.drv[i].out) { (r.car[i]->composto == 2 ? ch : sl)++; vm += r.car[i]->speed() / n; } std::printf("%4.0f s chuva %4.1f | onde passam %.2f, ao lado %.2f, linha seca %.2f, molhado %2d%% | media geral %.3f | slick %2d chuva %2d\n", T, k.chuva, tr, fo, li, m ? 100 * mo / m : 0, t.agua, sl, ch); std::fflush(stdout); } }
    }
    std::printf("semente %d: parou %.0f s, trilho seco %.0f s; trocas:", sem, parou, seco_trilho); for (double x : troca) std::printf(" %.0f", x); std::printf("\n%s", hist.c_str()); return 0;
}
