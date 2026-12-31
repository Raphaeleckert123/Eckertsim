// Onde a agua para: pe da zebra interna nas curvas inclinadas e pe do muro na reta. Uso: poca_test pista.trk mm/h minutos [s0 s1]
#include <cstdio>
#include <cstdlib>
#include "pista/track.h"
int main(int a, char **v) {
    Track t; std::string e; if (a < 4 || !t.load(v[1], e)) { puts(e.c_str()); return 1; } Clima c; c.comeca(Clima::LIMPO, 20, 2, 14, -30, false, 7); t.faz_tempo(c); Piso &p = *t.piso; const double R = atof(v[2]); const int N = Piso::N, M = Piso::M; std::fill(p.a.begin(), p.a.end(), 0.f);
    for (int k = 0; k < atof(v[3]) * 60 / 2; k++) for (int i = 0; i < N; i++) { for (int j = 0; j < M; j++) p.a[i * M + j] += (float)(R / 3600 * 2); if (R > 3) for (auto &q : p.nasc) if (q.i == i) p.a[i * M + q.j] += (float)((R - 3) / 3600 * 2 * q.area); p.corre(i, 2); }
    double tot = 0, fundo = 0; int n = 0, np = 0; for (int i = 0; i < N * M; i++) if (!p.fora[i]) { n++; tot += p.a[i]; np += p.a[i] > 3; fundo = std::max(fundo, (double)p.a[i]); } printf("%.0f mm/h: media %.2f mm, com poca (>3 mm) %.1f%%, mais funda %.0f mm\n", R, tot / n, 100. * np / n, fundo);
    if (a > 5) for (double s = atof(v[4]); s <= atof(v[5]); s += (atof(v[5]) - atof(v[4])) / 7) { const V3 o = t.at(s, 0); double h = s; const TrackPoint q = t.query(o.x, o.y, h); const int i = p.celula(s); printf("s%5.0f dir|", s); for (int j = 0; j < M; j++) if (!p.fora[i * M + j]) printf("%.0f ", p.a[i * M + j]); puts("|esq"); }
}
