// Som dos V6 biturbo: cada explosao e gerada no tempo certo, para todos os carros, e ouvida de um ponto de captura.
// V6 de 90 graus com explosoes alternadas a 90 e 150 graus de virabrequim: a nota-base e a ordem 1,5 (300 Hz a 12000 rpm), nao a das explosoes (600 Hz).
// Conferido no espectro de gravacoes de publico: Indy 500 de 2024 e Long Beach 2014. Niveis de turbo, cambio e vento sao estimativas.
#pragma once
#include <algorithm>
#include <cmath>
#include <vector>
#include "car.h"

struct SoundCar { V3 pos, vel, fwd; double rpm = 0, thr = 0, gap = 9, def = 0, turb = 0, slip = 0; int gear = 1; };
enum Mic { MIC_COCKPIT, MIC_TCAM, MIC_REAR, MIC_TRACK };     // de onde se ve: cockpit, santantonio, atras do carro, beira da pista
// Os cinco microfones presos no carro. A bordo se ouve a mistura deles, como numa transmissao, ou um so.
enum CarMic { CM_HELMET, CM_HOOP, CM_EXHAUST, CM_GEARBOX, CM_WING, CM_N };     // capacete, santantonio (tomada de ar), escapamento, cambio, asa dianteira

class RaceSound {
    static constexpr double SR = 48000, PI2 = 6.283185307179586, C = 343;
    struct Band {                                            // passa-banda (pico 1)
        double b = 0, a1 = 0, a2 = 0, z1 = 0, z2 = 0;
        void set(double f, double q) { const double w = PI2 * std::min(f, 20000.) / SR, al = std::sin(w) / (2 * q), n = 1 + al; b = al / n; a1 = -2 * std::cos(w) / n; a2 = (1 - al) / n; }
        double run(double x) { const double y = b * x + z1; z1 = z2 - a1 * y; z2 = -b * x - a2 * y; return y; }
    };
    struct Low { double k = 1, y = 0; void set(double f) { k = 1 - std::exp(-PI2 * std::min(f, 20000.) / SR); } double run(double x) { return y += (x - y) * k; } };
    struct Voice {
        double ph = 0, rpm = 9000, thr = 0, gain = 0, pan = 0, dop = 1, x[2] = {}, s[2] = {}, hold[2] = {}, tilt[6] = {}, env = 0, cut = 0, turbo = 0, wt = 0, wg = 0, blow = 0, hp = 0, hx = 0, near_ = 0, clk = 0, ct = 0; int next = 0, gear = 0, boom = 0; bool on = false;
        Band f[6], sub[2]; Low lp, lp2, nl;
    };
    Band own_[2][6]; Low mlp_[CM_N][2], mlq_[CM_N][2], tyre_[2], wet_[2], wlo_[2]; double mw_[CM_N] = {}; float ml_[2048][2] = {}; int mi_ = 0; double slot_ = 0, duck_ = 0;
    std::vector<Voice> v_; unsigned r_ = 91; Low wl_, wh_, wm_, rum_, crowd1_, crowd2_, scr_; Band scb_; double wind_ = 0, gust_ = 0, scrub_ = 0, comp_ = .2, t_ = 0; int mic_ = -1;
    std::vector<float> dl_; int di_ = 0; double wall_ = 0, gap_ = 9; std::vector<float> rv_[6]; int ri_[6] = {}; double rs_[6] = {}, rvg_ = 0;
    double rnd() { r_ ^= r_ << 13; r_ ^= r_ >> 17; r_ ^= r_ << 5; return r_ * 4.656612873e-10 - 1; }
public:
    double level = 1.35; int solo = -1;                       // solo: -1 = mistura; 0 a 4 = um microfone so
    double user[CM_N] = {1, 1, 1, 1, 1};                      // volume de cada microfone na mistura
    void reset() { v_.clear(); mic_ = -1; }

