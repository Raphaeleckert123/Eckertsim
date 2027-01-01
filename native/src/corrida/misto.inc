    // ---- Circuito misto e de rua: linha calculada, freada atras de quem vai na frente, passagem por dentro e respeito a quem esta ao lado. Sem safety car por enquanto.
    // Volta de referencia de cada modelo de carro no grid: ref(i) e a do carro i; lento(s), a do mais lento (safety car e fila)
    std::vector<Autopilot> refs_; std::vector<int> qual_ref_; std::vector<double> volta_ref_; const Autopilot &ref(int i) const { return refs_[qual_ref_[i]]; } double lento(double s) const { double v = 1e3; for (const Autopilot &a : refs_) v = std::min(v, a.planned(s)); return v; }
    double vao(int i, int j, double x) const { return x >= 0 ? ficha_[i].m.frente + ficha_[j].m.tras : ficha_[i].m.tras + ficha_[j].m.frente; }      // entre os centros quando i encosta em j, que esta x metros a frente
    double largura(int i, int j) const { return std::max(0., ficha_[i].m.meia + ficha_[j].m.meia - 1.96); }      // carros mais largos que o comum pedem mais espaco de lado
    std::vector<double> ritmo_, lado_, ya_, guarda_; double s1_ = 200;      // ya_: posicao lateral absoluta na largada; s1_: comeco da primeira curva
    std::vector<int> volta_pista_, fila_; std::vector<double> agua_l_; long conta_sente_ = 0; double molhada_linha_ = 0;      // molhada_linha_: agua media na linha de corrida (mm); enquanto ela nao seca, todos ficam no trilho aberto no molhado
         // agua_l_: faixa molhada que cada um esta usando para esfriar o pneu (99 = nenhuma)
public:
    bool busca_agua = true; double na_agua(int i) const { return misto ? agua_l_[i] : 99; }
private:
    void setup_misto(const Track &t, int slot) {
        const int n = (int)car.size(); refs_.clear(); refs_lado_.clear(); refs_c_.clear(); qual_ref_.assign(n, 0); { std::vector<std::string> ids; for (int i = 0; i < n; i++) { size_t k = std::find(ids.begin(), ids.end(), ficha_[i].id) - ids.begin(); if (k == ids.size()) { ids.push_back(ficha_[i].id); refs_.emplace_back(); refs_.back().prepare(t, ficha_[i].id.empty() ? car[0]->c : ficha_[i].c); refs_c_.push_back(ficha_[i].id.empty() ? car[0]->c : ficha_[i].c); refs_lado_.emplace_back(); for (int f = 0; f < 2; f++) { refs_lado_.back()[f].saber.faixa = f ? 1 : -1; refs_lado_.back()[f].prepare(t, ficha_[i].id.empty() ? car[0]->c : ficha_[i].c); } } qual_ref_[i] = (int)k; } t.margem = car[0]->c.margem; volta_ref_.clear(); for (const Autopilot &a : refs_) { double q = 0; for (double v : a.plan) q += a.step / std::max(8., v); volta_ref_.push_back(q); } } faz_trilhos(t); acha_curvas(); ritmo_.assign(n, 1); agua_l_.assign(n, 99); lado_.assign(n, 0); guarda_.assign(n, 99); ya_.assign(n, 0); s1_ = 200; for (double x = 20; x < 900; x += 5) if (std::fabs(at(k_, x)) > 1 / 160.) { s1_ = x; break; } volta_pista_.assign(n, 0); queue.resize(n); crew.clear(); lastp_.assign(n, 0); next_bad_ = nlap_ = 0; pace = 28; caution = 26; zone_a = L_ - 190; zone_b = L_ - 70; go_s_ = zone_a + 70; clear_ = false; work_ = 0; ref_ = 0; pv_ = VLARGA;
        const Box &b = t.box; const bool via = b["via"] > 0; zp_ = via ? b["s_in"] : L_ - 330; { Official o; o.kind = 0; o.via = via; o.s = o.home = via ? b["lim1"] + 26 : 60; o.lat = o.vl = via ? 2.2 : -11; if (b["resg_s"] > 0) { o.s = o.home = b["resg_s"]; o.lat = o.vl = b["resg_lat"]; o.sai = 1; } crew.push_back(o); }
        if (b["resg_s"] > 0) for (int k = 0; k < (b["posto_s"] > 0 ? 4 : 3); k++) {      // sem segundo posto: duas caminhonetes e a ambulancia, todas no fim do box, atras do muro                   // Taruma: resgate e ambulancia no fim do box e na agulha entre a 3 e o Tala, virados para o Tala
            Official o; o.kind = k & 1 ? 2 : 1; o.agulha = k > 1 && b["posto_s"] > 0; if (o.agulha) { o.s = b["posto_s"] - (k & 1 ? 0 : 9); o.lat = b["posto_lat"] + (k & 1 ? 0 : 4.5); } else { o.s = b["resg_s"] - (k > 1 ? 24 : k & 1 ? 8 : 16); o.lat = b["resg_lat"] + (k & 1 ? .6 : 1.2); o.sai = 1; } o.home = o.s; o.vl = o.lat; crew.push_back(o); }
        else for (int k = 0; k < 4; k++) {                                  // caminhonetes e ambulancias nos recuos mais fundos do muro, um por quarto de pista
            double m = -1, s0 = 0, l0 = 0; for (double s = L_ * k / 4 + 15; s < L_ * (k + 1) / 4 - 15; s += 5) { double r, l; t.walls(s, r, l); double h = s; const V3 p = t.at(s, 0); const TrackPoint q = t.query(p.x, p.y, h); if (via && r > 11.5) r = 0; if (!via && b.ok() && dist(b["s_in"], s) > 0 && dist(b["s_in"], s) < dist(b["s_in"], b["s_volta"])) (b["lat_vaga"] > 0 ? l : r) = 0;      /* nunca dentro do box */ r = std::min(r, 14.); l = std::min(l, 14.); if (std::max(r, l) > m) { m = std::max(r, l); s0 = s; l0 = r > l ? q.outer - r + 1.7 : q.inner + l - 1.7; } }
            Official o; o.kind = k == 1 || k == 3 ? 2 : 1; o.s = o.home = s0; o.lat = o.vl = l0; crew.push_back(o);
        }
        for (int i = 0; i < n; i++) {
            const int k = (int)grid.size() == n ? grid[i] : i == 0 ? slot : i - 1 < slot ? i - 1 : i; Driver &r = drv[i]; Car &c = *car[i]; r.row = k / 2; r.col = k % 2; r.lane = r.col ? -3.2 : 3.2; queue[k] = i; if (i == 0) fila_.assign(n, 0); fila_[i] = k; int kc = 0; for (int j = 0; j < n; j++) { const int kj = (int)grid.size() == n ? grid[j] : j == 0 ? slot : j - 1 < slot ? j - 1 : j; kc += kj < k && ficha_[j].classe == ficha_[i].classe && std::fabs(volta_ref_[qual_ref_[j]] - volta_ref_[qual_ref_[i]]) < .8; } int na = 0; for (int j = 0; j < n; j++) na += ficha_[j].classe == ficha_[i].classe && qual_ref_[j] == qual_ref_[i]; const double hab = .30 * (1 - (kc + .5) / std::max(1, na)) + .70 * std::clamp(.5 + 1.5 * (r.pers.talento - .5), 0., 1.); ritmo_[i] = (nivel > 1 ? .955 + .037 * std::min(1., (nivel - 1) / .05) + (.025 - .013 * std::min(1., (nivel - 1) / .05)) * hab : (.955 + .025 * hab + .004 * rnd()) * nivel) *      /* no nivel maximo todos andam a 100% do carro; o que passa disso vem de cada curva (ousa, perseguicao) */ std::sqrt((1 - r.eq.aderencia) * (drv[i].comp == 3 && c.c.pneu_rua ? pneu_rua_fatores(c.c.pneu_rua).mu : 1));      /* aprendeu de slick: com rua ou radial o limite e o do pneu montado */      /* talento e lugar no grid, que nao separa certinho: tem rapido saindo de tras */      /* kc: posicao entre os carros iguais: num grid misto a queda de ritmo nao soma com a do carro */
            if (mans) {                                                       // o primeiro do grid fica na vaga mais adiantada
                const double sv = MANS_S0 + MANS_PASSO * ((MANS_N - n) / 2 + n - 1 - k); r.turns = sv >= L_ ? 0 : -1; r.lane = -2.4 + 4.6 * k / std::max(1, n - 1); c.reset(t, Autopilot::wrap(sv, L_), MANS_LAT, 0); c.q = c.q * Quat{std::cos(MANS_ANG / 2), 0, 0, std::sin(MANS_ANG / 2)}; c.gear = 1; r.sai_vaga = sinal + .5 + .25 * rnd() + .13 * k; r.sl = c.s; r.v0 = 0; r.off = MANS_LAT - linha(i, c.s); ya_[i] = MANS_LAT; tl_[i].assign(cells_, (float)MANS_LAT); tt_[i].assign(cells_, -1e9f); continue;
            }
            c.reset(t, L_ - 95 - (n > 24 ? 7 : 9.5) * k, r.lane, VLARGA); r.sl = c.s; r.v0 = VLARGA; r.off = r.lane - linha(i, c.s); ya_[i] = r.lane; tl_[i].assign(cells_, (float)r.lane); tt_[i].assign(cells_, -1e9f);
        }
        look();
    }
    static constexpr double VLARGA = 30;
