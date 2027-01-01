// Nota da largada e da disputa: uma corrida curta. largada_test <trk> <carro> <carros> <segundos depois da verde> <semente> [nome=valor ...]
#include <algorithm>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <deque>
#include <algorithm>
#include <array>
#include <atomic>
#include <bitset>
#include <chrono>
#include <cmath>
#include <cstddef>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <ctime>
#include <deque>
#include <filesystem>
#include <fstream>
#include <functional>
#include <initializer_list>
#include <map>
#include <memory>
#include <mutex>
#include <random>
#include <set>
#include <string>
#include <thread>
#include <type_traits>
#include <utility>
#include <vector>
#define private public      // so o teste: mede o tracado ideal por dentro, sem mexer na corrida
#include "race.h"
#undef private
#include "grade.h"
#include "../src/rede/sala.h"
int main(int a, char **v) {
    Track t; std::string e; const char *arq = nullptr; int camp = 0; std::vector<Cerebro::Amostra> novas; if (a < 6 || !t.load(v[1], e)) return 1; for (int k = 6; k < a; k++) {      // nome=valor vale para todos; B.nome=valor so para a metade do grid que testa o cerebro novo
        std::string nm = v[k]; const size_t ig = nm.find('='); if (ig == std::string::npos) return 1; const std::string va = nm.substr(ig + 1); nm = nm.substr(0, ig); const bool so = nm.rfind("B.", 0) == 0; if (so) nm = nm.substr(2); const double x = atof(va.c_str()); bool ok = true; static const char *RE[4] = {"rede", "reded", "redet", "redel"}, *KA[4] = {"k", "kd", "kt", "kl"}, *RU[4] = {"ruido", "ruidod", "ruidot", "ruidol"};
        if (nm == "dois") Cerebro::dois = (int)x; else if (nm == "camp") camp = (int)x; else if (nm == "grava") arq = std::strchr(v[k], '=') + 1; else { ok = false; for (int b = so; b < 2; b++) { for (int r = 0; r < 4; r++) { if (nm == KA[r]) Cerebro::k[b][r] = x, ok = true; if (nm == RU[r]) Cerebro::ruido[r] = x, ok = true; if (nm == RE[r]) { auto &w = Cerebro::w[b][r]; w.resize(Cerebro::NW); FILE *f = std::fopen(va.c_str(), "rb"); if (!f || std::fread(w.data(), 4, w.size(), f) != w.size()) { std::puts("rede ruim"); return 1; } std::fclose(f); ok = true; } } for (int z = 0; z < Manha::N; z++) if (nm == Manha::NOME[z]) Manha::v[b][z] = x, ok = true; } } if (!ok) { std::printf("nao conheco %s\n", v[k]); return 1; } }
    Car me; me.c = rede::modelo(v[2])->faz(); const int n = atoi(v[3]), sem = atoi(v[5]); const double dur = atof(v[4]), L = t.length(); t.emborracha(.5, 1); Clima c; c.comeca(Clima::LIMPO, 24, 2, 15, -30, true, 1000 + sem); t.faz_tempo(c); t.clima->dinamico = false;
    Race R; if (camp) { auto ids = rede::monta_grade(camp, t, n, {}); std::reverse(ids.begin(), ids.end()); R.camp = camp; R.inscritos = rede::inscreve(camp, ids); R.janelas = 0; me.c = rede::spec_prova(camp, ids[n - 1]); } R.laps = 30; R.setup(t, &me, n, n - 1, sem); R.laps = 30; R.rule = 0; R.sozinho = 0; if (arq) Cerebro::grava = &novas; struct Pend { Cerebro::Amostra a; std::vector<double> p, d; double f; }; std::deque<Pend> pend; std::vector<double> gr(n, 0); FILE *sai = arq ? std::fopen(arq, "wb") : nullptr;
    std::vector<int> p0(n), p1, ant(n); std::vector<double> ini(n), av(n, 0), lat0(n); std::vector<char> g(n, 0), fora(n, 0); std::vector<double> gaps; double anda = 0, ideal = 0, lado = 0, larg = 0, usa = 0, tusa = 0; int saidas = 0, fortes = 0, leves = 0, trocas = 0, tcurva = 0, toq = 0; int fb = 0, atacado = 0, segurou = 0; struct Ataque { int i, j; double t; }; std::vector<Ataque> atq; std::vector<double> ult_atq(n, -99);
    const bool causa = getenv("CAUSA") != nullptr; std::map<std::string, double> causas; double verde = -1, tl = 0, preso = 0, tazul = 0; int passou = 0, mexeu = 0, plenas = 0; std::vector<int> fq(n, 999); std::vector<double> vant(n, 0); double tcedo = 0, tpista = 0, longe = 0, tlonge = 0;      // cedo: segundos por minuto de carro freando em ponto de plena aceleracao; longe: metros entre o carro e o tracado ideal, sem ninguem ao lado
     std::vector<char> at(n * n, 0);
    auto plena = [&](int i) { const Car &o = *R.car[i]; const double v = o.speed(); for (double x : {.05, .2, .4, .6, .8}) if (.93 * R.ideal(i, o.s + v * x) < v + 4 * x) return false; return true; };      // ponto de plena aceleracao: sozinho, ali o pe estaria no fundo, seja reta ou curva
    for (int k = 0; k < 400000; k++) { R.step(t, nullptr); if (k % 20 == 0) t.tempo(.02); if (R.phase == Race::FORM) continue; if (verde < 0) { verde = R.clock; for (int i = 0; i < n; i++) p0[i] = ant[i] = R.place[i], ini[i] = R.progress(i); } const double T = R.clock - verde; if (T > dur) break; if (k % 20) continue;
        if (k % 200 == 0) {      // defesa: alguem a menos de meio segundo e embalado na reta; 10 s depois, ainda estou na frente dele?
            for (size_t q = 0; q < atq.size();) { const Ataque &z = atq[q]; if (T < z.t + 10) { q++; continue; } if (!R.drv[z.i].out && !R.drv[z.j].out) atacado++, segurou += R.progress(z.i) > R.progress(z.j); atq.erase(atq.begin() + q); }
            if (T > 15) for (int i = 0; i < n; i++) { if (T < ult_atq[i] + 12 || R.drv[i].out || R.curva_em(R.car[i]->s) > 1 / 400.) continue; const Car &c = *R.car[i]; for (int j = 0; j < n; j++) if (j != i && !R.drv[j].out) { const double x = R.dist(R.car[j]->s, c.s); if (x > 4.5 && x < 4.5 + .45 * c.speed() && R.car[j]->speed() > c.speed() - .5 && R.place[j] > R.place[i]) { atq.push_back({i, j, T}); ult_atq[i] = T; break; } } } }
        if (camp && T > 25) for (int i = 0; i < n; i++) { if (R.drv[i].out) continue; if (R.drv[i].azul == 2) { bool par = false; for (int j = 0; j < n; j++) par |= j != i && std::fabs(R.dist(R.car[i]->s, R.car[j]->s)) < 8; if (fq[i] != 999 && R.drv[i].faixa_q != fq[i] && !par) mexeu++; fq[i] = R.drv[i].faixa_q; tazul += .02; } else fq[i] = 999; for (int j = 0; j < n; j++) if (R.classe(i) < R.classe(j) && !R.drv[j].out) { const double x = R.dist(R.car[i]->s, R.car[j]->s); if (x > 0 && x < 8 + .5 * R.car[i]->speed()) { preso += .02; break; } } for (int j = 0; j < n; j++) if (R.classe(i) < R.classe(j)) { const double x = R.progress(i) - R.progress(j); char &q = at[i * n + j]; if (x < -6) q = 1; else if (x > 6 && q) { q = 0; passou++; plenas += plena(i); } } }
        for (auto &q : novas) { Pend z{q, {}, {}, gr[q.i]}; for (int i = 0; i < n; i++) z.p.push_back(R.progress(i)), z.d.push_back(R.car[i]->avaria()); pend.push_back(std::move(z)); } novas.clear();
        for (size_t qi = 0; qi < pend.size();) { if (R.clock <= pend[qi].a.t + (pend[qi].a.rede % 2 ? 10 : 7)) { qi++; continue; }      // premio: posicoes ganhas de quem estava perto, chao ganho, e a conta de quem bateu (em si ou no vizinho) ou saiu da pista
            const Pend &z = pend[qi]; const int i = z.a.i; double y = 0, m = 0; int w = 0; for (int j = 0; j < n; j++) if (j != i && std::fabs(z.p[i] - z.p[j]) < 40) { y += std::tanh((R.progress(i) - R.progress(j)) / 6) - std::tanh((z.p[i] - z.p[j]) / 6); m += R.progress(j) - z.p[j]; w++; if (std::fabs(z.p[i] - z.p[j]) < 15) y -= 2 * std::min(1., std::max(0., R.car[j]->avaria() - z.d[j])); }
            if (w) y += (R.progress(i) - z.p[i] - m / w) / 40; y -= 5 * std::min(1., std::max(0., R.car[i]->avaria() - z.d[i])) + 1.5 * std::min(1., gr[i] - z.f); const float r = (float)z.a.rede, yy = (float)y; if (sai) { std::fwrite(&r, 4, 1, sai); std::fwrite(&yy, 4, 1, sai); std::fwrite(z.a.x, 4, Cerebro::NX, sai); } pend.erase(pend.begin() + qi); }
        if (T > 20 && p1.empty()) p1 = R.place; if (R.touches > toq) { toq = R.touches; }
        for (int i = 0; i < n; i++) { const Car &o = *R.car[i]; if (R.drv[i].out) continue; const double d = o.avaria(); if (d > av[i] + .30) fortes++, fb += Cerebro::banco(i); else if (d > av[i] + .02) leves++; av[i] = std::max(av[i], d);
            const bool w = (o.wh[0].grass && o.wh[2].grass) || (o.wh[1].grass && o.wh[3].grass); gr[i] += w ? .02 : 0; if (w && !g[i]) saidas++; g[i] = w; if (R.place[i] < ant[i]) { trocas++; if (T < 20) tcurva++; } ant[i] = R.place[i];
            const double vi = std::max(8., R.ideal(i, o.s)); if (T > 3) { ideal += .02; anda += .02 * std::min(1.1, o.speed() / vi); } if (R.curva_em(o.s) > 1 / 250. && !w) { usa += std::max({o.wh[0].slip, o.wh[1].slip, o.wh[2].slip, o.wh[3].slip}) * .02; tusa += .02; }
            { const double v_ = o.speed(), cai = (vant[i] - v_) / .02; vant[i] = v_; if (T > 15 && !w && v_ > 15) { tpista += .02; if (causa && plena(i)) { const Driver &D = R.drv[i]; const Controls &U = D.u; const bool fr = U.brake > .03, al = !fr && U.throttle < .7; if (fr || al) { const double pl = R.plano(i, o.s + v_ * .06) * D.limit * R.abre_na_curva(i), co = R.colado(i); int fj = -1; double fx = 60; for (int j = 0; j < n; j++) if (j != i && !R.drv[j].out) { const double x = R.dist(o.s, R.car[j]->s); if (x > 0 && x < fx) fx = x, fj = j; } const double m = std::min({pl, D.vlim, co});
                const char *q = D.aseg < 50 && D.aseg < 1.5 * (m - v_) + 1 ? "segue" : m > v_ + 1 ? "outro" : m == D.vlim ? "vlim" : m == co ? "colado" : D.limit < .93 ? "limite baixo" : "faixa pede"; char z[120]; std::snprintf(z, sizeof z, "%s %-12s %s %s %s", fr ? "FREIA" : "alivia", q, D.faixa_q ? "fora da linha" : "na linha", R.reta_livre(i) ? "reta" : "-", fj < 0 ? "so" : std::fabs(R.car[fj]->lat - o.lat) > 2 ? "livre a frente" : v_ > R.car[fj]->speed() + 1 ? "mais rapido" : "mesmo ritmo"); causas[z] += .02; } } if (cai > 5 && plena(i)) tcedo += .02; bool ao = false; for (int j = 0; j < n; j++) ao |= j != i && !R.drv[j].out && std::fabs(R.dist(o.s, R.car[j]->s)) < 7; if (!ao) { longe += std::fabs(o.lat - R.ref(i).linha(Autopilot::wrap(o.s, L))) * .02; tlonge += .02; } } }
            double m = 1e9; for (int j = 0; j < n; j++) if (j != i && !R.drv[j].out) { const double x = R.dist(o.s, R.car[j]->s); if (x > 0) m = std::min(m, x); if (j < i && std::fabs(x) < 3 && std::fabs(o.lat - R.car[j]->lat) < 6 && o.speed() > 15) lado += .02; } if (T > 15 && m < 300 && k % 200 == 0) gaps.push_back(std::max(0., m - 4.3) / std::max(10., o.speed())); } }
    double gb = 0; int nb = 0; for (int i = 0; i < n; i++) if (Cerebro::banco(i)) gb += p0[i] - R.place[i], nb++; if (nb) gb /= nb;      // lugares ganhos por quem testa o cerebro novo
    int tcl = 0; for (auto &h : R.hits) tcl += camp && h.a < n && h.b < n && R.classe(h.a) != R.classe(h.b);
    std::sort(gaps.begin(), gaps.end()); double muda = 0; for (int i = 0; i < n; i++) muda += std::abs(R.place[i] - p0[i]); double lid = 1e18, ult = 0; for (int i = 0; i < n; i++) { lid = std::min(lid, -R.progress(i)); ult = std::max(ult, -R.progress(i)); } (void)L; (void)tl; (void)larg;
    if (causa) { std::vector<std::pair<double, std::string>> z; for (auto &q : causas) z.push_back({60 * q.second / std::max(1., tpista), q.first}); std::sort(z.rbegin(), z.rend()); for (size_t q = 0; q < z.size() && q < 22; q++) std::printf("  %.2f s/min %s\n", z[q].first, z[q].second.c_str()); }
    std::printf("ritmo %.4f pneu %.3f vao %.3f lado %.1f trocas %d largada %d mudou %.2f leves %d fortes %d saidas %d espalha %.0f preso %.1f passou %d plena %d toquecl %d mexeu %d azul %.0f ganha %.3f fortesb %d atacado %d segurou %d cedo %.3f longe %.3f\n", anda / ideal, usa / tusa, gaps.empty() ? 9 : gaps[gaps.size() / 2], lado, trocas, tcurva, muda / n, leves, fortes, saidas, ult - lid, preso, passou, plenas, tcl, mexeu, tazul, gb, fb, atacado, segurou, 60 * tcedo / std::max(1., tpista), longe / std::max(1., tlonge));
    if (sai) std::fclose(sai);
}
