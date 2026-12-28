    // ---- Paradas: pilotos entram, param na vaga, trocam pneus, abastecem e saem. Serve para o box ao lado da pista (oval) e para o box em via propria (rua).
    const Track *pista_ = nullptr;
public:
    int vaga_de(int i) const { const int n = std::max(1, (int)pista_->box["vagas"]); if ((int)car.size() * 2 <= n) return (2 * i + 1) % n; return ((i == 0 ? n / 2 : i <= n / 2 ? i - 1 : i) + (n > (int)car.size() ? 1 : 0)) % n; }       // o jogador fica no meio
private:
    double na_vaga(int i, bool via) const { const Car &c = *car[i]; const Box &b = pista_->box; const double v = tipo && tem_garagem() ? b["gar_s0"] + b.vaga_gar(garagem_de(i)) + RAIO : b.vaga(vaga_de(i)); return via ? v - c.sp : dist(c.s, Autopilot::wrap(v, L_)); }     // metros ate parar
    bool no_box(int i) const { return drv[i].box >= 2 && (car[i]->via || car[i]->lat > at(hi_, car[i]->s) + 1.6); }
    // Quer parar? combustivel no fim, pneu gasto, dano, ou amarela com meio tanque
    void estrategia(int i) {
        if (tipo) return;
        Driver &d = drv[i]; const Car &c = *car[i]; if (!pista_->box.ok() || d.box || d.out || d.crash) return; if (d.lit0 > 0) { const double g = d.lit0 - c.tanque; if (g > 0) d.volta_l = d.volta_l > 0 ? .5 * (d.volta_l + g) : g; } d.lit0 = c.tanque; if (!bot(i)) return; if (d.fin > 0) { if (misto && (int)car.size() <= (int)pista_->box["vagas"]) d.box = 1; return; }      // depois da bandeirada: recolhe para o box
        const double faltam = voltas_que_faltam(i); if (faltam < 2) return; double g = 0; for (double x : c.gasto) g = std::max(g, x); if (g > d.gasto0 && d.gasto0 >= 0) d.volta_g = std::max(.6 * d.volta_g, g - d.gasto0); d.gasto0 = g;
        const bool seco = d.volta_l > 0 && c.tanque < d.volta_l * (1.7 + .6 * d.fome) && c.tanque < d.volta_l * faltam, gasto = (g > .74 + .1 * d.fome && faltam > 4) || (d.volta_g > 0 && g + d.volta_g * (2.2 + .3 * d.fome) > 1 && g + d.volta_g * faltam > 1), dano = c.avaria() > .3, chuva = misto && de_chuva(c.composto) != (c.composto == 2), janela = phase == YELLOW && c.tanque < .55 * c.c.tanque && c.tanque < d.volta_l * faltam;
        if (seco || gasto || dano || chuva || janela) d.box = 1;
    }
    double agua = 0;
    // Pneu de chuva ou liso? Olha a agua na pista, a chuva de agora e a que chega em poucos minutos; so troca com folga, para nao ficar entrando e saindo
    bool de_chuva(int comp) const {
        const Clima *k = pista_->clima.get(); if (!k) return agua > .35; const double ja = k->chuva, vem = std::max(k->chuva_em(k->cx, k->cy, 90), k->chuva_em(k->cx, k->cy, 180)); return comp == 2 ? agua > .045 || ja > .3 || vem > 2 : (agua > .10 && ja > .5) || (ja > .3 && vem > 6);
    }
    double piso_box(const Car &c, double v) const { return pista_->clima && !c.via ? pista_->confia(c.s, c.lat, v, c.composto) * (c.composto == 2 ? c.quente_ : 1) : 1; }
public:
    void molha(double a) { agua = a; }      // o tempo muda durante a prova
