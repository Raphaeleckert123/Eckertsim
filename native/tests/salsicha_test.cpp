// Salsicha do .box: altura no centro, nada fora dela, normal coerente com o relevo. Rodar: salsicha_test game/pistas/santacruz/santacruz.trk
#include "track.h"
#include <cstdio>
#include <cmath>
int main(int c, char **v) {
    Track t; std::string e; if (c < 2 || !t.load(v[1], e)) { std::printf("FALHA %s\n", e.c_str()); return 1; }
    const int n = (int)t.box["salsichas"]; int ruim = n < 1;
    for (int i = 0; i < n; i++) {
        auto k = [&](const char *q) { return t.box[("sal" + std::to_string(i) + "_" + q).c_str()]; };
        const double s = (k("ini") + k("fim")) / 2, sg = k("lado"); auto z = [&](double x, double so, TrackPoint *o = nullptr) { double h = so; const TrackPoint b = [&] { V3 p = t.at(so, 0); return t.query(p.x, p.y, h); }(); const V3 p = t.at(so, sg > 0 ? b.inner + x : b.outer - x); h = so; const TrackPoint q = t.query(p.x, p.y, h); if (o) *o = q; return q.z - p.z; };
        const double a = z(1.6, s), v0 = z(1.24, s), f = z(2.1, s), p = z(1.6, k("ini") - 1), m = z(.6, s); std::printf("salsicha %d: s %.0f centro %.3f vale %.3f bloco %.3f fora %.3f antes %.3f\n", i, s, a, v0, m, f, p);
        ruim |= a < .08 || a > .14 || std::fabs(f) > .01 || a - v0 < .05 || a - p < .05;
    }
    std::printf(ruim ? "FALHA salsicha\n" : "tudo certo\n"); return ruim;
}
