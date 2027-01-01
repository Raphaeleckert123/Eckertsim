// Som dos V6 biturbo: cada explosao e gerada no tempo certo, para todos os carros, e ouvida de um ponto de captura.
// V6 de 90 graus com explosoes alternadas a 90 e 150 graus de virabrequim: a nota-base e a ordem 1,5 (300 Hz a 12000 rpm), nao a das explosoes (600 Hz).
// Conferido no espectro de gravacoes de publico: Indy 500 de 2024 e Long Beach 2014. Niveis de turbo, cambio e vento sao estimativas.
#pragma once
#include "eco.h"
#include "mesa.h"
#include <algorithm>
#include <cmath>
#include <vector>
#include "car.h"
#include "timbre.h"
#include "gases.h"
#include "som/fonte_motor.h"
#include "som/motores/perfis.h"
#include "som/motores/mrx_gravado.h"
#include "som/motores/sigma_v8_tab.h"
#include "som/motores/onda.h"          // onda propria de cada carro (SomMotor + ficha do motor dele)
#include "som/motores/fichas_gases.h"

struct SoundCar { V3 pos, vel, fwd; double rpm = 0, thr = 0, gap = 9, def = 0, turb = 0, slip = 0, rmax = 12000, amb = 0, arq = 0, lado = -1; int gear = 1, cyl = 6, som = SOM_IR18; };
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
        double ph = 0, rpm = 9000, thr = 0, gain = 0, pan = 0, dop = 1, x[2] = {}, s[2] = {}, hold[2] = {}, tilt[8] = {}, env = 0, cut = 0, turbo = 0, wt = 0, wg = 0, blow = 0, ap = 0, apn = 0, apf = 0, apl = 0, apm = 0, gb = 0, gc = 0, gt = 9, gp = 9, gs = 0, gr = 0, gf = 0, hp = 0, hx = 0, near_ = 0, clk = 0, ct = 0, blip = 0, over = 0, solta = 0, tt = 9, pres = 0, esp = 0, et = 9, assob = 0, rmax = 12000, fr[8] = {}, ev = 0, eg = 0, env4 = 1, cg4 = 1, sub4 = 0, sb4 = 9, r04 = 0, ab[2] = {}, gl[2] = {}, alt = 0, vaga = 0, vagb = 0, rec[2] = {}, recn[2] = {}; int apc = 0, gq = 0, passo = 0, next = 0, gear = 0, boom = 0, cyl = 6, som = SOM_IR18; bool on = false, gok = false; const OndaCarro *onda = nullptr;
        Band f[6], sub[2], ar, chia, apb[3], gbd[6]; Low lp, lp2, nl; Cano cano[2]; Band jt[3]; double je = 0, jl = 0;
    };
    Band own_[2][6], est_[3]; Low mlp_[CM_N][2], mlq_[CM_N][2], tyre_[2], wet_[2], wlo_[2]; double mw_[CM_N] = {}; float ml_[2048][2] = {}; int mi_ = 0; double slot_ = 0, duck_ = 0, jit_ = 0, red_ = 0, amb_ = 0, arq_ = 0, lado_ = -1, slp_ = 0; Band rug_[2][6];
    Band cam_[2][9]; Low cal_[2][3]; bool cama_ok_ = false; double cn_ = 0, cng_ = 0, vel_ = 0, jc_ = 0, js_ = 0; int seg_ = -1; Ambiente amb4_; std::vector<Voice> v_; unsigned r_ = 91; Low wl_, wh_, wm_, rum_, crowd1_, crowd2_, scr_; Band scb_; double wind_ = 0, gust_ = 0, scrub_ = 0, comp_ = .2, t_ = 0; int mic_ = -1;
    std::vector<float> dl_; int di_ = 0; double wall_ = 0, gap_ = 9; std::vector<float> rv_[6]; int ri_[6] = {}; double rs_[6] = {}, rvg_ = 0;
    double rnd() { r_ ^= r_ << 13; r_ ^= r_ >> 17; r_ ^= r_ << 5; return r_ * 4.656612873e-10 - 1; }
public:
    double level = 1.35; int solo = -1;                       // solo: -1 = mistura; 0 a 4 = um microfone so
    double user[CM_N] = {1, 1, 1, 1, 1};                      // volume de cada microfone na mistura
    Mesa mesa;
    SomGravado mrx_gravado_, aldee_gravado_; bool mrx_tentou_ = false, aldee_tentou_ = false;   // por gravacao (teste MRX + Aldee K20); sem .wav, fallback no sintetizador
