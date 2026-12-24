#include "car.h"
static const double G = 9.80665, PI = 3.14159265358979;

void Car::reset(const Track &t, double s0, double l0, double v) {
    double h = -1; V3 p = t.at(s0, l0); TrackPoint tp = t.query(p.x, p.y, h);
    M3 r; r.z = tp.n; r.y = unit(cross(r.z, tp.dir)); r.x = cross(r.y, r.z);
    q = Quat::from(r); omg = {}; vel = r.x * v; pos = p + r.z * c.cg;
    for (int i = 0; i < 4; i++) { wh[i] = Wheel{}; wh[i].w = v / (i < 2 ? c.rf : c.rr); }
    double ratio = v / c.rr * 60 / (2 * PI); gear = 1;
    while (gear < 6 && ratio * c.gear[gear - 1] > c.rpm_max * .93) gear++;
    rpm = std::clamp(ratio * c.gear[gear - 1], c.rpm_idle, c.rpm_max);
    hint_ = tp.s; prev_s_ = s = tp.s; lat = l0; dist_ = 0; lap_time = 0; laps = 0; lap_valid = false; battery = 1; shift_t_ = 0; hit = 0; col_torque = 0; air = {}; push = twist = {}; conserta(); dir = tp.dir; buffet = 0; wall_gap = 99;
}

void Car::bate(double x, double y, double v) {
    v *= danos; if (v < 1.8) return; const int l = y > 0 ? 0 : 1; const double lado = y > 0 ? 1 : -1;
    if (x > 1.5) {
        const double a = std::min(1., (v - 1.8) / 5.5); if (a > asa[l]) { if (asa[l] < .5 && a >= .5) solta |= 1u << l; asa[l] = a; }
        if (v > 3) { const double k = std::min(.10, (v - 3) * .009); if (k > std::fabs(toe[l])) toe[l] = lado * k; } if (v > 7.5) furo[l] = true;
    } else if (x < -1.5) {
        const double a = std::min(1., (v - 3) / 8); if (a > asa[2]) { if (asa[2] < .5 && a >= .5) solta |= 4; asa[2] = a; }
        if (v > 4) { const double k = std::min(.08, (v - 4) * .008); if (k > std::fabs(toe[2 + l])) toe[2 + l] = lado * k; } if (v > 8.5) furo[2 + l] = true;
    }
    if (v > 4 && hit < .35) solta |= 8;
}

double Car::engine(double n, double thr) const {
    // Curva de potencia de turbo pequeno: torque cheio no meio, potencia maxima perto de 11500 rpm.
    double x = n / (c.rpm_max * .9583), p = c.power * std::clamp(x * (1 + 1.1 * (1 - x)) , 0., 1.02);
    double tq = std::min(c.torque_max, p / std::max(n * 2 * PI / 60, 150.)), drag = 14 + 22 * n / c.rpm_max;
    if (n > c.rpm_max) thr = 0;
    if (n < c.rpm_idle) thr = std::max(thr, std::min(1., (c.rpm_idle - n) / 400));
    return thr * (tq + drag) - drag;
}

