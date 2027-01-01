// ===== car.cpp -- o passo de fisica do carro (Car::step) e seus ajudantes =====
// O que simula: um passo completo da dinamica -- ar/aerodinamica, marchas,
// motor/embreagem/eixo, freio, as quatro rodas com pneu termico e dano,
// suspensao, muros e carroceria no chao -- terminando na integracao do chassi
// e das massas nao suspensas. Entradas: pista, Controls do passo e dt (s;
// use dt <= 0,5 ms, como pede car.h). Estado de entrada/saida e o proprio Car;
// a ficha (CarSpec) nao muda aqui. Forcas F (N) e momentos M (Nm) acumulam no
// referencial do carro e so viram aceleracao na integracao, no fim.
// Onde mexer: numero de carro, na ficha (car.h/carros/*.h); efeito isolado,
// na camada de fisica/*.h dele; constante solta daqui e (E) e vale para todos
// os carros -- mudar aqui muda a calibracao de todo mundo ao mesmo tempo.
// Teto/limite: os clamps estao junto de cada conta (curso +-0,08 m, volante
// +-steer_lock, pedais 0..1, giro minimo de 500 rpm etc.); integracao
// semi-implicita, estavel no dt pedido e sem subpasso escondido.
#include "car.h"
static const double G = 9.80665, PI = 3.14159265358979;

// --- reset: poe o carro na pista (s0/l0 em m, v em m/s), marcha e giro
// casados com a velocidade, e zera danos, temperaturas, freios, ar e tanque.
void Car::reset(const Track &t, double s0, double l0, double v) {
    double h = -1; V3 p = t.at(s0, l0); TrackPoint tp = t.query(p.x, p.y, h);
    M3 r; r.z = tp.n; r.y = unit(cross(r.z, tp.dir)); r.x = cross(r.y, r.z);
    q = Quat::from(r); omg = {}; vel = r.x * v; pos = p + r.z * c.cg;
    for (int i = 0; i < 4; i++) { wh[i] = Wheel{}; wh[i].w = v / (i < 2 ? c.rf : c.rr); }
    double ratio = v / c.rr * 60 / (2 * PI); gear = 1;
    while (gear < c.marchas && ratio * c.gear[gear - 1] > c.rpm_max * .93) gear++;
    rpm = std::clamp(ratio * c.gear[gear - 1], c.rpm_idle, c.rpm_max);
    hint_ = tp.s; prev_s_ = s = tp.s; lat = l0; dist_ = 0; lap_time = 0; laps = 0; lap_valid = false; battery = 1; shift_t_ = 0; pendente_ativo_ = false; cambio_dano = 0; cambio_erros = 0; drive = Drivetrain{}; motor.reinicia(); stall_aero.reinicia(); for (int i = 0; i < 4; i++) freio[i].reinicia(i < 2); coluna_ = {}; tq_textura = 0; hit = 0; col_torque = 0; air = {}; push = twist = {}; conserta(); via = 0; pneus_novos(composto); tanque = c.tanque; for (int i = 0; i < 3; i++) { fl[i] = 1; vfl[i] = 0; } dir = tp.dir; buffet = 0; wall_gap = 99;
}

// --- bate: registra o dano de uma pancada no ponto (x, y) do carro (m) a
// v m/s -- asa, alinhamento, furo, lata e, forte o bastante, roda arrancada.
// Abaixo de 1,8 m/s (ja com a escala de dano) nao acontece nada.
void Car::bate(double x, double y, double v) {
    v *= danos; if (v < 1.8) return; const int l = y > 0 ? 0 : 1; const double lado = y > 0 ? 1 : -1;
    if (x > 1.5) {
        const double a = std::min(1., (v - 1.8) / 5.5); if (a > asa[l]) { if (asa[l] < .5 && a >= .5) solta |= 1u << l; asa[l] = a; }
        if (v > 3) { const double k = std::min(.10, (v - 3) * .009); if (k > std::fabs(toe[l])) toe[l] = lado * k; } if (v > 7.5) furo[l] = true;
    } else if (x < -1.5) {
        amassado[3] = std::max(amassado[3], std::min(1., (v - 2) / 10));           // a asa traseira tem contato proprio, em pecas
        if (v > 4) { const double k = std::min(.08, (v - 4) * .008); if (k > std::fabs(toe[2 + l])) toe[2 + l] = lado * k; } if (v > 8.5) furo[2 + l] = true;
    }
    if (x > 1.5) amassado[0] = std::max(amassado[0], std::min(1., (v - 2) / 10)); else if (std::fabs(x) <= 1.5) amassado[1 + l] = std::max(amassado[1 + l], std::min(1., (v - 2) / 9));
    if (v > 12 && std::fabs(x) > 1.5) { const int k = (x > 0 ? 0 : 2) + l; if (!sem_roda[k]) { sem_roda[k] = true; pneu[k] = 0; furo[k] = true; solta |= 16u << k; } }     // suspensao arrebentada: roda arrancada
    if (v > 4 && hit < .35) solta |= 8;
}

// --- engine: torque do motor (Nm) no giro n (rpm) com pe thr (0..1), ja com
// arrasto interno, corte acima do giro maximo e ajuda da marcha lenta.
double Car::engine(double n, double thr) const {
    // Curva de potencia de turbo pequeno: torque cheio no meio, potencia maxima perto de 11500 rpm.
    double x = n / (c.rpm_max * .9583), p = c.power * std::clamp(x * (1 + 1.1 * (1 - x)) , 0., 1.02);
    double tq = std::min(c.torque_max, p / std::max(n * 2 * PI / 60, 150.)), drag = 14 + 22 * n / c.rpm_max;
    if (n > c.rpm_max) thr = 0;
    if (n < c.rpm_idle) thr = std::max(thr, std::min(1., (c.rpm_idle - n) / 400));
    return thr * (tq + drag) - drag;
}

