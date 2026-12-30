    // ---- Paradas: pilotos entram, param na vaga, trocam pneus, abastecem e saem. Serve para o box ao lado da pista (oval) e para o box em via propria (rua).
    const Track *pista_ = nullptr;
public:
    // Pitbox compartilhado: carros_por_box carros do grid dividem a mesma vaga (1 = individual,
    // como antes). So na corrida: treino/classificacao cada um tem sua garagem/vaga. Se faltam
    // vagas para os grupos, os grupos seguintes reusam vagas (compartilha mais, nunca trava).
    int vaga_de(int i) const { const int k = lugar(i), n = std::max(1, (int)pista_->box["vagas"]), g = tipo ? 1 : std::clamp(carros_por_box, 1, 4), grupos = std::max(1, ((int)car.size() + g - 1) / g), b = k / g; if (grupos * 2 <= n) return (2 * b + 1) % n; return ((b == 0 ? n / 2 : b <= n / 2 ? b - 1 : b) + (n > grupos ? 1 : 0)) % n; }       // o primeiro grupo fica no meio
    // Quem esta em servico na vaga de i (outro carro): so um por vez, o resto espera atras.
    int ocupante_box(int i) const { if (!pista_ || !pista_->box.ok() || tipo) return -1; const int v = vaga_de(i); for (int j = 0; j < (int)car.size(); j++) if (j != i && !drv[j].out && vaga_de(j) == v && estado_box(j) == 3) return j; return -1; }
    bool vaga_livre(int i) const { return ocupante_box(i) < 0; }
    // Ghost dentro do pit (estilo iRacing), opcional e so no multiplayer: sem contato quando
    // os dois estao na via/vaga do box e pelo menos um veio da rede. Na pista, contato normal.
    bool no_pit_lane(int i) const { return pista_ && pista_->box.ok() && (estado_box(i) >= 2 || car[i]->no_box(*pista_) >= 1); }
    bool fantasma_box(int i, int j) const { return ghost_box && papel != 0 && (fora(i) || fora(j)) && no_pit_lane(i) && no_pit_lane(j); }
    // O que a tela mostra: o outro carro translucido quando ele atravessa o nosso sem contato
    // (os dois no pit, ghost ligado, multiplayer). O nosso carro (0) nunca fica translucido.
    bool fantasma_visual(int i) const { return i != 0 && fantasma_box(0, i); }
    // Voltas de aquecimento: na verde, desconta as voltas de formacao do progresso de todos
    // (a volta da corrida comeca do zero; o pneu aqueceu de verdade, pela fisica).
    void fecha_aquecimento() { if (aqueceu_ || voltas_aquecimento <= 0) return; aqueceu_ = true; for (auto &d : drv) d.turns -= voltas_aquecimento; }
    int aquecimento_restam() const { if (phase != FORM || voltas_aquecimento <= 0 || aqueceu_ || car.empty()) return 0; int lead = 0; for (int i = 0; i < (int)car.size(); i++) if (place[i] == 0) lead = i; const double alvo = voltas_aquecimento * L_ - 40; return std::clamp((int)std::ceil((alvo - progress(lead)) / std::max(1., L_)), 0, voltas_aquecimento); }
    double falta_vaga(int i) const { return na_vaga(i, pista_->via != nullptr); }      // metros ate o ponto de parar; negativo: passou
    // Gente guia o proprio carro e nao tem roteiro de box: o estado sai de onde o carro esta. Assim os robos respeitam a fila, e parar no box nao vira amarela
    bool pessoa(int i) const { return papel == 1 ? fora(i) : i == 0 && pessoa_; }
    int estado_box(int i) const {
        const Driver &d = drv[i]; if (d.box || !pessoa(i) || !pista_->box.ok()) return d.box; const Car &c = *car[i]; if (!c.no_box(*pista_)) return 0;
        const Box &b = pista_->box; if (c.speed() < 1.5 && std::fabs((c.via ? c.lp : c.lat) - b["lat_vaga"]) < 2.2) return 3; return falta_vaga(i) < -3 ? 4 : 2;
    }
    // Tempo parado no box, em segundos (E): quatro pneus 7 s, combustivel
    // 9,5 L/s, conserto 14 s, troca dos discos de freio 600 s (10 min).
    // Tudo ao mesmo tempo, vale o servico mais demorado; o minimo
    // estacionario configurado entra na mesma conta. Igual ao dos robos.
    static constexpr double TEMPO_DISCOS = 600;   // 10 min de pit para trocar os discos (endurance)
    static double tempo_parada(const Car &c, double enche, bool pneus, bool conserta, double minimo = 0, bool discos = false) { return std::max({2., pneus ? 7. : 0., enche > c.tanque + .5 ? 1.2 + (enche - c.tanque) / 9.5 : 0., conserta && c.avaria() > .1 ? 14. : 0., discos ? TEMPO_DISCOS : 0., std::clamp(minimo, 0., 600.)}); }
    // Endurance de verdade: prova longa por tempo (1 h ou mais) ou por voltas.
    // So nela a troca de disco faz sentido e pode ser pedida.
    bool endurance() const { return !tipo && (tempo_prova >= 3600 || laps >= 80); }
    bool pode_trocar_disco() const { return troca_disco && endurance(); }
    // Gasto de uma volta em ritmo de corrida (L), para quem ainda nao completou nenhuma (E): potencia cheia por uma parte do tempo de volta
    double litros_volta(double consumo, int i = 0) const { double t = 0; if (misto) for (int k = 0; k < cells_; k++) t += ds_ / std::max(8., ref(i).planned(k * ds_)); else t = L_ / vcurva; const CarSpec &c = car[i]->c; return c.queima * c.power * t * (!misto ? .80 : pista_->via ? .45 : .58) * consumo; }
    // Robos largam com o mesmo combustivel de quem joga, e nunca com menos de 3 voltas
    void abastece_robos(double litros) { for (int i = 0; i < (int)car.size(); i++) if (bot(i)) { Car &c = *car[i]; const double l = litros_volta(c.consumo, i); c.tanque = !misto ? c.c.tanque : std::clamp(std::max(litros, 3 * l), 1., c.c.tanque);      /* no oval todos largam cheios: vinte carros deixando a pista a 330 km/h na mesma volta ainda se batem */ drv[i].volta_l = l; } }
    static constexpr double PENA_CONTRA = 20;      // segundos por punicao (E): o regulamento proibe e deixa a pena com os comissarios
    // Contramao: avisa com 8 m e pune com 40 m e 2 s contra o sentido da prova; insistindo, pune de novo a cada 100 m. Re devagar para sair de onde parou nao conta.
    // Verdadeiro no instante da punicao
    static bool anda_contra(Contramao &k, const Car &c, const Track &t, double T) {
        V3 dir = c.dir; if (c.via && t.via) { double h = c.sp; dir = t.via->query(c.pos.x, c.pos.y, h).dir; } const double v = dot(c.vel, dir);
        if (v < -4) { k.t += T; k.m -= v * T; } else if (v > 3) { k.t = std::max(0., k.t - 2 * T); k.m = k.t > 0 ? k.m * (1 - std::min(1., 3 * T)) : 0; } k.aviso = v < -1 && (k.m > 8 || k.m < 0); if (k.m < 40 || k.t < 2) return false; k.m = -60; k.n++; return true;
    }
