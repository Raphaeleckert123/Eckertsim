    // ---- Circuito misto e de rua: linha calculada, freada atras de quem vai na frente, passagem por dentro e respeito a quem esta ao lado. Sem safety car por enquanto.
    Autopilot ref_ap_; std::vector<double> ritmo_, lado_; std::vector<int> volta_pista_;
    void setup_misto(const Track &t, int slot) {
        const int n = (int)car.size(); ref_ap_ = Autopilot(); ref_ap_.prepare(t, car[0]->c); ritmo_.assign(n, 1); lado_.assign(n, 0); volta_pista_.assign(n, 0); queue.resize(n); crew.clear(); lastp_.assign(n, 0); rule = 0;
        for (int i = 0; i < n; i++) {
            const int k = i == 0 ? slot : i - 1 < slot ? i - 1 : i; Driver &r = drv[i]; Car &c = *car[i]; r.row = k / 2; r.col = k % 2; r.lane = r.col ? -3.2 : 3.2; queue[k] = i; ritmo_[i] = (i ? .955 - .0016 * k + .006 * rnd() : .945) * (i ? nivel : 1);
            c.reset(t, L_ - 95 - 9.5 * k, r.lane, VLARGA); r.sl = c.s; r.v0 = VLARGA; r.off = r.lane - at(base_, c.s); tl_[i].assign(cells_, (float)r.lane); tt_[i].assign(cells_, -1e9f);
        }
        look();
    }
    static constexpr double VLARGA = 30;
public:
    int volta_pista_n(int i) const { return misto ? volta_pista_[i] : 0; }