public:
    int carrega_mrx_gravado(const std::string &pasta) { mrx_tentou_ = true; return mrx_gravado_.carrega(pasta, "mrx"); }
    bool mrx_gravado_pronto() const { return mrx_gravado_.pronto(); }
    int carrega_aldee_gravado(const std::string &pasta) { aldee_tentou_ = true; return aldee_gravado_.carrega(pasta, "aldee"); }
    bool aldee_gravado_pronto() const { return aldee_gravado_.pronto(); }
    bool gravado_pronto(int) const { return false; }   // rollback total pro procedural (Raphael, 2026-12-28): loops gravados nao entram mais, dinamometro/onboard so referencia de construcao
    bool mrx_gravado(const Voice &v) const { return gravado_pronto(v.som); }   // gravacao ja traz o ambiente: eco sintetizado por cima duplica (Raphael, 2026-12-28: "menos eco")
    // niveis do jogador. falta_: o que o nivel do motor tirou do som, devolvido so ao nivelador, para ele nao subir o resto
    void reset() { v_.clear(); mic_ = -1; }

    // cars[0] e o carro ouvido de dentro; mic: posicao, direita e velocidade de quem escuta. Escreve n quadros estereo.
    void render(const std::vector<SoundCar> &cars, int mic, V3 pos, V3 right, V3 vel, int n, float *out) {
        if (n <= 0) return;
        mesa.passo(); falta_[0].assign(n, 0.); falta_[1].assign(n, 0.); const double xv = mesa[MS_VENTO], xe = mesa[MS_ECO];
        const bool cut = mic != mic_ || v_.size() != cars.size(); mic_ = mic; const bool inside = mic <= MIC_TCAM;
        if (v_.size() != cars.size()) { v_.assign(cars.size(), Voice()); for (auto &v : v_) { v.ph = .5 + .5 * rnd(); v.next = 0; v.next = 8; for (double &t : v.tilt) t = .10 * rnd(); } }
        if (dl_.empty()) { dl_.assign(8192, 0); const int L[6] = {1687, 2053, 2389, 2861, 3301, 3709}; for (int i = 0; i < 6; i++) rv_[i].assign(L[i], 0); wl_.set(900); wet_[0].set(900); wet_[1].set(90); wlo_[0].set(3500); tyre_[0].set(420); tyre_[1].set(420); wh_.set(140); wm_.set(3500); rum_.set(90); crowd1_.set(900); crowd2_.set(250); scr_.set(3000); scb_.set(520, .6); }
        std::vector<double> L(n, 0.), R(n, 0.), own(n, 0.), KL(n, 0.), KR(n, 0.); std::vector<std::pair<double, int>> order;
        for (int i = 0; i < (int)cars.size(); i++) { const V3 d = pos - cars[i].pos; order.push_back({std::sqrt(dot(d, d)), i}); }
        std::sort(order.begin(), order.end()); perto_ = order.empty() ? 0 : order[0].first; std::vector<char> play(cars.size(), 0); for (int k = 0; k < (int)order.size() && k < 16; k++) play[order[k].second] = 1; if (inside) play[0] = 1;
        for (int i = 0; i < (int)cars.size(); i++) if (play[i]) voice(i, cars[i], cars[i].pos, mic, pos, right, vel, n, cut, L, R, own, KL, KR); else v_[i].gain = 0;
        // Pneu: so soa quando escorrega de verdade (acima de 1 = passou do pico de aderencia); liso de corrida nao raspa no limite.
        // Vento no capacete / no microfone, rajadas do ar sujo, pneus
        const SoundCar &m = cars[0]; const double sp = std::sqrt(dot(m.vel, m.vel)) / 100, wt = mic == MIC_COCKPIT ? (m.cyl != 6 ? .12 : .15) : mic == MIC_TCAM ? .30 : mic == MIC_REAR ? .13 : 0, k = 1 - std::exp(-1 / (.03 * SR)), kc = 1 - std::exp(-1 / (.25 * SR));
        const double slip = inside || mic == MIC_REAR ? std::clamp((m.slip - 1.15) * 1.2, 0., 1.) * std::min(1., sp * 3) * (m.cyl != 6 ? .10 : .05) : 0;
        const double ecoa = v_.empty() ? 0 : v_[0].alt; const double eco_grav = gravado_pronto(m.som) ? .15 : 1;   /* MRX gravado: muro/arquibancada/ambiente a 15%, o resto ja esta na gravacao (E) */ const double duckk = std::exp(-1 / (.075 * SR)); const double refl = mic == MIC_TRACK ? .16 : (mic == MIC_REAR ? .07 : .028) + .115 * std::min(1.2, m.amb + m.arq) + (mic == MIC_TRACK ? .12 : .075) * ecoa, wg = mic == MIC_TRACK ? 0 : .55 / (1 + std::max(0., m.gap) / 1.6);
        for (int j = 0; j < n; j++) {
            t_ += 1 / SR; wind_ += (wt * sp * sp * (1 - 1.5 * m.def) - wind_) * k; gust_ += (rnd() * 60 - gust_) * .0009; scrub_ += (slip - scrub_) * k; rvg_ += (refl - rvg_) * k; wall_ += (wg - wall_) * k; amb_ += (m.amb - amb_) * k * .3; arq_ += (std::max(m.arq, .55 * ecoa) - arq_) * k * .3; lado_ += (m.lado - lado_) * k; gap_ += (std::clamp(m.gap, .3, 15.) - gap_) * k * .3;
            const double w0 = rnd(), a = wl_.run(w0), lo = rum_.run(a) * 5, hi = (wm_.run(w0) - a) * .35, g = std::clamp(1 + gust_ * (.25 + m.turb * 16), .15, 2.6), w = wind_ * (a * 1.2 + lo + hi) * g; double w2 = w * .85; const bool fechado = mic == MIC_COCKPIT && m.cyl != 6;
            if (inside) { const double u0 = rnd(), ua = wet_[0].run(u0); w2 = wind_ * (ua * 1.2 + (lo * .6 + wet_[1].run(ua) * 4) + (wlo_[0].run(u0) - ua) * .35) * g; }
            const double we = fechado ? cabine(3, w) : w, wd = fechado ? cabine(4, w2 + rnd() * wind_ * .05) : w2 + rnd() * wind_ * .05, sc = scrub_ * scb_.run(rnd()) * 4;
            // Muro: o proprio som volta com atraso conforme a distancia
            dl_[di_] = (float)(own[j] + w * .6); const double dd = 2 * gap_ / C * SR + 40; int q = (int)dd; const double fr = dd - q, e = (dl_[(di_ - q) & 8191] * (1 - fr) + dl_[(di_ - q - 1) & 8191] * fr) * wall_; di_ = (di_ + 1) & 8191;
            // Arquibancada: eco seco e abafado de 45 a 60 m (E)
            slp_ += (dl_[(di_ - 6700) & 8191] * .6 + dl_[(di_ - 7900) & 8191] * .5 - slp_) * .22; const double el = slp_ * .26 * arq_;
            // Aeroscreen e fones: a tela devolve o som em 1,9 e 3,1 ms e abafa o que vem de fora; o fone corta os extremos e aproxima o motor (E, sutil)
            const double vento_grav = eco_grav < 1 ? .25 : 1;   /* MRX gravado: vento sintetizado a 25%, a gravacao ja traz o ar (Raphael: apito/vento que nao combina) */
            double l = L[j] + we * xv * vento_grav + sc + xe * eco_grav * e * (.675 + .325 * lado_) + xe * eco_grav * el, r = R[j] + wd * xv * vento_grav + sc + xe * eco_grav * e * (.675 - .325 * lado_) + xe * eco_grav * el * .85;          // lado do muro mais perto: 1 = esquerda
            // Reflexo da reta e arquibancada
            const double in = (L[j] + R[j]) * .5; double rl = 0, rr = 0;
            const bool en = eco_novo && m.cyl != 6; if (en) { if (!amb4_.pronto()) amb4_.prepara(); amb4_.roda(in, rl, rr); const double g = eco_grav * (mic == MIC_COCKPIT ? .16 : mic == MIC_TRACK ? .34 : .30) * (.75 + .25 * std::min(1., amb_ + arq_)) * (.70 + .45 * ecoa); l += rl * g * xe; r += rr * g * xe; }
            if (!en) for (int c = 0; c < 6; c++) { auto &b = rv_[c]; const double y = b[ri_[c]]; rs_[c] += (y - rs_[c]) * .28; b[ri_[c]] = (float)(in + rs_[c] * .80); ri_[c] = (ri_[c] + 1) % (int)b.size(); (c & 1 ? rl : rr) += y; }
            if (!en) { const double rq = mic == MIC_TRACK ? .5 : 1; l += rl * rvg_ * rq * xe; r += rr * rvg_ * rq * xe; }      // na beira da pista o eco cheio tapava o intervalo entre um carro e outro
            if (mic == MIC_TRACK) { const double c1 = crowd1_.run(rnd()), c2 = crowd2_.run(c1), cr = (c1 - c2) * .035 * (1 + .3 * std::sin(t_ * 1.3)); l += cr * mesa[MS_AMBIENTE]; r += cr * mesa[MS_AMBIENTE]; }
            // Controle de nivel de transmissao: segura o pico e levanta o que esta longe
            const double e2 = std::max(std::fabs(l + falta_[0][j]), std::fabs(r + falta_[1][j])); if (slot_ <= 0) comp_ += (e2 - comp_) * (e2 > comp_ ? k * (fechado && eco_novo || mic >= MIC_REAR ? .5 : 6) : kc); else slot_ -= 1 / SR; const bool nv = inside && !v_.empty() && nova(v_[0]); const double gg = .62 * (mic == MIC_TRACK ? FORA * std::pow(std::max(comp_, .012), -.24) : nv ? 1.05 * std::pow(std::max(comp_, .035), -.20) : std::pow(std::max(comp_, .035), -.62)) * level * .62 * (fechado && eco_novo ? folga : 1);      // de fora o nivelador quase nao age: o carro cresce ao chegar e some ao ir embora
            if (mic == MIC_COCKPIT && m.cyl == 6) {
                as_[ai_ & 255][0] = (float)l; as_[ai_ & 255][1] = (float)r; const double pl = as_[(ai_ - 91) & 255][1] * .16 - as_[(ai_ - 149) & 255][0] * .09, pr = as_[(ai_ - 91) & 255][0] * .16 - as_[(ai_ - 149) & 255][1] * .09; ai_++;
                double x[2] = {l + pl, r + pr}; const double mid = (x[0] + x[1]) * .5; for (int e = 0; e < 2; e++) { x[e] = mid + (x[e] - mid) * .82; fg_[e] += (x[e] - fg_[e]) * .0092; fa_[e] += (x[e] - fa_[e]) * .50; x[e] = .80 * fa_[e] + .20 * x[e] - .22 * fg_[e]; } l = x[0]; r = x[1];
            }
            const double du = 1 - .72 * duck_; duck_ *= duckk; if (duck_ < 1e-4) duck_ = 0; { const double zl = l * gg * du + KL[j], zr = r * gg * du + KR[j]; out[2 * j] = (float)(inside ? std::tanh(zl) : .5 * zl); out[2 * j + 1] = (float)(inside ? std::tanh(zr) : .5 * zr); }      // de fora a soma sai inteira, sem entortar: quem segura o pico e o limite.h, no fim da mesa
                 // a troca entra depois do controle de nivel: assim ele nao engole a pancada
        }
    }
