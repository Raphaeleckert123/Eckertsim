// Destrocos: pedacos soltos nas batidas. Voam, quicam, escorregam, ficam no asfalto e estragam quem passa por cima. Massas, atrito e chances sao estimativas (E).
// GUIA DE LEITURA -- Destrocos (pedacos soltos das batidas)
// Simula: pecas rigidas simples que voam, quicam, escorregam, param no asfalto e machucam quem passa por cima.
// Nao simula: deformacao, rotacao com colisao real da forma, varredura continua (tunelamento e possivel) nem som/desenho.
// Entradas: bits Car.solta (o que soltou), pos/vel dos carros (m, m/s), Track e dt (s) em passo().
// Saidas: lista p de pecas (pos/vel/angulos), perigo() = indice da peca grande parada no asfalto (-1 nenhuma),
//   batidas/versao para quem desenha e chama amarela; efeito nos carros: asa, furo de pneu e novas lascas.
// Parametros: MAX = teto de pecas (a lasca mais antiga sai); livre = segundos sem machucar quem acabou de soltar;
//   tipos ASA_DIANT/PLACA/ASA_TRAS sao grandes, LASCA e miuda. Atrito, restituicao e chances de dano sao (E).
// Onde mexer: voo/quique/dano em passo, nascimento em colhe/nova, criterio de perigo em perigo().
// Teto: caixa aproximada do carro e numeros estimados; peca parada so vira perigo se for grande e estiver no asfalto.
#pragma once
#include <vector>
#include "car.h"
enum { ASA_DIANT, PLACA, ASA_TRAS, LASCA };      // meia asa dianteira, placa lateral, asa traseira, lasca de carbono

struct Peca { V3 pos, vel; double ang[3] = {}, w[3] = {}, livre = .6, hint = -1, s = 0, lat = 0, idade = 0; int tipo = LASCA; bool parada = false; };

class Destrocos {
public:
    static constexpr int MAX = 90; std::vector<Peca> p; int batidas = 0; long versao = 0;      // versao: sobe quando alguma peca anda, nasce ou some; batidas: carros atingidos por pedacos
    void limpa() { p.clear(); versao++; }
    // Pedaco grande parado no asfalto (o que chama a amarela); -1 = nenhum
    int perigo(const Track &t) const { for (size_t i = 0; i < p.size(); i++) if (p[i].tipo != LASCA && p[i].parada) { double h = p[i].s; const TrackPoint q = t.query(p[i].pos.x, p[i].pos.y, h); if (q.lat > q.outer && q.lat < q.inner) return (int)i; } return -1; }
    void passo(const Track &t, const std::vector<Car *> &car, double dt) {
        for (Car *c : car) if (c->solta) { colhe(*c); c->solta = 0; }
        std::vector<Peca> novas;
        for (auto &a : p) {
            a.idade += dt; a.livre -= dt;
            if (!a.parada) { versao++;
                a.vel.z -= 9.81 * dt; const double v = len(a.vel), k = a.tipo == LASCA ? .020 : .008; a.vel = a.vel * std::max(0., 1 - k * v * dt); a.pos += a.vel * dt; for (int i = 0; i < 3; i++) a.ang[i] += a.w[i] * dt;
                const TrackPoint q = t.query(a.pos.x, a.pos.y, a.hint); a.s = q.s; a.lat = q.lat; const V3 fora{q.dir.y, -q.dir.x, 0};
                if (q.lat < q.outer - .3 && a.pos.z < q.z + 1.0) { const double u = dot(a.vel, fora); if (u > 0) a.vel += fora * (-1.35 * u); }     // muro de fora
                if (a.pos.z < q.z + .03) {
                    a.pos.z = q.z + .03; const double u = dot(a.vel, q.n); if (u < 0) a.vel += q.n * (-1.3 * u); const V3 h = a.vel - q.n * dot(a.vel, q.n); const double m = len(h), f = std::min(m, 7. * dt); if (m > 1e-6) a.vel += h * (-f / m);
                    if (std::fabs(u) < .6) { for (int i = 0; i < 3; i++) a.w[i] *= std::max(0., 1 - 9 * dt); a.ang[0] += (std::round(a.ang[0] / 3.14159265) * 3.14159265 - a.ang[0]) * 8 * dt; a.ang[2] += (std::round(a.ang[2] / 3.14159265) * 3.14159265 - a.ang[2]) * 8 * dt; if (m < .3) { a.parada = true; a.vel = {}; } }
                }
            }
            if (a.livre > 0) continue;
            for (Car *c : car) {
                const V3 d = a.pos - c->pos; if (std::fabs(d.x) + std::fabs(d.y) > 5) continue; const V3 r = c->q.m().t(d); if (std::fabs(r.x) > 2.55 || std::fabs(r.y) > 1.0 || r.z > .7) continue;
                const double vr = len(a.vel - c->vel); if (vr < 8) continue; const double e = std::min(1.2, vr * vr / 8100); const int lado = r.y > 0 ? 0 : 1; batidas++;
                const bool grande = a.tipo != LASCA; c->asa[lado] = std::min(1., c->asa[lado] + (grande ? .35 : .03) * e * (.6 + .4 * std::fabs(rnd()))); if (.5 + .5 * rnd() < (grande ? .25 : std::fabs(r.y) > .6 ? .07 : .015) * e) c->furo[lado + (rnd() > 0 ? 2 : 0)] = true;      // (E) corta pneu
                if (grande) { c->solta |= 8; for (int k = 0; k < 3; k++) { Peca n = nova(LASCA, a.pos, c->vel * .6); novas.push_back(n); } if (a.tipo == ASA_DIANT) a.tipo = PLACA; }
                a.vel = c->vel * (.45 + .2 * rnd()) + V3{6 * rnd(), 6 * rnd(), 5 + 4 * rnd()}; a.pos.z += .1; for (double &w : a.w) w = 25 * rnd(); a.parada = false; a.livre = .35; break;
            }
        }
        for (auto &n : novas) poe(n);
    }
private:
    unsigned r_ = 77123; double rnd() { r_ ^= r_ << 13; r_ ^= r_ >> 17; r_ ^= r_ << 5; return r_ * 4.656612873e-10 - 1; }
    Peca nova(int tipo, V3 pos, V3 vel) { Peca a; a.tipo = tipo; a.pos = pos; a.vel = vel + V3{5 * rnd(), 5 * rnd(), 4 + 3 * rnd()}; for (int i = 0; i < 3; i++) { a.ang[i] = 3 * rnd(); a.w[i] = (tipo == LASCA ? 28 : 12) * rnd(); } return a; }
    void poe(const Peca &a) { if ((int)p.size() >= MAX) { size_t k = 0; for (size_t i = 0; i < p.size(); i++) if (p[i].tipo == LASCA) { k = i; break; } p.erase(p.begin() + k); } p.push_back(a); }
    void colhe(Car &c) {
        const M3 R = c.q.m(); auto solta = [&](int tipo, V3 r) { poe(nova(tipo, c.pos + R * r, c.vel * (.80 + .15 * rnd()))); };
        for (int k = 0; k < 2; k++) if (c.solta & (1u << k)) { const double y = k ? -.6 : .6; solta(ASA_DIANT, {2.2, y, -.05}); solta(PLACA, {2.2, y * 1.5, .05}); }
        if (c.solta & 4) { solta(ASA_TRAS, {-2.1, 0, .5}); solta(PLACA, {-2.1, .5, .5}); }
        for (int i = 0; i < ((c.solta & 8) ? 5 : 0); i++) solta(LASCA, {1.8 * rnd(), .9 * rnd(), .1});
    }
};