private:
    // Direcao de prova para quem joga (10 ms): fila da amarela, velocidade no box e contramao. O jogador online so calcula o aviso; quem pune e o servidor
    void fiscaliza(double T) {
        for (int i = 0; i < (int)car.size(); i++) {
            Driver &d = drv[i]; if (d.out || !(papel == 2 ? i == 0 && entrei && pessoa_ : pessoa(i)) || clock < toma || guiado(i)) { d.contra.aviso = false; continue; } const Car &c = *car[i];
            if (anda_contra(d.contra, c, *pista_, T) && papel != 2) { if (!tipo) d.pen += PENA_CONTRA; else if (tipo == CLASSIFICA) d.melhor = 0; } if (d.contra.aviso) d.limpa = false; if (papel == 2) continue;
            const int e = estado_box(i); if (phase == YELLOW && !tipo && queue.size() > 1) { const auto q = std::find(queue.begin(), queue.end(), i); if (e >= 2 && q != queue.end()) queue.erase(q); else if (!e && q == queue.end() && !d.crash) { queue.push_back(i); d.volta = false; d.troca = 0; } }
            if (papel == 1) { const int bx = c.no_box(*pista_); if (!bx) { d.multado = false; d.excesso = 0; } else if (bx == 2 && !d.multado) { d.excesso = c.speed() > pista_->box["vlim"] + 1.4 ? d.excesso + T : 0; if (d.excesso > .5) { d.multado = true; if (!tipo) d.pen += 10; } } }
        }
    }
    double na_vaga(int i, bool via) const { const Car &c = *car[i]; const Box &b = pista_->box; const double v = tipo && tem_garagem() ? b["gar_s0"] + b.vaga_gar(garagem_de(i)) + RAIO : b.vaga(vaga_de(i)); return via ? v - c.sp : dist(c.s, Autopilot::wrap(v, L_)); }     // metros ate parar
    bool no_box(int i) const { return estado_box(i) >= 2 && (car[i]->via || car[i]->lat > at(hi_, car[i]->s) + 1.6); }
    // Junta, metro a metro, a aderencia com pneu liso e com sulco por onde este carro passa; fecha a conta a cada volta
    void sente(int i) { Driver &d = drv[i]; const Car &c = *car[i]; if (!pista_->clima || c.speed() < 8 || no_box(i)) return; const double a = pista_->sente(c.s, c.lat, 0), b = pista_->sente(c.s, c.lat, 2); d.sl_ += a; d.ss_ += b; d.sp_ += a < .85 * b; d.sn_++; }
    void fecha_volta(int i) { Driver &d = drv[i]; if (d.sn_ > 50) { d.liso = d.sl_ / d.sn_; d.sulco = d.ss_ / d.sn_; d.pocas = d.sp_ / d.sn_; } d.sl_ = d.ss_ = d.sp_ = 0; d.sn_ = 0; }
    // Quer parar? combustivel no fim, pneu gasto, dano, ou amarela com meio tanque
    void estrategia(int i) {
        if (tipo) return;
        Driver &d = drv[i]; const Car &c = *car[i]; if (!pista_->box.ok() || d.box || d.out || d.crash) return; if (d.lit0 > 0) { const double g = d.lit0 - c.tanque; if (g > 0) d.volta_l = d.volta_l > 0 ? .5 * (d.volta_l + g) : g; } d.lit0 = c.tanque; if (!bot(i)) return; if (d.fin > 0) { if (misto && (int)car.size() <= (int)pista_->box["vagas"]) d.box = 1; return; }      // depois da bandeirada: recolhe para o box
        const double faltam = voltas_que_faltam(i); if (faltam < 2) return; double g = 0; for (double x : c.gasto) g = std::max(g, x); for (const FaixasPneu &x : c.faixa) g = std::max(g, .85 * x.pior()); if (g > d.gasto0 && d.gasto0 >= 0) d.volta_g = std::max(.6 * d.volta_g, g - d.gasto0); d.gasto0 = g;
        const bool seco = d.volta_l > 0 && c.tanque < d.volta_l * (1.7 + .6 * d.fome + 1.25 * (1 + d.mao)) && c.tanque < d.volta_l * (faltam + (misto ? .8 : 0)), gasto = (g > .60 + .08 * d.fome && faltam > 4) || (d.volta_g > 0 && g + d.volta_g * (2.2 + .3 * d.fome) > .74 && g + d.volta_g * faltam > .74)      /* o pneu cai muito antes do arame */, dano = c.avaria() > .3, chuva = misto && de_chuva(c.composto, i) != (c.composto == 2), janela = phase == YELLOW && c.tanque < .55 * c.c.tanque && c.tanque < d.volta_l * faltam;
        const bool freio = pode_trocar_disco() && c.freio_critico() && faltam > 10;   // disco no fim em endurance: para para trocar (10 min)
        if (seco || gasto || dano || chuva || janela || freio) d.box = 1;
    }
    double agua = 0;
    // Pneu de chuva ou liso? Olha a agua na pista, a chuva de agora e a que chega em poucos minutos; so troca com folga, para nao ficar entrando e saindo
    // i: o piloto decide pelo que sentiu na propria volta (aderencia que teria com cada pneu por onde passou), nao pela media da pista, que inclui a grama encharcada
    bool de_chuva(int comp, int i = -1) const {
        if (const Clima *k = pista_->clima.get(); k && i >= 0 && drv[i].liso > 0) { const Driver &d = drv[i]; const double ja = k->chuva, vem = std::max(k->chuva_em(k->cx, k->cy, 90), k->chuva_em(k->cx, k->cy, 180)), r = d.liso / d.sulco, f = .04 * (1 - d.fome); return comp == 2 ? !(r > 1.03 + f && d.pocas < .10 && ja < .3 && vem < 2) : (r < .94 - f && ja > .1) || (ja > .3 && vem > 6); }
        const Clima *k = pista_->clima.get(); if (!k) return agua > .35; const double ja = k->chuva, vem = std::max(k->chuva_em(k->cx, k->cy, 90), k->chuva_em(k->cx, k->cy, 180)); return comp == 2 ? agua > .045 || ja > .3 || vem > 2 : (agua > .10 && ja > .5) || (ja > .3 && vem > 6);
    }
    double piso_box(const Car &c, double v) const { return pista_->clima && !c.via ? pista_->confia(c.s, c.lat, v, c.composto) * (c.composto == 2 ? c.quente_ : 1) : 1; }