private:
    void pensa_misto(int i) {
        if (drv[i].out) return; const double T = .01; Car &c = *car[i]; Driver &d = drv[i]; const double v = c.speed(), la = 4 + v * .24, base = at(base_, c.s + la), lo = at(lo_, c.s + la), hi = at(hi_, c.s + la); double vl = 200, mn = lo, mx = hi, gap = 1e9; int blo = -1;
        for (int j : near_[i]) {
            if (drv[j].out) continue; const Car &o = *car[j]; const double x = dist(c.s, o.s), dl = o.lat - c.lat, g = x - LEN;
            if (std::fabs(x) < LEN + 1.2) { if (dl > 0) mx = std::min(mx, o.lat - 2.35); else mn = std::max(mn, o.lat + 2.35); if (x < LEN * .6 || std::fabs(dl) > 1.7) continue; }
            if (x <= 0 || x > 110) continue; const double meu = std::clamp(at(base_, o.s) + d.off, at(lo_, o.s), at(hi_, o.s)), w = std::min(1., x / 45); if (std::fabs(o.lat - (c.lat * (1 - w) + meu * w)) > 2.2) continue;
            const double r = g - 1.6 - .09 * v, u = o.speed(), lim = r > 0 ? std::sqrt(u * u + 2 * 8. * r) : std::max(0., u + 1.2 * r); if (lim < vl) vl = lim; if (g < gap) { gap = g; blo = j; }
        }
        const double aqui = ref_ap_.planned(c.s), adiante = ref_ap_.planned(c.s + 25 + v * 1.1); double alvo = base;
        if (d.pass >= 0) { const double x = dist(c.s, car[d.pass]->s); if (drv[d.pass].out || x < -LEN - 3 || x > 45 || clock > d.cool || (adiante < 28 && x > LEN * .5)) { d.pass = -1; d.cool = clock + 2; } }
        if (d.pass < 0 && blo >= 0 && phase == GREEN && clock > d.cool && gap < 4 + .45 * v && v > 22 && adiante > .72 * std::min(aqui, v + 8) && ritmo_[i] * aqui > car[blo]->speed() - 1) {
            double k = 0; for (double x = 30; x < 420 && std::fabs(k) < 1 / 70.; x += 6) k = at(k_, c.s + x);              // lado de dentro da proxima curva
            const Car &o = *car[blo]; const double re = hi - o.lat, rd = o.lat - lo; double s = k > 0 ? 1 : -1; if ((s > 0 ? re : rd) < 2.6) s = -s; if ((s > 0 ? re : rd) > 2.6) { d.pass = blo; lado_[i] = s; d.cool = clock + 7; d.passes++; }
        }
        if (d.pass >= 0) alvo = car[d.pass]->lat + lado_[i] * 2.75; if (phase == FORM) alvo = d.lane;
        if (mn > mx) mn = mx = .5 * (mn + mx); alvo = std::clamp(std::clamp(alvo, mn, mx), lo, hi); const double q = clock < green + 6 ? .8 : 2.8; d.off += std::clamp((alvo - base - d.off) * 1.6, -q, q) * T;
        const double fora = std::fabs(d.off), dano = c.avaria() > .45 ? .75 : 1; d.vlim = std::min(vl, phase == FORM ? VLARGA : 200.); d.v0 = v; d.limit = ritmo_[i] * (1 - .012 * std::min(fora, 4.)) * (1 - .35 * c.air.def) * dano;
    }
    void guia_misto(const Track &t, int i) {
        if (drv[i].out) return; Car &c = *car[i]; Driver &d = drv[i]; Controls &u = d.u; const double v = std::max(5., c.speed()), la = 4 + v * .24, s = c.s + la, y = std::clamp(at(base_, s) + d.off, at(lo_, s), at(hi_, s)); const V3 g = c.q.m().t(t.at(Autopilot::wrap(s, L_), y) - c.pos);
        u = Controls(); u.steer = 2 * g.y / (g.x * g.x + g.y * g.y) * (c.c.wheelbase + .0011 * v * v) * c.c.steer_ratio; const V3 vb = c.q.m().t(c.vel); const double be = vb.y / std::max(10., vb.x), ex = be - std::clamp(be, -.05, .05); u.steer += ex * c.c.steer_ratio;
        const double e = std::min(ref_ap_.planned(c.s + v * .06) * d.limit, d.vlim) - v, k = std::max(c.wh[RL].slip, c.wh[RR].slip); u.throttle = std::clamp(.5 + e * .5, 0., 1.) * std::clamp(1.9 - k, .12, 1.); u.brake = std::clamp(-e * .22 - .15, 0., 1.) * std::clamp(2.2 - 1.2 * std::max({c.wh[FL].slip, c.wh[FR].slip, k}), .15, 1.);
        d.up = !d.up && c.rpm > c.c.rpm_max * .98 && c.gear < 6 && k < 1.3; u.up = d.up; d.dn = !d.dn && want_down(c.c, c.rpm, c.gear); u.down = d.dn;
    }
    void controla_misto(const Track &t, bool human) {
        const double T = .01; const int n = (int)car.size(); int lead = 0; for (int i = 0; i < n; i++) if (place[i] == 0) lead = i;
        if (phase == FORM && car[lead]->s > L_ - 40) { phase = GREEN; green = clock; } if (phase == FORM && clock > 12) { phase = GREEN; green = clock; }
        for (int i = 0; i < n; i++) if (!drv[i].out) {
            Driver &d = drv[i]; Car &c = *car[i]; const double v = c.speed(); d.still = v < 3.5 ? d.still + T : 0;
            if ((i || !human) && d.still > 4) {                                      // preso ou virado: volta a linha quando houver espaco (provisorio, ate ter resgate nas ruas)
                bool livre = true; for (int j = 0; j < n; j++) if (j != i && !drv[j].out) { const double x = dist(c.s, car[j]->s); if (x > -45 && x < 14) livre = false; }
                if (livre || d.still > 14) { if (++volta_pista_[i] > 3) { d.out = true; c.pos.z -= 60; continue; } const double s = c.s; c.reset(t, s, at(base_, s), 10); if (c.avaria() > .1) c.conserta(); d.off = 0; d.pass = -1; d.still = 0; d.sl = c.s; }
            }
            if (laps && !d.fin && phase == GREEN && (over || i == lead) && lastp_[i] > 0 && std::floor(progress(i) / L_) > std::floor(lastp_[i] / L_) && (over || progress(i) >= laps * L_)) { d.fin = clock; over = true; }
            lastp_[i] = progress(i);
        }
    }
