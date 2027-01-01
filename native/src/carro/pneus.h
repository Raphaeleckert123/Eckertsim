// Barreira de pneus: pilhas com fita em volta, presas uma na outra, na frente do muro. A fileira amarrada cede junta e segura os pneus: so a batida forte arrebenta a fita, e mesmo ai
// metade dos pneus fica pendurada nela. Sem fita, espalha.
// Pneu de rua usado de 8,5 kg, quatro por pilha (E). Rigidez, atrito e resistencia da cinta tambem sao estimativas (E).
// GUIA DE LEITURA -- Barreira (pilhas de pneus na frente do muro; nao e o pneu do carro)
// Simula: fileiras amarradas que cedem juntas, cinta que arrebenta na batida forte, pilha que desmonta em 4 pneus
//   soltos que rolam, param no asfalto e empurram quem encosta. Nao simula muro deformavel continuo nem o pneu do carro.
// Entradas: Track (onde ha barreira, muros), carros (pos/vel) e dt (s). Saidas: forca/torque somados em
//   car->push (N) e car->twist (Nm), car->hit (0 a 1), pilhas/pneus soltos, perigo() e vp/vs (versoes p/ o desenho).
// Parametros: PASSO/RAIO/ALT/FUNDO em m, MP/MS em kg (pilha de 4 e pneu solto), MAXS = teto de pneus soltos;
//   rigidez/amortecimento ficam em bate/mola/anda e o limiar de desmontar, em bate/desmonta. Tudo (E).
// Onde mexer: montagem em monta (filas e reforco), contato carro-pilha em bate, cinta/muro em anda, pneu solto em rola/toca.
// Teto: contato no plano do chao com caixa aproximada do carro; so olha pilhas das zonas de 20 m perto do carro.
#pragma once
#include <algorithm>
#include <vector>
#include "car.h"
struct Pilha { V3 casa, pos, vel; double s = 0, lat = 0, hint = -1; V3 fora; float quieta = 0; bool cinta = false, ativa = false, inteira = true, mexida = false; int viz[3] = {-1, -1, -1}; int fila = 0; };      // cinta: presa na proxima; fora: rumo do muro
struct PneuSolto { V3 pos, vel, eixo{0, 0, 1}; double hint = -1, s = 0, lat = 0, giro = 0, rola = 0, livre = 0; bool parado = false; V3 ancora; double corda = 0; };      // corda: folga (m) do pneu que ficou preso na fita arrebentada
class Barreira {
public:
    static constexpr double PASSO = .64, RAIO = .31, FUNDO = Track::PNEU_FUNDO, MP = 34, MS = 8.5, ALT = .84; static constexpr int MAXS = 320;
    std::vector<Pilha> p; std::vector<PneuSolto> solto; int arrebentou = 0; bool anticorte = false; long vp = 0, vs = 0;      // vp, vs: sobem quando muda algo nas pilhas ou nos pneus soltos; o desenho so refaz o que mudou
    void monta(const Track &t) {
        p.clear(); solto.clear(); arrebentou = 0; const double L = t.length();
        for (int lado = 0; lado < 2; lado++) for (int fila = 0; fila < 4; fila++) { double s = 0,      /* fila 0 encostada no muro; as outras tres, so onde a barreira e reforcada, na frente dela */
                u = 0; bool antes = false; V3 q0;
            while (s < L) {
                if (!(t.pneus(s) & (1 << lado)) || (fila && !(t.pneus(s) & (4 << lado)))) { antes = false; s += .5; continue; }
                double dr, dl, h = s; const V3 c = t.at(s, 0); const TrackPoint q = t.query(c.x, c.y, h); t.walls(s, dr, dl); const double face = lado ? q.inner + dl + .3 : q.outer - dr - .3, l = face + (lado ? RAIO - fila * PASSO : fila * PASSO - RAIO); V3 x = t.at(s, l);
                if (antes) { u = len(x - q0); if (u < PASSO) { s += std::max(.01, (PASSO - u) * .9); continue; } p.back().cinta = u < PASSO * 1.25; }
                Pilha a; a.casa = a.pos = x; a.s = s; a.lat = l; a.hint = s; const V3 e{-q.dir.y, q.dir.x, 0}; a.fora = lado ? e : e * -1; a.fila = fila; p.push_back(a); q0 = x; antes = true; s += PASSO * .8;
            }
        }
        if (anticorte) for (int k = 0; k < std::min(48, (int)t.box["anti"]); k++) {      // opcional: fardos soltos por dentro da curva, atras da zebra, para quem corta (.box: anti N, antK_s, _lado, _pos da borda, _n pilhas); amarrados entre si, sem muro atras
            const std::string q = "ant" + std::to_string(k) + "_"; const auto le = [&](const char *c) { return t.box[(q + c).c_str()]; }; double s = le("s"); const double sg = le("lado") > 0 ? 1 : -1; const int n = std::clamp((int)le("n"), 1, 12);
            for (int i = 0; i < n; i++) { const V3 c = t.at(s, 0); double h = s; const TrackPoint g = t.query(c.x, c.y, h); const double l = sg > 0 ? g.inner + le("pos") : g.outer - le("pos"); Pilha a; a.casa = a.pos = t.at(s, l); a.s = std::fmod(s + L, L); a.lat = l; a.hint = s; a.fora = V3{-g.dir.y, g.dir.x, 0} * sg; a.cinta = i + 1 < n; p.push_back(a); double ds = PASSO; for (int r = 0; r < 4; r++) { const double u = len(t.at(s + ds, l) - a.casa); if (u > .05) ds *= PASSO / u; } s += std::clamp(ds, .1, 4.); }
        }
        zonas(L); vp++; vs++; ativas_ = false;
        for (size_t i = 0; i < p.size(); i++) { const int z = (int)(p[i].s / 20), nz = (int)zona_.size(); int n = 0; std::vector<std::pair<double, int>> o;      // encosto entre fileiras: as tres pilhas mais perto da fileira ao lado
            for (int k = z - 1; k <= z + 1; k++) for (int j : zona_[(k + nz) % nz]) if (std::abs(p[j].fila - p[i].fila) == 1) { const double u = len(p[j].casa - p[i].casa); if (u < PASSO * 1.6) o.push_back({u, j}); }
            std::sort(o.begin(), o.end()); for (auto &q : o) if (n < 3) p[i].viz[n++] = q.second; }
    }
    void refaz() { vp++; vs++; ativas_ = false; for (auto &a : p) { a.pos = a.casa; a.vel = {}; a.ativa = a.mexida = false; a.inteira = true; } solto.clear(); for (size_t i = 0; i + 1 < p.size(); i++) p[i].cinta = len(p[i + 1].casa - p[i].casa) < PASSO * 1.25; areas(); }
    // Pneus parados no asfalto (perigo) ; -1 = nenhum
    int perigo(int *quantos = nullptr) const { int k = -1, n = 0; for (size_t i = 0; i < solto.size(); i++) if (solto[i].parado && na_[i]) { k = (int)i; n++; } if (quantos) *quantos = n; return k; }
    void passo(const Track &t, const std::vector<Car *> &car, double dt) {      // soma as forcas em car->push e car->twist
        if (p.empty()) return;
        for (Car *c : car) {
            const int z = (int)(c->s / 20), nz = (int)zona_.size(); if (z < 0 || z >= nz) continue; M3 R; bool perto = false;
            for (int k = z - 1; k <= z + 1; k++) { const int q = (k + nz) % nz; if (!area_[q].alcanca(c->pos)) continue; if (!perto) { R = c->q.m(); perto = true; } for (int i : zona_[q]) bate(*c, R, i, dt); }      // so olha as pilhas de um trecho quando o carro chega perto delas
        }
        if (ativas_) { vp++; ativas_ = false; for (size_t i = 0; i < p.size(); i++) if (p[i].ativa) { anda(i, dt); ativas_ |= p[i].ativa; } }
        for (auto &a : solto) if (!a.parado) { vs++; rola(t, a, dt); }
        na_.assign(solto.size(), 0);
        for (size_t i = 0; i < solto.size(); i++) { auto &a = solto[i]; if (a.parado) { double h = a.hint; const TrackPoint q = t.query(a.pos.x, a.pos.y, h); a.s = q.s; a.lat = q.lat; na_[i] = q.lat > q.outer - .4 && q.lat < q.inner + .4; } for (Car *c : car) toca(*c, a, dt); }
    }
private:
    struct Area { double x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9; void poe(const V3 &v) { x0 = std::min(x0, v.x); x1 = std::max(x1, v.x); y0 = std::min(y0, v.y); y1 = std::max(y1, v.y); } bool alcanca(const V3 &v) const { return v.x > x0 - 4.7 && v.x < x1 + 4.7 && v.y > y0 - 4.7 && v.y < y1 + 4.7; } };      // retangulo que contem as pilhas do trecho; so cresce quando uma sai do lugar
    std::vector<Area> area_; std::vector<int> dona_; bool ativas_ = false; void areas() { area_.assign(zona_.size(), Area()); dona_.assign(p.size(), 0); for (size_t z = 0; z < zona_.size(); z++) for (int i : zona_[z]) { area_[z].poe(p[i].pos); dona_[i] = (int)z; } }
    std::vector<std::vector<int>> zona_; std::vector<char> na_; unsigned r_ = 9917; double rnd() { r_ ^= r_ << 13; r_ ^= r_ >> 17; r_ ^= r_ << 5; return r_ * 4.656612873e-10 - 1; }
    void zonas(double L) { zona_.assign((size_t)(L / 20) + 1, {}); for (size_t i = 0; i < p.size(); i++) zona_[std::min(zona_.size() - 1, (size_t)(p[i].s / 20))].push_back((int)i); areas(); }
    // Distancia do circulo ate a caixa do carro, no plano; devolve a normal (do carro para o pneu) e o ponto no carro
    static double caixa(const Car &c, const M3 &R, const V3 &x, double raio, V3 &n, V3 &r) {
        const V3 fr = std::fabs(R.x.z) < .9 ? unit(V3{R.x.x, R.x.y, 0}) : V3{1, 0, 0}, es{-fr.y, fr.x, 0}, dx = x - c.pos; const V3 q{dot(dx, fr), dot(dx, es), 0}; auto W = [&](const V3 &a) { return fr * a.x + es * a.y; };      // sempre no plano do chao: com o carro inclinado a pilha nao pode segura-lo em pe
        const Silhueta &sl = *c.c.sil; const double hf = sl.frente, ht = sl.tras, hy = std::max(.55, sl.meia * std::fabs(R.z.z)); const double zc = std::clamp(x.z + .42 - c.pos.z, -.12, .12); const V3 k{std::clamp(q.x, -ht, hf), std::clamp(q.y, -hy, hy), 0}; V3 d{q.x - k.x, q.y - k.y, 0}; double m = len(d);
        if (m > 1e-6) { n = W(d * (1 / m)); r = R.t(W(k) + V3{0, 0, zc}); return raio - m; }
        const double ex = std::min(hf - q.x, q.x + ht), ey = hy - std::fabs(q.y); const bool px = ex < ey; n = W(px ? V3{hf - q.x < q.x + ht ? 1. : -1., 0, 0} : V3{0, q.y > 0 ? 1. : -1., 0}); r = R.t(W(q) + V3{0, 0, zc}); return raio + std::min(ex, ey);
    }
    void bate(Car &c, const M3 &R, int i, double dt) {
        Pilha &a = p[i]; if (!a.inteira || std::fabs(a.pos.x - c.pos.x) + std::fabs(a.pos.y - c.pos.y) > 4.6 || std::fabs(a.pos.z - c.pos.z) > 1.6) return;
        V3 n, r; const double d = caixa(c, R, a.pos, RAIO, n, r); if (d <= 0) return; n.z = 0; const V3 vr = c.vel + R * cross(c.omg, r) - a.vel; const double vn = dot(vr, n), fn = std::clamp(5.5e4 * d + 1.4e3 * vn, 0., 6e4); V3 vt = vr - n * vn; vt.z = 0;
        const V3 F = n * fn + vt * (std::min(1., .55 * fn / (400 * std::max(.1, len(vt)))) * 400); a.vel += F * (dt / MP); a.vel.z = 0; a.ativa = a.mexida = true; ativas_ = true; a.quieta = 0; const V3 G_ = F * -1; c.push += G_; c.twist += cross(r, R.t(G_)); c.hit = std::max(c.hit, std::min(1., std::fabs(vn) / 18));
        if (vn > 3) c.bate(r.x, r.y, vn * .30);                      // borracha: amassa bem menos que o muro
        const bool preso = a.cinta || (i && p[i - 1].cinta); if (dot(a.pos - a.casa, a.fora) > (preso ? .30 : .20) + .06 * rnd() && len(c.vel) > (preso ? 17 : 11)) desmonta(i, c.vel, n);      // primeiro cede, depois arrebenta
    }
    void desmonta(size_t i, const V3 &vc, const V3 &n) {          // a pilha vira quatro pneus
        Pilha &a = p[i]; if (!a.inteira) return; vp++; vs++; const bool preso = a.cinta || (i && p[i - 1].cinta); const double solta = preso ? .5 : 1; a.inteira = false; a.mexida = true; a.ativa = false; a.cinta = false; if (i) p[i - 1].cinta = false; arrebentou++;
        const double v = std::min(24., len(vc)); const V3 d = unit(V3{vc.x, vc.y, 0}), tg = unit(d - a.fora * (1.5 * std::max(0., dot(d, a.fora))) + V3{.35 * rnd(), .35 * rnd(), 0});
        for (int k = 0; k < 4; k++) { if ((int)solto.size() >= MAXS) solto.erase(solto.begin()); PneuSolto s; s.pos = a.pos + V3{.1 * rnd(), .1 * rnd(), .11 + .21 * k}; s.vel = tg * (solta * v * (.35 + .30 * std::fabs(rnd()))) + V3{2 * rnd(), 2 * rnd(), 1.5 + solta * (.10 + .10 * k) * v * std::fabs(rnd())}; if (preso && k < 2) { s.ancora = a.casa; s.corda = 1.3 + .7 * std::fabs(rnd()); } s.hint = a.s; s.livre = .18; const bool pe = rnd() > .1; s.eixo = pe ? unit(V3{-s.vel.y, s.vel.x, .15 * rnd()}) : V3{0, 0, 1}; s.rola = pe ? 3.5 + 2.5 * rnd() : 0; solto.push_back(s); }
        (void)n;
    }
    void mola(Pilha &a, Pilha &b, bool &cinta, double dt) {
        V3 d = b.pos - a.pos; d.z = 0; const double m = std::max(1e-6, len(d)), x = m - std::max(PASSO, len(b.casa - a.casa) < PASSO * 1.25 ? len(b.casa - a.casa) : 0.); const V3 e = d * (1 / m); const double v = dot(b.vel - a.vel, e); double f = 0; if (x < 0) f = 4.5e4 * x + 350 * v; else if (cinta) f = 4.2e4 * x + 450 * v; if (cinta && x > .38) { cinta = false; }
        const V3 F = e * f; a.vel += F * (dt / MP); b.vel += F * (-dt / MP); if (std::fabs(f) > (a.ativa && b.ativa ? 260 : 900)) { ativas_ = true; if (!b.ativa) { b.ativa = b.mexida = true; } if (!a.ativa) { a.ativa = a.mexida = true; } a.quieta = b.quieta = 0; }
    }
    void anda(size_t i, double dt) {
        Pilha &a = p[i]; if (!a.inteira) { a.ativa = false; return; } const double lig = PASSO * 1.6;
        if (i + 1 < p.size() && p[i + 1].inteira && (a.cinta || len(p[i + 1].pos - a.pos) < lig)) mola(a, p[i + 1], a.cinta, dt);
        if (i && p[i - 1].inteira && !p[i - 1].ativa && (p[i - 1].cinta || len(p[i - 1].pos - a.pos) < lig)) mola(p[i - 1], a, p[i - 1].cinta, dt);
        for (int j : a.viz) if (j >= 0 && p[j].inteira && !(p[j].ativa && j < (int)i)) { bool nao = false; mola(a, p[j], nao, dt); }
        const double v = len(a.vel), f = std::min(v, .75 * 9.81 * dt); if (v > 1e-9) a.vel += a.vel * (-f / v);
        const double e = dot(a.pos - a.casa, a.fora) - (FUNDO - 2 * RAIO); if (e > 0) a.vel += a.fora * ((-9e4 * e - 900 * dot(a.vel, a.fora)) * dt / MP);      // encosta no muro de tras
        a.vel.z = 0; a.pos += a.vel * dt; area_[dona_[i]].poe(a.pos); a.quieta = v < .06 ? a.quieta + (float)dt : 0; if (a.quieta > .4) { a.ativa = false; a.vel = {}; }
    }
    void rola(const Track &t, PneuSolto &a, double dt) {
        a.livre -= dt; a.vel.z -= 9.81 * dt; a.pos += a.vel * dt; const TrackPoint q = t.query(a.pos.x, a.pos.y, a.hint); a.s = q.s; a.lat = q.lat; const double deitado = std::fabs(a.eixo.z), h = .105 * deitado + RAIO * std::sqrt(std::max(0., 1 - deitado * deitado)); double dr, dl; t.walls(q.s, dr, dl);
        const double wr = q.outer - dr - .3, wl = q.inner + dl + .3; const V3 e{-q.dir.y, q.dir.x, 0}; const double u = dot(a.vel, e); if ((q.lat < wr + .2 && u < 0) || (q.lat > wl - .2 && u > 0)) if (a.pos.z < q.z + 1.6) a.vel += e * (-1.45 * u);
        if (a.corda > 0) { V3 d = a.pos - a.ancora; d.z = 0; const double m = len(d); if (m > a.corda) { d = d * (1 / m); a.pos += d * (a.corda - m); const double w = dot(a.vel, d); if (w > 0) a.vel += d * (-1.2 * w); } }      // a fita segura
        const double alt = a.pos.z - q.z - h; V3 vh{a.vel.x, a.vel.y, 0}; const double v = len(vh); a.giro += v / RAIO * dt;
        if (alt < 0) { a.pos.z = q.z + h; const double w = dot(a.vel, q.n); if (w < 0) a.vel += q.n * (-w * (w < -1.2 ? 1.55 : 1.)); a.rola -= dt; const bool grama = t.grass(q.s, q.lat, q.outer, q.inner); const double at = (a.rola > 0 ? .5 + (grama ? 1.6 : 0) : 6.5) * dt, f = std::min(v, at); if (v > 1e-6) a.vel += vh * (-f / v); }
        if (a.rola > 0 && v > .8) { V3 ex = unit(V3{-vh.y, vh.x, 0}); if (dot(ex, a.eixo) < 0) ex = ex * -1; a.eixo = unit(a.eixo + ex * (4 * dt)); } else { const double sg = a.eixo.z < 0 ? -1 : 1; a.eixo = unit(a.eixo + V3{0, 0, sg} * (5 * dt)); if (v < .15 && std::fabs(a.eixo.z) > .985 && alt < .03) { a.eixo = {0, 0, sg}; a.vel = {}; a.parado = true; a.pos.z = q.z + .105; } }
    }
    void toca(Car &c, PneuSolto &a, double dt) {
        if (a.livre > 0 || std::fabs(a.pos.x - c.pos.x) + std::fabs(a.pos.y - c.pos.y) > 4 || a.pos.z - c.pos.z > .75) return; const M3 R = c.q.m(); V3 n, r; if (caixa(c, R, a.pos, RAIO, n, r) <= 0) return;
        const V3 vr = c.vel + R * cross(c.omg, r) - a.vel; const double vn = dot(vr, n); if (vn <= .2) return; const V3 J = n * (1.35 * vn * MS); a.vel += J * (1 / MS); a.vel.z += std::min(7., .16 * vn * (1 + .6 * rnd())); a.pos += n * .03; c.push += J * (-1 / dt); c.twist += cross(r, R.t(J * (-1 / dt)));
        a.parado = false; a.rola = rnd() > -.2 ? 2.5 + 2 * rnd() : 0; if (vn > 5) { c.bate(r.x, r.y, vn * .13); c.hit = std::max(c.hit, std::min(1., vn / 45)); }
    }
};
