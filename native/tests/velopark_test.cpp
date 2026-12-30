// Velopark sem robos: superficie, muros e troca pista/box do lado esquerdo. Uso: velopark_test game/pistas/velopark/velopark.trk
#include <cstdio>
#include "car.h"
static int ruim = 0; static void ve(bool ok, const char *q, double x) { std::printf("%s %s: %.4f\n", ok ? "ok   " : "FALHA", q, x); ruim += !ok; }
int main(int n, char **a) {
    Track t; std::string e; if (!t.load(n > 1 ? a[1] : "game/pistas/velopark/velopark.trk", e)) { puts(e.c_str()); return 1; } const double L = t.length(); std::printf("pista %.1f m, box %.1f m\n", L, t.via ? t.via->length() : 0.);
    double er = 0, mn = 1e9, deg = 0, zmin = 1e9, zmax = -1e9, fe = 0, ns = 0; V3 pn{0, 0, 1};
    for (double s = 0; s < L; s += .5) { double wr, wl; t.walls(s, wr, wl); const V3 c = t.at(s, 0); double h0 = s; const TrackPoint k = t.query(c.x, c.y, h0); zmin = std::min(zmin, c.z); zmax = std::max(zmax, c.z); mn = std::min({mn, wr, wl});
        for (double l : {k.outer + .5, 0., k.inner - .5}) { const V3 p = t.at(s, l), q = t.at(s + .5, l); double h = s, g = -1; const TrackPoint x = t.query(p.x, p.y, h), y = t.query(p.x, p.y, g); er = std::max({er, std::fabs(x.lat - l), std::fabs(x.z - p.z)}); deg = std::max(deg, std::fabs(q.z - p.z)); if (std::fabs(y.lat - l) > .05) fe++; if (t.grass(s, l, k.outer, k.inner)) fe++; }
        if (s > 0) ns = std::max(ns, len(k.n - pn)); pn = k.n; }
    ve(er < .002, "ida e volta s/lat", er); ve(mn > .25, "menor folga entre borda e muro (m)", mn); ve(deg < .05, "maior degrau em 0,5 m (m)", deg); ve(ns < .02, "salto da normal", ns); ve(fe == 0, "pontos com busca errada", fe); std::printf("desnivel %.1f m\n", zmax - zmin);
    const Track &v = *t.via; const Box &b = t.box; double dz = 0; int nd = 0; for (double s = 2; s < v.length() - 2; s += 1) if (s < b["p_bico0"] - 25 || s > b["p_bico1"] + 5) { const V3 p = v.at(s, 0); double h = -1; const TrackPoint k = t.query(p.x, p.y, h); if (k.lat > k.inner + 1 || k.lat < k.outer) continue; if (std::fabs(k.z - p.z) > .05) std::printf("  box %.0f, pista %.0f, lateral %.1f de %.1f: %.3f m\n", s, k.s, k.lat, k.inner, p.z - k.z); dz = std::max(dz, std::fabs(k.z - p.z)); nd++; } ve(dz < .06, "degrau entre pista e box (m)", dz);
    // carro levado pelo eixo do box, como faria quem joga: tem de trocar de superficie ao sair e ao voltar, uma vez cada
    Car c; c.reset(t, b["s_in"], 0, 0); int troca = 0, ant = 0; double s_ent = -1, s_vol = -1, bate = 0; for (double s = b["p_in"]; s < v.length() - 6; s += .02) { const V3 p = v.at(s, 0); double h = s; const TrackPoint k = v.query(p.x, p.y, h); c.pos.x = p.x; c.pos.y = p.y; c.pos.z = p.z + .35; c.vel = k.dir * 20; c.omg = V3{0, 0, 0}; const double an = std::atan2(k.dir.y, k.dir.x); c.q = Quat{std::cos(an / 2), 0, 0, std::sin(an / 2)}; c.step(t, Controls(), .0005); bate = std::max(bate, c.hit); if (c.via != ant) { troca++; (c.via ? s_ent : s_vol) = s; ant = c.via; } }
    std::printf("entrou no box em %.0f m (linha em %.0f) e voltou em %.0f m (linha em %.0f)\n", s_ent, b["p_sai"], s_vol, b["p_volta"]); ve(troca == 2, "trocas de superficie", troca); ve(bate < .01, "batida no caminho do box", bate);
    double rm = 1e9; for (int k = 0; k < (int)b["vagas"]; k++) { const V3 p = v.at(b.vaga(k), b["lat_vaga"]); double h = b.vaga(k); const TrackPoint q = v.query(p.x, p.y, h); rm = std::min(rm, q.inner - q.lat); } ve(rm > 1.2, "vaga dentro do patio (m de folga)", rm);
    std::puts(ruim ? "FALHOU" : "tudo certo"); return ruim;
}
