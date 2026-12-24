// Onde ha asfalto por dentro da pista. Uso: faixa_test pista.trk s0 s1 passo
#include <cstdio>
#include <cstdlib>
#include "track.h"
int main(int n, char **v) { Track t; std::string e; if (n < 5 || !t.load(v[1], e)) return 1; for (double s = atof(v[2]); s < atof(v[3]); s += atof(v[4])) { const V3 p = t.at(s, 0); double h = s; const TrackPoint q = t.query(p.x, p.y, h); std::printf("s %.0f borda %.1f asfalto ", s, q.inner); bool a = false; for (double l = q.inner - 1; l < 45; l += .5) { const bool g = !t.grass(s, l, q.outer, q.inner); if (g != a) { std::printf(g ? "%.1f.." : "%.1f ", l); a = g; } } std::printf("\n"); } }