private:
    std::vector<double> falta_[2]; double mf_[2] = {}; double piso() const { return std::max(mesa[MS_MOTOR], .02); }
    float as_[256][2] = {}; unsigned ai_ = 1024; double fg_[2] = {}, fa_[2] = {};      // tela e fones
    static constexpr double FIRE[6] = {0, .125, 1 / 3., .125 + 1 / 3., 2 / 3., .125 + 2 / 3.};     // fracao de 720 graus; pares = bancada A, impares = B
    // Engrenamento do par de dentes retos: giro do eixo de entrada vezes dentes da marcha (E: 15 a 21 dentes)
    static double mesh(const Voice &v) { static const double Z[7] = {15, 13, 15, 17, 19, 20, 21}; return v.rpm / 60 * Z[std::clamp(v.gear, 0, 6)] * .82; }
    // Troca do cambio sequencial: o anel de engate bate seco (0 ms) e a caixa inteira da a pancada quando o torque volta (E)
    // K20 turbo (MC40): eixo da turbina com inercia, pressao so com o pe embaixo e valvula de alivio ao fechar a borboleta. Tempos e niveis estimados (E).
    void turbina(Voice &v, double, double pe) {
        const double rr = v.rpm / v.rmax, gas = std::clamp((rr - .22) / .30, 0., 1.), alvo = v.cut > 0 ? v.turbo : pe * (.30 + .70 * gas) * std::min(1., .55 + .5 * rr) + .10 * rr, t = alvo > v.turbo ? .62 - .34 * gas : .95; v.turbo += (alvo - v.turbo) / (t * SR);
        const double p1 = pe > .25 ? std::max(0., v.turbo - .25) / .75 : 0; if (v.pres > .22 && (pe < .25 || v.cut > .02) && v.et > .12) { v.esp = std::min(1., v.pres * 1.25); v.et = 0; } v.pres += (p1 - v.pres) / ((p1 > v.pres ? .10 : .02) * SR); if (v.et < 9) v.et += 1 / SR;
    }
    // A turbina no caminho do escape: com pressao a descarga fica abafada e cheia; sem pressao (pe recem-posto) fica fina e mais baixa. E o que separa do aspirado (niveis E)
    double descarga(Voice &v, int e, double x) { if (eco_novo) x = v.cano[e].roda(x, std::clamp((v.rpm - 2500) / 2000, 0., 1.)); const double p = std::min(1., v.pres); v.ab[e] += (x - v.ab[e]) * .165; return (x * (1 - .25 * p) + v.ab[e] * .40 * p) * (.86 + .16 * p); }
    // Som da turbina: ar da admissao, chiado do compressor e o espirro da valvula (com o "chu-chu" curto do fim). Sem apito puro: quem apita e o GT40 P2, nao o MC40
    static bool audi(int som) { return som == SOM_SIGMA || som == SOM_MR18 || som == SOM_GT40_P2; }      // Audi 20V turbo: o turbo manda na assinatura
    double sopro(Voice &v, double nz) {
        if (v.cyl == 6 || !som_motor(v.som).turbo) return 0; const double q = v.et, vib = 1 + .5 * std::sin(PI2 * som_motor(v.som).chuchu * q) * std::clamp((q - .05) / .12, 0., 1.), e = q < .9 ? v.esp * std::min(1., q / .006) * std::exp(-q / (.15 * som_motor(v.som).espirro)) * vib : 0, w = rnd(); v.assob += (w - v.assob) * (.10 + .32 * std::exp(-q / .12));
        if (v.passo-- <= 0) { v.passo = 63; v.ar.set(750 + 1100 * v.turbo, .8); v.chia.set(3400 + 2800 * v.turbo, 5); }
        const double t2 = v.turbo * v.turbo; return (audi(v.som) ? 1.5 + .7 * v.pres : 1.) * som_motor(v.som).sopra /* Sigma: sopro/alivio mandam na assinatura, modulados por boost (E) */ * std::clamp((v.rpm - 1900) / 2200, 0., 1.) /* parado o turbo quase nao se ouve */ * (SOPRO * v.pres * (.35 + .65 * v.rpm / v.rmax) * v.ar.run(w) + CHIADO * t2 * v.chia.run(w) + ALIVIO * som_motor(v.som).alivio * e * (.55 * v.assob + .45 * (w - v.assob) * .5));
    }
    // Turbina grande (GT40 P2 e MR18), pelo espectro da onboard do no 5 (classificacao de Guapore, 14/03/2026; so numeros, nenhum audio). O assobio e da turbina, nao do motor:
    // ao pisar sobe de ~6 para 9,3 kHz em meio segundo, recua um pouco na troca, e ao tirar o pe cai devagar (9,6 para 7 kHz em 1,2 s). Acima de ~9,6 kHz deixa de ser nota
    // e vira chiado largo de 10 a 11,5 kHz. Niveis e tremor ajustados por medida; "tom preso ao giro" (versao anterior) soava a sintetizador
    double apito(Voice &v, double w) {
        const double k = v.cyl == 6 ? 0 : som_motor(v.som).apito; if (k <= 0) return 0;
        const double q = std::min(1., v.pres), alvo = 5300 + q * (3900 + 1500 * std::clamp((v.rpm - 5300) / 1500, 0., 1.)); if (v.apf < 1000) v.apf = alvo; v.apf += (alvo - v.apf) / ((alvo > v.apf ? .28 : v.cut > 0 ? 2.2 : 1.0) * SR);      // embalo do eixo
        v.apl += (q - v.apl) / ((q > v.apl ? .18 : .45) * SR); v.apn += (w - v.apn) * .0025; v.apm += (rnd() - v.apm) * .0006;      // forca, tremor rapido e balanco lento
        const double fr = v.ph * 4 - std::floor(v.ph * 4), pulso = std::exp(-3 * fr) - .32, alto = std::clamp((v.apf - 9300) / 1100, 0., 1.);
        v.ap += v.apf * (1 + .09 * v.apn + .004 * pulso) / SR; v.ap -= std::floor(v.ap);
        if (v.apc-- <= 0) { v.apc = 63; v.apb[0].set(v.apf * 1.02, 7); v.apb[1].set(v.apf * 1.05, 5); v.apb[2].set(v.apf, 28); }
        const double ar = v.apb[1].run(v.apb[0].run(w)), fino = v.apb[2].run(w), viva = std::clamp(1 + 16 * v.apm + .25 * pulso, .25, 1.9);
        return k * APITO * v.apl * v.apl * viva * ((1 - .80 * alto) * (.42 * std::sin(PI2 * v.ap) + 1.6 * fino) + (.35 + 1.25 * alto) * ar);
    }
    // Gases na reducao (GT40 P2 e MR18), medidos na mesma onboard (freada da curva 1: trocas em 8,2, 9,3 e 10,1 s). Cada marcha para baixo e uma pancada larga, +12 a 16 dB de 400 a 4000 Hz
    // por 50 a 100 ms, com um ou dois estalos menores atras; entre elas a nota do motor some e fica um ronco de ar grave que treme com as explosoes
    void reduz(Voice &v) { if (som_motor(v.som).gases <= 0) return; v.gt = 0; v.gs = .85 + .25 * rnd(); v.gq = 1 + (rnd() > -.2) + (rnd() > .5); v.gp = .045; }
    double gases_reducao(Voice &v) {
        const double k = v.cyl == 6 ? 0 : som_motor(v.som).gases; if (k <= 0) return 0; const double w = rnd();
        if (!v.gok) { v.gok = true; v.gbd[0].set(140, .9); v.gbd[1].set(330, 1.); v.gbd[2].set(700, 1.); v.gbd[3].set(1500, .9); v.gbd[4].set(3000, .9); v.gbd[5].set(125, .7); }
        v.gt += 1 / SR; if (v.gq > 0 && (v.gp -= 1 / SR) <= 0) { v.gb = v.gs; v.gs *= .38 + .14 * rnd(); v.gp = .07 + .06 * (rnd() + 1); v.gq--; }
        if (v.gq <= 0 && v.over > .6 && v.rpm > 3800 && rnd() * .5 + .5 < 1.3 / SR) v.gb = std::max(v.gb, .16 + .10 * rnd());      // estalo solto com o pe fora
        v.gb *= v.gb > .25 ? .99940 : .99925; v.gc += (v.gb - v.gc) * .012; v.gf += (std::clamp(v.over, 0., 1.) * std::clamp((v.rpm - 2500) / 2500, 0., 1.) - v.gf) * .0006;
        const double fr = v.ph * 4 - std::floor(v.ph * 4), x = w * v.gc, b = v.gbd[0].run(x) * 2.2 + v.gbd[1].run(x) * 1.8 + v.gbd[2].run(x) * 1.5 + v.gbd[3].run(x) * .50 + v.gbd[4].run(x) * .22;
        v.gr += (w - v.gr) * .25; return k * (GASES * std::tanh(1.6 * b) + RONCO * v.gf * (.35 + 1.3 * std::exp(-3.5 * fr)) * v.gbd[5].run(v.gr));
    }
    // A bordo, giro baixo: simulacao dos gases com a curva do motor real parado
    void interno(const double *q, double g, int mic, int j, std::vector<double> &L, std::vector<double> &R, std::vector<double> &own) {
        if (j == 0 && mic != mic_g_) { mic_g_ = mic; double d[LN]; for (int k = 0; k < LN; k++) d[k] = LENTA[1][k] + (mic == MIC_COCKPIT ? 0 : 1.5 + 2.5 * std::clamp((k - 13) / 4., 0., 1.)); for (auto &c : bai_) c.poe(LF, d, LN); }
        double y[2]; for (int e = 0; e < 2; e++) y[e] = g * bai_[e].run(q[e] + .18 * q[2] * (e ? 1.08 : .92) + .35 * q[3]);
        mg_[mj_][0] = (float)y[0]; mg_[mj_][1] = (float)y[1]; const double el = mg_[(mj_ - 197) & 2047][1], er = mg_[(mj_ - 283) & 2047][0]; mj_ = (mj_ + 1) & 2047; y[0] += .28 * el; y[1] += .28 * er; for (int e = 0; e < 2; e++) { falta_[e][j] += (1 - mesa[MS_MOTOR]) * y[e]; y[e] *= mesa[MS_MOTOR]; } L[j] += y[0]; R[j] += y[1]; own[j] += (y[0] + y[1]) * .5;
    }
    float mg_[2048][2] = {}; int mj_ = 0; gases::Curva<2047> bai_[2], baf_; int mic_g_ = -1; double perto_ = 0;      /* distancia do carro mais proximo: na beira da pista ele se destaca do pelotao */ bool baf_ok_ = false;
    std::unique_ptr<gases::Motor> gas_; int gas_cyl_ = 0, gas_som_ = -1; FonteMotor fonte_; double envn_ = 1, cab_[5] = {}, ch_[2] = {}; static constexpr double CHIADO_IN = .5;
    // MC40 e carro fechado: por dentro, ar, vento e turbina chegam abafados (um polo em 900 Hz; E)
    double cabine(int i, double x) { cab_[i] += (x - cab_[i]) * .111; return cab_[i]; }
    bool nova(const Voice &v) const { return motor_novo && v.cyl == 4 && solo < 0; }
