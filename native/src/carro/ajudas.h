// Ajudas de pilotagem do jogador: ABS, tracao, estabilidade, freada, re automatica e volante do controle. Nunca atuam nos carros da IA.
// GUIA DE LEITURA -- Ajudas (intervencao nos comandos do jogador)
// Simula: ABS, controle de tracao, estabilidade, freada assistida, re automatica e volante de controle (alavanca).
// Nao simula: carros da IA (nunca atua neles), fisica do pneu/motor, nem substitui o ABS/tc do proprio carro
//   quando propria=true (cabs/ctc mandam no lugar das ajudas genericas).
// Entradas: intensidades abs/tc/est/freio (0 a 1), re_auto, Controls do jogador (0 a 1), estado do Car, dt (s) e,
//   para a freada, o plano do Autopilot. Saidas: throttle/brake reduzidos, guina (torque de guinada, Nm),
//   volante() em rad de volante, luz_abs/luz_tc (0 a 1) e engate de re automatico.
// Parametros: intensidade maior = intervem mais cedo/forte; em segura(), solta/volta sao as taxas de aliviar/devolver.
// Onde mexer: limiares e taxas em aplica/segura, traducao alavanca->volante em volante (usa peak_a e steer_lock do carro).
// Teto: carro atravessado desliga ABS/tc de proposito; em baixa velocidade quase nao atua; depende dos picos do pneu.
#pragma once
#include "autopilot.h"
struct Ajudas {
    double abs = 0, tc = 0, est = 0, freio = 0; bool re_auto = false;       // intensidades de 0 (desligada) a 1
    bool propria = false; double cabs = 0, ctc = 0;       // ABS e tracao do proprio carro: mandam no lugar das ajudas de ABS e tracao
    double lb = 1, lt = 1, vol = 0, af = 0, xs = 0; bool solto = false; double luz_abs = 0, luz_tc = 0;
    void zera() { lb = lt = 1; vol = af = xs = 0; solto = false; luz_abs = luz_tc = 0; }
    // Alavanca do controle (-1 a 1, + = esquerda) vira volante. Solta: a roda aponta para onde o carro vai (contra-esterco natural).
    // Inclinada: pede uma fracao do angulo em que o pneu dianteiro rende mais. Em baixa velocidade vira esterco direto.
    double volante(const Car &c, double x, double dt) {
        const V3 v = c.q.m().t(c.vel); const double a = c.c.wheelbase * (1 - c.c.front), k = std::clamp((v.x - 4) / 8, 0., 1.), trava = c.c.steer_lock / c.c.steer_ratio * .85;
        const double al = v.x > 3 ? std::clamp(std::atan2(v.y + c.omg.z * a, v.x), -trava, trava) : 0; af += (al - af) * std::min(1., dt / .010); xs += std::clamp((x - xs) * std::min(1., dt / (.05 + .05 * est)), -6 * dt, 6 * dt);
        const double alvo = std::clamp(af * k + xs * (c.c.peak_a * (.92 - .40 * est) * k + trava * (1 - k)), -trava, trava) * c.c.steer_ratio, r = 13 * dt;
        vol += std::clamp((alvo - vol) * std::min(1., dt / .015), -r, r); return vol;
    }
    static void segura(double &l, double escorrega, double lim, double dt, double solta = 14, double volta = 5) { l = std::clamp(l + (escorrega > lim ? -solta * std::min(2., (escorrega - lim) / .25 + .3) : volta) * dt, .08, 1.); }
    void aplica(const Track &t, Car &c, const Autopilot &ap, Controls &u, double dt) {
        const V3 v = c.q.m().t(c.vel); const double vx = v.x;
        if (re_auto) {                                             // parado, solta e pisa de novo no freio: re. Em re o freio acelera e o acelerador freia
            if (vx > 2 && c.gear > 0) solto = false; else if (std::fabs(vx) < 1 && u.brake < .05) solto = true;
            if (c.gear >= 0 && solto && std::fabs(vx) < 1 && u.brake > .3 && u.throttle < .1) c.engata(-1);
            else if (c.gear < 0 && u.throttle > .1 && vx > -.8) { c.engata(1); solto = false; }
            if (c.gear < 0) { std::swap(u.throttle, u.brake); u.throttle *= std::clamp((9 + vx) / 2, 0., 1.); }
        }
        if (freio > 0 && c.gear > 0 && !ap.plan.empty() && !c.via) {      // chega depressa demais na curva: tira o pe e freia pela velocidade prevista
            const double e = vx - ap.planned(c.s + vx * .15) * (1 - .10 * freio) * (1 - .22 * t.agua);
            if (e > 0) { u.throttle *= std::clamp(1 - e / 2.5, 0., 1.); u.brake = std::max(u.brake, freio * std::clamp(e * .22 - .10, 0., 1.)); }
        }
        const double abs = propria ? cabs : this->abs, tc = propria ? ctc : this->tc; double tr = 0, pa = 0;
        const double roda_ = std::clamp((std::fabs(std::atan2(v.y, vx)) - .22) / .18, 0., 1.);      // atravessado: ABS e tracao saem de cena. Pneu de lado nao e roda travada, e pe no fundo tem de segurar o carro
        for (int i = 0; i < 4; i++) { const Wheel &w = c.wh[i]; const double s = w.kappa / c.c.peak_k; if (s < -.25) tr = std::max(tr, std::max(-s, w.slip)); if (i >= 2 && s > .25) pa = std::max(pa, std::max(s, w.slip)); }
        if (std::fabs(vx) < 3) tr = 0; tr *= 1 - roda_; pa *= 1 - roda_;
        segura(lb, u.brake > .02 ? tr : 0, 1.35 - .35 * abs, dt, 7, 20);      // solta pouco e devolve rapido: no asfalto ondulado, soltar muito alongava a freada em 6 m
        segura(lt, u.throttle > .02 && c.gear > 0 ? pa : 0, 1.40 - .45 * tc, dt);
        luz_abs += ((abs > 0 && lb < .93 && u.brake > .05) - luz_abs) * dt / .06; luz_tc += ((tc > 0 && lt < .93 && u.throttle > .05) - luz_tc) * dt / .06;
        if (abs > 0) u.brake *= lb + (1 - lb) * roda_; if (tc > 0) u.throttle *= lt;
        if (est > 0 && vx > 8) {                                    // estabilidade: so segura o giro que passa do pedido no volante
            const double lim = c.c.mu * (9.81 + .5 * c.c.rho * c.c.cla * vx * vx / c.c.mass) / vx, ped = std::clamp(vx * c.steer / c.c.steer_ratio / (c.c.wheelbase + .0011 * vx * vx), -lim, lim), e = c.omg.z - ped;
            const double be = std::atan2(v.y, vx), folga = .10 + .10 * (1 - est), ex = e * c.omg.z > 0 ? e - std::clamp(e, -folga, folga) : 0, eb = be - std::clamp(be, -.05, .05);
            c.guina = std::clamp(-ex * 9000. + eb * 14000., -5200., 5200.) * est;      // Nm (E)
        }
    }
};