private:
    // Entra no roteiro do box quando chega no trecho certo; devolve verdadeiro se o box esta guiando
    bool guiando_box(int i) {
        Driver &d = drv[i]; Car &c = *car[i]; const Box &b = pista_->box; if (!b.ok() || !d.box || d.out) return false; const bool via = b["via"] > 0;
        if (d.box == 1) { const double x = dist(b["s_in"], c.s); if (x < 0 || x > (via ? 15 : 60) || phase == FORM || (phase == YELLOW && !clear_ && c.avaria() < .3)) return false; if (d.fin > 0 || tipo) for (int j = 0; j < (int)car.size(); j++) if (j != i && drv[j].box == 2) { const double g = via ? (car[j]->via ? car[j]->sp : 0) : dist(c.s, car[j]->s); if (g > -5 && g < (misto ? 48 : 90)) return false; }      /* entrada cheia depois da bandeirada: da mais uma volta */ if (tipo && !misto) for (int j = 0; j < (int)car.size(); j++) if (j != i && !drv[j].out && std::fabs(dist(c.s, car[j]->s)) < 16 && car[j]->lat > c.lat) return false; d.box = 2; d.pass = -1; if (via) d.hbox = b["p_in"]; d.lat0 = c.lat - at(base_, c.s); d.sbox0 = c.s; if (phase == YELLOW) queue.erase(std::remove(queue.begin(), queue.end(), i), queue.end()); }
        return true;
    }
    void guia_box(const Track &t, int i, double dt) {
        Driver &d = drv[i]; Car &c = *car[i]; Controls &u = d.u; const Box &b = t.box; const bool via = b["via"] > 0; const double v = std::max(3., c.speed()); double la = 3.5 + v * .24; const double gw = piso_box(c, v); const double lv = b["lat_vaga"], l0 = b["lat_via"]; const M3 R = c.q.m(); V3 alvo; double vt;
        if (via) { double h = c.via ? c.sp : d.hbox; const TrackPoint k = t.via->query(c.pos.x, c.pos.y, h); d.hbox = h; c.sp = k.s; }
        const double f = na_vaga(i, via);                                     // positivo: ainda nao chegou
        const bool vai = d.box == 2; bool viz = false; for (int j : near_[i]) if (vai && drv[j].box >= 2 && drv[j].box < 4) { const double g = f - na_vaga(j, via) + (via ? c.sp - car[j]->sp : -dist(c.s, car[j]->s)); viz |= std::fabs(g) > 1 && g > 0 && g < 16; }      // vizinho de tras ocupado: entra mais fechado e devagar
        bool frente = false; if (d.box == 4) for (int j : near_[i]) if ((drv[j].box == 3 || drv[j].box == 5) && std::fabs(car[j]->lat - c.lat) < 6) { const double x = via ? car[j]->sp - c.sp : dist(c.s, car[j]->s); frente |= x > 1 && x < 16; }      // vizinho parado na frente: sai esterçando, devagar
        if (frente) la = 3.2 + v * .1;
        const double sl = frente ? 6 : std::max(12., 1.15 * b["passo"]);          // sai da vaga dentro do espaco ate o vizinho da frente
        auto lado = [&](double x) { return vai ? smooth(viz ? (1.2 * b["passo"] - x) / (1.2 * b["passo"] - 2.6) : (30 - x) / 22) : smooth(1 + x / sl); };       // x: metros ate a vaga naquele ponto; fora do trecho = faixa de rolagem
        if (viz && f < 24 && b["passo"] < 13) la = 2.2 + v * .16;
        const double y = l0 + (lv - l0) * std::clamp(lado(f - la), 0., 1.);
        if (via) { const double p = std::min(c.sp + la, t.via->length() - 3); double a, vp; t.via->racing(c.sp + v * .05, a, vp); alvo = t.via->at(p, y); vt = vp * std::min(1., std::sqrt(c.c.mu * c.c.uso / 1.679)); }      // a via foi medida com o MC40: carro com menos pneu entra mais devagar
        else {                                                                // oval: desce para a parte de dentro depois da curva 3 e reduz ate a linha de velocidade
            const double e = b["s_ent"], fora = b["lim1"], aq = b["aquece"], x1 = dist(fora, c.s); bool sai = false;
            auto rota = [&](double s) { const double q = dist(s, e), x0 = dist(fora, s); double yy = y; sai = d.box == 4 && x0 > 0 && x0 < 1700;
            if (s > b["s_in"] && q > -10) yy = (1 - smooth((95 - q) / 85)) * (at(hi_, s) - .2 + (q < 600 ? .5 : 0)) + smooth((95 - q) / 85) * (misto ? y : l0);
            if (vai && misto) { const double y0 = at(base_, s) + d.lat0; yy = y0 + (yy - y0) * smooth((dist(d.sbox0, s) - 4) / 165); }      // deixa a linha de corrida aos poucos: o golpe de volante joga o carro na grama
            if (sai && aq > 0) { const double m = at(hi_, s) + 1.25 + b["aq_off"]; yy = l0 + (m - l0) * smooth((x0 - 50) / 70); yy += (at(hi_, s) - yy) * smooth((s - aq - 60) / 280); }      // faixa de aquecimento por dentro das curvas 1 e 2; entra na reta oposta
            else if (sai && b["sai_off"] > 0) { const double m = at(hi_, s) + 1.2 + b["sai_off"]; yy = l0 + (m - l0) * smooth((x0 + 5) / 55); yy += (at(hi_, s) - yy) * smooth((x0 - 175) / 75); }      // saida estreita: acompanha o asfalto colado na zebra
            else if (sai) yy = l0 + (at(hi_, s) - l0) * smooth((x0 - 60) / 260);
            return t.at(s, yy); };
            alvo = rota(Autopilot::wrap(c.s + la, L_)); const double x = dist(c.s, b["lim0"]); vt = x > 0 && x < 1500 && !sai ? std::sqrt(b["vlim"] * b["vlim"] + 2 * (misto ? 5.5 * gw : 8.5) * std::max(0., x - (misto ? 22 : 6))) : sai || (d.box == 4 && dist(fora, c.s) > 0 && dist(fora, c.s) < 1700) ? (aq > 0 && c.s < aq + 40 ? 58 : 95) : b["vlim"];
            if (d.box == 4 && x1 > -90 && x1 < 1700) {                       // na saida, a velocidade vem do raio do proprio caminho
                const double a = c.c.mu * c.c.uso * 9.81 * .80 * (misto ? std::clamp(c.quente_ / .9, .6, 1.) : 1), h = 14; V3 p0 = rota(Autopilot::wrap(c.s, L_)), p1 = rota(Autopilot::wrap(c.s + h, L_));
                for (double x = h; x < 150; x += h) { const V3 p2 = rota(Autopilot::wrap(c.s + x + h, L_)); const double ax = p1.x - p0.x, ay = p1.y - p0.y, bx = p2.x - p1.x, by = p2.y - p1.y, la1 = std::hypot(ax, ay), lb1 = std::hypot(bx, by), k = std::fabs(ax * by - ay * bx) / std::max(1e-6, la1 * lb1 * .5 * (la1 + lb1)); vt = std::min(vt, std::sqrt(a / std::max(k, 1e-4) + 2 * 5 * x)); p0 = p1; p1 = p2; }
            }
        }
        if (c.no_box(t) == 2) vt = std::min(vt, b["vlim"] + 0.);      // o limite vale ate a linha do fim, tambem para quem ja esta saindo
        if (gw < .97 && misto && !c.via && vai) vt = std::min(vt, .96 * std::sqrt(gw) * ref(i).planned(c.s + 6));
        if (misto && !via && vai) vt = std::min(vt, .94 * ref(i).planned(c.s + v * .1));      // sai da linha de corrida ainda na curva: entra um pouco mais devagar
        if (d.box == 2 && f < -4 && f > -400 && c.speed() > 2) d.box = 4;             // passou da vaga: segue pela faixa, sai e tenta de novo na outra volta
        if (frente && f > -9) vt = std::min(vt, 4.5);
        if (viz && f < 26) vt = std::min(vt, b["passo"] < 13 ? 7. : 9.);
        if (d.box == 2 && f > -3) vt = std::min(vt, std::sqrt(2 * 7.5 * std::max(0., f - .12)));
        for (int j : near_[i]) if (drv[j].box >= 2 && !drv[j].out) {           // fila dentro do box
            const Car &o = *car[j]; const double x = dist(c.s, o.s), g = x - (guiado(j) && o.lat < 27 && drv[j].box > 5 ? 14. : LEN + 1.5); if (x <= 0 || x > std::max(60., c.speed() * 1.9)) continue; const double yo = c.via ? l0 + (lv - l0) * std::clamp(drv[j].box == 3 || drv[j].box == 5 ? 1. : drv[j].box == 6 ? .5 : drv[j].box == 2 ? smooth((30 - na_vaga(j, via)) / 22) : 0., 0., 1.) : o.lat, ym = l0 + (lv - l0) * std::clamp(lado(f - x + 1.5), 0., 1.); const double larg = drv[j].box > 5 ? 4.4 : 2.15; const bool livre = std::fabs(ym - yo) > larg && std::fabs(c.via ? 9 : o.lat - c.lat) > 2.15; if (livre && !(drv[j].box == 4 && x < 14)) continue;      // cruza o meu caminho ate a vaga?
            vt = std::min(vt, misto ? (g > .22 * v ? std::sqrt(o.speed() * o.speed() + 2 * 4.5 * (g - .22 * v)) : std::max(0., o.speed() + 1.2 * (g - .22 * v))) : g > 0 ? std::sqrt(o.speed() * o.speed() + 2 * 6 * g) : std::max(0., o.speed() - 1.));
        }
        if (tipo && d.box == 2 && f < .7 && c.speed() < .8) { parou_no_box(i); return; }
        if (d.box == 2 && f < .7 && c.speed() < .8) {
            d.box = 3; d.paradas++; const bool ultimo = (laps || tempo_prova > 0) && d.volta_l > 0; const double precisa = ultimo ? std::min(c.c.tanque, d.volta_l * (voltas_que_faltam(i) + 1.5)) : c.c.tanque; d.enche = std::max(c.tanque, precisa); const bool dano = c.avaria() > .1;
            d.tserv = clock + std::max(dano ? 14. : 6.6 + .9 * std::fabs(rnd()), 1.2 + (d.enche - c.tanque) / 9.5); d.serv0 = clock; if (d.jent >= 0 && d.jk >= 0) d.tserv = std::max(d.tserv, d.jent + parada_minima() - ((via ? b["lim1"] - c.sp : dist(c.s, b["lim1"])) / b["vlim"] + .5));       /* parada obrigatoria: espera o tempo minimo, contando o caminho ate a saida */ // (E) ~7 s para quatro pneus e tanque cheio; asa nova leva o dobro
        }
        if (d.box == 3) {
            vt = 0; const double k = std::clamp((clock - d.serv0 - .9) / std::max(.1, d.tserv - d.serv0 - 1.2), 0., 1.); c.tanque = std::max(c.tanque, c.tanque + (d.enche - c.tanque) * std::min(1., dt * 1.2 * k + (k >= 1 ? 1 : 0)));
            bool livre = true; for (int j : near_[i]) if (drv[j].box >= 2 && drv[j].box != 3) { const double x = dist(c.s, car[j]->s); if (x < -2 && x > -22 && car[j]->speed() > 4) livre = false; }
            if (clock > d.tserv && livre && d.fin <= 0) { c.tanque = std::max(c.tanque, d.enche); c.conserta(); if (misto && de_chuva(c.composto)) c.pneus_novos(2, 55); else c.pneus_novos(d.comp, misto ? 80 : 55); d.lit0 = 0;      /* no misto, a mesma temperatura que o jogo da a quem joga: com 55 graus o pneu nunca voltava a esquentar e todos escapavam na curva 2 */ d.box = 4; }
        }
        if (d.box == 4) {
            const bool fim = via ? !c.via && c.sp > b["p_volta"] - 5 && dist(b["s_volta"], c.s) > 4 : dist(b["s_volta"], c.s) > 0 && dist(b["s_volta"], c.s) < 300;
            if (fim) { d.box = 0; d.off = c.lat - at(base_, c.s); d.voff = 0; d.pass = -1; d.start = false; d.cool = misto ? clock + 1.5 : 1.5; for (double &g : d.g) g = c.lat; if (phase == YELLOW) queue.push_back(i); }
        }
        const V3 g = R.t(alvo - c.pos); u = Controls(); u.steer = 2 * g.y / std::max(4., g.x * g.x + g.y * g.y) * (c.c.wheelbase + .0009 * v * v) * c.c.steer_ratio;
        const double e = vt - c.speed(), k = std::max(c.wh[RL].slip, c.wh[RR].slip); u.throttle = vt < .3 ? 0 : std::clamp(.12 + e * .35, 0., 1.) * std::clamp(1.7 - k, .1, 1.); u.brake = vt < .3 ? .5 : std::clamp(-e * .16 - .03, 0., .9) * std::clamp(2.2 - 1.2 * std::max({c.wh[FL].slip, c.wh[FR].slip, k}), .15, 1.); if (c.speed() < 8 && vt < 8 && vt > .3) u.throttle = std::min(u.throttle, .25);
        d.up = !d.up && c.rpm > c.c.rpm_max * .97 && c.gear < 6; u.up = d.up; d.dn = !d.dn && want_down(c.c, c.rpm, c.gear); u.down = d.dn;
    }