public:
    int volta_pista_n(int i) const { return misto ? volta_pista_[i] : 0; }
private:
    // Parte da aderencia que vem da asa na velocidade planejada daqui: so ela some atras de outro carro
    double pressao(int i) const { const Car &c = *car[i]; const double v = ref(i).planned(c.s + c.speed() * .3), a = .5 * c.c.rho * c.c.cla * v * v / c.c.mass; return a / (9.81 + a); }
    double quente() const { return smooth((clock - green - 30) / 40) * (phase == GREEN ? 1 : 0); }      // 0 na primeira volta (pneu frio, pelotao espremido), 1 depois
    // Na vaga: reage a bandeira e espera um vao entre os que ja vem embalados. Verdadeiro enquanto o carro esta parado
    bool larga_mans(int i) {
        Driver &d = drv[i]; const Car &c = *car[i]; if (clock > d.sai_vaga + 12) return false; if (na_vaga(i)) { if ((i == 0 && pessoa_) || clock < d.sai_vaga - .05 || clock > sinal + 24) return true;
            for (int j : near_[i]) if (!na_vaga(j) && !drv[j].out) { const Car &o = *car[j]; const double x = dist(c.s, o.s); if (o.speed() > 5 && x < 2 && x > -(4 + 1.1 * o.speed()) && o.lat < -1.2) { d.sai_vaga = clock + .2; return true; } }
            return true; }
        if (ya_[i] < -7 && ya_[i] > -8) { ya_[i] = -3.2; d.off = -3.2 - linha(i, c.s); } return false;
    }
public:
    double onde(int i, double s) const { return misto ? linha(i, s) : 0; }
    double ritmo(int i) const { return misto ? ritmo_[i] : 1; }
    double planeja(int i, double s) const { return misto ? ref(i).planned(s) : 0; }