// Altura do chao para rodas e fundo do carro. Em circuito misto a face do barranco e parede: alem dela ninguem ganha a altura do topo.
// --- solo_: altura/normal do chao sob um ponto (m), sem deixar a face do
// barranco virar rampa em circuito misto.
static TrackPoint solo_(const Track &t, double x, double y, double &hint) {
    TrackPoint tp = t.query(x, y, hint); if (!t.kit || std::max(tp.lat - tp.inner, tp.outer - tp.lat) < 3) return tp;
    double wr, wl; t.walls(tp.s, wr, wl); const int pn = t.pneus(tp.s); const bool e = tp.lat > 0; const double ex = tp.lat - (e ? tp.inner + wl + (pn & 2 ? .7 : .1) : tp.outer - wr - (pn & 1 ? .7 : .1));
    if (e ? ex > 0 : ex < 0) { double h = tp.s; const TrackPoint q = t.query(x + tp.dir.y * ex, y - tp.dir.x * ex, h); tp.z = q.z; tp.n = q.n; }
    return tp;
}
// --- step: o passo inteiro, na ordem das secoes comentadas abaixo.
void Car::step(const Track &pista, const Controls &in, double dt) {
    // Box em superficie propria: troca ao cruzar a borda pintada, nos dois sentidos
    if (pista.via) {
        const Box &bx = pista.box; const double Lp = pista.length(); const bool esq = bx["via_esq"] > 0;      // via_esq: o box sai e volta pelo lado esquerdo (Velopark)
        if (!via) {
            const bool ent = s > bx["s_in"] && s < bx["s_sai"] + 40, sai = s > bx["s_volta"] - 40 && s < bx["s_volta"] + 60;
            if (ent || sai) { double h = s; const TrackPoint m = pista.query(pos.x, pos.y, h); if (esq ? m.lat > m.inner + .3 : m.lat < m.outer - .3) { double g = ent ? bx["p_sai"] : bx["p_volta"]; const TrackPoint k = pista.via->query(pos.x, pos.y, g); if (k.s > 5 && k.s < pista.via->length() - 5) { via = 1; hint_ = k.s; for (Wheel &w : wh) w.hint = k.s; } } }
        } else if (hint_ < bx["p_bico0"] || hint_ > bx["p_bico1"]) {
            double h = hint_ < bx["p_bico0"] ? bx["s_sai"] : bx["s_volta"]; const TrackPoint m = pista.query(pos.x, pos.y, h);
            if ((esq ? m.lat < m.inner + .1 : m.lat > m.outer - .1) || hint_ < 4 || hint_ > pista.via->length() - 4) { via = 0; hint_ = m.s; for (Wheel &w : wh) w.hint = m.s; }
        }
        (void)Lp;
    }
    // --- Referencial e clima: t e a superficie ativa (pista ou via do box);
    // dens escala a densidade do ar (rho_ar, kg/m3) e o folego do motor.
    // v = velocidade no referencial do carro (m/s); a/b = distancia do CG aos
    // eixos dianteiro/traseiro (m); mt/ms = massa total/suspensa (kg).
    const Track &t = via ? *pista.via : pista;
    const double dens = t.clima ? t.clima->densidade() : 1, rho_ar = c.rho * dens, folego = t.clima ? .45 + .55 * dens : 1;      // ar quente ou de baixa pressao: menos asa, menos arrasto e motor mais fraco (turbo compensa em parte)
    M3 R = q.m(); V3 v = R.t(vel);
    const double a = c.wheelbase * (1 - c.front), b = c.wheelbase * c.front;
    const double mt = massa(), ms = mt - 2 * (c.mu_f + c.mu_r), g_n = R.z.z * G;
    steer = std::clamp(in.steer, -c.steer_lock, c.steer_lock);
    const double delta = steer / c.steer_ratio;

    // --- Ar/aero: vento medio + rajada do lugar (amostrada nas duas asas),
    // vacuo e turbulencia de quem vai a frente, asas que cedem com a carga,
    // mapa de altura/arfagem/guinada com stall, carga e arrasto por asa e a
    // forca lateral do vento com seus momentos. Sai em F/M (N, Nm).
    // Velocidade em relacao ao ar: vento medio (perto do chao uns 70% do medido no mastro)
    // mais a rajada do lugar, amostrada na asa dianteira e na traseira — a frente sente
    // a rajada antes da traseira, e essa diferenca gira o carro (ver aero_rajada).
    const V3 vento = t.clima ? V3{t.clima->vx(), t.clima->vy(), 0} * .7 : V3{};
    double rgf[2], rgr[2];
    { const V3 pf = pos + R * V3{a, 0, 0}, pr = pos + R * V3{-b, 0, 0};
      aero_rajada(pf.x, pf.y, vento.x, vento.y, rgf[0], rgf[1]);
      aero_rajada(pr.x, pr.y, vento.x, vento.y, rgr[0], rgr[1]); }
    const V3 rajada{(rgf[0] + rgr[0]) * .5, (rgf[1] + rgr[1]) * .5, 0};
    const double raj_dif = R.t(V3{rgf[0] - rgr[0], rgf[1] - rgr[1], 0}).y;      // rajada lateral na frente menos a da traseira (m/s)
    const V3 var_ = v - R.t(vento + rajada);
    V3 F{}, M{};                                              // referencial do carro
    // Vacuo: o ar arrastado pelos carros a frente chega mais lento (menos arrasto e menos carga, sobretudo na frente) e em rajadas.
    const double ar_sujo = air.turb * std::min(1., c.sujo_f / .6);      // a trepidacao acompanha o quanto a asa sente o ar do carro da frente
    if (ar_sujo > 1e-4) {
        const double U = std::max(10., std::fabs(v.x)), k1 = std::min(1., dt * U / 1.5), k2 = std::min(1., dt * U / 12), a1 = std::sqrt(k1 * (2 - k1)), a2 = std::sqrt(k2 * (2 - k2));
        for (int i = 0; i < 4; i++) { rng_ ^= rng_ << 13; rng_ ^= rng_ >> 17; rng_ ^= rng_ << 5; const double n = (rng_ * 4.656612873e-10 - 1) * 1.7320508; gust_[i] += -gust_[i] * (i < 2 ? k1 : k2) + (i < 2 ? a1 : a2) * n; }
    }
    const double gu = ar_sujo * .71 * (gust_[0] + gust_[2]), gv = ar_sujo * .71 * (gust_[1] + gust_[3]); buffet = std::hypot(gu, gv) * std::fabs(v.x) + len(rajada);
    const double wall = 1 + .035 * std::exp(-std::max(0., wall_gap) / .9);          // (E) ar preso entre o carro e o muro
    auto dyn = [&](double k) { const double u = var_.x * std::max(.3, 1 - k); return .5 * rho_ar * u * std::fabs(u); };
    // Asas que cedem: cada uma e uma mola com massa e pouco amortecimento; carga alta abre o angulo (menos carga e arrasto) e a rajada faz tremer (E).
    // O alvo segue a carga de verdade: guinada e stall (do passo anterior) aliviam a asa, que volta a abrir quando o fluxo recola.
    const double q0 = .5 * rho_ar * var_.x * var_.x / c.q_ref, guin_pre = std::atan2(var_.y - gv * std::fabs(v.x), std::max(8., std::fabs(var_.x))); double ced[3];
    for (int i = 0; i < 3; i++) {
        const double ar = 1 - air.def * air.df[i], ra = ar_sujo * gust_[i == 2 ? 2 : i], w0 = i < 2 ? 175 : 110;       // 28 Hz na dianteira, 17 Hz na traseira
        const double alvo = q0 * std::max(0., ar * ar + 2 * ra) * std::clamp(1 - .55 * guin_pre * guin_pre, .7, 1.) * (1 - .25 * (i < 2 ? stall_aero.frente : stall_aero.tras));
        vfl[i] += (w0 * w0 * (alvo - fl[i]) - 2 * .09 * w0 * vfl[i]) * dt; fl[i] += vfl[i] * dt; fl[i] = std::clamp(fl[i], -.5, 6.); ced[i] = std::clamp(1 - c.dobra * (i < 2 ? .022 : .030) * (fl[i] - 1), .80, 1.06);
    }
    const double tz = std::min(1., .5 * (pla[0] + pla[1]) / .12), tp3 = std::min(1., pla[2] / .15);
    asa[2] = std::max(queb[2] ? 1. : 0., std::min(1., (queb[0] ? .22 : 0) + (queb[1] ? .22 : 0) + .15 * tz + .45 * tp3));        // dano da asa traseira sai das pecas
    const double alt = 1 + .9 * (c.alt_f - c.alt_r) - 1.6 * (c.alt_f + c.alt_r), eqa = 5. * (c.alt_r - c.alt_f);                   // altura: baixo da mais carga; traseira alta poe carga na frente
    const double af = asa[0] + asa[1], qd = dyn(air.def + .3 * gu) * wall * (1 + .10 * af - .12 * asa[2]), dfe = std::fabs(dyn(c.sujo_f * air.def * air.df[0] + ar_sujo * (.5 * gust_[0] + .71 * gust_[2]))) * .5 * c.cla * alt * (c.aero_front * (1 + eqa)) * (1 - .72 * asa[0]) * ced[0], dfd = std::fabs(dyn(c.sujo_f * air.def * air.df[1] + ar_sujo * (.5 * gust_[1] + .71 * gust_[2]))) * .5 * c.cla * alt * (c.aero_front * (1 + eqa)) * (1 - .72 * asa[1]) * ced[1],
        dff = dfe + dfd, dfr = std::fabs(dyn(c.sujo_r * air.def * air.df[2] + .5 * gu)) * c.cla * alt * (1 - c.aero_front * (1 + eqa)) * (1 - .55 * asa[2]) * (.45 + .55 * ced[2]), vs = var_.y - gv * std::fabs(v.x);
    const double uf_ = .5 * (wh[FL].u + wh[FR].u) - .5 * dff / c.kf, ur_ = .5 * (wh[RL].u + wh[RR].u) - .5 * dfr / c.kr, guin_ = std::atan2(vs, std::max(8., std::fabs(var_.x)));
    AeroFatores afm = aero_mapa(c.aero, uf_, ur_, guin_, c.wheelbase);
    { const AeroFatores st = stall_aero.passo(uf_, ur_, guin_, dt); afm.frente *= st.frente; afm.tras *= st.tras; afm.arrasto *= st.arrasto; }   // stall com histerese
    const double dff2 = dff * afm.frente, dfr2 = dfr * afm.tras;
    // Arrasto com a asa dianteira cedendo tambem (pouco: ela e baixa) e momento de
    // arfagem do arrasto agindo acima do CG, na mesma conta da forca (E).
    const double arrasto_fx = -qd * afm.arrasto * c.cda * (.55 + .45 * ced[2]) * (.94 + .03 * (ced[0] + ced[1]));
    M.x += (dfe - dfd) * -.45 * afm.frente; F.x += arrasto_fx; F.z -= dff2 + dfr2; M.y += dff2 * a - dfr2 * b + arrasto_fx * .12;                  // empurra a frente para baixo: +pitch
    { const AeroLateral lat_a = aero_lateral(rho_ar, var_.x, vs);   // vento de lado: empurra, rola e gira pelo centro de pressao
      F.y += lat_a.fy; M.x += lat_a.mx; M.z += lat_a.mz + .45 * rho_ar * std::fabs(var_.x) * raj_dif; }   // rajada que chegou na frente e nao na traseira (E)
    F += R.t(push); M += twist; M.z += guina;

    // --- Marchas: manual em H (passa pelo neutro, recusa e raspa sem
    // embreagem/carga/giro casado, money shift danifica) ou sequencial
    // (corte breve e toque de acelerador na reducao). shift_t_ e o relogio.
    // Marchas
    if (shift_t_ > 0) shift_t_ -= dt;
    if (c.cambio == 1) {
        // Manual em H: a troca passa pelo neutro e leva o tempo da mao na alavanca.
        // Sem abrir a embreagem (ou tirar a carga/casar o giro no heel-and-toe) a
        // alavanca recusa, raspa e acumula dano; dano 1 quebra o cambio no neutro.
        // Sair da marcha pede embreagem ou alivio; entrar na outra pede embreagem ou giro casado, e a mao espera o giro
        // chegar por ate 0,6 s. E nessa espera, em neutro, que o autoblip sobe o giro e o autolift deixa cair.
        if (pendente_ativo_) esperou_ += dt;
        if (pendente_ativo_ && shift_t_ <= 0) {
            const double giro_alvo = giro_tracao() * relacao(c, pendente_) * 60 / (2 * PI), dif = std::fabs(giro_alvo - rpm) / c.rpm_max; const bool livre = pendente_ <= 0 || parte_neutro_ || in.clutch > .62 || dif < (sobe_troca_ ? .18 : .09);
            if (livre || esperou_ > .6) {
                gear = pendente_; pendente_ativo_ = false; if (!livre) { cambio_erros++; cambio_dano = std::min(1., cambio_dano + cambio_dano_erro(std::clamp(in.throttle, 0., 1.)) * danos); }      // entrou raspando
                if (gear > 0 && giro_alvo > c.rpm_max * 1.05) { cambio_erros++; cambio_dano = std::min(1., cambio_dano + std::min(.5, (giro_alvo / c.rpm_max - 1.05) * 2) * danos); }   // money shift: reduziu cedo demais (E)
                if (cambio_dano >= 1) gear = 0;
            }
        }
        const bool quer_subir = in.up && !up_, quer_descer = in.down && !dn_;
        if ((quer_subir || quer_descer) && shift_t_ <= 0 && !pendente_ativo_ && cambio_dano < 1) {
            const int alvo = gear + (quer_subir ? 1 : -1);
            const bool cabe = quer_subir ? (gear >= 0 && gear < c.marchas) : (gear > 1 || (gear >= 0 && std::fabs(v.x) < (gear ? 3. : 1.5)));
            if (cabe) {
                if (alvo == 0 || gear == 0 || cambio_sai(in.clutch, in.throttle)) {
                    parte_neutro_ = gear == 0; sobe_troca_ = quer_subir; esperou_ = 0; pendente_ = alvo; pendente_ativo_ = true; gear = 0; shift_t_ = cambio_tempo_troca(quer_subir); toque_ = false;   // heel-and-toe e do piloto: sem toque automatico
                } else {
                    cambio_erros++; cambio_dano = std::min(1., cambio_dano + cambio_dano_erro(std::clamp(in.throttle, 0., 1.)) * danos);
                    shift_t_ = .18;   // raspou e recusou: a marcha fica (E)
                    if (cambio_dano >= 1) gear = 0;
                }
            }
        }
    } else {
        if (in.up && !up_ && gear < c.marchas && shift_t_ <= 0 && (gear >= 0 || v.x > -3)) { gear++; shift_t_ = .045; toque_ = false; }
        if (in.down && !dn_ && gear <= 1 && gear >= 0 && std::fabs(v.x) < (gear ? 3. : 1.5) && shift_t_ <= 0) { gear--; shift_t_ = .12; toque_ = false; }       // 1a, neutro, re
        else if (in.down && !dn_ && gear > 1 && shift_t_ <= 0 && giro_tracao() * c.gear[gear - 2] * 60 / (2 * PI) < c.rpm_max * 1.02) { gear--; shift_t_ = .06; toque_ = true; }
    }
    up_ = in.up; dn_ = in.down;

    // --- Motor/embreagem/eixo: torque do motor com lag de turbo, corte
    // termico, hibrido (boost/recarga), TC e consumo; capacidade da
    // embreagem pelo pedal (manual) ou automatica na saida (sequencial);
    // o deslizamento aquece a embreagem e o eixo elastico entrega as rodas.
    // Motor <-> embreagem <-> eixo traseiro travado
    const double wax = giro_tracao(), ratio = relacao(c, gear), we = rpm * 2 * PI / 60;
    double thr = std::clamp(in.throttle, 0., 1.);
    const bool cutting = shift_t_ > 0 && c.cambio != 1;   // manual: quem corta e o pe do piloto
    if (tanque <= 0) thr = 0;
    double te = engine(rpm, cutting ? (toque_ && we < wax * ratio && rpm < c.rpm_max * .97 ? 1 : 0) : thr); if (te > 0) te *= folego; { const double fm = motor.passo(thr, rpm / c.rpm_max, v.x, t.clima ? t.clima->ar : 22, air.def, som_motor(c.som).turbo, dt); if (te > 0) te *= fm; }   // lag do turbo e corte termico (atras de outro carro esquenta)
    if (te > 0) tanque = std::max(0., tanque - te * we * c.queima * consumo * dt);
    if (in.boost && battery > 0 && !cutting && thr > .5 && v.x > 20) { te += c.hybrid / std::max(we, 300.); battery = std::max(0., battery - dt / 6.); }
    else if (thr < .05 && v.x > 20 && battery < 1) { battery = std::min(1., battery + dt / 9.); te -= .6 * c.hybrid / std::max(we, 300.); }        // recarrega na freada e segura um pouco o eixo
    if (te > 0 && c.tc > 0) te *= 1 - tc_corte(std::max(wh[c.fwd ? FL : RL].kappa, wh[c.fwd ? FR : RR].kappa), c.peak_k, std::fabs(v.x), c.tc * elet_tc);   // TC corta o torque quando patina
    double cap;
    if (c.cambio == 1) cap = c.emb_cap * drive.capacidade() * embreagem_acoplamento(std::clamp(in.clutch, 0., 1.), c.emb_ponto, c.emb_faixa) * (gear ? 1 : 0);   // pedal com ponto de acoplamento, sem saida automatica
    else {
        cap = 900 * drive.capacidade() * (1 - std::clamp(in.clutch, 0., 1.)) * (cutting ? .35 : 1) * (gear ? 1 : 0);
        if (wax * ratio < c.rpm_idle * 2 * PI / 60) cap *= std::clamp((rpm - c.rpm_idle) / 3500, 0., 1.);   // saida automatica
    }
    double tce = std::clamp((we - wax * ratio) * .4 * c.ie / dt, -cap, cap);
    rpm = std::max(500., (we + (te - tce) / c.ie * dt) * 60 / (2 * PI));
    drive.embreagem(tce, we - wax * ratio, dt);
    const double taxle = drive.passo(tce * ratio * c.eff, dt);   // eixo elastico: em regime entrega o pedido

    // --- Freio e composto: bias vivo (migra com o fade de cada eixo, travado
    // em 0,35..0,75) e a janela de temperatura do composto montado (duro,
    // macio, chuva ou rua) que as rodas vao usar. fs[] guarda a forca de
    // suspensao de cada roda para a integracao; hubF/fn, a forca no cubo.
    double fs[4], trq = 0, tqp = 0, aqua_frente = 0; const double bias_vivo = std::clamp(c.brake_front + migracao_bias(.5*(freio[FL].fator()+freio[FR].fator()), .5*(freio[RL].fator()+freio[RR].fator())), .35, c.fwd ? .90 : .75); V3 hubF[4]; double fn[4];
    const Piso *const chao = t.piso && !via ? t.piso.get() : nullptr;
    const bool pneu_rua_ = composto == 3 && c.pneu_rua; const PneuRua prua0 = pneu_rua_fatores(c.pneu_rua); const double tbom_ = pneu_rua_ ? prua0.t_bom : composto == 2 ? c.t_bom - 32 : c.t_bom, jan_ = pneu_rua_ ? prua0.janela : composto == 2 ? c.janela + 14 : c.janela, queda_ = pneu_rua_ ? prua0.queda : c.queda * (composto == 2 ? 1.7 : 1);
    // --- Rodas/pneu (uma por vez, FL/FR/RL/RR): geometria viva e raio
    // efetivo, chao e superficie sob a roda, carga vertical do pneu,
    // aderencia (temperatura, desgaste, sujeira, pressao, cambagem, agua,
    // aquaplanagem), relaxacao do escorregamento, patch de 5 pontos,
    // carcaca, calor/desgaste/dano, flat spot e as forcas no chassi/FFB.
    for (int i = 0; i < 4; i++) {
        Wheel &w = wh[i]; const bool f = i < 2, right = i & 1;
        const double x = f ? a : -b, y = (f ? c.track_f : c.track_r) * (right ? -.5 : .5);
        if (furo[i]) pneu[i] = std::max(0., pneu[i] - dt / (estouro[i] ? .06 : .7)); susto[i] = std::max(0., susto[i] - dt);
        double cam_ef = f ? c.cam_f : c.cam_r, d_conv = 0; geometria_roda(f ? c.geo.frente : c.geo.tras, w.u, (wh[f ? FR : RR].u - wh[f ? FL : RL].u) / (f ? c.track_f : c.track_r), right ? -1 : 1, cam_ef, cam_ef, d_conv);
        const double r0 = (f ? c.rf : c.rr) + (i == RR ? c.stagger : 0) - (sem_roda[i] ? .16 : .045 * (1 - pneu[i])) - (plat[i] > 1e-5 ? plat[i] * std::exp(-std::pow(std::remainder(wh[i].spin - platg[i], 2 * PI) / .24, 2)) : 0), dl = (f ? delta : 0) + d_conv + toe[i] + (f ? c.conv_f : c.conv_r) * (right ? 1 : -1);
        const V3 hub = {x, y, -c.cg + (f ? c.rf : c.rr) + w.u}; const V3 hw = pos + R * hub;
        TrackPoint tp = solo_(t, hw.x, hw.y, w.hint); w.s = tp.s; w.lat = tp.lat; w.outer = tp.outer; w.inner = tp.inner; w.visto = !via; tp.z += t.rugosidade(tp.s, tp.lat) * (w.grass ? 3 : 1);
        const double gap = (hw.z - tp.z) * tp.n.z, comp = std::min(r0 - gap, .12);
        const double larg = f ? c.larg_f : c.larg_r, perfil = f ? c.perfil_f : c.perfil_r, dim = larg / .28;   // dimensoes do pneu; nominal .28/.45 neutro
        w.cam = cam_ef; w.toe = dl - (f ? delta : 0);   // geometria viva p/ animacao de suspensao
        const V3 n = R.t(tp.n), vh = v + cross(omg, hub) + V3{0, 0, w.vu};
        w.fz = comp > 0 ? std::max(0., c.kt * std::sqrt(dim) * std::pow(.45 / perfil, .3) * (.35 + .65 * pr[i]) * comp - c.ct * dot(vh, n)) : 0;   // largo e perfil baixo: carcaca mais dura (E)           // a pressao faz a maior parte da rigidez
        w.grass = t.grass(tp.s, tp.lat, tp.outer, tp.inner); w.brita = w.grass && t.brita(tp.s, tp.lat); w.terra = w.grass && t.terra(tp.s, tp.lat);
        const double cs = std::cos(dl), sn = std::sin(dl);
        V3 fwd = unit(V3{cs, sn, 0} - n * dot(V3{cs, sn, 0}, n)), side = cross(n, fwd);
        const V3 vc = v + cross(omg, {hub.x, hub.y, hub.z - gap}) + V3{0, 0, w.vu};
        const double vx = dot(vc, fwd), vy = dot(vc, side), av = std::max(std::fabs(vx), 2.);
        const bool vivo = chao && !w.grass; const Piso::Lugar aqui = vivo ? chao->lugar(tp.s, tp.lat) : Piso::Lugar(); const double filme = vivo && t.clima ? Piso::le(chao->a, aqui) : 0, ag = vivo && t.clima ? std::min(1., filme / 1.2) : t.agua, tpis = vivo && t.clima ? Piso::le(chao->T, aqui) : t.clima ? (t.piso ? t.piso->tmed : t.clima->ar + 10) : 37, tar = t.clima ? t.clima->ar : 22;
        // Relaxacao: o escorregamento leva uma distancia para se formar
        const PneuRua prua = pneu_rua_ ? prua0.com_gomo(faixa[i].sem_desenho(prua0.gomo)) : prua0;      // o desenho some muito antes do pneu
        // Aderencia: temperatura, desgaste, sujeira, pressao, cambagem e agua (E)
        const double fora_t = std::max(0., std::fabs(tb[i] - tbom_) - jan_) / queda_, gt = 1 - std::min(.30, .22 * fora_t * fora_t), gd = (1 - faixa[i].perda()) * dano_pneu[i].fator(), gp = 1 - .35 * (pr[i] - 1) * (pr[i] - 1) * 4, cam = cam_ef;
        const double carrega = (w.fy > 0) == right ? 1 : -1, gc = 1 - 1.1 * carrega * cam - 9 * cam * cam, chuva = composto == 2 ? .80 - .10 * ag - .10 * (1 - ag) : 1 - (ag > .02 ? .10 + .34 * ag : 0), chuva_ = !t.clima ? chuva : composto == 2 ? .80 - .07 * ag : pneu_rua_ ? 1 - prua.molhado * std::sqrt(ag) : 1 - .50 * std::sqrt(ag);      // liso perde muito logo no umido; o de chuva quase nao sente
        const double lamina = filme > .12 ? std::sqrt(dim) * ( std::clamp((filme - .12) / 1.35, 0., 1.) * std::clamp((std::fabs(vx) - 12) / 26, 0., 1.) * (composto == 2 ? .38 : pneu_rua_ ? prua.lamina : 1) * std::clamp(1.5 - .5 * w.fz / c.fz0, .6, 1.4)) : 0, gpis = t.clima ? 1 - std::clamp(.0008 * (tpis - 37), -.025, .035) : 1;      // aquaplanagem: agua funda, velocidade e pouco peso; asfalto quente demais escorrega
        if (i == 0) quente_ = gt; else quente_ = std::min(quente_, gt); { const double g = gd * (1 - .16 * sujo[i]) * (1 - 12 * plat[i]) * ciclo[i].fator(); inteiro_ = i == 0 ? g : std::min(inteiro_, g); }
        double sup[5] = {1, 1, 1, 1, 1}; if (f) zebra_roda_[i] = !via && t.liso(tp) == 2 ? (right ? -1 : 1) : 0;   // dianteira na zebra, p/ o FFB vivo   // superficie por ponto do patch: tinta/zebra molhada so derruba quem esta nela
        if (t.clima && !via && !w.terra && (t.agua > .003 || filme > .01)) { auto liso_em = [&](const TrackPoint &q) { const int k = t.liso(q); return k ? 1 - (k == 1 ? .64 : .72) * std::min(1., std::max(filme / .045, t.agua * 9)) : 1.; };
            sup[0] = sup[3] = sup[4] = liso_em(tp);
            for (int lado_ = 0; lado_ < 2; lado_++) { const V3 off = R * (side * (lado_ ? .4 * larg : -.4 * larg)); double h_ = w.hint; sup[lado_ ? 2 : 1] = liso_em(solo_(t, hw.x + off.x, hw.y + off.y, h_)); } }
        // mu efetivo da roda: superficie, ar no pneu, sensibilidade a carga,
        // temperatura/desgaste/pressao/sujeira, composto, flat spot, borracha
        // na pista, ciclo termico e aquaplanagem -- tudo multiplicando c.mu.
        const double mu = c.mu * (w.terra ? .55 * (1 - .62 * ag) : w.grass ? .45 * (1 - (t.clima ? .66 : .3) * (t.clima ? std::min(1., 6 * t.agua) : ag)) : chuva_) * (.5 + .5 * pneu[i]) * (1 - c.load_sens * (w.fz / c.fz0 - 1)) * gt * gd * gp * (1 - .16 * sujo[i]) * (composto == 1 ? 1.018 : pneu_rua_ ? prua.mu : 1) * (sem_roda[i] ? .3 : 1) * (1 - 12 * plat[i]) * (vivo ? chao->adere(aqui, ag) : 1) * gpis * ciclo[i].fator() * (1 - .92 * std::min(1., lamina));   // contato_fator e liso agora vivem por ponto no patch5
        const double relax = c.relax_y * std::clamp(std::pow(.28 / larg, .3), .8, 1.25) *   // largo responde mais rapido de lado (E)
             (pneu_rua_ ? prua.relax : 1) * std::clamp(.85 + .15 * w.fz / c.fz0, .8, 1.15) * (1.6 - .6 * pr[i]) * contato_comprimento(pr[i], w.fz / c.fz0) * (1 + 1.6 * std::min(1., lamina)); if (f) aqua_frente = std::max(aqua_frente, std::min(1., lamina)); ciclo[i].passo(tb[i], tbom_);          // carcaca mais carregada ou murcha demora mais para responder
        w.tan_a += (-vy - av * w.tan_a) * std::min(1., dt / relax);
        w.kappa += (w.w * r0 - vx - av * w.kappa) * std::min(1., dt / (c.relax_x * std::sqrt(r0 / .315) * (pneu_rua_ ? prua.relax : 1)));
        const double kdef = c.amort_pneu > 0 ? c.amort_pneu * (w.w * r0 - vx - av * w.kappa) / c.relax_x : 0;   // a borracha que ainda esta torcendo ja empurra: sem isto a roda leve vai e volta a uns 20 Hz na primeira
        w.tan_a = std::clamp(w.tan_a, -1.5, 1.5); w.kappa = std::clamp(w.kappa, -1.5, 1.5);
        const double sx = (w.kappa + kdef) / (c.peak_k * (pneu_rua_ ? prua.pico_lon : 1)), sy = w.tan_a / (c.peak_a * (pneu_rua_ ? prua.pico_lat : 1)), rho = std::hypot(sx, sy);   // rua: pico largo, progressivo
        w.slip = rho;
        const double D = std::max(.3, mu) * w.fz;
        const double sy_p = f ? sy : traseira_sy_suave(sy);   // traseira: queda pos-pico progressiva, pico intacto
        const Patch5 patch = patch5(D, w.fz, f ? c.pacejka_f : c.pacejka_r, sx, sy_p,
            omg.z / (av * c.peak_k), -omg.z / (av * c.peak_a), pr[i], w.fz / c.fz0, cam, right ? -1 : 1,
            termo[i].tb, tb[i], tbom_, jan_, queda_, sup, .5 * larg, .11 * std::sqrt(r0 / .315) * contato_comprimento(pr[i], w.fz / c.fz0));   // meia-largura e meio-comprimento reais do pneu
        w.fx = patch.fx; w.fy = patch.fy * gc + (f ? c.pacejka_f : c.pacejka_r).cambagem * D * cam * (right ? -1 : 1);
        if (!f) w.fy *= recupera[i].passo(w.tan_a, rho, dt);   // contraestercou/aliviou: aderencia volta em rampa
        // Escorregando de vez, o atrito aponta contra o movimento da borracha no chao. Pela razao dos escorregamentos (os dois no limite) saia em diagonal e o carro atravessado deslizava como no gelo.
        if (rho > 1.5) { const double gx = w.w * r0 - vx, gy = -vy, g = std::hypot(gx, gy), m = std::clamp((rho - 1.5) / 3, 0., 1.) * std::clamp(g / 1.5, 0., 1.); if (g > .1) { const double ff = std::hypot(w.fx, w.fy); double ex = w.fx * (1 - m) + ff * gx / g * m, ey = w.fy * (1 - m) + ff * gy / g * m; const double n_ = std::hypot(ex, ey); if (n_ > 1) { w.fx = ex * ff / n_; w.fy = ey * ff / n_; } } }
        // Carcaca: afunda, anda de lado e torce como mola; o apoio desloca junto com ela
        const double ky = 330e3 * (.4 + .6 * pr[i]) * (.3 + .7 * pneu[i]), kz = std::min(1., dt / .006); def[i][0] = comp > 0 ? comp : 0; def[i][1] += (w.fy / ky - def[i][1]) * kz; def[i][2] += (w.fx * r0 / 34e3 - def[i][2]) * kz;
        // Calor: trabalho do escorregamento e da flexao aquecem; ar, asfalto e agua esfriam. A pressao segue a carcaca.
        const double Ps = std::fabs(w.fx * w.kappa * av) + std::fabs(w.fy * w.tan_a * av), va = std::fabs(vx), amb = .72 * tar + .28 * tpis - (t.clima ? 0 : 6 * ag);
        const double mole = t.clima && composto == 2 ? 1 + .75 * (1 - std::min(1., ag / .15)) : 1;      // pneu de chuva no seco: borracha macia em blocos altos que dobram e cozinham; a agua apaga isso
        // Pneu quente evapora ate a lamina fina, e isso leva muito calor embora: por isso passar na agua resolve
        double rep[3]; termo_reparticao(cam + (f ? c.cam_fab_f : c.cam_fab_r), w.fy, w.fz, right ? -1 : 1, rep);
        {
          const double resf = 18 + 1.15 * va + (26 + 1.3 * va) * (t.clima ? std::max(ag, .75 * std::min(1., filme / .25) * std::clamp((tb[i] - 45) / 25, 0., 1.)) : ag);
          const double flex = std::pow(perfil / .45, .5);   // perfil alto flexiona e esquenta mais (E)
          termo[i].passo(dt, c.esquenta * (pneu_rua_ ? prua.esquenta : 1) * mole * (.42 * Ps + .0062 * flex * w.fz * va), c.esquenta * (pneu_rua_ ? prua.esquenta : 1) * mole * .0062 * flex * w.fz * va + aro_calor_w(freio[i].t, tc[i], ag, f), resf * std::sqrt(dim * r0 / .315), (12 + .32 * va) * std::sqrt(dim * r0 / .315), amb, rep, dim * r0 / .315);   // area/massa termica pela dimensao
          tb[i] = termo[i].media_b(); ti[i] = termo[i].media_i(); tc[i] = termo[i].media_c(); }
        pr[i] = (f ? c.psi_f : c.psi_r) * (termo[i].gas() + 273) / ((pneu_rua_ ? prua.t_bom : c.t_bom) - 5 + 273) * pneu[i];
        { const double dgasto = dt * Ps * 2.6e-8 / std::sqrt(dim) * c.gasta * desgaste * (composto == 1 ? 1.5 : composto == 2 ? 1 + 5 * (1 - ag) : pneu_rua_ ? prua.gasta : 1) * (1 + (composto == 2 ? std::max(0., tb[i] - c.t_bom + 14) / 7 : pneu_rua_ ? std::max(0., tb[i] - 95) / 18 : std::max(0., tb[i] - c.t_bom - 25) / 30));   // rua quente demais esfarela (E)
          const double apoio = w.fz > 1 ? std::clamp(w.fy * (right ? 1 : -1) / w.fz, -1., 1.) : 0; double onde[3] = {0, 0, 0}; if (!w.grass && faixa[i].toca(def[i][0], larg / 2, cam + (f ? c.cam_fab_f : c.cam_fab_r), pr[i], apoio)) { faixa[i].gasta(dgasto * (1 + .8 * dano_pneu[i].bolha)); faixa[i].zonas(onde); }
          dano_pneu[i].passo(dgasto, onde, tb[i], .45 * tc[i] + .55 * ti[i], tbom_, jan_, Ps, va, ag, dt); gasto[i] = std::min(1., faixa[i].media()); }   // desgaste por setor, graining e blistering
        if (faixa[i].pior() >= 1 && desgaste > 0 && !furo[i] && va > 5) { furo[i] = estouro[i] = true; susto[i] = .12; solta |= 8; hit = std::max(hit, 1.); }   // acabou a borracha numa faixa: a lona rasga e o pneu estoura
        if (w.grass && va > 3) sujo[i] = std::min(1., sujo[i] + dt * (w.terra ? 3 + 3 * ag : 3)); else sujo[i] = std::max(0., sujo[i] - dt * va / 350);
        if (vivo && va > 3) {                            // deixa borracha, varre e gruda bolinhas
            rng_ ^= rng_ << 13; rng_ ^= rng_ >> 17; rng_ ^= rng_ << 5; sujo[i] = std::min(std::max(sujo[i], .5), sujo[i] + dt * va / 80 * Piso::le(chao->m, aqui)); t.piso->rola(tp.s, tp.lat, Ps * dt, va * dt, w.fy > 0 ? -1 : 1, (rng_ & 1023) / 1023.); if (t.clima) t.piso->corta(tp.s, tp.lat, va * dt, Ps * dt * .5); }
        // Roda travada: o atrito come sempre o mesmo ponto da borracha. Marcada, ela tende a travar outra vez no mesmo lugar.
        if (desgaste > 0 && !w.grass && va > 4 && std::fabs(w.w * r0) < .12 * va && w.fz > 200) { if (plat[i] < 2e-4) platg[i] = w.spin; plat[i] = std::min(.0040, plat[i] + dt * std::fabs(w.fx) * va * 6e-9 * desgaste * (1 - .5 * ag)); } else if (plat[i] > 0) plat[i] = std::max(0., plat[i] - dt * Ps * 1.2e-11);
        const V3 Fh = fwd * w.fx + side * w.fy; hubF[i] = Fh + n * w.fz;
        // Forcas horizontais entram no chassi pela area de contato; a vertical passa pela mola.
        const V3 arm{hub.x, hub.y + def[i][1] * -.5, hub.z - gap}; V3 Fb{hubF[i].x, hubF[i].y, 0}; if (w.brita) { const double vh_ = std::hypot(vx, vy); Fb += (fwd * vx + side * vy) * (-.38 * w.fz / std::max(vh_, 2.)); }      // a roda afunda e empurra as pedras (E)
       
        F += Fb; M += cross(arm, Fb); M.z += patch.mz; fn[i] = hubF[i].z;   // Mz do patch em 5 pontos
        if (f) {
            const double tp_ = ffb_mz_trail(c.trail_pneu, rho, w.kappa) * c.ffb_mz;         // some antes do limite: o volante "alivia"
            trq -= w.fy * (ffb_trail_mech_vivo(c.trail_mech, w.u) + tp_); tqp -= w.fy * tp_;
            trq += (right ? 1 : -1) * ffb_scrub_vivo(c.raio_scrub, w.u, cam_ef) * (w.fx + std::sin(ffb_caster_vivo(c.caster, w.u)) * w.fz);      // o curso muda a geometria; uma roda contra a outra: ondulacao, zebra, freada torta e roda travando
        }
        // --- Torque na roda: freio da roda (pedal x bias x ABS x mordida do
        // disco, Nm) aquecendo o disco; tracao do eixo atras; resistencia ao
        // rolamento e pneu murcho segurando; integra o giro w (rad/s) sem
        // deixar o freio inverter o sinal num passo so.
        // Roda
        const double iw = f ? c.iw_f : c.iw_r + .5 * c.ie * ratio * 0, bt = std::clamp(in.brake, 0., 1.) * c.brake * (f ? bias_vivo : 1 - bias_vivo) / 2 * abs_fator(w.kappa, c.peak_k, std::fabs(vx), c.abs * elet_abs) * freio[i].fator();   // ABS solta a roda que trava; disco frio/fade morde menos
        freio[i].passo(bt, w.w, vx, tar, air.def, ag, f, dt);
        double tw = -w.fx * r0 - (.012 * rolamento_fator(pr[i], tb[i], tbom_, w.fz / c.fz0) + .05 * (1 - pneu[i])) * w.fz * r0 * (std::fabs(w.w) > 11 ? std::copysign(1., w.w) : std::tanh(w.w * 2)) + (f == c.fwd ? taxle * .5 : 0);
        double nw = w.w + tw / iw * dt; const double db = bt / iw * dt;
        w.w = std::fabs(nw) <= db ? 0 : nw - std::copysign(db, nw);
        w.spin += w.w * dt; if (std::fabs(w.spin) >= 2 * PI) w.spin = std::fmod(w.spin, 2 * PI);
    }
    // --- Diferencial: eixo travado iguala as traseiras; autoblocante deixa
    // diferenca ate o que a pre-carga + rampa seguram neste passo.
    Wheel &te_ = wh[c.fwd ? FL : RL], &td_ = wh[c.fwd ? FR : RR]; const double mean = .5 * (te_.w + td_.w), dif = .5 * (te_.w - td_.w);
    const double lock = c.spool ? 1e9 : (c.lsd_pre + c.lsd_k * std::fabs(taxle)) * diferencial_fator(taxle) / (c.fwd ? c.iw_f : c.iw_r) * dt, left = std::copysign(std::max(0., std::fabs(dif) - lock), dif);
    te_.w = mean + left; td_.w = mean - left;           // eixo travado (oval) ou autoblocante

    // --- Suspensao: forca vertical de cada canto (N) = peso estatico + mola
    // + batente progressivo + amortecedor por curva + barra + weight jacker,
    // com piso de -2000 N (a suspensao nao puxa o chassi para baixo sem fim).
    // Molas, amortecedores e barras. u > 0 = roda sobe em relacao ao chassi.
    const double ms0 = c.mass - 2 * (c.mu_f + c.mu_r), pf = ms0 * G * b / c.wheelbase / 2, pr_ = ms0 * G * a / c.wheelbase / 2;
    for (int i = 0; i < 4; i++) {
        const bool f = i < 2; const double other = wh[i ^ 1].u;
        fs[i] = (f ? pf : pr_) + (f ? c.kf : c.kr) * wh[i].u + batente_forca(wh[i].u, f ? c.kf : c.kr) + amortecedor_forca(f ? c.cf : c.cr, wh[i].vu) + (f ? c.arb_f : c.arb_r) * (wh[i].u - other) * .5 + (i == RR ? c.kr * c.jack : 0);
        fs[i] = std::max(fs[i], -2000.);
        const double x = f ? a : -b, y = (f ? c.track_f : c.track_r) * ((i & 1) ? -.5 : .5);
        F.z += fs[i]; M += cross({x, y, 0}, {0, 0, fs[i]});
    }

    // --- Muros: posicao na pista (s/lat), folga ate o muro (wall_gap, m) e
    // contato dos pontos do carro (rodas, bico, traseira e asa traseira em
    // pecas) com concreto, SAFER, pilha de pneus/barranco e muro do box:
    // forca normal com teto, atrito raspando, dano via bate() e volta
    // invalidada. Longe do muro esta secao nao faz nada.
    // Muros: contato nos quatro cantos do carro, dos dois lados quando existirem
    hit = std::max(0., hit - dt * 3);
    TrackPoint me = t.query(pos.x, pos.y, hint_); s = me.s; lat = me.lat; dir = me.dir;
    if (via) { const Box &bx = pista.box; const double Lp = pista.length(), dp = bx["p_volta"] - bx["p_sai"], ds_ = std::fmod(bx["s_volta"] - bx["s_sai"] + Lp, Lp); sp = me.s; lp = me.lat; s = std::fmod(bx["s_sai"] + (sp - bx["p_sai"]) / dp * ds_ + Lp, Lp); lat = lp - 55; }
    const double sl_ = me.s, la_ = me.lat; double dr, dl; t.walls(sl_, dr, dl); const double fol = t.kit ? 0 : .3;      // no oval o muro desenhado fica 30 cm atras da medida do arquivo; nas outras pistas, em cima dela
    double wr = me.outer - dr - fol, wl = me.inner + dl + fol; const int pn_ = t.pneus(sl_); if (const int pn = pn_) { if (pn & 1) wr -= Track::PNEU_FUNDO - fol; if (pn & 2) wl += Track::PNEU_FUNDO - fol; } const double md = t.mid(sl_), sf = t.soft(sl_);
    if (md > 0) { if (la_ < md + t.mid_t * .5) wl = std::min(wl, md); else wr = std::max(wr, md + t.mid_t); }   // muro do pit: vale dos dois lados
    wall_gap = std::min(la_ - wr, wl - la_) - c.sil->meia;
    double inc_ = 0; if (t.kit) { double r0, l0, r1, l1; t.walls(sl_ - 1, r0, l0); t.walls(sl_ + 1, r1, l1); inc_ = la_ - wr < wl - la_ ? (r0 - r1) * .5 : (l1 - l0) * .5; if (std::fabs(inc_) < .25) inc_ = 0; } const double cinc_ = 1 / std::sqrt(1 + inc_ * inc_);
    double toca[3] = {0, 0, 0};
    const bool quina = t.quina(sl_);
    if (quina || la_ < wr + 4.2 || la_ > wl - 4.2) {
        const V3 left = V3{-me.dir.y, me.dir.x, 0};
        const Silhueta &sil = *c.sil;      // bico, rodas e traseira do proprio carro
        for (int i = 0; i < 8; i++) {
            V3 r{sil.cantos[i].x, sil.cantos[i].y, t.kit ? std::min(0., .25 - c.cg) : -.2};      /* o bico encosta a uns 25 cm do chao; mais baixo que isso a batida de frente levantava o carro leve */ bool pneu = pn_ & (la_ - wr < wl - la_ ? 1 : 2); if (pneu) {      // pneus com barranco atras: contato na altura do centro de massa e no plano do chao, inclinado ou nao
                const V3 fr = std::fabs(R.x.z) < .9 ? unit(V3{R.x.x, R.x.y, 0}) : V3{1, 0, 0}, es{-fr.y, fr.x, 0}; r = R.t(fr * r.x + es * (r.y * std::max(.6, std::fabs(R.z.z)))); }
            const double at = la_ + dot(R * r, left);
            bool rs = at < wr; pneu = pn_ & (rs ? 1 : 2); double d = (rs ? wr - at : at - wl) * cinc_; V3 nw = inc_ ? unit((rs ? left : left * -1) + V3{me.dir.x, me.dir.y, 0} * (rs ? -inc_ : inc_)) : rs ? left : left * -1;
            if (quina && !(md > 0 && (at < wr || la_ < md + t.mid_t * .5))) { rs = at < 0; d = t.no_muro(pos + R * r, sl_, rs, nw, &pneu); }
            if (d > 0) {
                const V3 vp = R * (v + cross(omg, r)); const double vn = dot(vp, nw); bate(r.x, r.y, -vn);
                const double g = pneu ? (t.barranco() ? 1.6 : 0) : rs && md * (la_ - md) <= 0 ? sf : 0, duro = g > 1 ? 0 : std::max(0., d - (g > 0 ? .45 : .12));      // duro: concreto (ou o SAFER no fim do curso) nao deixa o carro entrar
                // SAFER: cede ate ~40 cm e devolve pouca energia
                const double face = g > 1 ? 1.6e6 * std::max(0., d - .4) : 0;      // d conta da face da terra, ja atras dos pneus: terra compacta, endurece com o quanto o carro afunda
                const double fnm = std::clamp(4e5 * std::max(.16, 1 - .68 * g) * d - (vn < 0 ? (g > 1 ? 3.5e3 : 1.2e4) : 1.2e4 + 2.6e4 * g) * vn + (g > 1 ? 5e5 * std::max(0., d - .1) : 0) + face + 9e5 * duro, 0., 9e5 * std::min(.3, duro) + 4e5 * (1 - .35 * g) + (g > 1 ? 8e5 * std::clamp(d - .3, 0., .5) : 0) + face);      // g > 1: o pneu amassa e o barranco segura
                V3 vt = vp - nw * vn; vt.z *= .15; /* raspa no muro, quase nao escala */ const V3 Fw = nw * fnm - unit(vt) * (.3 * fnm * std::min(1., len(vt)));
                const V3 fb = R.t(Fw); F += fb; M += cross(r, fb); { const double k_ = std::min(1., fnm / 4e4); const V3 en = cross(R.z, me.n); M += R.t(en * (std::min(1., 6 * len(en)) / std::max(1e-6, len(en)) * .22 * fnm)); M.x -= omg.x * 2600 * k_; M.y -= omg.y * 5200 * k_; } hit = std::max(hit, std::min(1., -vn / 12)); lap_valid = false;
            }
        }
        // Asa traseira encosta antes do resto quando a traseira vem primeiro: a lateral dobra, depois os planos; volta se foi pouco, entorta ou quebra se foi muito
        for (int i = 0; i < 3; i++) if (!queb[i] && danos > 0) {
            const V3 r{i < 2 ? -2.62 : -2.52, i == 0 ? .56 : i == 1 ? -.56 : 0, .50}; const double at = la_ + dot(R * r, left) , d = std::max(wr - at, at - wl) - pla[i]; if (d <= 0) continue;
            const bool rs = wr - at > at - wl; const V3 nw = rs ? left : left * -1, vp = R * (v + cross(omg, r)); const double vn = dot(vp, nw), kf_ = i < 2 ? 3.2e4 : 6.5e4, fn_ = std::clamp(kf_ * d - 700 * vn, 0., 1.1e4); toca[i] = d;
            const V3 fb = R.t(nw * fn_); F += fb; M += cross(r, fb);
        }
    }
    for (int i = 0; i < 3; i++) {
        ela[i] = toca[i] > 0 ? toca[i] : ela[i] * std::exp(-dt * 30); const double cede = i < 2 ? .035 : .045, rompe = i < 2 ? .11 : .16;       // ate 3,5 cm volta; daqui em diante entorta; 11 cm arranca a lateral, 16 cm os planos
        if (toca[i] > cede) pla[i] += (toca[i] - cede) * std::min(1., dt * 60) * danos * .8;
        if (!queb[i] && (toca[i] + pla[i] > rompe)) { queb[i] = true; solta |= i == 2 ? 4u : 8u; if (i == 2) for (int k = 0; k < 2; k++) queb[k] = true; }
    }
    if (wh[FL].grass && wh[FR].grass && wh[RL].grass && wh[RR].grass) lap_valid = false;

    // --- Carroceria no chao: contato dos cantos da carroceria quando o carro
    // esta bem inclinado (capotando/montado), com atrito e amortecimento de
    // rolagem/arfagem para nao girar para sempre.
    // Carroceria no chao: so conta com o carro bem inclinado (capotando ou montado no muro)
    { const TrackPoint g0 = me; const V3 up = R.z; if (dot(up, g0.n) < .97) {
        for (int i = 0; i < 8; i++) {
            const V3 r{(i & 1) ? 2.3 : -2.3, (i & 2) ? .95 : -.95, (i & 4) ? .62 : -c.cg + .06}; const V3 w = pos + R * r; double h_ = hint_; const TrackPoint tp = solo_(t, w.x, w.y, h_); const double d = (tp.z - w.z) * tp.n.z; if (d <= 0) continue;
            const V3 vp = R * (v + cross(omg, r)); const double vn = dot(vp, tp.n), fn_ = std::min(1., c.mass / 900) * std::clamp(9e4 * std::min(d, .25) - 6e3 * vn, 0., 3e4); const V3 vt = vp - tp.n * vn, Fw = tp.n * fn_ - unit(vt) * (.45 * fn_ * std::min(1., len(vt))), fb = R.t(Fw); F += fb; M += cross(r, fb);
        }
        M.x -= omg.x * 900; M.y -= omg.y * 1800; } }

    // --- Integracao: F/M viram aceleracao linear (m/s2) e angular (rad/s2,
    // com o acoplamento giroscopico entre eixos); cada massa nao suspensa
    // integra o curso contra a forca do pneu e a da suspensao, com o curso
    // travado em +-0,08 m; depois velocidade, posicao e orientacao, o
    // amortecimento de parado, e a saida do FFB (pneu/geometria/textura/
    // zebra pela coluna elastica, em Nm no volante).
    // Integracao (semi-implicita). No plano move a massa toda; na vertical, so a suspensa.
    V3 acc{F.x / mt, F.y / mt, F.z / ms};
    V3 al{(M.x - (c.izz - c.iyy) * omg.y * omg.z) / c.ixx, (M.y - (c.ixx - c.izz) * omg.z * omg.x) / c.iyy, (M.z - (c.iyy - c.ixx) * omg.x * omg.y) / c.izz};
    for (int i = 0; i < 4; i++) {
        const bool f = i < 2; const double mu = f ? c.mu_f : c.mu_r;
        const double x = f ? a : -b, y = (f ? c.track_f : c.track_r) * ((i & 1) ? -.5 : .5);
        const double body = acc.z + al.x * y - al.y * x;
        wh[i].vu += ((fn[i] - fs[i]) / mu - body) * dt; wh[i].u += wh[i].vu * dt;
        const double lim = std::clamp(wh[i].u, -.08, .08); if (lim != wh[i].u) { wh[i].u = lim; wh[i].vu = 0; }
    }
    (void)g_n;
    vel += (R * acc + V3{0, 0, -G}) * dt; omg += al * dt; pos += vel * dt; q.spin(omg, dt);
    if (v.x < 1.5 && in.throttle < .02 && std::fabs(v.y) < .5) { double k = std::exp(-dt * 4); vel = vel * k; }
    tq_pneu = tqp / c.steer_ratio; tq_geo = (trq - tqp) / c.steer_ratio; { const double e = .5 * (wh[FL].vu - wh[FR].vu); zebra += (e - zebra) * std::min(1., dt * 400); }
    { const double sup = wh[FL].brita || wh[FR].brita ? 1. : wh[FL].terra || wh[FR].terra ? .7 : wh[FL].grass || wh[FR].grass ? .45 : 0; const int g = plat[FL] > plat[FR] ? FL : FR;
      const double zv = (zebra_roda_[FL] + zebra_roda_[FR]) * .5;   // uma roda na zebra puxa pro lado dela; as duas, batem juntas
        zebra_viva += (ffb_zebra(pista.rib, std::fabs(v.x), dist_, zv) * ffb_g_zebra - zebra_viva) * std::min(1., dt * 160);   // filtro ~25 Hz: impacto sem serrilha
        tq_textura = ffb_teto_macio(ffb_textura(zebra, sup, std::fabs(v.x), plat[g], wh[FL].spin, wh[g].spin - platg[g], c.ffb_textura) * ffb_g_textura + zebra_viva, 7);   // teto macio anti-clipping
      col_torque = coluna_.passo(trq * (1 - .55 * aqua_frente) / c.steer_ratio * ffb_assistencia(c.ffb_assist, std::fabs(v.x)) + tq_textura, dt, c.ffb_coluna); }      // Nm no volante, pela coluna

    // --- Cronometro: tempo da volta (s) e distancia (m) pelo cruzamento da
    // linha; volta so conta se andou a pista quase toda, e o melhor tempo so
    // entra com a volta valida (sem muro, sem grama nas quatro rodas).
    // Cronometro
    const double L = pista.length(); double ds = s - prev_s_; if (ds > L / 2) ds -= L; if (ds < -L / 2) ds += L;
    lap_time += dt; dist_ += ds;
    if (prev_s_ > L * .75 && s < L * .25) {
        if (dist_ > L * .98) { last_lap = lap_time; laps++; if (lap_valid && (best_lap == 0 || last_lap < best_lap)) best_lap = last_lap; }
        lap_time = 0; dist_ = 0; lap_valid = true;
    }
    prev_s_ = s;
}