public:
    void molha(double a) { agua = a; }      // o tempo muda durante a prova
private:
    // Entra no roteiro do box quando chega no trecho certo; devolve verdadeiro se o box esta guiando
    bool guiando_box(int i) {
        Driver &d = drv[i]; Car &c = *car[i]; const Box &b = pista_->box; if (!b.ok() || !d.box || d.out) return false; const bool via = b["via"] > 0;
        if (d.box == 1) { const double x = dist(b["s_in"], c.s); if (x < 0 || x > (via ? 15 : !tipo && !misto ? 340 : 60) || phase == FORM || (phase == YELLOW && !clear_ && c.avaria() < .3)) return false; if (d.fin > 0 || tipo) for (int j = 0; j < (int)car.size(); j++) if (j != i && drv[j].box == 2) { const double g = via ? (car[j]->via ? car[j]->sp : 0) : dist(c.s, car[j]->s); if (g > -5 && g < (misto ? 48 : 90)) return false; }      /* entrada cheia depois da bandeirada: da mais uma volta */ if (camp && !tipo) { int ch = 0; for (int j = 0; j < (int)car.size(); j++) ch += j != i && !drv[j].out && estado_box(j) == 2; if (ch >= (phase == YELLOW ? 5 : 8)) return false; }      /* com a amarela todos querem parar juntos: entrada cheia, para na volta seguinte */ if (!misto && (tipo || (phase == GREEN && x < 330))) for (int j = 0; j < (int)car.size(); j++) if (j != i && !drv[j].out && std::fabs(dist(c.s, car[j]->s)) < 16 && car[j]->lat > c.lat) return false; d.box = 2; d.pass = -1; if (via) d.hbox = b["p_in"]; d.lat0 = c.lat - (misto ? linha(i, c.s) : at(base_, c.s)); d.sbox0 = c.s; if (phase == YELLOW) queue.erase(std::remove(queue.begin(), queue.end(), i), queue.end()); }
        return true;
    }
    void guia_box(const Track &t, int i, double dt) {
        Driver &d = drv[i]; Car &c = *car[i]; Controls &u = d.u; const Box &b = t.box; const bool via = b["via"] > 0; const double v = std::max(3., c.speed()); double la = 3.5 + v * .24; const double gw = piso_box(c, v); const double lv = b["lat_vaga"], l0 = b["lat_via"]; const M3 R = c.q.m(); V3 alvo; double vt;
        if (via) { double h = c.via ? c.sp : d.hbox; const TrackPoint k = t.via->query(c.pos.x, c.pos.y, h); d.hbox = h; c.sp = k.s; }
        const double f = na_vaga(i, via);                                     // positivo: ainda nao chegou
        const bool vai = d.box == 2; bool viz = false; for (int j : near_[i]) if (const int e = vai ? estado_box(j) : 0; e >= 2 && e < 4) { const double g = f - na_vaga(j, via) + (via ? c.sp - car[j]->sp : -dist(c.s, car[j]->s)); viz |= std::fabs(g) > 1 && g > 0 && g < (b["passo"] < 11 ? 27 : 16); }      // vizinho de tras ocupado: entra mais fechado e devagar
        bool frente = false; if (d.box == 4) for (int j : near_[i]) if (const int e = estado_box(j); (e == 3 || e == 5) && std::fabs(car[j]->lat - c.lat) < 6) { const double x = via ? car[j]->sp - c.sp : dist(c.s, car[j]->s); frente |= x > 1 && x < 16; }      // vizinho parado na frente: sai esterçando, devagar
        if (frente) la = 3.2 + v * .1;
        const double sl = frente ? 6 : std::max(12., 1.15 * b["passo"]);          // sai da vaga dentro do espaco ate o vizinho da frente
        auto lado = [&](double x) { return vai ? smooth(viz ? (1.2 * b["passo"] - x) / (1.2 * b["passo"] - 2.6) : (30 - x) / 22) : smooth(1 + x / sl); };       // x: metros ate a vaga naquele ponto; fora do trecho = faixa de rolagem
        if (viz && f < 24 && b["passo"] < 13) la = 2.2 + v * .16;
        const double y = l0 + (lv - l0) * std::clamp(lado(f - la), 0., 1.);
        if (via) { const double p = std::min(c.sp + la, t.via->length() - 3); double a, vp; t.via->racing(c.sp + v * .05, a, vp); alvo = t.via->at(p, y); vt = vp * std::min(1., std::sqrt(c.c.mu * c.c.uso / 1.679)); }      // a via foi medida com o MC40: carro com menos pneu entra mais devagar
        else {                                                                // oval: desce para a parte de dentro depois da curva 3 e reduz ate a linha de velocidade
            const double e = b["s_ent"], fora = b["lim1"], aq = b["aquece"], x1 = dist(fora, c.s); bool sai = false;
            auto rota = [&](double s) { const double q = dist(s, e), x0 = dist(fora, s); double yy = y; sai = d.box == 4 && x0 > 0 && x0 < 1700;
            if (s > b["s_in"] && q > -10) yy = (1 - smooth((95 - q) / 85)) * (at(hi_, s) - .2 + (q < 600 ? .5 : 0)) + smooth((95 - q) / 85) * (misto ? y : l0); if (double e_; b.entrada(s, e_)) yy = e_ + y - l0;
            if (vai && misto) { const double y0 = linha(i, s) + d.lat0; yy = y0 + (yy - y0) * smooth((dist(d.sbox0, s) - 4) / (b.ent.empty() ? 165 : 45)); }      // deixa a linha de corrida aos poucos: o golpe de volante joga o carro na grama
            if (double e_; d.box == 4 && b.saida(s, e_)) yy = e_ + y - l0; else if (sai && aq > 0) { const double m = at(hi_, s) + 1.25 + b["aq_off"]; yy = l0 + (m - l0) * smooth((x0 - 50) / 70); yy += (at(hi_, s) - yy) * smooth((s - aq - 60) / 280); }      // faixa de aquecimento por dentro das curvas 1 e 2; entra na reta oposta
            else if (sai && b["sai_off"] > 0) { const double m = at(hi_, s) + 1.2 + b["sai_off"]; yy = l0 + (m - l0) * smooth((x0 + 5) / 55); yy += (at(hi_, s) - yy) * smooth((x0 - 175) / 75); }      // saida estreita: acompanha o asfalto colado na zebra
            else if (sai) yy = l0 + (at(hi_, s) - l0) * smooth(b["sai_len"] > 0 ? (x0 - b["sai_ini"]) / b["sai_len"] : (x0 - 60) / 260);
            return t.at(s, yy); };
            alvo = rota(Autopilot::wrap(c.s + la, L_)); const double x = dist(c.s, b["lim0"]); vt = x > 0 && x < 1500 && !sai ? std::sqrt(b["vlim"] * b["vlim"] + 2 * (misto ? 5.5 * gw : 8.5) * std::max(0., x - (misto ? 22 : 6))) : sai || (d.box == 4 && dist(fora, c.s) > 0 && dist(fora, c.s) < 1700) ? (aq > 0 && c.s < aq + 40 ? 58 : 95) : b["vlim"];
            if (d.box == 4 && x1 > -90 && x1 < 1700) {                       // na saida, a velocidade vem do raio do proprio caminho
                const double a = c.c.mu * c.c.uso * 9.81 * .80 * (misto ? std::clamp(c.quente_ / .9, .6, 1.) : std::clamp(c.quente_, .5, 1.)), h = 14; V3 p0 = rota(Autopilot::wrap(c.s, L_)), p1 = rota(Autopilot::wrap(c.s + h, L_));
                for (double x = h; x < 150; x += h) { const V3 p2 = rota(Autopilot::wrap(c.s + x + h, L_)); const double ax = p1.x - p0.x, ay = p1.y - p0.y, bx = p2.x - p1.x, by = p2.y - p1.y, la1 = std::hypot(ax, ay), lb1 = std::hypot(bx, by), k = std::fabs(ax * by - ay * bx) / std::max(1e-6, la1 * lb1 * .5 * (la1 + lb1)); vt = std::min(vt, std::sqrt(a / std::max(k, 1e-4) + 2 * 5 * x)); p0 = p1; p1 = p2; }
            }
        }
        if (c.no_box(t) == 2) vt = std::min(vt, b["vlim"] + 0.);      // o limite vale ate a linha do fim, tambem para quem ja esta saindo
        if (via && d.box == 4 && c.via && phase != YELLOW) {      // fim da via: so entra na pista com vao; esperando muito, aceita um vao menor
            const double fim_ = b["p_volta"] - 14, x = fim_ - c.sp; if (x > -3 && x < 70) { const double seg = d.preso_box > 15 ? 1.4 : d.preso_box > 6 ? 2. : 2.8; bool vem = false; for (int j = 0; j < (int)car.size(); j++) if (j != i && !drv[j].out && !car[j]->via) { const Car &o = *car[j]; const double y = dist(o.s, b["s_volta"]); if (o.speed() > 12 && y > -12 && y < 8 + o.speed() * (seg + std::max(0., x) / 14)) vem = true; } if (vem) { vt = std::min(vt, std::sqrt(2 * 5. * std::max(0., x))); if (v < 6) d.preso_box += dt; } } }
        if (gw < .97 && misto && !c.via && vai) vt = std::min(vt, .96 * std::sqrt(gw) * ref(i).planned(c.s + 6));
        if (misto && !via && vai) vt = std::min(vt, .94 * ref(i).planned(c.s + v * .1));      // sai da linha de corrida ainda na curva: entra um pouco mais devagar
        if (d.box == 2 && f < -4 && f > -400 && c.speed() > 2) d.box = 4;             // passou da vaga: segue pela faixa, sai e tenta de novo na outra volta
        if (frente && f > -9) vt = std::min(vt, 4.5);
        if (viz && f < 26) vt = std::min(vt, b["passo"] < 13 ? 7. : 9.);
        if (d.box == 2 && f > -3) vt = std::min(vt, std::sqrt(2 * 7.5 * std::max(0., f - .12)));
        if (misto && vai && !c.via && c.lat < at(hi_, c.s) + 1.5) for (int j : near_[i]) if (estado_box(j) < 2 && !drv[j].out) {      // ainda na pista: quem segue reto, ou a fila da amarela, tambem conta
            const Car &o = *car[j]; const double x = dist(c.s, o.s), g = x - LEN - 1.5; if (x <= 0 || x > 90 || std::fabs(o.lat - c.lat) > 2.4 || o.speed() > v + .5) continue; vt = std::min(vt, g > .2 * v ? std::sqrt(o.speed() * o.speed() + 2 * 4.5 * (g - .2 * v)) : std::max(0., o.speed() + 1.2 * (g - .2 * v)));
        }
        if (misto && !c.via) for (const Official &o : crew) if (o.mode && !o.via) {      // resgate e pace car voltando para a base pela mesma entrada
            const double x = dist(c.s, o.s), g = x - 6; if (x > 0 && x < 90 && std::fabs(o.lat - c.lat) < 2.8 && o.v < v + .5) vt = std::min(vt, g > .2 * v ? std::sqrt(o.v * o.v + 2 * 4.5 * (g - .2 * v)) : std::max(0., o.v + 1.2 * (g - .2 * v)));
        }
        for (int j : near_[i]) if (estado_box(j) >= 2 && !drv[j].out) {           // fila dentro do box
            const Car &o = *car[j]; const double x = dist(c.s, o.s), g = x - (guiado(j) && o.lat < 27 && drv[j].box > 5 ? 14. : LEN + 1.5); if (x <= 0 || x > std::max(60., c.speed() * 1.9)) continue; const double yo = c.via && pessoa(j) ? o.lp : c.via ? l0 + (lv - l0) * std::clamp(drv[j].box == 3 || drv[j].box == 5 ? 1. : drv[j].box == 6 ? .5 : drv[j].box == 2 ? smooth((30 - na_vaga(j, via)) / 22) : 0., 0., 1.) : o.lat, ym = l0 + (lv - l0) * std::clamp(lado(f - x + 1.5), 0., 1.); const double larg = drv[j].box > 5 ? 4.4 : 2.15; const bool livre = std::fabs(ym - yo) > larg && std::fabs(c.via ? (o.via && estado_box(j) != 3 ? o.lp - c.lp : 9) : o.lat - c.lat) > 2.15; if (livre && !(estado_box(j) == 4 && x < 14)) continue;      // cruza o meu caminho ate a vaga?
            vt = std::min(vt, misto ? (g > .22 * v ? std::sqrt(o.speed() * o.speed() + 2 * 4.5 * (g - .22 * v)) : std::max(0., o.speed() + 1.2 * (g - .22 * v))) : g > 0 ? std::sqrt(o.speed() * o.speed() + 2 * 6 * g) : std::max(0., o.speed() - 1.));
        }
        if (d.box == 2 && !tipo && ocupante_box(i) >= 0) vt = std::min(vt, std::sqrt(2 * 6. * std::max(0., f - (LEN + 2.5))));      // vaga compartilhada ocupada: espera atras, sem entrar no servico
        if (tipo && d.box == 2 && f < .7 && c.speed() < .8) { parou_no_box(i); return; }
        if (d.box == 2 && f < .7 && c.speed() < .8 && vaga_livre(i)) {
            d.box = 3; d.paradas++; const bool ultimo = (laps || tempo_prova > 0) && d.volta_l > 0; const double precisa = ultimo ? std::min(c.c.tanque, d.volta_l * (voltas_que_faltam(i) + 1.5)) : c.c.tanque; d.preso_box = 0; d.enche = std::max(c.tanque, precisa); const bool dano = c.avaria() > .1;
            d.tserv = clock + std::max({dano ? 14. : 6.6 + .9 * std::fabs(rnd()), 1.2 + (d.enche - c.tanque) / 9.5, std::clamp(tempo_min_parada, 0., 600.), pode_trocar_disco() && c.freio_critico() ? TEMPO_DISCOS : 0.}); d.serv0 = clock; if (d.jent >= 0 && d.jk >= 0) d.tserv = std::max(d.tserv, d.jent + parada_minima() - ((via ? b["lim1"] - c.sp : dist(c.s, b["lim1"])) / b["vlim"] + .5));      /* parada obrigatoria: espera o tempo minimo, contando o caminho ate a saida */       // (E) ~7 s para quatro pneus e tanque cheio; asa nova leva o dobro
        }
        if (d.box == 3) {
            vt = 0; const double k = std::clamp((clock - d.serv0 - .9) / std::max(.1, d.tserv - d.serv0 - 1.2), 0., 1.); c.tanque = std::max(c.tanque, c.tanque + (d.enche - c.tanque) * std::min(1., dt * 1.2 * k + (k >= 1 ? 1 : 0)));
            bool livre = true; for (int j : near_[i]) if (const int e = estado_box(j); e >= 2 && e != 3) { const double x = dist(c.s, car[j]->s); if (x < -2 && x > -std::max(22., 6 + 1.7 * car[j]->speed()) && (car[j]->speed() > 4 || (e == 4 && x > -20 && clock < drv[j].tserv + 3))) livre = false; }
            if (clock > d.tserv && livre && d.fin <= 0) { c.tanque = std::max(c.tanque, d.enche); c.conserta(); if (pode_trocar_disco() && c.alerta_freio()) c.troca_discos(); { const int q = misto && de_chuva(c.composto, i) ? 2 : d.comp; c.pneus_novos(q, q == 2 ? 55 : q == 3 ? 50 : 80); }      /* mesmos pneus de quem joga */ d.lit0 = 0; d.box = 4; }
        }
        if (d.box == 4) {
            const bool fim = via ? !c.via && c.sp > b["p_volta"] - 5 && dist(b["s_volta"], c.s) > 4 : dist(b["s_volta"], c.s) > 0 && dist(b["s_volta"], c.s) < 300;
            if (fim) { d.box = 0; d.off = c.lat - at(base_, c.s); d.voff = 0; d.pass = -1; d.start = false; d.cool = misto ? clock + 1.5 : 1.5; for (double &g : d.g) g = c.lat; if (phase == YELLOW) queue.push_back(i); }
        }
        const V3 g = R.t(alvo - c.pos); u = Controls(); u.steer = 2 * g.y / std::max(4., g.x * g.x + g.y * g.y) * (c.c.wheelbase + .0009 * v * v) * c.c.steer_ratio;
        const double e = vt - c.speed(), k = std::max(c.wh[RL].slip, c.wh[RR].slip); u.throttle = vt < .3 ? 0 : std::clamp(.12 + e * .35, 0., 1.) * std::clamp(1.7 - k, .1, 1.); u.brake = vt < .3 ? .5 : std::clamp(-e * .16 - .03, 0., .9) * std::clamp(2.2 - 1.2 * std::max({c.wh[FL].slip, c.wh[FR].slip, k}), .15, 1.); if (c.speed() < 8 && vt < 8 && vt > .3) u.throttle = std::min(u.throttle, .25);
        d.up = !d.up && giro_troca(c) > c.c.rpm_max * .97 && c.gear < c.c.marchas; u.up = d.up; d.dn = !d.dn && want_down(c); u.down = d.dn; if (c.c.cambio == 1) d.ap.pe.passo(u.up, u.down, c.gear, c.speed(), .01, u.clutch, u.throttle);
    }