private:
    // Cada um aprendeu tres linhas com o seu carro: a ideal e uma por metade da pista. Lado a lado cada um corre na sua metade, com a velocidade dela
    std::vector<std::array<Autopilot, 2>> refs_lado_; const Autopilot &ref_lado(int i) const { return refs_lado_[qual_ref_[i]][drv[i].faixa > 0]; }
    // Faixas da largura de um carro, de beira a beira. Codigo da faixa: 0 ideal, 1/-1 as linhas aprendidas de cada metade, 100 + n a posicao n, contada em quartos de faixa desde a direita
    std::vector<std::vector<Autopilot>> trilhos_; int n_trilho_ = 0; int ultima() const { return 100 + 4 * (n_trilho_ - 1); }
    void faz_trilhos(const Track &t) {
        double w = 0; int m = 0; for (double s = 0; s < L_; s += 10, m++) { const V3 e = t.at(s, 0); double h = s; const TrackPoint z = t.query(e.x, e.y, h); w += z.inner - z.outer - 2.6; } n_trilho_ = std::clamp((int)(w / std::max(1, m) / 2.35) + 1, 2, 8); trilhos_.assign(refs_.size(), {});
        for (size_t k = 0; k < refs_.size(); k++) for (int q = 0; q < n_trilho_; q++) { trilhos_[k].emplace_back(); Autopilot &a = trilhos_[k].back(); a.trilho = (double)q / (n_trilho_ - 1); const Saber &e = refs_lado_[k][1].saber, &d = refs_lado_[k][0].saber; if (e.ok() && d.ok() && e.uso.size() == d.uso.size()) { a.saber = e; a.saber.faixa = 0; for (size_t i = 0; i < e.uso.size(); i++) { a.saber.uso[i] = (q == 0 || q == n_trilho_ - 1 ? .91 : .97) /* a escola treina o meio de cada metade: a beira e estimada e fica com folga (5% na velocidade pede ~6% na aderencia) */ * std::min({e.uso[i], d.uso[i], 1.05}); a.saber.freia[i] = .85 * std::min(e.freia[i], d.freia[i]);      /* paralelo a pista a curva aperta de uma vez: freia antes, para nao chegar freando com o volante virado */  a.saber.sai[i] = std::min(e.sai[i], d.sai[i]); } } a.prepare(t, refs_c_[k]); }
    }
    std::vector<CarSpec> refs_c_;
    double linha(int i, double s) const { s = Autopilot::wrap(s, L_); const double a = ref(i).linha(s) + passeio(i, s), m = drv[i].mescla; return m > 0 ? a + (linha_f(i, drv[i].faixa, s) - a) * smooth(m) : a; }
    double plano(int i, double s) const { s = Autopilot::wrap(s, L_); const double a = ref(i).envelope(s), m = drv[i].mescla; if (m > 0 && drv[i].tec == CRUZA) return .97 * a; return m > 0 ? std::min(a + (plano_f(i, drv[i].faixa, s) - a) * smooth(m), a) : a; }
    double no_ar_sujo(int i) const { const Car &c = *car[i]; return std::sqrt(std::max(.3, 1 - 1.3 * c.c.teme * c.air.def * pressao(i))); }
    // Curva de pe embaixo: o teto dela nunca foi medido na escola (o carro nao chega la), entao o ar sujo desconta da velocidade que ele faz ali de verdade, sozinho
    double colado(int i) const {
        const Car &c = *car[i]; if (phase != GREEN || c.air.def < .02) return 1e3; double m = 1e3; for (double x : {.1, .5, .9}) { const double q = c.s + x * c.speed(), V = ref(i).planned(q), g = V * V * std::fabs(at(k_, q)); if (g > 12) m = std::min(m, V); } return m * no_ar_sujo(i) * .985;
    }
    // Trocar para uma faixa mais de fora no meio da curva gasta aderencia: alem de contornar, o carro tem de parar de abrir antes da faixa nova. Devolve quanto do ritmo sobra para isso
    double abre_na_curva(int i) const {
        const Driver &d = drv[i]; const Car &c = *car[i]; if (phase != GREEN || !auto_(i) || d.mescla <= 0 || d.crash || d.box) return 1;
        const double v = std::max(8., c.speed()), q = at(k_, c.s + .4 * v), V = plano(i, c.s + .4 * v), tem = V * V * std::fabs(q); if (tem < 6) return 1;
        const double fora = q > 0 ? -1 : 1, abre = fora * lateral(i), falta = std::max(.5, fora * (linha(i, c.s + .4 * v) - c.lat)), a = abre > .4 ? std::min(6., abre * abre / (2 * falta)) : 0;
        return std::sqrt(std::max(.7, 1 - a / tem));
    }
    void escolhe_faixa(int i, double T) {      // com alguem emparelhado (ou quase) vai para a sua metade; sozinho de novo, volta a ideal
        Driver &d = drv[i]; const Car &c = *car[i]; const double sa = c.s + 4 + c.speed() * .24, antes_ = linha(i, sa); if (d.pensou++ % 5 == 0) decide(i); const int q = d.faixa_q;
        if (q) { if (q != d.faixa) { d.faixa = q; if (d.mescla > .5) d.mescla = 1; } d.mescla = std::min(1., d.mescla + 2.2 * T); } else d.mescla = std::max(0., d.mescla - 1.2 * T);
        // O plano anda junto do carro: se ele ficou longe do que foi pedido, o alvo volta para perto de onde ele esta, e a velocidade e a de quem ainda nao chegou na linha
        if (phase == GREEN && auto_(i) && c.speed() > 12 && !d.box && ya_[i] > 90) { const double dev = c.lat - (linha(i, c.s) + d.off); if (std::fabs(dev) > 1) d.off += (dev - (dev > 0 ? 1 : -1)) * std::min(1., 6. * T); }
        d.off += antes_ - linha(i, sa);      // trocar de linha nao muda o alvo de repente: parte de onde esta e vai chegando
    }