void Car::step(const Track &t, const Controls &in, double dt) {
    M3 R = q.m(); V3 v = R.t(vel);
    const double a = c.wheelbase * (1 - c.front), b = c.wheelbase * c.front;
    const double ms = c.mass - 2 * (c.mu_f + c.mu_r), g_n = R.z.z * G;
    steer = std::clamp(in.steer, -c.steer_lock, c.steer_lock);
    const double delta = steer / c.steer_ratio;

    V3 F{}, M{};                                              // referencial do carro
    // Vacuo: o ar arrastado pelos carros a frente chega mais lento (menos arrasto e menos carga, sobretudo na frente) e em rajadas.
    if (air.turb > 1e-4) {
        const double U = std::max(10., std::fabs(v.x)), k1 = std::min(1., dt * U / 1.5), k2 = std::min(1., dt * U / 12), a1 = std::sqrt(k1 * (2 - k1)), a2 = std::sqrt(k2 * (2 - k2));
        for (int i = 0; i < 4; i++) { rng_ ^= rng_ << 13; rng_ ^= rng_ >> 17; rng_ ^= rng_ << 5; const double n = (rng_ * 4.656612873e-10 - 1) * 1.7320508; gust_[i] += -gust_[i] * (i < 2 ? k1 : k2) + (i < 2 ? a1 : a2) * n; }
    }
    const double gu = air.turb * .71 * (gust_[0] + gust_[2]), gv = air.turb * .71 * (gust_[1] + gust_[3]); buffet = std::hypot(gu, gv) * std::fabs(v.x);
    const double wall = 1 + .035 * std::exp(-std::max(0., wall_gap) / .9);          // (E) ar preso entre o carro e o muro
    auto dyn = [&](double k) { const double u = v.x * std::max(.3, 1 - k); return .5 * c.rho * u * std::fabs(u); };
    const double af = asa[0] + asa[1], qd = dyn(air.def + .3 * gu) * wall * (1 + .10 * af - .12 * asa[2]), dff = std::fabs(dyn(1.15 * air.def + gu)) * c.cla * c.aero_front * (1 - .36 * af), dfr = std::fabs(dyn(.8 * air.def + .5 * gu)) * c.cla * (1 - c.aero_front) * (1 - .55 * asa[2]), vs = v.y - gv * std::fabs(v.x);
    F.x -= qd * c.cda; F.z -= dff + dfr; M.y += dff * a - dfr * b;                  // empurra a frente para baixo: +pitch
    M.y -= qd * c.cda * .12; F.y -= .5 * c.rho * std::fabs(v.x) * vs * 1.6; M.z -= .5 * c.rho * std::fabs(v.x) * vs * -.25;
    F += R.t(push); M += twist;

    // Marchas
    if (shift_t_ > 0) shift_t_ -= dt;
    if (in.up && !up_ && gear < 6 && shift_t_ <= 0) { gear++; shift_t_ = .045; }
    if (in.down && !dn_ && gear > 1 && shift_t_ <= 0 && .5 * (wh[RL].w + wh[RR].w) * c.gear[gear - 2] * 60 / (2 * PI) < c.rpm_max * 1.02) { gear--; shift_t_ = .06; }
    up_ = in.up; dn_ = in.down;

    // Motor <-> embreagem <-> eixo traseiro travado
    const double wax = .5 * (wh[RL].w + wh[RR].w), ratio = c.gear[gear - 1], we = rpm * 2 * PI / 60;
    double thr = std::clamp(in.throttle, 0., 1.);
    const bool cutting = shift_t_ > 0;
    double te = engine(rpm, cutting ? 0 : thr);
    if (in.boost && battery > 0 && !cutting && thr > .5 && v.x > 20) { te += c.hybrid / std::max(we, 300.); battery = std::max(0., battery - dt / 6.); }
    else if (thr < .05 && v.x > 20) battery = std::min(1., battery + dt / 9.);
    double cap = 900 * (1 - std::clamp(in.clutch, 0., 1.)) * (cutting ? .35 : 1);
    if (wax * ratio < c.rpm_idle * 2 * PI / 60) cap *= std::clamp((rpm - c.rpm_idle) / 3500, 0., 1.);   // saida automatica
    double tc = std::clamp((we - wax * ratio) * .4 * c.ie / dt, -cap, cap);
    rpm = std::max(500., (we + (te - tc) / c.ie * dt) * 60 / (2 * PI));
    const double taxle = tc * ratio * c.eff;

    double fs[4], trq = 0; V3 hubF[4]; double fn[4];
    for (int i = 0; i < 4; i++) {
        Wheel &w = wh[i]; const bool f = i < 2, right = i & 1;
        const double x = f ? a : -b, y = (f ? c.track_f : c.track_r) * (right ? -.5 : .5);
        if (furo[i]) pneu[i] = std::max(0., pneu[i] - dt / .7);
        const double r0 = (f ? c.rf : c.rr) + (i == RR ? c.stagger : 0) - .045 * (1 - pneu[i]), dl = (f ? delta : 0) + toe[i];
        const V3 hub = {x, y, -c.cg + (f ? c.rf : c.rr) + w.u}; const V3 hw = pos + R * hub;
        TrackPoint tp = t.query(hw.x, hw.y, w.hint);
        const double gap = (hw.z - tp.z) * tp.n.z, comp = std::min(r0 - gap, .12);
        const V3 n = R.t(tp.n), vh = v + cross(omg, hub) + V3{0, 0, w.vu};
        w.fz = comp > 0 ? std::max(0., c.kt * comp - c.ct * dot(vh, n)) : 0;
        w.grass = t.grass(tp.s, tp.lat, tp.outer, tp.inner);
        const double cs = std::cos(dl), sn = std::sin(dl);
        V3 fwd = unit(V3{cs, sn, 0} - n * dot(V3{cs, sn, 0}, n)), side = cross(n, fwd);
        const V3 vc = v + cross(omg, {hub.x, hub.y, hub.z - gap}) + V3{0, 0, w.vu};
        const double vx = dot(vc, fwd), vy = dot(vc, side), av = std::max(std::fabs(vx), 2.);
        // Relaxacao: o escorregamento leva uma distancia para se formar
        const double mu = c.mu * (w.grass ? .45 : 1) * (.5 + .5 * pneu[i]) * (1 - c.load_sens * (w.fz / c.fz0 - 1));
        w.tan_a += (-vy - av * w.tan_a) * std::min(1., dt / c.relax_y * 1.) ;
        w.kappa += (w.w * r0 - vx - av * w.kappa) * std::min(1., dt / c.relax_x);
        w.tan_a = std::clamp(w.tan_a, -1.5, 1.5); w.kappa = std::clamp(w.kappa, -1.5, 1.5);
        const double sx = w.kappa / c.peak_k, sy = w.tan_a / c.peak_a, rho = std::hypot(sx, sy);
        w.slip = rho;
        const double D = std::max(.3, mu) * w.fz, mf = std::sin(1.5 * std::atan(1.7320508 * rho)), k = rho > 1e-6 ? D * mf / rho : D * 2.598;
        w.fx = k * sx; w.fy = k * sy;
        const V3 Fh = fwd * w.fx + side * w.fy; hubF[i] = Fh + n * w.fz;
        // Forcas horizontais entram no chassi pela area de contato; a vertical passa pela mola.
        const V3 arm{hub.x, hub.y, hub.z - gap}; V3 Fb{hubF[i].x, hubF[i].y, 0};
        F += Fb; M += cross(arm, Fb); fn[i] = hubF[i].z;
        if (f) {
            const double tp_ = c.trail_pneu * std::max(-.1, 1 - rho * .95);         // some antes do limite: o volante "alivia"
            trq -= w.fy * (c.trail_mech + tp_);
        }
        // Roda
        const double iw = f ? c.iw_f : c.iw_r + .5 * c.ie * ratio * 0, bt = std::clamp(in.brake, 0., 1.) * c.brake * (f ? c.brake_front : 1 - c.brake_front) / 2;
        double tw = -w.fx * r0 - (.012 + .05 * (1 - pneu[i])) * w.fz * r0 * std::tanh(w.w * 2) + (f ? 0 : taxle * .5);
        double nw = w.w + tw / iw * dt; const double db = bt / iw * dt;
        w.w = std::fabs(nw) <= db ? 0 : nw - std::copysign(db, nw);
        w.spin = std::fmod(w.spin + w.w * dt, 2 * PI);
    }
    const double mean = .5 * (wh[RL].w + wh[RR].w), dif = .5 * (wh[RL].w - wh[RR].w);
    const double lock = c.spool ? 1e9 : (c.lsd_pre + c.lsd_k * std::fabs(taxle)) / c.iw_r * dt, left = std::copysign(std::max(0., std::fabs(dif) - lock), dif);
    wh[RL].w = mean + left; wh[RR].w = mean - left;           // eixo travado (oval) ou autoblocante

    // Molas, amortecedores e barras. u > 0 = roda sobe em relacao ao chassi.
    const double pf = ms * G * (b - (c.mu_f - c.mu_r) * 0) / c.wheelbase / 2, pr = ms * G * a / c.wheelbase / 2;
    for (int i = 0; i < 4; i++) {
        const bool f = i < 2; const double other = wh[i ^ 1].u;
        fs[i] = (f ? pf : pr) + (f ? c.kf : c.kr) * wh[i].u + (f ? c.cf : c.cr) * wh[i].vu + (f ? c.arb_f : c.arb_r) * (wh[i].u - other) * .5 + (i == RR ? c.kr * c.jack : 0);
        fs[i] = std::max(fs[i], -2000.);
        const double x = f ? a : -b, y = (f ? c.track_f : c.track_r) * ((i & 1) ? -.5 : .5);
        F.z += fs[i]; M += cross({x, y, 0}, {0, 0, fs[i]});
    }

    // Muros: contato nos quatro cantos do carro, dos dois lados quando existirem
    hit = std::max(0., hit - dt * 3);
    TrackPoint me = t.query(pos.x, pos.y, hint_); s = me.s; lat = me.lat; dir = me.dir;
    double dr, dl; t.walls(s, dr, dl); double wr = me.outer - dr - .3, wl = me.inner + dl + .3; const double md = t.mid(s), sf = t.soft(s);
    if (md > 0) { if (lat < md + t.mid_t * .5) wl = std::min(wl, md); else wr = std::max(wr, md + t.mid_t); }   // muro do pit: vale dos dois lados
    wall_gap = std::min(lat - wr, wl - lat) - .98;
    if (lat < wr + 3.8 || lat > wl - 3.8) {
        const V3 left = V3{-me.dir.y, me.dir.x, 0};
        for (int i = 0; i < 4; i++) {
            const V3 r{i < 2 ? 1.95 : -2.1, (i & 1) ? -.98 : .98, -.2}; const double at = lat + dot(R * r, left);
            const bool rs = at < wr; const double d = rs ? wr - at : at - wl; const V3 nw = rs ? left : left * -1;
            if (d > 0) {
                const V3 vp = R * (v + cross(omg, r)); const double vn = dot(vp, nw); bate(r.x, r.y, -vn);
                const double g = rs && md * (lat - md) <= 0 ? sf : 0;       // SAFER: cede ate ~40 cm e devolve pouca energia
                const double fnm = std::clamp(4e5 * (1 - .68 * g) * d - (vn < 0 ? 1.2e4 : 1.2e4 + 2.6e4 * g) * vn, 0., 4e5 * (1 - .35 * g));
                V3 vt = vp - nw * vn; vt.z *= .15; /* raspa no muro, quase nao escala */ const V3 Fw = nw * fnm - unit(vt) * (.3 * fnm * std::min(1., len(vt)));
                const V3 fb = R.t(Fw); F += fb; M += cross(r, fb); { const double k_ = std::min(1., fnm / 4e4); const V3 en = cross(R.z, me.n); M += R.t(en * (std::min(1., 6 * len(en)) / std::max(1e-6, len(en)) * .22 * fnm)); M.x -= omg.x * 2600 * k_; M.y -= omg.y * 5200 * k_; } hit = std::max(hit, std::min(1., -vn / 12)); lap_valid = false;
            }
        }
    }
    if (wh[FL].grass && wh[FR].grass && wh[RL].grass && wh[RR].grass) lap_valid = false;

    // Carroceria no chao: so conta com o carro bem inclinado (capotando ou montado no muro)
    { const TrackPoint g0 = me; const V3 up = R.z; if (dot(up, g0.n) < .97) {
        for (int i = 0; i < 8; i++) {
            const V3 r{(i & 1) ? 2.3 : -2.3, (i & 2) ? .95 : -.95, (i & 4) ? .62 : -c.cg + .06}; const V3 w = pos + R * r; double h_ = hint_; const TrackPoint tp = t.query(w.x, w.y, h_); const double d = (tp.z - w.z) * tp.n.z; if (d <= 0) continue;
            const V3 vp = R * (v + cross(omg, r)); const double vn = dot(vp, tp.n), fn_ = std::clamp(9e4 * std::min(d, .25) - 6e3 * vn, 0., 3e4); const V3 vt = vp - tp.n * vn, Fw = tp.n * fn_ - unit(vt) * (.45 * fn_ * std::min(1., len(vt))), fb = R.t(Fw); F += fb; M += cross(r, fb);
        }
        M.x -= omg.x * 900; M.y -= omg.y * 1800; } }

    // Integracao (semi-implicita). No plano move a massa toda; na vertical, so a suspensa.
    V3 acc{F.x / c.mass, F.y / c.mass, F.z / ms};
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
    col_torque = trq / c.steer_ratio;                         // Nm no volante, sem direcao assistida

    // Cronometro
    const double L = t.length(); double ds = s - prev_s_; if (ds > L / 2) ds -= L; if (ds < -L / 2) ds += L;
    lap_time += dt; dist_ += ds;
    if (prev_s_ > L * .75 && s < L * .25) {
        if (dist_ > L * .98) { last_lap = lap_time; laps++; if (lap_valid && (best_lap == 0 || last_lap < best_lap)) best_lap = last_lap; }
        lap_time = 0; dist_ = 0; lap_valid = true;
    }
    prev_s_ = s;
}