public:
    bool eco_novo = true;                                       // eco do MC40 (eco.h) e cama do som de dentro; falso = o de antes, para comparar
    // Cama do som de dentro do MC40: cambio, carroceria e asfalto por baixo da nota. Medida na onboard do MC50 (quase igual com e sem o pe, logo vem do carro andando); acima de 2,5 kHz fica bem menor de proposito (o usuario nao quer chiado)
    static constexpr int NC = 9; static constexpr double CF[NC] = {60, 100, 170, 280, 460, 760, 1250, 2050, 3400}; double cama[NC] = {.001, 1.631, .921, 1.086, .371, .320, .166, .046, .028}, solto = .10, folga = .62, grita = 1.5;      // solto: quanto uma explosao difere da outra
    bool usa_gases = true, motor_novo = false;                 // motor_novo: fonte unica (fonte_motor.h) no carro do jogador; em comparacao com o som atual
    // Curva da marcha lenta (dB, tercos de oitava): [0] de fora, [1] a bordo. Achada por native/tests/confere_lenta.cpp contra o MC50CA parado na oficina
    static constexpr int LN = 26; static inline double LF[LN], LENTA[2][LN] = {
        {-12.3, -17.5, -16.6, -21, -29.9, -33.6, -26.5, -13.9, -7.8, -7.8, -8.3, -8.8, -7.2, -6.9, -12.5, -20.9, -21.3, -18.2, -15.7, -15.6, -16, -16.2, -17.1, -18.7, -18.9, -17.3},
        {-3.6, -7.1, -6, -9.5, -16.9, -20.2, -15, -5.3, .3, 1.6, 1.8, .9, 2.2, 3.8, -.3, -5.4, -5.8, -2.7, -.2, -.1, -.5, -.7, -1.6, -3.2, -3.4, -1.8}};
    static inline const bool lf_ok = [] { for (int k = 0; k < LN; k++) LF[k] = 39.685 * std::pow(2, k / 3.); return true; }();