    // cars[0] e o carro ouvido de dentro; mic: posicao, direita e velocidade de quem escuta. Escreve n quadros estereo.
    void render(const std::vector<SoundCar> &cars, int mic, V3 pos, V3 right, V3 vel, int n, float *out) {
        if (n <= 0) return;
        const bool cut = mic != mic_ || v_.size() != cars.size(); mic_ = mic; const bool inside = mic <= MIC_TCAM;
        if (v_.size() != cars.size()) { v_.assign(cars.size(), Voice()); for (auto &v : v_) { v.ph = .5 + .5 * rnd(); v.next = 0; while (v.next < 6 && FIRE[v.next] < v.ph) v.next++; for (double &t : v.tilt) t = .10 * rnd(); } }
        if (dl_.empty()) { dl_.assign(8192, 0); const int L[6] = {1687, 2053, 2389, 2861, 3301, 3709}; for (int i = 0; i < 6; i++) rv_[i].assign(L[i], 0); wl_.set(900); wet_[0].set(900); wet_[1].set(90); wlo_[0].set(3500); tyre_[0].set(420); tyre_[1].set(420); wh_.set(140); wm_.set(3500); rum_.set(90); crowd1_.set(900); crowd2_.set(250); scr_.set(3000); scb_.set(1100, 1.2); }
        std::vector<double> L(n, 0.), R(n, 0.), own(n, 0.), KL(n, 0.), KR(n, 0.); std::vector<std::pair<double, int>> order;
        for (int i = 0; i < (int)cars.size(); i++) { const V3 d = pos - cars[i].pos; order.push_back({std::sqrt(dot(d, d)), i}); }
        std::sort(order.begin(), order.end()); std::vector<char> play(cars.size(), 0); for (int k = 0; k < (int)order.size() && k < 16; k++) play[order[k].second] = 1; if (inside) play[0] = 1;
        for (int i = 0; i < (int)cars.size(); i++) if (play[i]) voice(i, cars[i], cars[i].pos, mic, pos, right, vel, n, cut, L, R, own, KL, KR); else v_[i].gain = 0;
        // Vento no capacete / no microfone, rajadas do ar sujo, pneus
        const SoundCar &m = cars[0]; const double sp = std::sqrt(dot(m.vel, m.vel)) / 100, wt = mic == MIC_COCKPIT ? .30 : mic == MIC_TCAM ? .42 : mic == MIC_REAR ? .13 : 0, k = 1 - std::exp(-1 / (.03 * SR)), kc = 1 - std::exp(-1 / (.25 * SR));
        const double slip = inside || mic == MIC_REAR ? std::clamp((m.slip - .85) * 1.5, 0., 1.) * std::min(1., sp * 3) * .20 : 0;
        const double duckk = std::exp(-1 / (.075 * SR)); const double refl = mic == MIC_TRACK ? .16 : mic == MIC_REAR ? .07 : .025, wg = mic == MIC_TRACK ? 0 : .55 / (1 + std::max(0., m.gap) / 1.6);
        for (int j = 0; j < n; j++) {
            t_ += 1 / SR; wind_ += (wt * sp * sp * (1 - 1.5 * m.def) - wind_) * k; gust_ += (rnd() * 60 - gust_) * .0009; scrub_ += (slip - scrub_) * k; rvg_ += (refl - rvg_) * k; wall_ += (wg - wall_) * k; gap_ += (std::clamp(m.gap, .3, 15.) - gap_) * k * .3;
            const double w0 = rnd(), a = wl_.run(w0), lo = rum_.run(a) * 5, hi = (wm_.run(w0) - a) * .35, g = std::clamp(1 + gust_ * (.25 + m.turb * 16), .15, 2.6), w = wind_ * (a * 1.2 + lo + hi) * g; double w2 = w * .85;
            if (inside) { const double u0 = rnd(), ua = wet_[0].run(u0); w2 = wind_ * (ua * 1.2 + (lo * .6 + wet_[1].run(ua) * 4) + (wlo_[0].run(u0) - ua) * .35) * g; }
            const double sc = scrub_ * scb_.run(rnd()) * 4;
            // Muro: o proprio som volta com atraso conforme a distancia
            dl_[di_] = (float)(own[j] + w * .6); const double dd = 2 * gap_ / C * SR + 40; int q = (int)dd; const double fr = dd - q, e = (dl_[(di_ - q) & 8191] * (1 - fr) + dl_[(di_ - q - 1) & 8191] * fr) * wall_; di_ = (di_ + 1) & 8191;
            double l = L[j] + w + sc + e * .35, r = R[j] + w2 + rnd() * wind_ * .05 + sc + e;          // o muro fica a direita
            // Reflexo da reta e arquibancada
            const double in = (L[j] + R[j]) * .5; double rl = 0, rr = 0;
            for (int c = 0; c < 6; c++) { auto &b = rv_[c]; const double y = b[ri_[c]]; rs_[c] += (y - rs_[c]) * .28; b[ri_[c]] = (float)(in + rs_[c] * .80); ri_[c] = (ri_[c] + 1) % (int)b.size(); (c & 1 ? rl : rr) += y; }
            l += rl * rvg_; r += rr * rvg_;
            if (mic == MIC_TRACK) { const double c1 = crowd1_.run(rnd()), c2 = crowd2_.run(c1), cr = (c1 - c2) * .035 * (1 + .3 * std::sin(t_ * 1.3)); l += cr; r += cr; }
            // Controle de nivel de transmissao: segura o pico e levanta o que esta longe
            const double e2 = std::max(std::fabs(l), std::fabs(r)); if (slot_ <= 0) comp_ += (e2 - comp_) * (e2 > comp_ ? k * 6 : kc); else slot_ -= 1 / SR; const double gg = .62 * std::pow(std::max(comp_, .035), -.62) * level * .62;
            const double du = 1 - .72 * duck_; duck_ *= duckk; if (duck_ < 1e-4) duck_ = 0; out[2 * j] = (float)std::tanh(l * gg * du + KL[j]); out[2 * j + 1] = (float)std::tanh(r * gg * du + KR[j]);      // a troca entra depois do controle de nivel: assim ele nao engole a pancada
        }
    }
private:
    static constexpr double FIRE[6] = {0, .125, 1 / 3., .125 + 1 / 3., 2 / 3., .125 + 2 / 3.};     // fracao de 720 graus; pares = bancada A, impares = B
    // Engrenamento do par de dentes retos: giro do eixo de entrada vezes dentes da marcha (E: 15 a 21 dentes)
    static double mesh(const Voice &v) { static const double Z[7] = {15, 13, 15, 17, 19, 20, 21}; return v.rpm / 60 * Z[std::clamp(v.gear, 0, 6)] * .82; }
    // Troca do cambio sequencial: o anel de engate bate seco (0 ms) e a caixa inteira da a pancada quando o torque volta (E)
    double knock(Voice &v, double nz) {
        v.ct += 1 / SR; const double q = v.ct, a = std::exp(-q / .006), r = q - .050, b = r > 0 ? std::exp(-r / .030) : 0, m = r > 0 ? std::exp(-r / .012) : 0; if (q > .3) v.clk = 0;
        return v.clk * (a * (.5 * std::sin(PI2 * 1450 * q) + .4 * std::sin(PI2 * 2630 * q) + .3 * std::sin(PI2 * 4100 * q) + .6 * nz) + b * (1.0 * std::sin(PI2 * 92 * r) + .5 * std::sin(PI2 * 205 * r)) + m * (.6 * std::sin(PI2 * 780 * r) + .5 * std::sin(PI2 * 1900 * r) + .8 * nz));
    }
    // O proprio carro, ouvido pelos cinco microfones presos nele.
    void board(Voice &v, const SoundCar &c, const double *y, double nz, double T, int j, int cam, std::vector<double> &L, std::vector<double> &R, std::vector<double> &own, std::vector<double> &KL, std::vector<double> &KR) {
        static const double MIX[2][CM_N] = {{1, .30, .26, .30, .30}, {.22, 1, .55, .24, .34}};             // cockpit e camera do santantonio
        static const double G[CM_N][6] = {{1.6, 1.45, .95, 1.15, .90, .40}, {1.0, 1.35, 1.25, 1.55, 1.20, .60}, {1.5, 1.7, 1.2, 1.35, 1.25, .95}, {1.5, .9, .5, .25, .12, .05}, {1.2, .8, .35, .15, .06, .03}};
        static const double X[CM_N] = {.42, .55, .22, .85, .70}, LP[CM_N] = {5600, 9000, 14000, 7000, 6500}, DRV[CM_N] = {1.5, 1.5, 2.6, 1.3, 1.2};     // X: quanto de uma bancada chega ao outro lado
        static const double WH[CM_N] = {.022, .012, .010, .16, .003}, TU[CM_N] = {.016, .060, .030, .020, .004}, KN[CM_N] = {.95, .80, .70, 1.5, .25}, BL[CM_N] = {.05, .16, .14, .04, 0};      // engrenagens, turbina, pancada da troca, alivio
        const double dop = 1; double band[2][6];
        if (j == 0) { for (int m = 0; m < CM_N; m++) for (int e = 0; e < 2; e++) mlp_[m][e].set(LP[m]), mlq_[m][e].set(LP[m] * 1.5); static const double F[6] = {185, 330, 640, 1150, 1900, 3400}, Q[6] = {1.1, 1.3, 1.5, 1.6, 1.6, 1.5}; for (int b = 0; b < 2; b++) for (int f = 0; f < 6; f++) own_[b][f].set(F[f] * (b ? 1.035 : 1), Q[f]); }     // os dois canos nao sao iguais
        for (int b = 0; b < 2; b++) { const double x = y[b] * (1 + nz * .55) + nz * .06 * T * v.rpm / 12000; for (int f = 0; f < 6; f++) band[b][f] = own_[b][f].run(x); }
        v.wt += PI2 * (2300 + 6200 * v.turbo) * dop / SR; if (v.wt > PI2) v.wt -= PI2; v.wg += PI2 * mesh(v) / SR; if (v.wg > 6 * PI2) v.wg -= 6 * PI2;
        const double sp = std::sqrt(dot(c.vel, c.vel)) / 100, load = .35 + .65 * T, wob = 1 + .25 * std::sin(v.wg / 6 * 1.0);
        const double wh = load * wob * v.rpm / 12000 * (std::sin(v.wg) + .45 * std::sin(2 * v.wg + .6) + .22 * std::sin(3 * v.wg + 1.1) + .30 * std::sin(v.wg * 5 / 6)), tu = v.turbo * v.turbo * (std::sin(v.wt) + .35 * std::sin(v.wt * 1.013) + .5 * nz), kn = v.clk > 0 ? knock(v, nz) : 0;
        double l = 0, r = 0;
        for (int m = 0; m < CM_N; m++) {
            const double goal = solo >= 0 ? (m == solo ? 1. : 0.) : MIX[cam == MIC_COCKPIT ? 0 : 1][m] * user[m]; mw_[m] += (goal - mw_[m]) * .0004; if (mw_[m] < .002) continue;
            double a = 0, b = 0; for (int f = 0; f < 6; f++) { a += G[m][f] * band[0][f]; b += G[m][f] * band[1][f]; }
            double ql = a + X[m] * b, qr = b + X[m] * a; ql = std::tanh(ql * DRV[m]) * .75; qr = std::tanh(qr * DRV[m]) * .75;
            const double k = WH[m] * wh, u = TU[m] * tu, bl = BL[m] * v.blow * nz; ql += k + u * .7 + bl; qr += k * .8 + u + bl * .6;
            if (m == CM_WING) for (int e = 0; e < 2; e++) { const double q0 = rnd(), rl = tyre_[e].run(q0); (e ? qr : ql) = (e ? qr : ql) * .5 + sp * sp * (rl * 1.6 + (q0 - rl) * .10) * (1 + .5 * c.slip); }      // vento e rolamento, um lado de cada vez
            ql = mlq_[m][0].run(mlp_[m][0].run(ql)); qr = mlq_[m][1].run(mlp_[m][1].run(qr)); l += ql * mw_[m]; r += qr * mw_[m];
            const double kk = kn * KN[m] * mw_[m]; KL[j] += kk * .52; KR[j] += kk * .48;
        }
        // Reflexos curtos dentro do carro (4,1 e 5,9 ms), cruzados: dao espaco sem parecer eco
        ml_[mi_][0] = (float)l; ml_[mi_][1] = (float)r; const double el = ml_[(mi_ - 197) & 2047][1], er = ml_[(mi_ - 283) & 2047][0]; mi_ = (mi_ + 1) & 2047; l += .28 * el; r += .28 * er;
        L[j] += l; R[j] += r; own[j] = (l + r) * .5;
    }
    void voice(int i, const SoundCar &c, V3 src, int mic, V3 pos, V3 right, V3 vel, int n, bool cut, std::vector<double> &L, std::vector<double> &R, std::vector<double> &own, std::vector<double> &KL, std::vector<double> &KR) {
        Voice &v = v_[i]; const bool me = i == 0, inside = mic <= MIC_TCAM, on_ = me && inside; const V3 d = src - pos; const double D = std::max(1.5, std::sqrt(dot(d, d))); const V3 u = d * (1 / D);
        // De fora: doppler, distancia, absorcao do ar e escape apontado para tras
        const double vr = dot(c.vel - vel, u), dop = on_ ? 1 : std::clamp(C / (C + vr), .6, 1.7), back = dot(c.fwd, u);            // back = 1: ouvinte atras do carro
        double g = on_ ? 1 : std::min(1.6, 9 / (D + 2)) * (.72 + .30 * back) * (inside ? .55 : 1.25), pan = on_ ? 0 : std::clamp(dot(u, right), -1., 1.) * .8;
        const double air = on_ ? (mic == MIC_COCKPIT ? 5200 : 8500) : (inside ? 2600 : 15000 / (1 + D / 70)) * (.72 + .28 * back);
        const bool fresh = cut || !v.on; v.on = true; if (fresh) { v.gain = g; v.pan = pan; v.dop = dop; v.rpm = c.rpm; v.thr = c.thr; }
        if (c.gear != v.gear) { if (v.gear && c.gear > v.gear) { v.cut = .052; v.boom = 4; } else if (v.gear) { v.blow = .6; v.cut = .030; v.boom = 3; } if (v.gear) { v.clk = c.gear > v.gear ? 1 : .8; v.ct = 0; if (me && mic != MIC_TRACK) { slot_ = .16; duck_ = 1; } } v.gear = c.gear; }
        static const double F[6] = {185, 330, 640, 1150, 1900, 3400}, Q[6] = {1.1, 1.3, 1.5, 1.6, 1.6, 1.5};
        static const double G[4][6] = {{1.6, 1.45, .85, 1.05, .80, .34}, {1.2, 1.35, 1.05, 1.45, 1.10, .55}, {1.4, 1.6, .88, .82, .66, .34}, {1.1, 1.5, .85, .90, .72, .36}};
        const double *gk = G[on_ ? mic : inside ? MIC_REAR : mic]; for (int b = 0; b < 6; b++) v.f[b].set(F[b] * dop, Q[b]);
        v.lp.set(air); v.lp2.set(air * 1.6); v.nl.set(5200); v.sub[0].set(95, .9); v.sub[1].set(95, .9);
        const double kp = 1 - std::exp(-1 / (.006 * SR)), kt = 1 - std::exp(-1 / (.18 * SR)), near = on_ ? 0 : std::pow(std::min(1., 6 / D), 1.4) * std::pow(std::sqrt(dot(c.vel, c.vel)) / 100, 2) * (inside ? .35 : .8);
        for (int j = 0; j < n; j++) {
            v.rpm += (std::max(c.rpm, 1200.) - v.rpm) * kp; const double th0 = v.thr; v.thr += (c.thr - v.thr) * kp; v.gain += (g - v.gain) * kp; v.pan += (pan - v.pan) * kp; v.dop += (dop - v.dop) * kp; v.near_ += (near - v.near_) * kp;
            if (th0 - v.thr > .0006) v.blow = std::min(.6, v.blow + .002); v.blow *= .99990; v.turbo += ((.35 + .65 * v.thr) * v.rpm / 12000 - v.turbo) * kt; if (v.cut > 0) v.cut -= 1 / SR;
            const double inc = v.rpm / 120 / SR * v.dop, idle = std::clamp((5200 - v.rpm) / 1200, 0., 1.) * (1 - std::min(1., v.thr * 4)), T = std::max(v.thr, .16 * idle), lvl = (v.cut > 0 ? .01 : .22 + .78 * T);
            for (int b = 0; b < 2; b++) { v.x[b] += v.hold[b]; v.hold[b] = 0; }
            v.ph += inc; if (v.ph >= 1) { v.ph -= 1; v.next = 0; }
            while (v.next < 6 && v.ph >= FIRE[v.next]) {
                const int b = v.next & 1; const double fr = std::min(1., (v.ph - FIRE[v.next]) / inc); double a = lvl * (1 + v.tilt[v.next] * (T > .5 ? 1 : 1.8)) * (1 + rnd() * (.05 + .20 * (1 - T) * (1 - .7 * idle))); if (T < .2 && v.rpm > 6500 && rnd() > .985) a += .9; if (v.boom > 0 && v.cut <= 0) { a += .55 * v.boom; v.boom--; }     // ao voltar a faisca queima a mistura acumulada: o estalo da troca    // estalo ao tirar o pe
                v.x[b] += a * fr; v.hold[b] += a * (1 - fr); v.next++;
            }
            // Pulso de escape (abafado pela turbina: mais fechado sem carga)
            const double kd = std::exp(-1 / ((.00042 + .0003 * (1 - T)) * SR) * v.dop); double y[2];
            for (int b = 0; b < 2; b++) { v.x[b] *= kd; v.s[b] += (v.x[b] - v.s[b]) * .32; y[b] = v.s[b]; }
            { const double g0 = v.sub[0].run(y[0]), g1 = v.sub[1].run(y[1]); y[0] += 1.6 * idle * g0; y[1] += 1.6 * idle * g1; } double ex = y[0] + .48 * y[1]; v.env += (ex - v.env) * .02; const double nz = v.nl.run(rnd()); ex += nz * (ex * .55 + .03 * T * v.rpm / 12000 * 4);
            if (on_) { board(v, c, y, nz, T, j, mic, L, R, own, KL, KR); continue; }
            const double h = ex - v.hx + .992 * v.hp; v.hx = ex; v.hp = h; double o = 0; for (int b = 0; b < 6; b++) o += gk[b] * v.f[b].run(h);
            o = std::tanh(o * 1.5) * .75;
            v.wt += PI2 * (2300 + 6200 * v.turbo) * v.dop / SR; if (v.wt > PI2) v.wt -= PI2; v.wg += PI2 * mesh(v) * v.dop / SR; if (v.wg > 6 * PI2) v.wg -= 6 * PI2;
            o += .010 * v.turbo * v.turbo * (std::sin(v.wt) + .5 * nz) + .016 * (.4 + .6 * T) * std::sin(v.wg) * v.rpm / 12000 + v.blow * nz * .09;
            if (v.clk > 0) { const double k = knock(v, nz) * (me ? .30 : .10); o += k; if (me && mic == MIC_REAR) { KL[j] += k * .5; KR[j] += k * .5; } }
            o += v.near_ * (nz * .55 + v.env * .1 * nz);                                        // ar e pneus de quem passa perto
            o = v.lp2.run(v.lp.run(o)); if (me && mic == MIC_REAR) { const double w = (y[0] - y[1]) * .22 * v.gain; L[j] += w; R[j] -= w; } const double s = o * v.gain; if (me) own[j] = o * std::min(1., v.gain);
            L[j] += s * std::sqrt(.5 * (1 - v.pan)) * 1.2; R[j] += s * std::sqrt(.5 * (1 + v.pan)) * 1.2;
        }
    }
};
