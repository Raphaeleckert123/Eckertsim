    // ---- Treino e classificacao: todos comecam na garagem (ou na vaga do box, onde nao ha garagem medida), dao algumas voltas e voltam. Vale o melhor tempo.
public:
    enum Tipo { CORRIDA, TREINO, CLASSIFICA }; int tipo = CORRIDA; double prazo = 0; std::vector<int> grid; std::vector<char> reserva;      // prazo: duracao (s); grid[i]: lugar do carro i na largada (vazio: pela ordem); reserva[i]: lugar de gente, o robo nao tira da garagem
    static constexpr double RAIO = 8.5;      // curva de saida da garagem (m)
    bool tem_garagem() const { return pista_ && pista_->box["garagens"] > 0; }
    int garagem_de(int i) const { return Box::garagem(lugar(i), (int)car.size()); }
    bool parado_dentro(int i) const { const Car &c = *car[i]; return tem_garagem() ? c.lat > pista_->box["gar_lat"] - 4 : c.no_box(*pista_) && c.speed() < .5; }
    // Tempo de volta que o ritmo deste piloto permite: vale para quem nao marcou tempo quando a sessao e encerrada antes
    double volta_estimada(int i) const { double s = 0; for (int k = 0; k < cells_; k++) s += ds_ / std::max(8., ref_ap_.planned(k * ds_) * (misto ? ritmo_[i] : 1)); return s; }
    void encerra_sessao() { if (!tipo || over) return; for (int i = 0; i < (int)car.size(); i++) { Driver &d = drv[i]; if (d.melhor <= 0 && misto && (papel ? bot(i) : i > 0)) d.melhor = volta_estimada(i) * (1.012 + .006 * rnd()); if (!d.fin) { d.fin = std::max(clock, .01); d.vfim = d.giros; } } over = true; look(); }
    void para_garagem(int i) { if (tipo) { car[i]->conserta(); guarda_carro(i); drv[i].sai = clock + 20; } }      // o carro volta para dentro da garagem
    // Quem tem o melhor tempo larga na frente; sem tempo, atras, na ordem em que estava
    std::vector<int> ordem() const { std::vector<int> r(car.size()); for (size_t i = 0; i < car.size(); i++) r[i] = place[i]; return r; }
