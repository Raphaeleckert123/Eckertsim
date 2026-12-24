    // ---- Paradas: pilotos entram, param na vaga, trocam pneus, abastecem e saem. Serve para o box ao lado da pista (oval) e para o box em via propria (rua).
    const Track *pista_ = nullptr;
    int vaga_de(int i) const { const int n = std::max(1, (int)pista_->box["vagas"]); return i == 0 ? n / 2 : (i <= n / 2 ? i - 1 : i) % n; }       // o jogador fica no meio
    double na_vaga(int i, bool via) const { const Car &c = *car[i]; const Box &b = pista_->box; const double v = b.vaga(vaga_de(i)); return via ? v - c.sp : dist(c.s, Autopilot::wrap(v, L_)); }     // metros ate parar
    bool no_box(int i) const { return drv[i].box >= 2 && (car[i]->via || car[i]->lat > at(hi_, car[i]->s) + 1.6); }
    // Quer parar? combustivel no fim, pneu gasto, dano, ou amarela com meio tanque
    void estrategia(int i) {
        Driver &d = drv[i]; const Car &c = *car[i]; if (!pista_->box.ok() || d.box || d.out || d.crash) return; if (d.lit0 > 0) { const double g = d.lit0 - c.tanque; if (g > 0) d.volta_l = d.volta_l > 0 ? .5 * (d.volta_l + g) : g; } d.lit0 = c.tanque; if (!i) return;
        const double faltam = laps ? laps - std::floor(progress(i) / L_) : 999; if (faltam < 2) return; double g = 0; for (double x : c.gasto) g = std::max(g, x);
        const bool seco = d.volta_l > 0 && c.tanque < d.volta_l * (1.7 + .6 * d.fome) && c.tanque < d.volta_l * faltam, gasto = g > .74 + .1 * d.fome && faltam > 4, dano = c.avaria() > .3, chuva = misto && ((agua > .35) != (c.composto == 2)), janela = phase == YELLOW && c.tanque < .55 * c.c.tanque && c.tanque < d.volta_l * faltam;
        if (seco || gasto || dano || chuva || janela) d.box = 1;
    }
    double agua = 0;
    // Entra no roteiro do box quando chega no trecho certo; devolve verdadeiro se o box esta guiando
    bool guiando_box(int i) {
        Driver &d = drv[i]; Car &c = *car[i]; const Box &b = pista_->box; if (!b.ok() || !d.box || d.out) return false; const bool via = b["via"] > 0;
        if (d.box == 1) { const double x = dist(b["s_in"], c.s); if (x < 0 || x > (via ? 45 : 60) || phase == FORM || (phase == YELLOW && !clear_ && c.avaria() < .3)) return false; d.box = 2; d.pass = -1; if (phase == YELLOW) queue.erase(std::remove(queue.begin(), queue.end(), i), queue.end()); }
        return true;
    }
    void guia_box(const Track &t, int i, double dt) {
        Driver &d = drv[i]; Car &c = *car[i]; Controls &u = d.u; const Box &b = t.box; const bool via = b["via"] > 0; const double v = std::max(3., c.speed()), la = 3.5 + v * .24, lv = b["lat_vaga"], l0 = b["lat_via"]; const M3 R = c.q.m(); V3 alvo; double vt;
        if (via) { double h = c.via ? c.sp : d.hbox; const TrackPoint k = t.via->query(c.pos.x, c.pos.y, h); d.hbox = h; c.sp = k.s; }
        const double f = na_vaga(i, via);                                     // positivo: ainda nao chegou
        const bool vai = d.box == 2; auto lado = [&](double x) { return vai ? smooth((30 - x) / 22) : smooth((26 + x) / 20); };       // x: metros ate a vaga naquele ponto; fora do trecho = faixa de rolagem
        const double y = l0 + (lv - l0) * std::clamp(lado(f - la), 0., 1.);
        if (via) { const double p = std::min(c.sp + la, t.via->length() - 3); double a, vp; t.via->racing(c.sp + v * .05, a, vp); alvo = t.via->at(p, y); vt = vp; }
        else {                                                                // oval: desce para a parte de dentro depois da curva 3 e reduz ate a linha de velocidade
            const double s = Autopilot::wrap(c.s + la, L_), e = b["s_ent"], q = dist(s, e), fora = b["lim1"]; double yy = y; const bool sai = d.box == 4 && dist(fora, s) > 0 && dist(fora, s) < 900;
            if (s > b["s_in"] && q > -10) yy = (1 - smooth((95 - q) / 85)) * (at(hi_, s) - .2 + (q < 600 ? .5 : 0)) + smooth((95 - q) / 85) * l0; if (sai) yy = l0 + (at(hi_, s) - l0) * smooth((dist(fora, s) - 60) / 260);
            alvo = t.at(s, yy); const double x = dist(c.s, b["lim0"]); vt = x > 0 && x < 1500 && !sai ? std::sqrt(b["vlim"] * b["vlim"] + 2 * 8.5 * std::max(0., x - 6)) : sai || (d.box == 4 && dist(fora, c.s) > 0 && dist(fora, c.s) < 900) ? 95 : b["vlim"];
        }
        if (d.box == 2 && f > -3) vt = std::min(vt, std::sqrt(2 * 7.5 * std::max(0., f - .12)));
        for (int j : near_[i]) if (drv[j].box >= 2 && !drv[j].out) {           // fila dentro do box
            const Car &o = *car[j]; const double x = dist(c.s, o.s), g = x - LEN - 1.5; if (x <= 0 || x > 60) continue; const bool parado = drv[j].box == 3; if (parado ? std::fabs(y - o.lat - (c.via ? 55 : 0)) > 2.4 : std::fabs(o.lat - c.lat) > 2.6 && !(drv[j].box == 4 && x < 14)) continue; vt = std::min(vt, g > 0 ? std::sqrt(o.speed() * o.speed() + 2 * 6 * g) : std::max(0., o.speed() - 1.));
        }
        if (d.box == 2 && f < .7 && c.speed() < .8) {
            d.box = 3; d.paradas++; const bool ultimo = laps && d.volta_l > 0; const double precisa = ultimo ? std::min(c.c.tanque, d.volta_l * (laps - std::floor(progress(i) / L_) + 1.5)) : c.c.tanque; d.enche = std::max(c.tanque, precisa); const bool dano = c.avaria() > .1;
            d.tserv = clock + std::max(dano ? 14. : 6.6 + .9 * std::fabs(rnd()), 1.2 + (d.enche - c.tanque) / 9.5); d.serv0 = clock;       // (E) ~7 s para quatro pneus e tanque cheio; asa nova leva o dobro
        }
        if (d.box == 3) {
            vt = 0; const double k = std::clamp((clock - d.serv0 - .9) / std::max(.1, d.tserv - d.serv0 - 1.2), 0., 1.); c.tanque = std::max(c.tanque, c.tanque + (d.enche - c.tanque) * std::min(1., dt * 1.2 * k + (k >= 1 ? 1 : 0)));
            bool livre = true; for (int j : near_[i]) if (drv[j].box >= 2 && drv[j].box != 3) { const double x = dist(c.s, car[j]->s); if (x < -2 && x > -22 && car[j]->speed() > 4) livre = false; }
            if (clock > d.tserv && livre) { c.tanque = std::max(c.tanque, d.enche); c.conserta(); c.pneus_novos(misto && agua > .35 ? 2 : d.comp, 55); d.lit0 = 0; d.box = 4; }
        }
        if (d.box == 4) {
            const bool fim = via ? !c.via && c.sp > b["p_volta"] - 5 && dist(b["s_volta"], c.s) > 4 : dist(b["s_volta"], c.s) > 0 && dist(b["s_volta"], c.s) < 300;
            if (fim) { d.box = 0; d.off = c.lat - at(base_, c.s); d.voff = 0; d.pass = -1; d.start = false; d.cool = misto ? clock + 1.5 : 1.5; for (double &g : d.g) g = c.lat; if (phase == YELLOW) queue.push_back(i); }
        }
        const V3 g = R.t(alvo - c.pos); u = Controls(); u.steer = 2 * g.y / std::max(4., g.x * g.x + g.y * g.y) * (c.c.wheelbase + .0009 * v * v) * c.c.steer_ratio;
        const double e = vt - c.speed(), k = std::max(c.wh[RL].slip, c.wh[RR].slip); u.throttle = vt < .3 ? 0 : std::clamp(.12 + e * .35, 0., 1.) * std::clamp(1.7 - k, .1, 1.); u.brake = vt < .3 ? .5 : std::clamp(-e * .16 - .03, 0., .9) * std::clamp(2.2 - 1.2 * std::max({c.wh[FL].slip, c.wh[FR].slip, k}), .15, 1.); if (c.speed() < 8 && vt < 8 && vt > .3) u.throttle = std::min(u.throttle, .25);
        d.up = !d.up && c.rpm > c.c.rpm_max * .97 && c.gear < 6; u.up = d.up; d.dn = !d.dn && want_down(c.c, c.rpm, c.gear); u.down = d.dn;
    }
