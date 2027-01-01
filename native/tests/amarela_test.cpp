// Bandeira amarela com gente ligada: tem de limpar a pista e relargar. Uso: amarela_test pista.trk caso [segundos]
// caso 0: jogador roda e segue andando; 1: bot bate; 2: jogador fica parado na pista; 3: jogador atrasado, longe da fila; 4: outro carro bate com a fila pronta para relargar
#define private public
#include <cstdio>
#include <cstdlib>
#include <deque>
#include "race.h"
int main(int a, char **v) {
    Track t; std::string e; if (a < 3 || !t.load(v[1], e)) return 1; const int caso = std::atoi(v[2]), n = t.has_line() ? 20 : 33, nj = 3; const double dur = a > 3 ? std::atof(v[3]) : 700;
    auto spec = [&](Car &c) { if (t.has_line()) c.c = mc40_spec(); };
    Car sc; spec(sc); Race S; S.laps = 60; S.setup(t, &sc, n, 0, 2); S.rede(1, 0);
    struct J { Car me; Race R; int k; std::deque<Race::Bytes> sobe; }; std::vector<std::unique_ptr<J>> js;
    for (int j = 0; j < nj; j++) { js.push_back(std::make_unique<J>()); J &p = *js.back(); p.k = 4 + 6 * j; spec(p.me); p.R.laps = 60; p.R.setup(t, &p.me, n, p.k, 2); p.R.rede(2, p.k); S.humano(p.k, true); }
    if (std::getenv("SEMAQ")) { S.esquenta_pneu = false; for (auto &p : js) p->R.esquenta_pneu = false; }
    double t0 = -1, t1 = -1, limpo = -1; const int k = js[0]->k; int fase = -1; bool de_novo = false; int preso = -1;
    for (long i = 0; i < (long)(dur * 1000); i++) {
        const double T = i * .001; S.step(t, nullptr);
        if (i % 33 == 0) { const auto b = S.manda_todos(); for (auto &p : js) p->R.recebe_todos(b.data(), b.size(), .01); } if (i % 100 == 0) { const auto b = S.manda_prova(); for (auto &p : js) p->R.recebe_prova(b.data(), b.size()); }
        for (auto &p : js) { if (!p->R.entrei) continue;
            if (caso == 2 && p->k == k && t0 > 0 && T < t0 + 40) { p->me.reset(t, p->me.s, p->me.lat, 0); }                     // parado 40 s
            else if (caso == 3 && p->k == k && t0 > 0 && T < t0 + 25 && p->me.speed() > 12) p->me.vel = p->me.vel * .995;
            p->R.step(t, nullptr); if (i % 16 == 0) { const auto b = p->R.manda_estado(); S.recebe_estado(p->k, b.data(), b.size()); } }
        if (S.phase != fase) { fase = S.phase; std::printf("  %.1f s fase %d, incidente do carro %d\n", T, fase, S.inc_car_); }
        if (t0 < 0 && T > 45 && S.phase == Race::GREEN) { t0 = T; if (caso == 1) S.crash(7, 1); else { S.yellow(S.car[k]->s, S.car[k]->lat); S.inc_car_ = k; } }
        if (caso == 4 && !de_novo && S.phase == Race::YELLOW && S.step_y == 2) { de_novo = true; for (int q : S.queue) if (S.bot(q) && preso < 0 && S.place[q] > 4) preso = q; std::printf("  %.0f s carro %d quebra e para com a fila pronta: s %.0f\n", T, preso, S.car[preso]->s); }
        if (preso >= 0 && !S.drv[preso].out) { Car &c = *S.car[preso]; c.vel = c.vel * .997; if (c.speed() < 2) c.reset(t, c.s, c.lat, 0); }
        if (t0 > 0 && limpo < 0 && S.phase == Race::YELLOW && S.clear_) limpo = T; if (limpo > 0 && t1 < 0 && S.phase == Race::GREEN) { t1 = T; break; }
        if (std::getenv("EQUIPE") && T > std::atof(std::getenv("EQUIPE")) && i % 10000 == 0) { std::printf("  %.0f s inc %.0f lat %.1f carro %d:", T, S.inc_s, S.inc_lat, S.inc_car_); for (auto &w : S.crew) std::printf(" [modo %d s %.0f lat %.1f v %.0f espera %.0f]", w.mode, w.s, w.lat, w.v, w.wait); std::printf("\n   "); for (int q = 0; q < n; q++) if (S.car[q]->speed() < 6 || S.drv[q].crash) std::printf(" %d(s %.0f lat %.1f v %.0f crash %d parado %.0f%s)", q, S.car[q]->s, S.car[q]->lat, S.car[q]->speed(), S.drv[q].crash, S.drv[q].still, S.drv[q].out ? " fora" : ""); std::printf("\n"); std::fflush(stdout); }
        if (std::getenv("CARROS") && t0 > 0 && T > std::atof(std::getenv("CARROS")) && i % 20000 == 0) { std::printf("  %.0f s safety s %.0f v %.0f modo %d\n", T, S.crew[0].s, S.crew[0].v, S.crew[0].mode); for (size_t q = 0; q < S.queue.size(); q++) { const int c = S.queue[q]; std::printf("     %2d%s s %4.0f lat %5.1f v %3.0f volta %d parado %.0f avaria %.2f marcha %d alvo %.0f\n", c, S.bot(c) ? " " : "H", S.car[c]->s, S.car[c]->lat, S.car[c]->speed(), (int)S.drv[c].volta, S.drv[c].still, S.car[c]->avaria(), S.car[c]->gear, S.drv[c].vlim); } std::printf("     incidente s %.0f lat %.1f carro %d limpo %d enviado %d trabalho %.0f\n", S.inc_s, S.inc_lat, S.inc_car_, S.clear_, S.sent_, S.work_); for (auto &o : S.crew) if (&o != &S.crew[0] && o.mode) std::printf("     resgate tipo %d modo %d s %.0f lat %.1f v %.1f base %.0f via %d espera %.0f wait %.0f alvo %.1f\n", o.kind, o.mode, o.s, o.lat, o.v, o.home, o.via, o.espera, o.wait, o.alvo); std::string f; for (int c = 0; c < n; c++) if (std::find(S.queue.begin(), S.queue.end(), c) == S.queue.end()) f += " " + std::to_string(c) + (S.drv[c].out ? "(fora)" : S.drv[c].crash ? "(batido)" : S.drv[c].box >= 2 ? "(box)" : "(?)"); std::printf("     sem fila:%s\n", f.c_str()); }
        if (t0 > 0 && i % 60000 == 0) { int lon = 0; double mx = 0; for (size_t q = 1; q < S.queue.size(); q++) { const double x = S.dist(S.car[S.queue[q]]->s, S.car[S.queue[q - 1]]->s); if (x < 0 || x > 48) { lon++; if (std::getenv("VER")) std::printf("    carro %d atras do %d: %.0f m\n", S.queue[q], S.queue[q - 1], x); } mx = std::max(mx, x); } std::printf("  %.0f s passo %d limpo %d trabalho %.0f fila %d (fora do lugar %d, maior vao %.0f m) incidente s %.0f\n", T, S.step_y, S.clear_, S.work_, (int)S.queue.size(), lon, mx, S.inc_s); }
    }
    const bool ok = t1 > 0; std::printf("%s caso %d: amarela aos %.0f s, pista limpa em %.0f s, relargada em %.0f s\n", ok ? "ok  " : "FALHA", caso, t0, limpo - t0, t1 - t0); return !ok;
}
