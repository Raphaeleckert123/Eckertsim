// Resgate numa pista mista: um robo bate, as equipes saem da base, atendem e voltam. resgate_test pista [s do acidente]
#define private public
#include <cstdio>
#include <cstdlib>
#include "race.h"
int main(int a, char **v) { Track t; std::string e; if (a < 2 || !t.load(v[1], e)) return 1; Car c; c.c = mc40_spec(); Race r; r.laps = 40; r.setup(t, &c, 14, 0, 3); const double alvo = a > 2 ? std::atof(v[2]) : 1500;
    auto posto = [&](const char *q) { int ruim = 0; std::printf("%s\n", q); for (auto &o : r.crew) { double h = o.s, dr, dl; const V3 p = t.at(o.s, 0); const TrackPoint k = t.query(p.x, p.y, h); t.walls(o.s, dr, dl); const double fora = std::max(k.outer - dr - o.lat, o.lat - k.inner - dl); const bool box = o.via || (t.box["resg_s"] > 0 && (o.agulha || std::fabs(o.lat - t.box["resg_lat"]) < 2)); const bool mal = o.mode || !(box || fora > -3); ruim += mal; std::printf("  %s s %.0f lat %.1f, %s%s\n", o.kind == 0 ? "safety car " : o.kind == 1 ? "caminhonete" : "ambulancia ", o.s, o.lat, box ? "no box, atras do muro" : fora > -3 ? "encostado no muro" : "EXPOSTO", o.mode ? ", FORA DA BASE" : ""); } return ruim; };
    int ruim = posto("no comeco"); bool bateu = false, amarela = false; double fim = 0, t0 = 0, cheg = 0;
    for (long k = 0; k < 700000 && !fim; k++) { r.step(t, nullptr); const double T = k * .001; if (!bateu && r.phase == Race::GREEN && T > 60 && std::fabs(r.dist(r.car[5]->s, alvo)) < 5) { r.crash(5, 1); bateu = true; t0 = T; } if (bateu) { if (r.phase == Race::YELLOW) amarela = true; if (!cheg) for (auto &o : r.crew) if (o.kind && o.mode == 1 && o.v < .5 && std::fabs(r.dist(o.s, r.inc_s)) < 60) cheg = T - t0; bool todos = true; for (auto &o : r.crew) todos &= !o.mode; if (amarela && r.phase == Race::GREEN && todos) fim = T - t0; } }
    ruim += posto("no fim"); std::printf("%s: chegaram em %.0f s, relargou e todos na base em %.0f s\n", ruim || !fim ? "RUIM" : "ok", cheg, fim); return ruim || !fim; }
