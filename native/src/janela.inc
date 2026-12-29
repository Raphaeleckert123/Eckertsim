    // ---- Prova por tempo e paradas obrigatorias dos campeonatos. As janelas e a parada minima encolhem junto com a duracao da prova (regulamento: 15 e 4 min em 2 h).
    static constexpr int JAN = 8;
public:
    double inicio_ = -1, jan_mais_[JAN] = {};      // inicio_: hora da primeira bandeira verde; jan_mais_: quanto cada janela foi esticada por amarela com o box fechado
    double escala_prova() const { const Campeonato *c = campeonato(camp); return c && tempo_prova > 0 ? tempo_prova / (120 * 60) : 0; }
    int num_janelas() const { return inicio_ >= 0 && camp && tempo_prova > 0 ? std::min(janelas, (int)JAN) : 0; }
    double parada_minima() const { const Campeonato *c = campeonato(camp); return c ? c->jan_min * std::min(1., escala_prova()) : 0; }
    double janela_abre(int k) const { return inicio_ + tempo_prova * (k + 1) / (janelas + 1) - .5 * dura_janela(); }
    double janela_fecha(int k) const { return janela_abre(k) + dura_janela() + jan_mais_[k]; }
    double dura_janela() const { const Campeonato *c = campeonato(camp); return c ? std::max(c->jan_dur * std::min(1., escala_prova()), std::min(1.7 * L_ / 40, .85 * tempo_prova / (janelas + 1))) : 0; }      // prova curta: a janela dura pelo menos uma volta e meia, senao ha quem nao passe pela entrada do box com ela aberta
    int janela_aberta() const { for (int k = 0; k < num_janelas(); k++) if (clock >= janela_abre(k) && clock < janela_fecha(k)) return k; return -1; }
    double resta_prova() const { return tempo_prova <= 0 ? 0 : inicio_ < 0 ? tempo_prova : std::max(0., tempo_prova - (clock - inicio_)); }
    bool no_pit(int i) const { return fora(i) && pista_->via ? rem[i].via : car[i]->no_box(*pista_) == 2; }
    double voltas_que_faltam(int i) const {
        if (laps) return laps - std::floor(progress(i) / L_); if (tempo_prova <= 0) return 999; const double feitas = progress(i) / L_, t = inicio_ < 0 ? 0 : clock - inicio_; return 1 + resta_prova() / (feitas > 1.5 ? t / feitas : L_ / 42);
    }
    // Classificacao por classe e pontos: so pontua quem fez ao menos 75% das voltas do vencedor da propria classe (CGST 2021, art. 8.1; Endurance 2022)
    int voltas_validas(int i) const { return (drv[i].fin > 0 ? drv[i].vfim : (int)std::max(0., std::floor(progress(i) / L_))) - drv[i].jvoltas; }
    int pontos(int i) const {
        const Campeonato *c = campeonato(camp); if (!c || ficha_[i].classe < 0) return 0; const int k = lugar_classe(i); if (k > 9) return 0; int v = i; for (int j = 0; j < (int)car.size(); j++) if (ficha_[j].classe == ficha_[i].classe && place[j] < place[v]) v = j;
        return voltas_validas(i) > 0 && voltas_validas(i) >= .75 * voltas_validas(v) ? c->pontos[k] : 0;
    }
private:
    void relogio_prova() {      // 10 ms
        if (tipo) return; if (papel == 2) { Driver &d = drv[0]; const bool pit = no_pit(0); if (pit && d.jent < 0) { const int a = janela_aberta(); d.jent = clock; d.jk = a >= 0 && !(d.jfeitas >> a & 1) ? a : -1; } else if (!pit) { d.jent = d.jk = -1; } return; }      // na rede quem conta e o servidor; aqui e so o cronometro da propria parada
        if (inicio_ < 0 && phase == GREEN) { inicio_ = green; const int nv = std::max(1, (int)pista_->box["vagas"]); for (int i = 0; i < (int)drv.size(); i++) drv[i].jquer = (i / nv % 2 ? .5 : 0) + .4 * (.5 + .5 * rnd()); }      // mais carros que vagas: metade para no comeco da janela, metade no fim
        if (tempo_prova > 0 && !laps && inicio_ >= 0 && clock - inicio_ >= tempo_prova) laps = std::max(1, (int)std::floor(progress(leader()) / L_) + 1);      // tempo esgotado: quem lidera termina a volta e recebe a quadriculada
        const int nj = num_janelas(); if (!nj) return; const int aberta = janela_aberta(); if (aberta >= 0 && phase == YELLOW && !clear_) jan_mais_[aberta] += .01; const Campeonato &cp = *campeonato(camp); const double k_ = std::min(1., escala_prova()); const int pula = std::max(1, (int)std::lround(cp.pula * k_)), parc = std::max(1, (int)std::lround(cp.parcial * k_)); const Box &b = pista_->box;
        for (int i = 0; i < (int)car.size(); i++) {
            Driver &d = drv[i]; if (d.out || d.fin > 0) continue; const Car &c = *car[i]; const bool pit = no_pit(i);
            if (pit && d.jent < 0) { d.jent = clock; d.jk = aberta >= 0 && !(d.jfeitas >> aberta & 1) ? aberta : -1; }      // quem ja estava no box quando a janela abriu tem de sair e entrar de novo
            else if (!pit && d.jent >= 0) { const double t = clock - d.jent, m = parada_minima(); if (d.jk >= 0) { d.jfeitas |= 1 << d.jk; if (t < m - .05) { d.jvoltas += parc; d.pen += m - t; } } d.jent = d.jk = -1; }
            for (int k = 0; k < nj; k++) if (!(d.jfeitas >> k & 1) && clock >= janela_fecha(k) && !(pit && d.jk == k)) { d.jfeitas |= 1 << k; d.jvoltas += pula; }
            if (auto_(i) && !d.box && !d.crash && phase != FORM) for (int k = 0; k < nj; k++) if (!(d.jfeitas >> k & 1)) {      // piloto da IA: escolhe a volta em que chega na entrada do box com a janela aberta
                const double x = Autopilot::wrap(b["s_in"] - c.s, L_); if (x < 350 || x > 900) break; const double chega = clock + (x + Autopilot::wrap(b["lim0"] - b["s_in"], L_)) / 40, volta = L_ / 40, ini = janela_abre(k) + 1, fim = janela_fecha(k) - 3; if (chega >= ini && (chega >= ini + d.jquer * (fim - ini) || chega + 1.3 * volta > fim)) d.box = 1; break;
            }
        }
    }