private:
    static constexpr double SOPRO = .20, CHIADO = .12, ALIVIO = .45, APITO = .40, GASES = 3.0, RONCO = 5.0;      // turbo discreto: neste carro quem manda e o grito do motor (pedido de quem conhece)
    // Em giro alto e pe embaixo o K20 grita: de 5.000 rpm para cima os agudos do escape crescem ate ~7 dB
    static double alto(const Voice &v, double pe) { return v.cyl != 6 ? som_motor(v.som).grito * std::clamp((v.rpm / v.rmax - .62) / .30, 0., 1.) * (.35 + .65 * std::clamp(pe, 0., 1.)) : 0; }
    double grito(Voice &v, int e, double x, double k = 1.25) { v.gl[e] += (x - v.gl[e]) * .135; return x + (x - v.gl[e]) * k * v.alt; }
    // Receita harmonica por motor (2026-12-29): o perfil escalar sobre a mesma onda-base K20 fazia
    // todos soarem iguais (excecao Hayabusa). Cada motor ganha conteudo proprio aqui, procedural,
    // sem sample. v.ph e o ciclo de 2 voltas: ordem 4 = fundamental das explosoes (rpm/30).
    // Niveis todos estimados (E), a validar de ouvido. MC40, Hayabusa e IR18 nao passam por aqui.
    double receita(Voice &v, int e, double x, double carga, bool dentro, double nz) {
        const double rr = std::clamp(v.rpm / v.rmax, 0., 1.), cg = std::clamp(carga, 0., 1.);
        if (v.onda) {     // carro com onda propria: o timbre ja e do motor dele; aqui so a caixa (dentes retos cantam, mais na reducao) e a cabine fechada
            const SomMotor &p = som_motor(v.som); double y = x; if (dentro && p.cabina > 0) { v.rec[e] += (x - v.rec[e]) * .13; y = x * (1 - .75 * p.cabina) + v.rec[e] * p.cabina; }
            if (p.canta > 0) y += p.canta * (.45 + .55 * std::max(cg, .9 * v.over)) * rr * (std::sin(v.wg) + .55 * std::sin(2 * v.wg + .6) + .25 * std::sin(3 * v.wg + 1.1)); return y; }
        switch (v.som) {
        case SOM_GT40_P2: {     // Audi 20V turbo medido na onboard do no 5: 400 Hz a 2 kHz 10 a 15 dB abaixo do grave; a turbina grande engole o grito do escape
            v.rec[e] += (x - v.rec[e]) * .045; v.recn[e] += (v.rec[e] - v.recn[e]) * .09; return x * .17 + v.rec[e] * .75 + v.recn[e] * .85; }
        case SOM_SIGMA: case SOM_MR18: {   // Audi 1.9 turbo: turbina amortece o pulso, mais escuro com boost (sopro/alivio em sopro())
            const double p = std::min(1., v.pres); v.rec[e] += (x - v.rec[e]) * (.20 - .11 * p);
            return x * (.74 - .20 * p) + v.rec[e] * (.36 + .30 * p); }
        case SOM_MRX: {     // Duratec aspirado: harmonicos altos rastreando o giro + whine Hewland (mais em reducao)
            const double g = (.035 + .085 * rr) * (.35 + .65 * cg), wh = .020 * (.35 + .65 * cg) * rr * (v.blip > 0 ? 1.9 : 1. + .7 * v.over);
            static const double Z[7] = {15, 13, 15, 17, 19, 20, 21}; return x + g * (std::sin(PI2 * 8 * v.ph) + .6 * std::sin(PI2 * 12 * v.ph + .4) + .35 * std::sin(PI2 * 16 * v.ph + 1.)) + wh * std::sin(PI2 * v.ph * Z[std::clamp(v.gear, 0, 6)] * 1.64); }   // whine na fase do virabrequim: mesh(v) em ordens de ph (E)
        case SOM_VETTORE: { // mesmo Duratec, instalacao oposta: cockpit fechado abafa (so onboard); sem whine forte
            v.rec[e] += (x - v.rec[e]) * (dentro ? .10 : .24);
            return dentro ? x * .42 + v.rec[e] * .68 : x * .82 + v.rec[e] * .28; }
        case SOM_MINELLI: case SOM_SPYDER: {  // AP 8v: sub-harmonicos impares, rouquidao por ciclo e admissao Weber com o pe
            v.recn[e] += (nz - v.recn[e]) * .06;
            const double sub = (.055 * std::sin(PI2 * 2 * v.ph) + .035 * std::sin(PI2 * 6 * v.ph + .7)) * (.4 + .6 * cg);
            const double rouco = 1. + .05 * std::sin(PI2 * 3 * v.ph) + .03 * std::sin(PI2 * 7 * v.ph);
            return x * rouco + sub + .05 * cg * rr * (nz - v.recn[e]); }
        case SOM_ALDEE: {   // K20: degrau tipo VTEC ~5.800-6.200 abrindo harmonicos altos, sobre o perfil do short
            const double u = std::clamp((v.rpm - 5800.) / 400., 0., 1.), degrau = u * u * (3 - 2 * u);
            v.rec[e] += (x - v.rec[e]) * .12;
            const double g = (.015 + .085 * degrau) * (.35 + .65 * cg);
            return x + degrau * .18 * (x - v.rec[e]) + g * (std::sin(PI2 * 12 * v.ph) + .55 * std::sin(PI2 * 16 * v.ph + .5) + .3 * std::sin(PI2 * 20 * v.ph + 1.1)); }
        default: return x;
        }
    }
    // Camera externa, K20: o escape vem na frente. O gas que sai do cano faz ruido que pulsa com cada explosao e cresce com carga, giro e com o ouvinte atras do carro (niveis E)
    static constexpr double ESCAPE = 1.2, JATO = 1.15; double jato(Voice &v, double o, double T, double back) {
        const double p = std::fabs(o); v.je += (p - v.je) * (p > v.je ? .06 : .005); v.jl += (rnd() - v.jl) * .30; const double q = 1.6 * v.jl; return JATO * v.je * (.35 + .65 * T) * (.55 + .65 * v.rpm / v.rmax) * (.85 + .35 * back) * (2.6 * v.jt[0].run(q) + 1.5 * v.jt[1].run(q) + .30 * v.jt[2].run(q)); }
    static constexpr double VAGA = 12, FORA = 1.0, FORA_ONDA = 1.0;      // FORA_ONDA: nivel da onda propria na camera externa
    double knock(Voice &v, double nz) {
        v.ct += 1 / SR; const double q = v.ct, a = std::exp(-q / .006), r = q - .050, b = r > 0 ? std::exp(-r / .030) : 0, m = r > 0 ? std::exp(-r / .012) : 0; if (q > .3) v.clk = 0;
        return v.clk * (a * (.5 * std::sin(PI2 * 1450 * q) + .4 * std::sin(PI2 * 2630 * q) + .3 * std::sin(PI2 * 4100 * q) + .6 * nz) + b * (1.0 * std::sin(PI2 * 92 * r) + .5 * std::sin(PI2 * 205 * r)) + m * (.6 * std::sin(PI2 * 780 * r) + .5 * std::sin(PI2 * 1900 * r) + .8 * nz));
    }
    // O proprio carro, ouvido pelos cinco microfones presos nele.
    void board(Voice &v, const SoundCar &c, const double *y, double nz, double T, int j, int cam, std::vector<double> &L, std::vector<double> &R, std::vector<double> &own, std::vector<double> &KL, std::vector<double> &KR) {
        static const double MIX[2][CM_N] = {{1, .30, .26, .30, .30}, {.22, 1, .55, .24, .34}};             // cockpit e camera do santantonio
        static const double G[CM_N][6] = {{1.6, 1.45, .95, 1.15, .90, .40}, {1.0, 1.35, 1.25, 1.55, 1.20, .60}, {1.5, 1.7, 1.2, 1.35, 1.25, .95}, {1.5, .9, .5, .25, .12, .05}, {1.2, .8, .35, .15, .06, .03}};
        static const double EQ[2][6] = {{.33, .40, 1.45, 1.0, 1.4, 1.4}, {.50, .48, 1.30, 1.6, 2.2, 1.6}};          // timbre do primeiro som a bordo (engine_on e k20_on), que o usuario prefere: mais medio e brilho
        static const double X[CM_N] = {.42, .55, .22, .85, .70}, LP[CM_N] = {5600, 9000, 14000, 7000, 6500}, DRV[CM_N] = {1.5, 1.5, 2.6, 1.3, 1.2};     // X: quanto de uma bancada chega ao outro lado
        static const double WH[CM_N] = {.022, .012, .010, .16, .003}, TU[CM_N] = {.034, .080, .042, .030, .008}, KN[CM_N] = {.95, .80, .70, 1.5, .25}, BL[CM_N] = {.05, .16, .14, .04, 0};      // engrenagens, turbina, pancada da troca, alivio
        const double dop = 1; double band[2][6], l = 0, r = 0; ch_[0] = ch_[1] = 0;
        if (gravado_pronto(v.som) && (v.som == SOM_MRX || v.som == SOM_ALDEE)) {   // desligado pelo rollback acima: MRX/Aldee soam pelo sintetizador procedural
            SomGravado &grav = v.som == SOM_MRX ? mrx_gravado_ : aldee_gravado_;
            if (v.som == SOM_MRX && !mrx_tentou_) { mrx_tentou_ = true; for (const char *p : {"game/som/mrx", "som/mrx", "../game/som/mrx"}) if (grav.carrega(p, "mrx") >= 2) break; }
            if (v.som == SOM_ALDEE && !aldee_tentou_) { aldee_tentou_ = true; for (const char *p : {"game/som/aldee", "som/aldee", "../game/som/aldee"}) if (grav.carrega(p, "aldee") >= 2) break; }
            if (grav.pronto()) {
                vel_ = std::sqrt(dot(c.vel, c.vel));   // cama de ar na saida() le vel_; sem isto ficava o valor de outro carro
                // Troca sequencial e corte rapido, sem morrida: giro segurado no topo durante o corte
                // (~40 ms) e queda curta pra marcha nova (~45 ms). O glide de .19 s do v.rpm e o
                // mergulho de carga/volume herdados do K20 faziam o giro morrer antes do engate
                // (Raphael, 2026-12-28). Flat shift: pe continua embaixo, carga nao desaba.
                const bool troca = v.sb4 < .5;
                v.cg4 += (std::clamp(troca ? .55 : v.cut > 0 ? .06 : T, 0., 1.) - v.cg4) * (troca ? .004 : v.cut > 0 ? .012 : .0011);
                envn_ += ((v.cut > 0 ? .88 : 1.) - envn_) * (v.cut > 0 ? .02 : .006);
                double rpm_som = v.rpm;
                if (troca) { const double u = std::clamp((v.sb4 - .04) / .045, 0., 1.), w = u * u * (3 - 2 * u); rpm_som = v.r04 + (std::max(c.rpm, 1200.) - v.r04) * w; }
                const double bl = v.blip > 0 && v.cut <= 0 ? std::min(1., std::min((.17 - v.blip) / .012, v.blip / .06)) * .85 : 0;   // punta-tacco da reducao: giro sobe e o loop entra com carga (E)
                grav.quadro(rpm_som * (1 + .045 * bl), std::min(1., v.cg4 + .25 * bl), .85 * envn_, l, r);   // loop normalizado -12 dB RMS; .85 casa com o nivel da fonte nova (E)
                if (v.clk > 0) { const double k = knock(v, nz) * som_motor(v.som).cambio * .30; l += k; r += k * .92; }   // engate do Hewland: bate seco e a caixa da a pancada quando o torque volta; sintetizado discreto, sem trecho limpo isolado no onboard (E)
                saida(v, nz, j, cam, l, r, L, R, own); return;
            }
        }
        if (nova(v)) { fonte(v, T, cam, l, r); saida(v, nz, j, cam, l, r, L, R, own); return; }
        if (j == 0) { for (int m = 0; m < CM_N; m++) for (int e = 0; e < 2; e++) mlp_[m][e].set(LP[m]), mlq_[m][e].set(LP[m] * 1.5); static const double F6[6] = {185, 330, 640, 1150, 1900, 3400}, F4[6] = {120, 250, 500, 1050, 2100, 3600}, Q[6] = {1.1, 1.3, 1.5, 1.6, 1.6, 1.5}; const double *F = v.cyl != 6 ? F4 : F6; for (int b = 0; b < 2; b++) for (int f = 0; f < 6; f++) own_[b][f].set(F[f] * som_motor(v.som).ressonancia * (b ? 1.035 : 1), Q[f]); }     // os dois canos nao sao iguais
        for (int b = 0; b < 2; b++) { const double x = y[b] * (1 + nz * .55) + nz * .06 * T * v.rpm / v.rmax; for (int f = 0; f < 6; f++) band[b][f] = own_[b][f].run(x); }
        v.wt += PI2 * (v.cyl != 6 ? 1500 + 6400 * v.turbo : 2300 + 6200 * v.turbo) * dop / SR; if (v.wt > PI2) v.wt -= PI2; v.wg += PI2 * mesh(v) / SR; if (v.wg > 6 * PI2) v.wg -= 6 * PI2;
        vel_ = std::sqrt(dot(c.vel, c.vel)); const double sp = vel_ / 100, load = .35 + .65 * std::max(T, .75 * v.over), wob = 1 + .25 * std::sin(v.wg / 6 * 1.0);
        const double wh = load * wob * v.rpm / v.rmax * (std::sin(v.wg) + .45 * std::sin(2 * v.wg + .6) + .22 * std::sin(3 * v.wg + 1.1) + .30 * std::sin(v.wg * 5 / 6)), tu = v.cyl != 6 ? 0 : v.turbo * v.turbo * (std::sin(v.wt) + .35 * std::sin(v.wt * 1.013) + .5 * nz), kn = v.clk > 0 ? knock(v, nz) : 0;
        for (int m = 0; m < CM_N; m++) {
            const double goal = solo >= 0 ? (m == solo ? 1. : 0.) : MIX[cam == MIC_COCKPIT ? 0 : 1][m] * user[m]; mw_[m] += (goal - mw_[m]) * .0004; if (mw_[m] < .002) continue;
            double a = 0, b = 0; const SomMotor &pm = som_motor(v.som); for (int f = 0; f < 6; f++) { const double g = G[m][f] * EQ[v.cyl != 6][f] * (f < 2 ? pm.grave : f > 3 ? pm.brilho : 1); a += g * band[0][f]; b += g * band[1][f]; }
            double ql = a + X[m] * b, qr = b + X[m] * a; ql = std::tanh(ql * DRV[m]) * .75; qr = std::tanh(qr * DRV[m]) * .75;
            const double k = WH[m] * wh * (mesa[MS_CAMBIO] / piso()), u = TU[m] * tu * (mesa[MS_TURBO] / piso()), bl = BL[m] * v.blow * nz * (mesa[MS_TURBO] / piso()); ql += k + u * .7 + bl; qr += k * .8 + u + bl * .6;
            if (m == CM_WING) for (int e = 0; e < 2; e++) { const double q0 = rnd(), rl = tyre_[e].run(q0); (e ? qr : ql) = (e ? qr : ql) * .5 + mesa[MS_VENTO] / piso() * sp * sp * (rl * 1.6 + (q0 - rl) * .10) * (1 + .5 * c.slip); }      // vento e rolamento, um lado de cada vez
            ql = mlq_[m][0].run(mlp_[m][0].run(ql)); qr = mlq_[m][1].run(mlp_[m][1].run(qr)); l += ql * mw_[m]; r += qr * mw_[m];
            const double kk = kn * KN[m] * mw_[m] * mesa[MS_CAMBIO]; KL[j] += kk * .30; KR[j] += kk * .28;
        }
        // Base do som a bordo: ordens do motor medidas em onboard real (V6) ou o primeiro som (K20). Abaixo do menor giro medido entra a sintese por explosao.
        if (solo < 0) {
            const bool q4 = v.cyl != 6; const double lo = v.cyl == 8 || v.onda ? 1900 : q4 ? 2400 : 3900, hi = v.cyl == 8 || v.onda ? 2700 : q4 ? 3600 : 5300, mixw = std::sin(std::clamp((v.rpm - lo) / (hi - lo), 0., 1.) * PI2 / 4), carga = q4 ? (v.cg4 += (std::clamp(v.sb4 < .10 ? .30 : v.cut > 0 ? .06 : T, 0., 1.) - v.cg4) * (v.sb4 < .10 ? .0012 : v.cut > 0 ? .012 : .0011)) : std::clamp(T, 0., 1.); if (q4) v.env4 += ((v.sb4 < .10 ? .84 : v.cut > 0 ? .30 : v.over > .3 ? .34 + .22 * v.rpm / v.rmax : 1.) - v.env4) * (v.cut > 0 ? .010 : .0045);      // K20, medido em 6 trocas reais: subindo marcha o motor nao some, perde agudos por ~0,1 s e o giro escorrega ate a marcha nova
            // Medido: na troca o volume quase nao cai (so o tom desce); cada reducao e um estouro de 6 a 8 dB por 0,1 a 0,2 s
            if (v.blip > 0) red_ += (1 - red_) * .004; else red_ *= .99975; jit_ += (rnd() - jit_) * .004; const double amp = (q4 ? v.env4 : v.cut > 0 && v.boom > 3 ? (v.tt < 1 ? .93 : .62) : 1) * (1 + jit_ * (2 + 4 * (1 - carga))) * (1 + .35 * red_);
            auto ler = [&](const float *t, double ph) { ph = (ph - std::floor(ph)) * TAB_N; const int i0 = (int)ph & (TAB_N - 1); const double f = ph - std::floor(ph); return t[i0] * (1 - f) + t[(i0 + 1) & (TAB_N - 1)] * f; };
            if (q4 && cam == MIC_COCKPIT && eco_novo) { const int sg = (int)(v.ph * 4) & 3; if (sg != seg_) { seg_ = sg; jc_ = rnd() * solto * som_motor(v.som).rouco; } js_ += (jc_ - js_) * .015; } else js_ = 0;
            const double at = .00010 * v.rpm / 120, com = std::sqrt(carga), sem = std::sqrt(1 - carga); double w[2] = {}, gn[6] = {};      // o lado direito ouve 0,1 ms depois (mais que isso cancela as ordens altas)
            if (v.onda) { const auto p = v.onda->em(v.rpm); for (int k = 0; k < 2; k++) {      // onda do proprio motor, 12 giros
                const double g = k ? 1 - carga : carga, gr = k ? sem : com; for (int e = 0; e < 2; e++) w[e] += g * v.onda->le(k, p, v.ph - e * at); for (int b = 0; b < 6; b++) gn[b] += gr * (b > 2 && cam == MIC_COCKPIT ? .7 : 1) * v.onda->ruido(k, p, b); } }
            else if (v.cyl == 8) for (int k = 0; k < 2; k++) {      // V8: as mesmas contas do K20 com a tabela dele, cinco giros
                const double g = k ? 1 - carga : carga, gr = k ? sem : com; const float *A = V8_RPM; int a = 0; while (a < 3 && v.rpm > A[a + 1]) a++; const double u = std::clamp((v.rpm - A[a]) / (A[a + 1] - A[a]), 0., 1.);
                for (int e = 0; e < 2; e++) w[e] += g * ((1 - u) * ler(V8_TAB[k][a], v.ph - e * at) + u * ler(V8_TAB[k][a + 1], v.ph - e * at)); for (int b = 0; b < 6; b++) gn[b] += gr * (b > 2 && cam == MIC_COCKPIT ? .7 : 1) * ((1 - u) * V8_NOI[k][a][b] + u * V8_NOI[k][a + 1][b]);
            }
            else if (q4) for (int k = 0; k < 2; k++) {
                const double g = k ? 1 - carga : carga, gr = k ? sem : com; const float *A = K20_RPM[k]; const int a = v.rpm > A[1] ? 1 : 0; const double u = std::clamp((v.rpm - A[a]) / std::max(1.f, A[a + 1] - A[a]), 0., 1.);
                for (int e = 0; e < 2; e++) w[e] += g * ((1 - u) * ler(K20_TAB[k][a], v.ph - e * at) + u * ler(K20_TAB[k][a + 1], v.ph - e * at)); for (int b = 0; b < 6; b++) gn[b] += gr * (b > 2 ? cam == MIC_COCKPIT ? .7 : 2.4 : 1) * ((1 - u) * K20_NOI[k][a][b] + u * K20_NOI[k][a + 1][b]);
            }
            else for (int k = 0; k < 2; k++) {
                const double g = k ? 1 - carga : carga, gr = k ? sem : com; const float *A = V6_RPM[k]; int a = 0; while (a < 3 && v.rpm > A[a + 1]) a++; const double u = std::clamp((v.rpm - A[a]) / (A[a + 1] - A[a]), 0., 1.);
                for (int e = 0; e < 2; e++) w[e] += g * ((1 - u) * ler(V6_TAB[k][a], v.ph - e * at) + u * ler(V6_TAB[k][a + 1], v.ph - e * at)); for (int b = 0; b < 6; b++) gn[b] += gr * ((1 - u) * V6_NOI[k][a][b] + u * V6_NOI[k][a + 1][b]);
            }
            if (j == 0) for (int e = 0; e < 2; e++) for (int b = 0; b < 6; b++) rug_[e][b].set(NOI_F[b], .9);
            const double pulsa = .75 + .5 * std::min(1., std::fabs(w[0]) * 1.6), resto = 1 - .92 * mixw;
            // Troca para cima, media de 23 trocas reais: agudos e medios nao mudam, o tom desce em ~20 ms com uma oscilacao curta e o grave (abaixo de 400 Hz) sobe 5 dB; esse grave ja sai das ordens 1,5 e 3, mais fortes no giro de chegada
            for (int e = 0; e < 2; e++) { const double q = rnd(); double no = 0; for (int b = 0; b < 6; b++) no += gn[b] * rug_[e][b].run(q); double &o = e ? r : l; const double ru = mixw * amp * no * pulsa * (1 + .35 * red_); if (q4 && cam == MIC_COCKPIT) { ch_[e] = ru; o = o * resto + mixw * amp * w[e] * (1 + js_); } else o = o * resto + mixw * amp * w[e] + ru; }
        }
        saida(v, nz, j, cam, l, r, L, R, own);
    }
    // Fonte nova: a troca so corta e devolve o volume; o resto ja esta nas tabelas
    void fonte(Voice &v, double T, int cam, double &l, double &r) {
        v.cg4 += (std::clamp(v.sb4 < .10 ? .30 : v.cut > 0 ? .06 : T, 0., 1.) - v.cg4) * (v.sb4 < .10 ? .0012 : v.cut > 0 ? .012 : .0011); envn_ += ((v.sb4 < .10 ? .84 : v.cut > 0 ? .30 : 1.) - envn_) * (v.cut > 0 ? .010 : .0045);
        double o[4]; fonte_.quadro(v.ph, v.rpm, v.cg4, o); const bool dentro = cam == MIC_COCKPIT; l = .42 * envn_ * (grito(v, 0, o[0], 1.2) + (dentro ? cabine(0, o[2]) : o[2])); r = .42 * envn_ * (grito(v, 1, o[1], 1.2) + (dentro ? cabine(1, o[3]) : o[3]));      // so a nota grita; o chiado nao
    }
    void saida(Voice &v, double nz, int j, int cam, double l, double r, std::vector<double> &L, std::vector<double> &R, std::vector<double> &own) {
        // K20: estalos no escape (troca, toque de acelerador e desaceleracao). A tabela de ordens nao os tem; aqui eles passam inteiros
        if (v.cyl != 6 && solo < 0 && !gravado_pronto(v.som)) { if (j == 0) { est_[0].set(170, 1.1); est_[1].set(520, 1.); est_[2].set(1500, .9); } v.ev *= .99795; v.eg *= .99930; const double q = rnd() * v.ev, s = est_[0].run(q * .8 + v.eg * .05 * rnd()) * 2.6 + est_[1].run(q) * 1.5 + est_[2].run(q) * .9; const double e = std::tanh(s * (cam == MIC_COCKPIT ? .75 : 1.2)) * .55 * som_motor(v.som).estalo * (v.som == SOM_SPYDER && v.over > .3 ? 1.35 : 1.) /* AP: estalo irregular so em alivio/reducao (E) */ * (mesa[MS_ESTALO] / piso()); l += e; r += e * .93; }
        if (v.cyl != 6 && !nova(v) && !gravado_pronto(v.som)) { const double gk = cam == MIC_COCKPIT && eco_novo ? grita : 3.; l = grito(v, 0, descarga(v, 0, l), gk); r = grito(v, 1, descarga(v, 1, r), gk); if (cam == MIC_COCKPIT) { l += CHIADO_IN * cabine(0, ch_[0]); r += CHIADO_IN * cabine(1, ch_[1]); } }
        if (v.cyl != 6 && !gravado_pronto(v.som)) { l = receita(v, 0, l, v.thr, cam == MIC_COCKPIT, nz); r = receita(v, 1, r, v.thr, cam == MIC_COCKPIT, nz); }   // assinatura harmonica por motor, tambem a bordo
        const double nota = std::fabs(l); mf_[0] = (1 - mesa[MS_MOTOR]) * l; mf_[1] = (1 - mesa[MS_MOTOR]) * r; l *= mesa[MS_MOTOR]; r *= mesa[MS_MOTOR];
        if (v.cyl != 6 && cam == MIC_COCKPIT && solo < 0 && eco_novo) { if (!cama_ok_) { cama_ok_ = true; for (int e = 0; e < 2; e++) for (int b = 0; b < NC; b++) cam_[e][b].set(CF[b], 1.3); for (int e = 0; e < 2; e++) for (auto &q : cal_[e]) q.set(1500); } if (j == 0) cn_ = std::pow(std::min(1.25, vel_ / 45), 1.2) * (.45 + .55 * std::clamp((v.rpm - 2000) / 3500, 0., 1.)); cng_ += (cn_ - cng_) * .0006; const double q0 = rnd(), pu = .82 + .36 * std::min(1., nota * 1.6); double cl = 0, cr = 0; for (int b = 0; b < NC; b++) { const double q1 = b < 3 ? q0 : rnd(); cl += cama[b] * cam_[0][b].run(q0); cr += cama[b] * cam_[1][b].run(q1); } for (auto &q : cal_[0]) cl = q.run(cl); for (auto &q : cal_[1]) cr = q.run(cr); const double cama_g = mrx_gravado(v) ? .15 : 1; l += cama_g * cng_ * pu * cl * mesa[MS_CARROCERIA]; r += cama_g * cng_ * pu * cr * mesa[MS_CARROCERIA];   /* gravado ja tem o ar do cockpit: cama sintetizada so um resto (E) */ }      // so a nota grita; o ar da gravacao entra abafado
        { const double ap = apito(v, nz), sp = sopro(v, nz); double s = sp * (cam == MIC_COCKPIT ? .6 : .8); if (v.cyl != 6 && cam == MIC_COCKPIT) s = cabine(2, s) + (v.som == SOM_GT40_P2 || v.som == SOM_MR18 ? .10 * sp : 0); s += ap * (cam == MIC_COCKPIT ? .95 : .8); /* apito e chiado entram direto: na onboard do GT40 P2 passam pela cabine quase inteiros */ s *= mesa[MS_TURBO]; s += gases_reducao(v) * (mesa[MS_ESTALO] / piso()); if (solo < 0 || solo == CM_HOOP) { l += s; r += s * .82; } }
        // Reflexos curtos dentro do carro (4,1 e 5,9 ms), cruzados: dao espaco sem parecer eco
        ml_[mi_][0] = (float)l; ml_[mi_][1] = (float)r; const double el = ml_[(mi_ - 197) & 2047][1], er = ml_[(mi_ - 283) & 2047][0]; mi_ = (mi_ + 1) & 2047; const double reflexo = mrx_gravado(v) ? .05 : .28; l += reflexo * el; r += reflexo * er;   // idem: reflexo curto sintetizado duplica o da gravacao
        L[j] += l; R[j] += r; own[j] = (l + r) * .5;
    }
    void voice(int i, const SoundCar &c, V3 src, int mic, V3 pos, V3 right, V3 vel, int n, bool cut, std::vector<double> &L, std::vector<double> &R, std::vector<double> &own, std::vector<double> &KL, std::vector<double> &KR) {
        Voice &v = v_[i]; const bool me = i == 0, inside = mic <= MIC_TCAM, on_ = me && inside; const V3 d = src - pos; const double D = std::max(1.5, std::sqrt(dot(d, d))); const V3 u = d * (1 / D);
        // De fora: doppler, distancia, absorcao do ar e escape apontado para tras
        const double vr = dot(c.vel - vel, u), dop = on_ ? 1 : std::clamp(C / (C + vr), .6, 1.7), back = dot(c.fwd, u);            // back = 1: ouvinte atras do carro
        double g = on_ ? 1 : std::min(1.6, 9 / (D + 2)) * (.72 + .30 * back) * (inside ? .55 : 1.25) * (mic == MIC_TRACK ? std::pow((std::max(perto_, 1.5) + 2) / (D + 2), 1.6) : 1), pan = on_ ? 0 : std::clamp(dot(u, right), -1., 1.) * .8;
        const double air = on_ ? (mic == MIC_COCKPIT ? 5200 : 8500) : (inside ? 2600 : 15000 / (1 + D / 45)) * (.72 + .28 * back);
        const bool fresh = cut || !v.on; v.on = true; if (fresh) { v.gain = g; v.pan = pan; v.dop = dop; v.rpm = c.rpm; v.thr = c.thr; }
        if (c.gear != v.gear) { if (v.gear && c.gear > v.gear) { v.cut = gravado_pronto(c.som) ? .045 : c.cyl != 6 ? .074 : .052;   /* Hewland sequencial: corte curto, sem morrida (E) */ v.boom = c.cyl != 6 ? 2 : 4; v.sub4 = 0; if (c.cyl != 6) { v.sb4 = 0; v.r04 = v.rpm; } } else if (v.gear) { if (c.cyl == 6) v.blow = .6; v.cut = c.cyl != 6 ? .038 : .030; v.sb4 = 9; v.boom = 3; v.blip = .17; v.solta = .7; reduz(v); v.sub4 = c.cyl != 6 ? .12 : 0; } if (v.gear) { const bool sobe = c.gear > v.gear, indy = on_ && c.cyl == 6; if (sobe && indy) v.tt = 0; v.clk = gravado_pronto(c.som) ? (sobe ? .55 : .45) : c.cyl != 6 ? 0 : sobe ? (indy ? .12 : 1) : .8; v.ct = 0;      /* a pancada e do Xtrac da Indy; o cambio do MC40 nao tem */ if (me && mic != MIC_TRACK && c.cyl == 6) { slot_ = sobe && indy ? .34 : .16; duck_ = mic == MIC_REAR ? 1 : sobe && indy ? 0 : .22; } } v.gear = c.gear; }
        v.cyl = c.cyl; v.som = c.som; v.onda = v.cyl != 6 ? onda_de(v.som) : nullptr; v.rmax = c.rmax; const bool q4 = v.cyl != 6; const SomMotor &pm = som_motor(v.som); for (int e = 0; e < v.cyl && e < 8; e++) v.fr[e] = v.cyl == 6 ? FIRE[e] : e / (double)v.cyl;
        static const double F6[6] = {185, 330, 640, 1150, 1900, 3400}, F4[6] = {120, 250, 500, 1050, 2100, 3600}, Q[6] = {1.1, 1.3, 1.5, 1.6, 1.6, 1.5}; const double *F = q4 ? F4 : F6;      // F4: ressonancias do som original do MC40
        static const double G[4][6] = {{1.6, 1.45, .85, 1.05, .80, .34}, {1.2, 1.35, 1.05, 1.45, 1.10, .55}, {1.4, 1.6, .88, .82, .66, .34}, {1.1, 1.5, .85, .90, .72, .36}};
        const double *gk = G[on_ ? mic : inside ? MIC_REAR : mic]; for (int b = 0; b < 6; b++) v.f[b].set(F[b] * pm.ressonancia * dop, Q[b]);
        static const double Q4[6] = {.6, .36, 1.2, 1.7, 3.8, 2.4};      // de fora: faixas medidas na passagem do MC50 na curva 1 (300 a 2400 Hz quase iguais)
        v.lp.set(air); v.lp2.set(air * 1.6); v.nl.set(5200); v.sub[0].set(95, .9); v.sub[1].set(95, .9); if (q4) { v.jt[0].set(420 * dop, .7); v.jt[1].set(1150 * dop, .7); v.jt[2].set(2700 * dop, .7); }
        const double kv = 1 - std::exp(-1 / (.025 * SR)), kp = 1 - std::exp(-1 / (.006 * SR)), kt = 1 - std::exp(-1 / (.18 * SR)), kq = 1 - std::exp(-1 / (.42 * SR)), near = on_ ? 0 : std::pow(std::min(1., 6 / D), 1.4) * std::pow(std::sqrt(dot(c.vel, c.vel)) / 100, 2) * (inside ? .35 : .8);
        for (int j = 0; j < n; j++) {
            v.rpm += (std::max(c.rpm, 1200.) - v.rpm) * (v.sub4 > 0 ? kp * .24 : kp); if (v.sub4 > 0) v.sub4 -= 1 / SR; if (v.sb4 < .5) { v.sb4 += 1 / SR; if (v.sb4 < .19) { const double u = v.sb4 / .19, w = u * u * (3 - 2 * u); v.rpm = v.r04 + (std::max(c.rpm, 1200.) - v.r04) * w; } } const double th0 = v.thr; v.thr += (c.thr - v.thr) * kp; v.gain += (g - v.gain) * kp; v.pan += (pan - v.pan) * kp; v.dop += (dop - v.dop) * kp; v.near_ += (near - v.near_) * kp;
            if (!q4 && th0 - v.thr > .0006) v.blow = std::min(.6, v.blow + .002); v.blow *= .99990; { const double alvo = q4 ? v.turbo : (.35 + .65 * v.thr) * v.rpm / 12000; v.turbo += (alvo - v.turbo) * (alvo > v.turbo ? kq : kt); }
            if (q4) { v.alt += (alto(v, c.thr) - v.alt) * kv; v.vaga += (rnd() - v.vaga) * .00006; v.vagb += (v.vaga - v.vagb) * .0004; }
            if (q4 && pm.turbo) turbina(v, th0, c.thr);      // a turbina enche devagar e assobia subindo
            if (v.cut > 0) v.cut -= 1 / SR; else if (v.blip > 0) v.blip -= 1 / SR; if (v.tt < 9) v.tt += 1 / SR;
            const double bl = v.blip > 0 && v.cut <= 0 ? std::min(1., std::min((.17 - v.blip) / .012, v.blip / .06)) * .85 : 0, rr = v.rpm / v.rmax;      // toque de acelerador da reducao
            v.over += ((v.thr < .08 && rr > .28 ? 1 : 0) * (1 - bl) - v.over) * kv; if (v.over > .5 && v.solta < 0) v.solta = .7; if (v.thr > .3) v.solta = -1; if (v.solta > 0) v.solta = std::max(0., v.solta - 1 / SR);
            const double lenta = q4 ? std::clamp((.30 - v.rpm / v.rmax) / .05, 0., 1.) * (1 - std::min(1., c.thr * 8)) : 0;      // solto, este motor oscila uns 4% na marcha lenta
            const double inc = v.rpm / 120 / SR * v.dop * (1 + std::clamp(v.vagb * VAGA, -.04, .04) * lenta) * (1 + .035 * bl) * (on_ && v.tt < .4 ? 1 - .020 * std::exp(-v.tt / .08) * std::sin(PI2 * 10 * v.tt) : 1) * (v.sb4 > .19 && v.sb4 < .5 ? 1 + .014 * std::exp(-(v.sb4 - .19) / .09) * std::sin(PI2 * 9 * (v.sb4 - .19)) : 1), idle = std::clamp((.43 * v.rmax - v.rpm) / (.1 * v.rmax), 0., 1.) * (1 - std::min(1., v.thr * 4)), T = std::max({v.thr, .16 * idle, bl}), lvl = (v.cut > 0 ? .01 : .22 + .78 * T + v.over * (.08 + .24 * rr));      // sem carga o motor vira bomba de ar: grave, aspero e descendo com o giro
            for (int b = 0; b < 2; b++) { v.x[b] += v.hold[b]; v.hold[b] = 0; }
            v.ph += inc; if (v.ph >= 1) { v.ph -= 1; v.next = 0; }
            while (v.next < v.cyl && v.ph >= v.fr[v.next]) {
                static constexpr int CRUZ[8] = {0, 1, 1, 0, 1, 0, 0, 1}; const int b = v.cyl == 8 ? CRUZ[v.next] : q4 ? 0 : v.next & 1; const double fr = std::min(1., (v.ph - v.fr[v.next]) / inc); double a = lvl * (1 + v.tilt[v.next] * (T > .5 ? 1 : 1.8)) * (1 + rnd() * (.05 + .20 * (1 - T) * (1 - .7 * idle))); if (v.over > .3 && v.cut <= 0) { if (rnd() > .55) a *= .45; const double chance = (.010 + .075 * std::max(0., v.solta)) * std::min(1., rr * 1.4); if (rnd() * .5 + .5 < chance) { const double e = 1.5 + .9 * rnd(); a += e; if (q4) { v.ev += .34 * e; v.eg += .20 * e; } } } if (v.boom > 0 && v.cut <= 0) { a += .55 * v.boom; if (q4) { v.ev += .05 * v.boom; v.eg += .12 * v.boom; } v.boom--; }     // ao voltar a faisca queima a mistura acumulada: o estalo da troca    // estalo ao tirar o pe
                v.x[b] += a * fr; v.hold[b] += a * (1 - fr); v.next++;
            }
            // Pulso de escape (abafado pela turbina: mais fechado sem carga)
            const double kd = std::exp(-1 / ((.00042 + .0003 * (1 - T)) * SR) * v.dop); double y[2];
            for (int b = 0; b < 2; b++) { v.x[b] *= kd; v.s[b] += (v.x[b] - v.s[b]) * .32; y[b] = v.s[b]; } if (v.cyl == 4) y[1] = y[0] * .92;
            { const double g0 = v.sub[0].run(y[0]), g1 = v.sub[1].run(y[1]); y[0] += 1.6 * idle * g0; y[1] += 1.6 * idle * g1; } double ex = y[0] + .48 * y[1]; v.env += (ex - v.env) * .02; const double nz = v.nl.run(rnd()); ex += nz * (ex * .55 + .03 * T * rr * 4);
            // Motor do jogador: simulacao dos gases so em giro baixo; de 3.300 rpm para cima manda o som medido nas onboards (pedido do usuario: so a baixa precisava mudar)
            const double wl = q4 && me && usa_gases && !(on_ && nova(v)) ? std::clamp((3300 - v.rpm) / 900, 0., 1.) : 0, ga = std::sqrt(wl) * (1 - .80 * std::min(1., v.thr)), gb = std::sqrt(1 - wl); double qg[4] = {}; const bool gas = q4 && me && usa_gases && v.rpm < 3900 && !(on_ && nova(v));      // comeca a girar antes de entrar na mistura
            if (gas) { if (!gas_ || gas_cyl_ != v.cyl || gas_som_ != v.som) { gases::Ficha fi; gas_ = std::make_unique<gases::Motor>(gases::ficha(v.som, fi) ? fi.s : v.cyl == 8 ? gases::v8() : gases::k20()); gas_cyl_ = v.cyl; gas_som_ = v.som; } gas_->quadro(v.rpm * v.dop, std::max(c.thr, bl), v.cut > 0, lenta >= 1, qg); }
            if (on_) { const double l0 = L[j], r0 = R[j]; own[j] = 0; board(v, c, y, nz, T, j, mic, L, R, own, KL, KR); for (int e = 0; e < 2; e++) falta_[e][j] += mf_[e] * (wl > 0 ? gb : 1); if (wl > 0) { L[j] = l0 + (L[j] - l0) * gb; R[j] = r0 + (R[j] - r0) * gb; own[j] *= gb; } if (gas || j == 0) interno(qg, ga, mic, j, L, R, own); continue; }
            double og = 0; if (gas) { if (!baf_ok_) { baf_ok_ = true; baf_.poe(LF, LENTA[0], LN); } og = ga * baf_.run(.5 * (qg[0] + qg[1]) + .18 * qg[2] + .35 * qg[3]); }
            const double h = ex - v.hx + .992 * v.hp; v.hx = ex; v.hp = h; double o = 0; for (int b = 0; b < 6; b++) o += gk[b] * (q4 ? Q4[b] : 1) * (b < 2 ? pm.grave : b > 3 ? pm.brilho : 1) * v.f[b].run(h);
            o = inside ? std::tanh(o * 1.5) * .75 : std::tanh(o * .7) * 1.55;      // de fora satura pouco: o motor mantem os picos da explosao
            if (v.onda) {     // de fora tambem: a onda do motor dele na frente, a explosao sintetizada so por baixo
                const auto p = v.onda->em(v.rpm); v.cg4 += (std::clamp(v.cut > 0 ? .06 : T, 0., 1.) - v.cg4) * .002; v.env4 += ((v.cut > 0 ? .25 : .45 + .55 * T + .25 * v.over) - v.env4) * .008;
                o = o * .30 + FORA_ONDA * v.env4 * (v.cg4 * v.onda->le(0, p, v.ph) + (1 - v.cg4) * v.onda->le(1, p, v.ph)); }
            if (q4) o = grito(v, 0, descarga(v, 0, o), inside ? 1.25 : .8); if (q4) o = receita(v, 0, o, T, false, nz);   // assinatura harmonica por motor, tambem de fora
            if (wl > 0) o = o * gb + og;
            const double xm = me ? mesa[MS_MOTOR] : 1, xt = me ? mesa[MS_TURBO] : 1, xc = me ? mesa[MS_CAMBIO] : 1, xr = q4 && !inside ? .65 : 1; if (q4 && !inside) { const double z = jato(v, o, T, back); o = ESCAPE * (o + z * (me ? mesa[MS_JATO] : 1)); } { const double f = (1 - xm) * o * v.gain * .85; falta_[0][j] += f; falta_[1][j] += f; o *= xm; }
            v.wt += PI2 * (q4 ? 1500 + 6400 * v.turbo : 2300 + 6200 * v.turbo) * v.dop / SR; if (v.wt > PI2) v.wt -= PI2; v.wg += PI2 * mesh(v) * v.dop / SR; if (v.wg > 6 * PI2) v.wg -= 6 * PI2;
            o += ((sopro(v, nz) + apito(v, nz)) * .8 + 1.2 * gases_reducao(v)) * xt * xr + (q4 ? 0 : .010) * xt * v.turbo * v.turbo * (std::sin(v.wt) + .5 * nz) + .016 * xc * (.4 + .6 * T) * std::sin(v.wg) * rr + v.blow * nz * .09 * xt;
            if (v.clk > 0) { const double k = knock(v, nz) * pm.cambio * (me ? .30 : .10) * xc; o += k; if (me && mic == MIC_REAR) { KL[j] += k * .5; KR[j] += k * .5; } }
            o += v.near_ * (nz * .55 + v.env * .1 * nz) * (me ? mesa[MS_VENTO] : 1) * xr;                                        // ar e pneus de quem passa perto
            o = v.lp2.run(v.lp.run(o)); if (me && mic == MIC_REAR) { const double w = (y[0] - y[1]) * .22 * v.gain * xm; L[j] += w; R[j] -= w; } const double s = o * v.gain * (me ? 1 : mesa[MS_OUTROS]); if (me) own[j] = o * std::min(1., v.gain);
            L[j] += s * std::sqrt(.5 * (1 - v.pan)) * 1.2; R[j] += s * std::sqrt(.5 * (1 + v.pan)) * 1.2;
        }
    }
};
