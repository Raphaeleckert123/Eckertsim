// Fiscal do servidor: nenhum carro honesto pode ser tirado, trapaca tem de cair. fiscal_test <trk> <mc40|road|ir18> carros semente aderencia potencia
#include <cstdio>
#include <cstdlib>
#include "race.h"
#include "fiscal.h"
int main(int a, char **v) {
    Track t; std::string e; if (a < 7 || !t.load(v[1], e)) return 9; const std::string m = v[2]; const CarSpec f = m == "mc40" ? mc40_spec() : m == "road" ? road_spec() : CarSpec(); const int n = atoi(v[3]); const double mu = atof(v[5]), po = atof(v[6]);
    Car eu; eu.c = f; eu.c.mu *= mu; eu.c.power *= po; eu.c.torque_max *= po; if (mu > 1) eu.c.uso = .95; Race R; R.laps = 9; R.setup(t, &eu, n, n / 2, atoi(v[4])); std::vector<Movimento> M(n); std::vector<double> s(n, 0), pego(n, 0); for (int i = 0; i < n; i++) { M[i].comeca(f, !t.has_line()); s[i] = R.car[i]->s; }
    for (int k = 0; k < 90000; k++) { R.step(t, nullptr); if (k % 16) continue; for (int i = 0; i < n; i++) if (!R.drv[i].out) { const Car &c = *R.car[i]; const double g = R.dist(s[i], c.s); s[i] = c.s; if (M[i].ve(R.clock, c.vel, g) && !pego[i]) { pego[i] = R.clock; std::printf("  carro %d em %.1f s, s %.0f: %s\n", i, R.clock, c.s, M[i].motivo().c_str()); } } }
    int np = 0; double pi = 0; for (int i = 0; i < n; i++) { np += pego[i] > 0; pi = std::max(pi, M[i].pior); } int bat = 0; for (auto &d : R.drv) bat += d.crash > 0;
    std::vector<double> x = ficha(f); auto pad = [](const char *, double d) { return d; }; auto tr = [](const char *k, double d) { return std::string(k) == "asa_t" ? 1.5 : d; }; CarSpec g = f; g.mu *= 1.01; CarSpec j = f; auto ac = [](const char *k, double d) { return std::string(k) == "mapa" ? .9 : std::string(k) == "asa_f" ? 1.1 : d; }; acerta(j, f, ac);
    const bool fi = confere_carro(x, f, pad).empty() && !confere_carro(ficha(g), f, pad).empty() && !confere_carro(x, f, tr).empty() && confere_carro(ficha(j), f, ac).empty() && !confere_carro(ficha(j), f, pad).empty();
    double rl = 0, ra = 0; for (int i = 1; i < n; i++) { rl = std::max(rl, M[i].rl); ra = std::max(ra, M[i].ra); } std::printf("  carro 0: curva %.2f, sobra %.2f | outros: curva %.2f, sobra %.2f\n", M[0].rl, M[0].ra, rl, ra);
    std::printf("%s %s aderencia %.2f potencia %.2f: tirados %d de %d (carro 0: %.1f s), pior nota %.1f, batidos %d, ficha %s\n", v[1], v[2], mu, po, np, n, pego[0], pi, bat, fi ? "ok" : "FALHA"); return !fi;
}
