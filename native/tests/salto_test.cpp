// Quem sai longe da pista passa perto de outro trecho dela e a posicao na volta muda de uma vez, sem salto nenhum: o fiscal nao pode tirar. Teleporte continua caindo. salto_test <trk>
#include <cstdio>
#include "race.h"
#include "fiscal.h"
int main(int n, char **a) {
    Track t; std::string e; if (n < 2 || !t.load(a[1], e)) return 9; const double L = t.length(), dt = 1 / 60., v = 20; auto dist = [&](double x, double y) { double d = y - x; return d > L / 2 ? d - L : d < -L / 2 ? d + L : d; };
    int velho = 0, novo = 0, caminhos = 0, pulos = 0;
    for (double s0 = 0; s0 < L; s0 += 60) for (double s1 = s0 + 300; s1 < s0 + L - 300; s1 += 60) {      // atravessa o miolo em linha reta, devagar, indo e voltando
        const V3 p0 = t.at(s0, 0), p1 = t.at(std::fmod(s1, L), 0); const V3 d = p1 - p0; const double c = len(d); if (c > 260) continue; caminhos++; const V3 u = d * (1 / c); Movimento A, B; A.comeca(mc40_spec(), false); B.comeca(mc40_spec(), false); double s = s0, T = 0; bool pa = false, pb = false; V3 q = p0;
        for (int k = 0; k < 4 * c / (v * dt); k++) { const double x = std::fmod(k * v * dt, 2 * c), y = x < c ? x : 2 * c - x; const V3 p = p0 + u * y, w = u * (x < c ? v : -v); double h = s; const double r = t.query(p.x, p.y, h).s, g = dist(s, r), m = len(p - q); if (g > 40) pulos++; s = r; q = p; T += dt; pa |= A.ve(T, w, g); pb |= B.ve(T, w, g, m); } velho += pa; novo += pb; }
    Movimento M; M.comeca(mc40_spec(), false); bool pego = false; for (int k = 0; k < 600; k++) { const bool tele = k % 60 == 59; pego |= M.ve(k * dt, V3{30, 0, 0}, tele ? 120 : .5, tele ? 120 : .5); }
    const bool ok = !novo && pego; std::printf("%s %s: %d travessias, %d mudancas de trecho; tirados antes %d, agora %d; teleporte %s\n", ok ? "ok" : "FALHA", a[1], caminhos, pulos, velho, novo, pego ? "pego" : "passou"); return !ok;
}