#include "disputa.inc"
    double lado_par(int i, int j) const { return 2.35 + largura(i, j) + (qual_ref_[i] != qual_ref_[j] ? .25 : 0); }
    // Freada de quem vai na frente (m/s2, negativa), medida do carro e alisada em 60 ms: quem segue freia junto, em vez de esperar a velocidade cair
    std::vector<std::array<double, 3>> frea_;
    double acel_de(int j) const { return j < (int)frea_.size() ? std::clamp(frea_[j][2], -16., 6.) : 0; }
    double freio_max(int i) const { const CarSpec &k = car[i]->c; return k.freia * k.mu * car[i]->seco_fator() * 9.81; }
    // Andar na caixa do outro: freia junto e na mesma medida, encosta ate g0 e so cede quando a distancia que resta pede boa parte do freio. Sem velocidade-limite: era isso que fazia a sanfona
    double segue(int i, int j, double g, double molhado) const {
        const double v = car[i]->speed(), dv = v - car[j]->speed(), al = acel_de(j), b = mh(Manha::FREIA, i) * freio_max(i) * molhado, g0 = .5 + (mh(Manha::COLA, i) + mh(Manha::COLA_FRIO, i) * (1 - quente()) + .25 * (1 - molhado)) * v;
        double pede = (dv > 0 ? dv * dv / (2 * std::max(.3, g - .6 * g0)) : 0) - al, calma = 0;
        // Ele freou no ponto dele, e o meu chega depois: conta em metros, nao na mesma hora. So antecipo se o chao que resta ate a curva nao der
        if (pe_embaixo() && al < -3 && g > .6 * g0 + 1 && phase == GREEN && !curvas_.empty()) { const Curva *k = proxima(car[j]->s); const double u = car[j]->speed(), vm = .93 * ref(j).planned(k->s); if (dist(car[j]->s, k->s) > 0 && u > vm + 2 && v > vm) { const double q = (v * v - vm * vm) / (2 * ((u * u - vm * vm) / (-2 * al) + g - .6 * g0)); if (q < pede) pede = q, calma = .15; } }
        const double l1 = .7 + calma, tarde = pede > l1 * b ? -1.05 * pede : 14 - (14 + l1 * b) * smooth((pede / b - l1 + .2) / .2);      /* sem pressa de frear, o pe e todo dele: com teto de 5 m/s2 quem vinha atras saia de toda curva lenta com meio acelerador */
        const double cola = al + 1.6 * (g - g0) - 2.2 * dv; return g < g0 + 1.5 + .4 * std::max(0., dv) ? std::min(tarde, cola) : tarde;
    }
    double freada_de(int j) const { return j < (int)frea_.size() ? std::clamp(frea_[j][2], -16., 0.) : 0; }
    void mede_freada() { frea_.resize(car.size(), {0, 0, 0}); for (int j = 0; j < (int)car.size(); j++) { auto &f = frea_[j]; const double v = car[j]->speed(), dt = clock - f[1]; if (dt < .004) continue; if (dt < .05) f[2] += ((v - f[0]) / dt - f[2]) * std::min(1., dt / .06); else f[2] = 0; f[0] = v; f[1] = clock; } }
    double lateral(int j) const { const Car &c = *car[j]; return c.dir.x * c.vel.y - c.dir.y * c.vel.x; }      // m/s para a esquerda da pista
    // Chegando em alguem bem mais lento: onde cada um vai estar quando se encontrarem? Se for no mesmo lugar, ja e fila, mesmo que agora ele esteja do outro lado da pista
    bool encontro(int i, int j, double x, double lij) const {
        const Car &c = *car[i], &o = *car[j]; const double dv = c.speed() - o.speed(), g = x - lij; if (dv < 2 || g < 0 || g > dv * 2.4) return false;
        const double tc = g / dv, s = Autopilot::wrap(o.s + o.speed() * tc, L_), w = std::min(1., tc / 1.2), eu = (c.lat + lateral(i) * std::min(tc, .6)) * (1 - w) + (linha(i, s) + drv[i].off) * w, el = (o.lat + lateral(j) * std::min(tc, .6)) * (1 - w) + (linha(j, s) + drv[j].off * .6) * w; return std::fabs(eu - el) < 2.3;
    }
    // Regras do pe embaixo (01/01/2027): so em autodromo e depois que o bolo da largada abriu. Na primeira meia volta vale a margem inteira
    bool pe_embaixo() const { return !Cerebro::rua && clock > green + 25; }
    // Ja saiu de tras dele: ao lado agora, daqui a meio segundo e nas duas faixas adiante. Entao nao e fila, e o pe fica no fundo
    bool solto_dele(int i, int j, double x, double lij) const {
        if (phase != GREEN || !auto_(i) || drv[j].crash || drv[j].still > .5 || x < lij * .6) return false; const Car &c = *car[i], &o = *car[j]; const double dl = o.lat - c.lat, z = dl > 0 ? 1 : -1, L2 = 2.0 + largura(i, j); if (dl * z < L2 || (dl + (lateral(j) - lateral(i)) * .5) * z < L2) return false;
        for (double q : {12., 35.}) { const double s = Autopilot::wrap(c.s + q, L_); if ((linha(j, s) + drv[j].off - linha(i, s) - drv[i].off) * z < L2) return false; } return true;
    }
    void pensa_misto(int i) {
        if (drv[i].out) return; if (mans && larga_mans(i)) return; const double T = .004;      /* 250 leituras por segundo; escolha de linha, 50 */ defende(i, T); escolhe_faixa(i, T); Car &c = *car[i]; Driver &d = drv[i]; const double v = c.speed(), la = 4 + v * .24, base = linha(i, c.s + la), lo = std::min<double>(at(lo_, c.s + la), base), hi = std::max<double>(at(hi_, c.s + la), base); d.aseg = 99; double vl = 200, mn = lo, mx = hi, gap = 1e9, ce = 99, cd = -99; int blo = -1; const bool reta = reta_livre(i); double aperto = 0; const double freio_mol = pista_->clima && pista_->agua > .05 ? std::clamp(pista_->confia(c.s, c.lat, v, c.composto) * (c.composto == 2 ? c.quente_ : 1) * (clock < green + 30 ? .72 : .92), .35, 1.) : 1;      // no molhado (ou com o pneu errado) o freio segura menos: distancia maior
        for (int j : near_[i]) {
            if (drv[j].out || na_vaga(j)) continue; const Car &o = *car[j]; const double x = dist(c.s, o.s), dl = o.lat - c.lat, lij = vao(i, j, x), g = x - lij, dd = (o.lat - ref(j).linha(o.s)) - (c.lat - ref(i).linha(c.s)); const bool atras = camp && phase == YELLOW && !drv[j].crash && drv[j].still < .8, curvo = camp && x > lij + .5 && x < (atras ? 40 : 20) && (atras ||  (std::min(ref(i).planned(o.s), ref(i).planned(o.s + 30)) < 40 || (clock < green + 25 && clock > green + 4 && o.speed() < v + .5))); const bool fila = x > lij * .6 && x < 60 && !(pe_embaixo() && !curvo && solto_dele(i, j, x, lij)) && ((x < 40 && std::fabs(dd) < (curvo ? 4.8 : 1.9) && !(d.pass == j && d.mescla > .5)) || (x < 25 && std::fabs(dl) < 2.1) || (x < 16 && std::fabs(dl) < 6 && (dl + (lateral(j) - lateral(i)) * .7) * (dl > 0 ? 1 : -1) < 2.1) || encontro(i, j, x, lij));      /* fechando em diagonal: quem esta atras cede antes de encostar */      // dd: afastamento contado a partir da linha. No meio de um S o carro da frente parece ao lado, mas vai na mesma linha. Em curva, quem vai na frente e escorrega para fora volta para a linha: no grid misto ninguem mergulha nesse buraco
            if (mans && clock < d.sai_vaga + 12 && c.lat < -4.8 && (o.lat < -4 || x > 3)) { if (x > 0 && x < 9 && std::fabs(dl) < 2.2) vl = std::min(vl, std::max(5., o.speed() + 1.5)); continue; }      // ainda na faixa das vagas: os carros saem em paralelo, 3 m um do outro
            if (camp && phase == GREEN && x > 1.2 && x < lij + 5 && std::fabs(dl) > 1.2 && std::fabs(dl) < 9 && clock > green + 5) {      // lado a lado e a linha dele, logo adiante, encosta na beira do meu lado: nao cabem dois, e quem esta atras cede antes da curva
                const double L2 = lado_par(i, j) + .3; bool cabe = true; for (double q = 20; q <= 75 && cabe; q += 11) { const double s = o.s + q, y = linha(j, s) + drv[j].off * .5; cabe = dl < 0 ? at(hi_, s) - y > L2 : y - at(lo_, s) > L2; } if (!cabe && !(reta && pe_embaixo())) vl = std::min(vl, std::max(12., o.speed() - 1.5 - .35 * std::max(0., lij + 2 - x)));
            }
            if (std::fabs(x) < lij + 1.2) { const double lado = 2.35 + largura(i, j) + (qual_ref_[i] != qual_ref_[j] ? .25 : 0); const double vem = lateral(j) * .5; if (dl > 0) { const double z = o.lat + std::min(0., vem) - lado; mx = std::min(mx, z); ce = std::min(ce, z); } else { const double z = o.lat + std::max(0., vem) + lado; mn = std::max(mn, z); cd = std::max(cd, z); } if (x < lij * .6 || (std::fabs(dl) > 1.7 && !fila)) continue; }
            if (x <= 0 || x > std::max(110., (v * v - o.speed() * o.speed()) / 9 + 30)) continue; const double meu = std::clamp(linha(i, o.s) + d.off, at(lo_, o.s), at(hi_, o.s)), w = std::min(1., x / 45); if (!fila && std::fabs(o.lat - (c.lat * (1 - w) + meu * w)) > 2.2) continue;
            const double r = g - .8 - (.06 - .05 * quente() + (clock < green + 22 ? 0. : 0) + (clock < green + 30 ? .45 : mh(Manha::RESPIRO, i)) * (1 - freio_mol)) * v, u = std::max(0., o.speed() + .45 * std::min(0., freada_de(j) + 1.5)), lim = r > 0 ? std::sqrt(u * u + 2 * (atras ? 7 * std::clamp(c.quente_, .55, 1.) - 1.5 : (7 + (.77 * c.c.freia * c.c.mu * 9.81 - 7) * quente()) * (u < .55 * v ? .62 : 1) * freio_mol) * r) : std::max(u < 3 && std::fabs(dl) > .6 ? 3. : 0., u + 1.2 * r); if (phase == GREEN && auto_(i) && !drv[j].crash && drv[j].still < .5 && o.speed() > std::max(8., .55 * v)) d.aseg = std::min(d.aseg, segue(i, j, g, freio_mol)); else if (lim < vl) vl = lim; if (reta && v > u) aperto = std::max(aperto, g > 1.2 ? (v - u) * (v - u) / (2 * std::max(.3, g - 1)) : drv[j].still > .5 ? 99. : 1.5 * (v - u)); if (reta && (drv[j].crash || drv[j].still > .5)) aperto = 99; if (g < gap) { gap = g; blo = j; }
        }
        for (const Official &o : crew) if (o.kind && o.mode && o.v > 5 && !o.via) {      // resgate e ambulancia andando: segue atras, como de qualquer carro
            const double x = dist(c.s, o.s), w = std::clamp(x / 45, 0., 1.), meu = std::clamp(linha(i, o.s) + d.off, at(lo_, o.s), at(hi_, o.s)); if (x <= 0 || x > 110 || o.v > v + 3 || (std::fabs(o.lat - (c.lat * (1 - w) + meu * w)) > 2.6 && (x > 25 || std::fabs(o.lat - c.lat) > 2.6))) continue;
            const double r = x - 6.5 - (.16 - .05 * quente()) * v; vl = std::min(vl, r > 0 ? std::sqrt(o.v * o.v + 2 * 5 * r) : std::max(3., o.v + 1.2 * r));
        }
        // Parados, destrocos e resgate: contorna pelo lado com mais espaco
        std::vector<std::pair<double, double>> ob; double desvio = 0, perto = 1e9, sobra = 9;
        for (int j : near_[i]) if (!no_box(j) && car[j]->speed() < 6 && (drv[j].still > .8 || drv[j].crash || drv[j].out)) { const double x = dist(c.s, car[j]->s); if (x > -6 && x < 90) ob.push_back({x, car[j]->lat}); }
        for (size_t k = 1; k < crew.size(); k++) if (crew[k].mode && crew[k].v < 5.5) { const double x = dist(c.s, crew[k].s); if (x > -7 && x < 90) ob.push_back({x, crew[k].lat}); }
        for (auto &a : dest.p) if (a.tipo != LASCA && a.parada) { const double x = dist(c.s, a.s); if (x > -4 && x < 70) ob.push_back({x, a.lat}); }
        for (auto &a : barr.solto) { const double x = dist(c.s, a.s); if (x > -4 && x < 70) ob.push_back({x, a.lat}); }
        double wr_ = 0, wl_ = 0; pista_->walls(Autopilot::wrap(c.s + 10, L_), wr_, wl_); const double folga_d = std::clamp(wr_ - 2.4, 0., 3.5), folga_e = std::clamp(wl_ - 2.4, 0., 3.5);      // quanto de grama da para usar de cada lado
        ob.erase(std::remove_if(ob.begin(), ob.end(), [&](auto &o) { return o.second < lo - 1.5 || o.second > hi + 1.5; }), ob.end());
        // Quem ja passa longe do que esta parado segue no ritmo: so conta o que fica no caminho da linha dele
        if (phase == GREEN) ob.erase(std::remove_if(ob.begin(), ob.end(), [&](auto &o) { const double x = std::max(o.first, 0.); return std::fabs(linha(i, Autopilot::wrap(c.s + x, L_)) + d.off * std::max(0., 1 - x / 60) - o.second) > 2.7 && (x > 35 || std::fabs(c.lat - o.second) > 2.2); }), ob.end());
        for (auto &o : ob) perto = std::min(perto, o.first);
        if (!ob.empty()) {      // olha o grupo inteiro e escolhe o vao mais livre, nao so o lado do primeiro obstaculo
            double nota = -1e9; for (double y = lo - folga_d; y <= hi + folga_e; y += .25) { double f = 9; for (auto &o : ob) if (o.first < perto + 28) f = std::min(f, std::fabs(y - o.second)); const double z = std::min(f, 2.9) * 10 - .25 * std::fabs(y - c.lat) - 1.2 * (std::max(0., lo - y) + std::max(0., y - hi)); if (z > nota) { nota = z; desvio = y; sobra = f; } }
        }
        const bool contorna = perto < 1e8; d.leve = reta && !contorna && aperto < 3.5; if (contorna) vl = std::max(std::min(vl, std::sqrt((phase == YELLOW ? 7. * 7 : std::pow(9 + 14 * std::clamp((sobra - 1.95) / .95, 0., 1.), 2)) + 2 * 5 * std::max(0., perto - 16))), 6.); const bool tampado = contorna && sobra < 1.95 && perto > 2; if (tampado) vl = std::min(vl, std::sqrt(2 * 3. * std::max(0., perto - 11)));      // sem passagem: espera o resgate abrir
        const double fd_ = contorna ? folga_d : 0, fe_ = contorna ? folga_e : 0; d.grama_d = fd_; d.grama_e = fe_;
        aquece(i, T); if (phase == YELLOW) { double ff = 0; vl = std::min(vl, std::min(hold(i, v, ff), std::max(15., .66 * ref(i).planned(c.s)))); if (std::fabs(dist(c.s, inc_s)) < 60 && inc_s >= 0 && !clear_) vl = std::min(vl, 16.); }
        const double aqui = plano(i, c.s), adiante = ref(i).planned(c.s + 25 + v * 1.1); double alvo = pista_->clima && phase == GREEN && clock > green + 20 ? base * (1 - .42 * std::clamp((molhada_linha_ - .05) / .3, 0., 1.)) : base; double curva = 200; for (double x = 8; x < 60 + 1.5 * v; x += 8) curva = std::min(curva, ref(i).planned(c.s + x)); bool ladoalado = false; for (int j : near_[i]) if (!drv[j].out && !na_vaga(j) && !no_box(j) && std::fabs(dist(c.s, car[j]->s)) < vao(i, j, dist(c.s, car[j]->s)) + 1.5) ladoalado = true;
        double freia_ = 10; while (freia_ < 420 && ref(i).planned(c.s + freia_) > .93 * v) freia_ += 10;
        if (guarda_[i] < 90 && (curva < 46 || phase != GREEN || contorna)) guarda_[i] = 99;            // depois da tentativa fica na faixa ate a freada: nao volta para a linha no meio da reta
        // Piloto do Muse (ia.h): um deslize raro por curva, ataque com criterio e bandeira azul. Defesa (pode_defender) desligada: ver ROADMAP. Nada de serpente aqui.
        const bool curva_ = curva < 46; if (curva_ != d.na_curva) { d.na_curva = curva_; d.linhas = 0; d.erra = curva_ && i ? ia::deslize(d.pers, .5 + .5 * rnd()) : 0; 
            // Extrapola: com gente na frente ou nos calcanhares, entra acima do que aprendeu. O carro escorrega e ele corrige na mao; quem e mais solido faz menos
            if (curva_) { d.ousa = 0; if (auto_(i) && phase == GREEN && clock > green + 8) { double perto = 0; for (int j : near_[i]) if (!drv[j].out) { const double x = dist(c.s, car[j]->s); if (x > -14 && x < 22) perto = 1; } const double q = .5 + .5 * rnd(); if (q < (perto ? .22 + .40 * d.pers.agressividade : .08)) d.ousa = (.008 + .022 * (.5 + .5 * rnd())) * (1.3 - .6 * d.pers.consistencia); } } }
        double atras_m = 1e9; bool atacado = false; d.azul = 0; d.azul_para = -1;
        if (phase == GREEN && clock > green + 25 && !d.box && !contorna) for (int j : near_[i]) {
            if (drv[j].out || na_vaga(j) || no_box(j) || drv[j].crash) continue; const Car &o = *car[j]; const double x = dist(c.s, o.s); if (x >= 0 || x < -60) continue; const double dv = o.speed() - v, g = -x - vao(i, j, x); atacado |= drv[j].pass == i || g < 7 || (g < 25 && std::fabs(o.lat - c.lat) > 2) || dv > 5;      // quem ja saiu para passar, ou vem perto demais: nao fecha a porta
            if (const int az = ia::decide_azul(tempo_prova >= 3600 || laps >= 80 || multiclasse() ? ia::Formato::Endurance : ia::Formato::Sprint, -x, dv, progress(j) - progress(i) > L_ - 80, ficha_[j].classe >= 0 && ficha_[i].classe >= 0 && ficha_[j].classe < ficha_[i].classe)) { d.azul = az; d.azul_para = j; } else if (g > 3 && dv > .3 && std::fabs(o.lat - c.lat) < 2) atras_m = std::min(atras_m, g);
        }
        if (i && !atacado && !curva_ && !ladoalado && d.pass < 0 && guarda_[i] > 90 && v > 30 && freia_ > 90 && d.azul == 1) {
            double k = 0; for (double x = 30; x < 420 && std::fabs(k) < 1 / 70.; x += 6) k = at(k_, c.s + x); guarda_[i] = (k > 0 ? 1 : -1) * (d.azul == 1 ? -1.8 : 1.2 + d.pers.defesa); d.linhas++;      // azul de prova curta: abre por fora
        }
        if (d.pass < 0 && d.mescla <= 0 && !d.box && !contorna && phase == GREEN && clock > green + 20) alvo = std::clamp(alvo + linha_chuva(i, c.s + la), lo, hi);
        if (d.erra > 0 && d.pass < 0 && d.mescla <= 0 && !contorna) { const Curva *k = proxima(c.s); if (k && dist(c.s, k->s) < 25) alvo = std::clamp(alvo - k->lado * std::min(2.2, 60 * d.erra), lo + .2, hi - .2); }      // errou: passa do ponto e abre a porta por dentro
        if (busca_agua && pista_->clima && pista_->piso && c.composto == 2 && phase == GREEN && d.pass < 0 && guarda_[i] > 90 && !contorna && curva > 44 && v > 22) {      // pista secando: na reta sai do trilho seco e passa na agua para esfriar o pneu de chuva
            const double q = std::max({c.tb[0], c.tb[1], c.tb[2], c.tb[3]}), liga = c.c.t_bom - 32 + .5 * (c.c.janela + 14); if (q > (agua_l_[i] < 90 ? liga - 6 : liga)) { const Piso &P = *pista_->piso; auto molhado = [&](double l) { double w = 0; for (double x : {12., 30., 50.}) w += std::min(1.2, (double)P.le(P.a, c.s + x, l)) / 3; return w; }; double me = std::max(.09, molhado(alvo) + .06), on = 99; for (double l = lo + .5; l < hi - .4; l += .5) { const double w = molhado(l) - .012 * std::fabs(l - c.lat) + (std::fabs(l - agua_l_[i]) < .6 ? .03 : 0); if (w > me) { me = w; on = l; } } agua_l_[i] = on; if (on < 90) alvo = on; } else agua_l_[i] = 99;
        } else agua_l_[i] = 99;
        if (d.fin > 0) {                                                      // volta de desaceleracao: devagar, sem passar, com distancia de quem vai a frente
            if (d.pass >= 0 && car[d.pass]->speed() > 8) d.pass = -1; vl = std::min(vl, 58 - 22 * smooth((clock - d.fin - 3) / 9)); for (int j : near_[i]) { const Car &o = *car[j]; const double x = dist(c.s, o.s); if (x > 0 && x < 70 && drv[j].box < 2 && !drv[j].out && std::fabs(o.lat - c.lat) < 5) vl = std::min(vl, std::max(o.speed() < 3 ? 4. : 0., o.speed() + .25 * (x - 32))); }
        }
        double fx = 1; if (const double tr = reta && pe_embaixo() ? 200. : trafego(i, v); tr < vl) { vl = tr; conta_alivia++; } if (d.pass >= 0) guarda_[i] = 99; else if (guarda_[i] < 90) alvo = std::clamp(base + guarda_[i], lo + .35, hi - .35);
        if (d.pass >= 0) alvo = base; if (contorna) alvo = desvio; if (d.crash == 2) { alvo = lo + .3; vl = std::min(vl, c.lat < lo + 1.2 ? 0. : 18.); } else if (d.crash == 3) vl = std::min(vl, 30.); if (phase == FORM) alvo = d.lane;
        // Escapou e esta lento: espera a brecha na beira, do lado em que esta, antes de voltar para a linha
        if (phase == GREEN && auto_(i) && clock > green + 10 && !d.box && v < 20 && v < .6 * ref(i).planned(c.s)) {
            const double fora_l = c.lat - ref(i).linha(c.s); bool vem = false; for (int j : near_[i]) if (!drv[j].out && !drv[j].crash) { const double x = -dist(c.s, car[j]->s), z = car[j]->speed(); if (x > -2 && x < 200 && z > v + 4 && x < 6 + (z - v) * 3.5) vem = true; }
            if (vem && std::fabs(fora_l) > 1.6 && (c.lat > at(hi_, c.s) - .3 || c.lat < at(lo_, c.s) + .3)) { if (fora_l > 0) { mn = std::max(mn, std::min(c.lat, hi)); cd = std::max(cd, mn); } else { mx = std::min(mx, std::max(c.lat, lo)); ce = std::min(ce, mx); } vl = std::min(vl, 9.); }
        }
        cerca(i, cd > ce ? .5 * (cd + ce) : cd, cd > ce ? .5 * (cd + ce) : ce, lo, hi, T); if (mn > mx) mn = mx = .5 * (mn + mx); if (contorna) { if (mn == lo) mn -= fd_; if (mx == hi) mx += fe_; } alvo = std::clamp(std::clamp(alvo, mn, mx), lo - fd_, hi + fe_); const double q = contorna ? 4. : clock < green + 6 ? mh(Manha::VIRA, i) : v > 42 ? mh(Manha::LADO_R, i) : mh(Manha::LADO_C, i); d.off += std::clamp((alvo - base - d.off) * 1.6, -q, q) * T;
        if (const double p1 = progress(i); p1 >= s1_ + 40) ya_[i] = 99; else if (ya_[i] < 90 && phase != YELLOW && !contorna && !d.crash) {      // largada: cada fila guarda a sua faixa; junta na linha so ao chegar na primeira curva
            const double w = smooth((p1 - (s1_ - 110)) / 130), yt = std::clamp(std::clamp(d.pass >= 0 ? alvo : d.lane * (1 - w) + base * w, mn, mx), lo, hi), qq = w > 0 ? 2.8 : mans ? 1.8 : mh(Manha::VIRA, i); ya_[i] += std::clamp((yt - ya_[i]) * 1.6, -qq, qq) * T; d.off = ya_[i] - base;
        }
        if (contorna && !tampado && d.crash != 2 && d.crash != 1) vl = std::max(vl, 5.);
        d.qmin = std::min(d.qmin, c.quente_); if (phase != GREEN || d.box) d.qv = false; const double frio_ = c.composto == 2 ? 1 : std::sqrt(std::clamp(c.quente_ / std::max(.5, d.qn), .6, 1.));      // pneu frio agarra ate 30% menos: o piloto alivia ate ele esquentar
        const double fora = std::max(std::fabs(d.off), std::fabs(c.lat - linha(i, c.s)) - .5), dano = c.avaria() > .45 ? .75 : 1; d.vlim = std::min(vl, phase == FORM ? (voltas_aquecimento > 0 ? std::clamp(.55 * ref(i).planned(c.s + v * 1.2), 11., VLARGA) : VLARGA) : 200.); d.v0 = v; const double solta = smooth((clock - green - 55) / 20) * (phase == GREEN ? 1 : 0);      // na primeira volta o pelotao vai espremido: margem inteira. Depois, quem persegue aperta e o pelotao anda junto do lider
        d.limit = (pista_->clima ? 1 - .11 * smooth((pista_->agua - .05) / .2) : 1) * fx * d.freio_chuva * sujeira(i) * (d.fin > 0 ? 1 - .18 * smooth((clock - d.fin - 5) / 30) : 1) * (1 - d.cede) * (1 - d.erra) * std::min(mh(Manha::TETO_, i), ritmo_[i] * mao_na_curva(i) * entrada(i) * (1 + d.ousa + (blo >= 0 && clock > green + mh(Manha::EMPURRA_T, i) ? mh(Manha::VACUO, i) * smooth((1.6 * v - gap) / (.6 * v)) : 0) + (d.pass >= 0 && d.mescla > .4 ? mh(Manha::PASSA, i) : 0))) * frio_ * (1 - mh(Manha::FORA_, i) * std::min(fora, 6.)) * (ladoalado ? 1. : 1) * (clock < green + 25 ? 1 - 0 * (1 - c.c.cautela) * (fila_[i] > 20 ? .93 : 1) : 1) * no_ar_sujo(i) * (1 + c.c.aperta * quente()) * dano * std::sqrt((pista_->clima ? pista_->confia(c.s, c.lat, v, c.composto) * (c.composto == 2 ? c.quente_ : 1) : agua > .02 ? (c.composto == 2 ? .80 - .10 * agua : .90 - .34 * agua) : 1) * std::clamp(c.inteiro_, .5, 1.) * (std::min({c.tb[0], c.tb[1], c.tb[2], c.tb[3]}) < 45 ? .97 : 1));
    }
    // Longe dos olhos de quem joga: so ai um carro abandonado pode sair da pista (sem resgate)
    bool longe(int i) const { for (int j = 0; j < (int)car.size(); j++) if (j != i && (papel == 1 ? fora(j) : j == 0) && std::fabs(dist(car[i]->s, car[j]->s)) < 260 && len(car[i]->pos - car[j]->pos) < 700) return false; return i != 0 || papel == 1; }
    // Preso no muro: re e frente, alternadas, ate apontar para a pista
    bool manobra(int i) {
        Car &c = *car[i]; Driver &d = drv[i]; if (d.re <= 0) return false; d.re -= .001; const V3 f = c.q.m() * V3{1, 0, 0}; const double e = std::atan2(c.dir.x * f.y - c.dir.y * f.x, dot(c.dir, f)) * -1, vx = dot(c.vel, f);
        if (std::fabs(e) < .6 && c.q.m().z.z > .5) { d.re = 0; d.still = 0; d.crash = 0; d.off = c.lat - linha(i, c.s); d.voff = 0; d.pass = -1; c.engata(1); return false; }
        const bool tras = std::fmod(d.re, 5.) > 2.; Controls &u = d.u; u = Controls(); if (tras ? c.gear >= 0 : c.gear < 1) { u.brake = 1; if (std::fabs(vx) < 1) c.engata(tras ? -1 : 1); return true; }
        u.steer = std::clamp(e * 9., -.8 * c.c.steer_lock, .8 * c.c.steer_lock) * (tras ? -1 : 1); u.throttle = std::fabs(vx) < 4 ? .45 : 0; return true;
    }
    void guia_misto(const Track &t, int i) {
        if (drv[i].out || manobra(i)) return; if (sozinho > 0) drv[i].limit = sozinho; Car &c = *car[i]; Driver &d = drv[i]; Controls &u = d.u; const double beira = d.mescla > .02 && !d.crash && d.box == 0 && phase == GREEN ? .7 * std::min(1., d.mescla * 3) : 0;      /* fora da linha ideal: guarda um palmo da borda para o carro assentar */ const double v = std::max(5., c.speed()), la = mans && clock < d.sai_vaga + 12 && c.lat < -4.6 ? 8. : 4 + v * .24, s = c.s + la, a_ = d.aq * std::min(2.2, .5 * (at(hi_, s) - at(lo_, s))), y = std::clamp(d.aq > 0 ? std::clamp(linha(i, s) + d.off, at(lo_, s) + a_, at(hi_, s) - a_) + serpente(i, la) : linha(i, s) + d.off, std::min<double>(at(lo_, s), linha(i, s)) - d.grama_d + beira, std::max<double>(at(hi_, s), linha(i, s)) + d.grama_e - beira); const V3 g = c.q.m().t(t.at(Autopilot::wrap(s, L_), d.piso > d.teto ? .5 * (d.piso + d.teto) : std::clamp(y, d.piso, d.teto)) - c.pos);
        u = Controls(); u.steer = 2 * g.y / (g.x * g.x + g.y * g.y) * (c.c.wheelbase + .0011 * v * v) * c.c.steer_ratio;
        const double e = std::min({plano(i, c.s + v * .06) * d.limit * abre_na_curva(i), d.vlim, colado(i)}) - c.speed(), k = c.patina(); u.throttle = std::clamp(.5 + e * (.5 + .22 * d.estilo.pe), 0., 1.) * std::clamp(1.9 - k, c.speed() < 9 ? .4 : .12, 1.); double fr_ = std::clamp(-e * .22 - .15, 0., 1.); if (d.aseg < 50 && phase == GREEN) { const double q = 1 - c.air.def, arrasto = .5 * c.c.rho * c.c.cda * v * v * q * q / c.c.mass + .5, push = std::min(11., .93 * c.c.power / std::max(v, 20.) / c.c.mass); u.throttle = std::min(u.throttle, std::clamp((d.aseg + arrasto) / push, 0., 1.)); fr_ = std::max(fr_, std::clamp((-d.aseg - arrasto - .4) / freio_max(i), 0., 1.)); } u.brake = fr_ * std::clamp(1 + 2.2 * (1 - std::max({c.wh[FL].slip, c.wh[FR].slip, k})), .12, 1.);      /* passou do pico: alivia o pedal para a dianteira voltar a virar */
        // Olha para onde o carro esta indo de verdade, nao so para a linha: se vai passar da borda, alivia antes; so freia (de leve) se for sair muito
        if (phase == GREEN && auto_(i) && v > 14 && !d.crash && d.box == 0) {
            const double lv = c.dir.x * c.vel.y - c.dir.y * c.vel.x, h = .55, y1 = c.lat + lv * h, s1 = c.s + v * h, sai = std::max(y1 - std::max<double>(at(hi_, s1), linha(i, s1)), std::min<double>(at(lo_, s1), linha(i, s1)) - y1) - .15;
            if (sai > 0) { u.throttle *= std::clamp(1 - sai / 1.1, .15, 1.); if (sai > 1.4) u.brake = std::max(u.brake, std::min(.25, (sai - 1.4) * .15)); }
        }
        if (d.leve) u.brake = 0;
        d.ap.mao.corrige(c, u, .01);
        // Frente escorregando alem do pico (pneu gasto): entra um pouco mais devagar dali em diante. Sem isso o MC40 abria mais a cada volta, ate o muro.
        // Tirar o pe no meio da curva foi testado e piora: quem vem atras bate
        if (phase == GREEN && c.speed() > 6) d.cede = std::clamp(d.cede + (std::max(c.wh[FL].slip, c.wh[FR].slip) > 1.3 && std::fabs(d.off) < 1 ? .03 : -.002) * .001, 0., .08);
        if (d.crash == 4 && dist(d.bate, c.s) > 0 && dist(d.bate, c.s) < 60) { u.throttle = 1; u.brake = 0; u.steer += 2.4; } if (d.crash == 1 || (d.crash == 4 && c.hit > .3)) { d.crash = 1; u.throttle = 0; u.brake = .5; }
        if (rodando(c)) { u = Controls(); u.brake = 1; u.clutch = 1; return; }
        d.up = !d.up && giro_troca(c) > c.c.rpm_max * .98 && c.gear < c.c.marchas && k < 1.3; u.up = d.up; d.dn = !d.dn && want_down(c); u.down = d.dn; if (c.c.cambio == 1) d.ap.pe.passo(u.up, u.down, c.gear, c.speed(), .01, u.clutch, u.throttle);
    }
    // Vale com ou sem bandeira amarela: agua na linha de corrida e o que cada piloto sente por onde passa
    void mede_piso() {
        conta_sente_++; if (conta_sente_ % 100 == 0 && pista_->clima && pista_->piso) { double w = 0; int m = 0; for (double s = 0; s < L_; s += 12, m++) w += pista_->piso->le(pista_->piso->a, s, at(base_, s)); molhada_linha_ = w / std::max(1, m); }
        for (int i = 0; i < (int)car.size(); i++) if (!drv[i].out && (conta_sente_ + i) % 10 == 0) sente(i);
    }
    void controla_misto(const Track &t, bool human) {
        mede_piso();
        if (phase != FORM && rule) { control(t, human); return; } const double T = .01; const int n = (int)car.size(); int lead = 0; for (int i = 0; i < n; i++) if (place[i] == 0) lead = i;
        // Voltas de aquecimento: formacao a VLARGA (serpenteando, pneu aquece pela fisica;
        // cobertor ligado sai quente, desligado sai frio e esquenta na volta). Le Mans: sai da
        // vaga diagonal no sinal e forma o pelotao; a verde so depois das voltas pedidas.
        // Sem aquecimento (0), comportamento de sempre.
        if (phase == FORM && voltas_aquecimento > 0) { const bool soltou = !mans || clock >= sinal; if (soltou && progress(lead) >= voltas_aquecimento * L_ - 40) { fecha_aquecimento(); phase = GREEN; green = clock; } }
        else if (mans && phase == FORM) { if (clock >= sinal) { phase = GREEN; green = clock; } } else if (phase == FORM && car[lead]->s > L_ - 40) { phase = GREEN; green = clock; } if (phase == FORM && clock > 12 && !mans && voltas_aquecimento <= 0) { phase = GREEN; green = clock; }
        for (int i = 0; i < n; i++) if (!drv[i].out) {
            Driver &d = drv[i]; Car &c = *car[i]; const double v = c.speed(); d.still = estado_box(i) >= 2 ? 0 : v < 3.5 ? d.still + T : 0;
            if (!rule && (papel ? bot(i) : i || !human) && !d.box) {                                            // sem roda ou destruido: encosta fora da linha e abandona
                if (d.crash == 0 && phase == GREEN && (c.sem_roda[0] || c.sem_roda[1] || c.sem_roda[2] || c.sem_roda[3] || c.avaria() > 1.45)) { d.crash = 2; d.pass = -1; }
                // Avariado e sem conseguir andar: em vez de ficar se arrastando na linha, encosta
                if (phase != GREEN || d.crash || c.avaria() < .25 || c.speed() > .4 * ref(i).planned(c.s)) d.arrasta = clock; else if (clock > d.arrasta + 5) { d.crash = 2; d.pass = -1; }
                if (d.crash == 2 && d.still > 2.5 && longe(i) && !tipo) { d.out = true; c.pos.z -= 60; continue; }
            }
            if (!rule && (papel ? bot(i) : i || !human) && !d.box && d.re <= 0 && d.crash != 2 && d.still > 4) {                                      // preso ou virado: volta a linha quando houver espaco (provisorio, ate ter resgate nas ruas)
                bool livre = true; for (int j = 0; j < n; j++) if (j != i && !drv[j].out) { const double x = dist(c.s, car[j]->s); if (x > -45 && x < 14) livre = false; }
                if (livre || d.still > 14) { if (++volta_pista_[i] > 4 || c.q.m().z.z < .5 || c.avaria() > 1.2) d.crash = 2; else { d.re = 15; d.still = 0; } }
            }
            if (laps && !d.fin && phase == GREEN && (over || i == lead) && lastp_[i] > 0 && std::floor(progress(i) / L_) > std::floor(lastp_[i] / L_) && (over || progress(i) >= laps * L_)) { d.fin = clock; d.vfim = (int)std::floor(progress(i) / L_); over = true; }
            if (lastp_[i] > 0 && std::floor(progress(i) / L_) > std::floor(lastp_[i] / L_)) { fecha_volta(i); estrategia(i); } lastp_[i] = progress(i);
        }
    }