private:
    bool auto_(int i) const { return papel ? papel == 1 && bot(i) : i != 0 || !pessoa_; }
    void guarda_carro(int i) { Driver &d = drv[i]; Car &c = *car[i]; const double tq = c.tanque; c.na_garagem(*pista_, tem_garagem() ? garagem_de(i) : vaga_de(i)); c.tanque = tq; d.sl = c.s; d.box = 5; d.cam = 0; d.v0 = 0; d.off = d.voff = 0; d.pass = -1; d.crash = 0; d.re = d.still = 0; d.limpa = false; if (misto) { guarda_[i] = ya_[i] = 99; agua_l_[i] = 99; } }
    void comeca_sessao() {
        phase = GREEN; green = -100; rule = 0; azar = 0; laps = 0; solta_ = 0; mans = false; over = false; queue.clear(); const int n = (int)car.size(); if ((int)reserva.size() != n) reserva.assign(n, 0);
        for (int i = 0; i < n; i++) { Driver &d = drv[i]; d.start = false; d.turns = 0; d.melhor = d.tv = 0; d.giros = 0; d.sai_vaga = 0; guarda_carro(i); d.sai = 4 + 38 * (.5 + .5 * rnd()) * (i ? 1 : .2); d.plano = plano(); if (misto) ritmo_[i] = (tipo == CLASSIFICA ? .975 : .955) * (tem_garagem() ? 1 : .975) * (i ? nivel : 1) * (1 + .010 * rnd()); std::fill(tl_[i].begin(), tl_[i].end(), (float)car[i]->lat); std::fill(tt_[i].begin(), tt_[i].end(), -1e9f); }
        look();
    }
    int plano() { return tipo == CLASSIFICA ? 2 : 4 + (int)(2 + 2 * rnd()); }      // voltas lancadas antes de voltar
    // Saida livre: ninguem passando em frente nem vizinho manobrando
    double solta_ = 0;      // hora em que o ultimo carro saiu
    bool saida_livre(int i) const {
        if (clock < solta_ + (tem_garagem() ? 3 : 7)) return false;
        int rua = 0; for (const Driver &d : drv) rua += d.box < 5 && !d.out; if (rua >= (misto ? L_ / (tem_garagem() ? (tipo == CLASSIFICA ? 108 : 135) : 210) : 14)) return false;      // pista cheia: espera a vez, como nos grupos de classificacao
        const double s0 = tem_garagem() ? pista_->box["gar_s0"] + pista_->box.vaga_gar(garagem_de(i)) + RAIO : car[i]->s; for (int j = 0; j < (int)car.size(); j++) if (j != i && !drv[j].out) { const Car &o = *car[j]; if ((pista_->box["via"] > 0 ? !o.via : o.lat < at(hi_, o.s) + 1.6) || (drv[j].box == 5) || (o.lat > 27 && o.speed() < .2)) continue; const double x = o.via || car[i]->via ? o.sp - car[i]->sp : dist(s0, o.s); if (x > (drv[j].box == 2 ? -95 : -34) && x < 14) return false; } return true;
    }
    // Caminho entre a garagem e a faixa do box, em metros desde a garagem: reta e um quarto de volta para a esquerda
    double caminho(int i, double u, double &s, double &l, double &rumo) const { const Box &b = pista_->box; if (!tem_garagem()) { const double a = b["lat_vaga"], e = b["lat_via"], D = 11, k = std::clamp(u / D, 0., 1.); s = b.vaga(vaga_de(i)) + u; l = a + (e - a) * smooth(k); rumo = std::atan((e - a) * 6 * k * (1 - k) / D); if (b["via"] <= 0) s = Autopilot::wrap(s, L_); return D; } const double sg = b["gar_s0"] + b.vaga_gar(garagem_de(i)), l0 = b["gar_lat"], l1 = b["lat_vaga"] + RAIO, reta = l0 - l1, total = reta + RAIO * 1.5707963; if (u < reta) { s = sg; l = l0 - u; rumo = -1.5707963; } else { const double a = std::min((u - reta) / RAIO, 1.5707963); s = sg + RAIO * (1 - std::cos(a)); l = l1 - RAIO * std::sin(a); rumo = a - 1.5707963; } s = Autopilot::wrap(s, L_); return total; }
    bool guiado(int i) const { return drv[i].box >= 5; }
    // 1 ms: quem esta na garagem, saindo ou sendo empurrado de volta nao passa pela fisica do pneu
    void leva_garagem(int i, double dt) {
        Driver &d = drv[i]; Car &c = *car[i]; d.u = Controls(); d.u.brake = 1; d.u.clutch = 1; if (d.box == 5) { c.vel = c.omg = {}; c.rpm = clock > d.sai - 9 && clock < prazo ? c.c.rpm_idle : 0; return; }
        double s, l, r; const double total = caminho(i, 0, s, l, r); d.vcam += std::clamp((d.box == 6 ? 5. : -1.3) - d.vcam, -1.2 * dt, 1.8 * dt); d.cam = std::clamp(d.cam + d.vcam * dt, 0., total); caminho(i, d.cam, s, l, r); const double k = d.box == 7 ? smooth(1 - (total - d.cam) / 6) : 0; const bool vi = pista_->box["via"] > 0; c.leva(vi ? *pista_->via : *pista_, vi ? s : Autopilot::wrap(s + d.es * k, L_), l + d.el * k, r + d.er * k, d.vcam, dt, vi); d.u.brake = 0; if (d.box == 6) { d.u.throttle = .2; c.rpm = std::max(c.rpm, c.c.rpm_idle * 1.3); } else c.rpm = 0;
        if (d.box == 6 && d.cam >= total - .01) { d.box = 4; d.sl = c.s; for (Wheel &w : c.wh) w.w = c.speed() / c.c.rr; } else if (d.box == 7 && d.cam <= .01) { const double e = d.enche; c.na_garagem(*pista_, tem_garagem() ? garagem_de(i) : vaga_de(i)); c.tanque = e; d.sl = c.s; d.box = 5; d.vcam = 0; }
    }
    void parou_no_box(int i) {      // chegou em frente a garagem: a equipe empurra de re; sem garagem, espera na propria vaga
        Driver &d = drv[i]; Car &c = *car[i]; d.paradas++; d.enche = c.c.tanque * (tipo == CLASSIFICA ? .35 : .8); d.plano = plano(); d.giros0 = 0; d.sai = clock + (tipo == CLASSIFICA ? 60 : 100) + 40 * rnd(); d.vcam = 0;
        if (!tem_garagem()) { c.conserta(); c.pneus_novos(misto && de_chuva(c.composto) ? 2 : d.comp, 55); c.tanque = d.enche; d.box = 5; return; }
        double s, l, r; d.cam = caminho(i, 1e9, s, l, r); d.cam = caminho(i, 0, s, l, r); caminho(i, d.cam, s, l, r); d.es = dist(s, c.s); d.el = c.lat - l; const V3 f = c.q.m() * V3{1, 0, 0}; d.er = std::atan2(c.dir.x * f.y - c.dir.y * f.x, dot(c.dir, f)) - r; d.box = 7;
    }
    void passo_sessao() {      // 10 ms
        const int n = (int)car.size(); const double vr = L_ / 40; bool todos = true;
        for (int i = 0; i < n; i++) {
            Driver &d = drv[i]; Car &c = *car[i]; if (d.out) continue; const bool eu = auto_(i);
            if (!papel && i == 0) { if (pessoa_ && d.box) { if (d.box >= 5) c.rpm = c.c.rpm_idle; d.box = 0; } else if (!pessoa_ && !d.box && parado_dentro(0) && c.speed() < .5) { d.box = 5; d.cam = 0; d.sai = clock + 1; } }
            if (clock >= prazo && !d.fin && (d.box >= 2 || (c.lat > at(hi_, c.s) + 1.6 && c.speed() < 25))) { d.fin = clock; d.vfim = d.giros; }
            if (eu && d.box == 5 && clock > d.sai && clock < prazo - 95 && !(i < (int)reserva.size() && reserva[i]) && saida_livre(i)) { if (d.enche <= 0) c.tanque = c.c.tanque * (tipo == CLASSIFICA ? .35 : .8); if (misto && de_chuva(c.composto) != (c.composto == 2)) c.pneus_novos(de_chuva(c.composto) ? 2 : d.comp, 55); d.giros0 = d.giros; d.box = 6; d.cam = d.vcam = 0; solta_ = clock; }
            if (eu && !d.box && !d.crash && (d.fin > 0 || d.giros - d.giros0 > d.plano || c.avaria() > .3 || c.tanque < 4) && Autopilot::wrap(pista_->box["s_in"] - c.s, L_) > 450) d.box = 1;      // decide longe da entrada: precisa de espaco para frear
            if (eu && ((d.crash == 2 && d.still > 6 && longe(i)) || (d.box < 2 && c.avaria() > .3 && c.speed() < 9 && (d.preso += .01) > 6 && (papel == 1 || i == 0 || !pessoa_ || len(c.pos - car[0]->pos) > 150)) || (d.box >= 2 && d.box < 5 && (d.preso = c.speed() < .5 ? d.preso + .01 : 0) > 25))) { c.conserta(); c.pneus_novos(d.comp, 55); guarda_carro(i); d.sai = clock + 180; }      // quebrou ou bateu: rebocado
            if (d.box >= 5) d.preso = 0; todos &= d.fin > 0;
        }
        if (clock >= prazo && !over && (todos || clock > prazo + 3.2 * vr)) { for (Driver &d : drv) if (!d.fin) { d.fin = clock; d.vfim = d.giros; } over = true; }
    }
    // Cronometro igual para todos: hora exata em que cada carro cruzou a linha. A volta vale se o carro nao passou pelo box nem saiu com as quatro rodas
    void cronometra(int i, double antes) {
        Driver &d = drv[i]; const Car &c = *car[i]; if (d.box >= 2 || c.lat > at(hi_, c.s) + 4.5 || c.lat < at(lo_, c.s) - 3) d.limpa = false; if (!(antes > L_ * .75 && c.s < L_ * .25)) return;
        const double t = clock - c.s / std::max(1., c.speed()); if (d.tv > 0) { const double x = t - d.tv; if (d.limpa && x > 20 && (!over || !d.fin)) { d.ultima = x; if (d.melhor <= 0 || x < d.melhor) d.melhor = x; } } d.tv = t; d.giros++; d.limpa = d.box < 2 && c.lat < at(hi_, c.s) + 1.6; if (clock >= prazo && !d.fin) { d.fin = clock; d.vfim = d.giros; }
    }
