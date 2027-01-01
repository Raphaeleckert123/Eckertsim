    // ---- Tecnicas de disputa na pista mista e de rua (dentro da classe Race). Tudo e decisao de linha, freio e hora: o carro e o mesmo do jogador.
    // Por dentro: freia por dentro com sobreposicao real. Por fora: quando o de dentro esta coberto. Finta (drible da vaca): ameaca um lado e vai no outro.
    // X: entra mais devagar e aberto, cruza por dentro na saida. Defesa: uma mudanca so por reta, que tambem corta o vacuo de quem vem. Trafego: alivia antes para alcancar o mais lento na saida da curva.
    enum Tecnica { NENHUMA, DENTRO_, FORA_, CRUZA, FINTA };
    struct Curva { double s, ini, fim, v; int lado; }; std::vector<Curva> curvas_;      // apice, onde freia, onde termina a saida, velocidade no apice; lado: +1 o de dentro e a esquerda
    void acha_curvas() {
        curvas_.clear(); const std::vector<double> &p = refs_[0].plan; const int n = (int)p.size(); if (n < 50) return; const double ds = refs_[0].step; const int w = std::max(2, (int)(25 / ds));
        for (int i = 0; i < n; i++) {
            bool min = p[i] < 60; for (int e = 1; e <= w && min; e++) min = p[i] <= p[(i + e) % n] && p[i] < p[(i - e + n) % n] + 1e-9; if (!min) continue; int a = i, b = i; while (i - a < n / 2 && p[(a - 1 + n) % n] >= p[(a + n) % n] - .02) a--; while (b - i < n / 2 && p[(b + 1) % n] >= p[b % n] - .02 && p[b % n] < 1.35 * p[i]) b++;
            if (p[(a + n) % n] < 1.10 * p[i]) continue; double k = 0; for (double x = -15; x <= 15; x += 5) k += at(k_, i * ds + x); curvas_.push_back({i * ds, Autopilot::wrap(a * ds, L_), Autopilot::wrap(b * ds, L_), p[i], k > 0 ? 1 : -1});
        }
    }
    const Curva *proxima(double s) const { const Curva *r = nullptr; double m = 1e9; for (const Curva &c : curvas_) { const double x = Autopilot::wrap(c.fim - s, L_); if (x < m) { m = x; r = &c; } } return r; }      // a curva em que esta ou a que vem
    // Lugar que o vizinho ocupa vale no volante, nao so na intencao: chega aos poucos, sem tranco, e some aos poucos
    void cerca(int i, double mn, double mx, double lo, double hi, double T) {
        Driver &d = drv[i]; const double y = car[i]->lat; if (mx < 90) mx = std::max(mx, lo + .3); if (mn > -90) mn = std::min(mn, hi - .3);      /* ninguem abre espaco pela grama */ if (mx < 90) d.teto = std::max(mx, std::min(d.teto, std::max(y, mx)) - 4.5 * T); else d.teto = std::min(99., d.teto + 3 * T); if (mn > -90) d.piso = std::min(mn, std::max(d.piso, std::min(y, mn)) + 4.5 * T); else d.piso = std::max(-99., d.piso - 3 * T);
        if (d.teto > 25) d.teto = 99; if (d.piso < -25) d.piso = -99;
    }
    // Pensa adiante: imagina os proximos segundos em cada linha (ideal, metade esquerda, metade direita, X) com os vizinhos andando junto, e fica com a que rende mais sem bater.
    // Quem ja tem meio carro ao lado espera que o outro respeite a metade dele; sem isso, conta com o outro na linha dele e nao mergulha.
    double linha_f(int i, int f, double s) const { if (f >= 100) { const auto &z = trilhos_[qual_ref_[i]]; const int k = std::min((f - 100) / 4, n_trilho_ - 2); const double w = (f - 100) * .25 - k; return z[k].linha(s) * (1 - w) + z[k + 1].linha(s) * w; } return f == 0 ? ref(i).linha(s) : refs_lado_[qual_ref_[i]][f > 0].linha(s); }
    double plano_f(int i, int f, double s) const { const double a = ref(i).envelope(s); if (f >= 100) { const auto &z = trilhos_[qual_ref_[i]]; const int k = std::min((f - 100) / 4, n_trilho_ - 2); const double w = (f - 100) * .25 - k; return std::min(a, z[k].envelope(s) * (1 - w) + z[k + 1].envelope(s) * w); } return f == 0 ? a : std::min(a, refs_lado_[qual_ref_[i]][f > 0].envelope(s)); }
    // Chuva: a borracha molhada vira sabao, e cada um procura a pista de um jeito. Quanto agarra em cada lugar e do piso: se a escolha foi boa ou ruim, aparece no tempo.
    // 0 teima no tracado seco; 1 por fora, contornando a borracha; 2 por dentro, curto; 3 procura onde o carro agarra (o talento diz quao bem sente)
    double linha_chuva(int i, double s) const {
        if (!i || !pista_->clima || !pista_->piso || pista_->agua < .12) return 0; const Driver &d = drv[i]; const double molha = smooth((pista_->agua - .12) / .2), a = linha(i, s), lo = at(lo_, s) + .3, hi = at(hi_, s) - .3; if (d.modo_chuva == 0 || hi <= lo) return 0;
        if (d.modo_chuva == 3) return molha * d.sente_l; double k = 0; for (double x = -20; x <= 40; x += 10) k += at(k_, s + x) / 7; const double q = std::clamp(k * 70, -1., 1.), la = d.modo_chuva == 1 ? -q : q; return molha * (std::clamp(a + la * d.quanto_chuva, std::min(lo, a), std::max(hi, a)) - a);
    }
    // Curva mais fechada que a da linha estudada pede menos velocidade: compara as duas trajetorias e devolve o teto daqui ate o fim da freada
    double teto_chuva(int i) const {
        const Car &c = *car[i]; const double v = c.speed(); const double sobra = drv[i].off - linha_chuva(i, c.s), some = 30 + 1.4 * v; auto curva = [&](double s, bool com) { V3 p[3]; for (int q = 0; q < 3; q++) { const double z = Autopilot::wrap(s + (q - 1) * 12., L_); p[q] = pista_->at(z, linha(i, z) + (com ? linha_chuva(i, z) + sobra * (1 - smooth(std::max(0., dist(c.s, z)) / some)) : 0)); } const double x1 = p[1].x - p[0].x, y1 = p[1].y - p[0].y, x2 = p[2].x - p[1].x, y2 = p[2].y - p[1].y; return std::fabs(2 * (x1 * y2 - y1 * x2) / std::max(1e-6, std::hypot(x1, y1) * std::hypot(x2, y2) * std::hypot(p[2].x - p[0].x, p[2].y - p[0].y))); };
        double r = 1; for (double x = 0; x < 20 + 1.6 * v; x += 14) { const double s = Autopilot::wrap(c.s + x, L_), a = curva(s, false), b = curva(s, true), q = plano(i, s); if (b < 1 / 400. || b <= a) continue; const double alvo = q * std::sqrt(std::max(a, 1 / 400.) / b); r = std::min(r, std::sqrt(alvo * alvo + 2 * 4.5 * x) / std::max(8., plano(i, c.s))); } return std::max(.55, r);
    }
    void sente_chuva(int i) {      // modo 3: olha o piso logo adiante em cada faixa, com o erro de quem ve pelo para-brisa
        Driver &d = drv[i]; if (d.modo_chuva != 3 || !pista_->clima || !pista_->piso || pista_->agua < .12) return; const Car &c = *car[i]; const double v = c.speed(), s = c.s + 8 + .5 * v, a = linha(i, s), lo = at(lo_, s) + .4, hi = at(hi_, s) - .4; double m = -1, y = 0;
        for (double l = lo; l <= hi; l += .5) { double q = 0; for (double x : {0., .5, 1.}) q += pista_->confia(s + x * v, l, v, c.composto) / 3; q -= .010 * std::fabs(l - a) + .006 * std::fabs(l - a - d.sente_l); q += (1 - d.pers.talento) * .02 * std::sin(l * 2.3 + i * 5.1 + s * .02); if (q > m) { m = q; y = l - a; } } d.sente_l += std::clamp(y - d.sente_l, -.12, .12);
    }
    static constexpr int PASSOS = 30; static constexpr double DT = .2;
    struct Visao { int j; double s[PASSOS], y[PASSOS], v[PASSOS]; };
    void preve(int j, double x0, int f, double lim, double *s, double *y, double *v, int g = 9, double troca = 1e9) const {      // s contado a partir de quem pensa
        const Car &o = *car[j]; const CarSpec &k = o.c; double S = x0, V = std::max(1., o.speed()), off = o.lat - linha_f(j, f, Autopilot::wrap(o.s, L_)); const double vlat = 2.2;
        for (int p = 0; p < PASSOS; p++) {
            const double sp = Autopilot::wrap(o.s + (S - x0), L_), q = (g < 2 ? ref(j).envelope(Autopilot::wrap(sp + V * .1, L_)) * (S - x0 < troca ? .965 : .995) : plano_f(j, f, Autopilot::wrap(sp + V * .1, L_)) ) * lim, am = std::clamp(.75 * k.power / std::max(12., V) / k.mass - .5 * k.rho * k.cda * (1 - o.air.def) * (1 - o.air.def) * V * V / k.mass, .2, 7.); V = V < q ? std::min(q, V + am * DT) : std::max(q, V - 12 * DT); S += V * DT; if (g < 2 && S - x0 > troca && f != g) { const double z = Autopilot::wrap(o.s + (S - x0), L_); off += linha_f(j, f, z) - linha_f(j, g, z); f = g; } const double fica = f ? 0 : linha_chuva(j, Autopilot::wrap(sp + V * DT, L_)); off += std::clamp(fica - off, -vlat * DT, vlat * DT);
            s[p] = S; y[p] = linha_f(j, f, Autopilot::wrap(o.s + (S - x0), L_)) + off; v[p] = V;
        }
    }
    int faixa_em(int i, double s, double y) const { int m = 100; double q = 1e9; for (int f = 100; f <= ultima(); f += 4) { const double e = std::fabs(linha_f(i, f, s) - y); if (e < q) q = e, m = f; } return m; }      // a faixa inteira mais perto de onde o carro esta
    int lado_f(int i, int f, double s) const { if (!f) return 0; const double z = linha_f(i, f, s) - ref(i).linha(s); return z > .4 ? 1 : z < -.4 ? -1 : 0; }
    // Disputa da linha ideal: lado a lado, fica com ela quem esta na frente por um terco de carro (x: quanto o outro esta adiante)
    bool manda(int i, int j, double x) const { return clock > green + mh(Manha::MANDA_T, i) && x < -mh(Manha::DONO, i) * vao(i, j, x) && !drv[i].crash && car[i]->speed() > car[j]->speed() - 4; }
    void decide(int i) {
        sente_chuva(i); Driver &d = drv[i]; d.freio_chuva = auto_(i) && ((pista_->clima && pista_->agua >= .12) || std::fabs(d.off) > 1.2 || std::fabs(d.def_l) > .5) && !(ya_[i] < 90 && progress(i) < s1_ - mh(Manha::ANTES, i)) ? teto_chuva(i) : 1; const Car &c = *car[i];
        // Largada: cada fila guarda o seu lado ate sair da primeira curva; so quem ficou sem ninguem do outro lado vai para a linha ideal
        if (phase == GREEN && !mans && !d.box && !d.crash && !d.out && progress(i) < s1_ + mh(Manha::TRAVA_M, i) && clock < green + mh(Manha::TRAVA_T, i)) { bool gente = false; for (int j : near_[i]) if (!drv[j].out && drv[j].lane * d.lane < 0) { const double x = dist(c.s, car[j]->s); const double z = 12; gente |= x > -z && x < z; } d.faixa_q = gente ? (d.lane > 0 ? 1 : -1) : 0; d.pass = -1; d.tec = NENHUMA; return; }
        if (phase != GREEN || d.box || d.crash || d.fin > 0 || c.speed() < 10 || (ya_[i] < 90 && progress(i) < s1_ - mh(Manha::ANTES, i))) { d.faixa_q = 0; if (d.tec != NENHUMA) d.tec = NENHUMA; d.pass = -1; return; }
        Visao viz[8]; int nv = 0, frente = -1; double xf = 1e9; const double L0 = vao(i, i, 0);
        for (int j : near_[i]) { if (nv >= 8) break; if (drv[j].out || no_box(j) || na_vaga(j)) continue; const double x = dist(c.s, car[j]->s); if (x > 75 || x < -22) continue; const double dl = car[j]->lat - c.lat; const bool junto = std::fabs(x) < vao(i, j, x) + .5 && std::fabs(dl) > 1.4;
            const int f = junto ? (drv[j].faixa_q >= 100 ? drv[j].faixa_q : faixa_em(j, car[j]->s, car[j]->lat)) : drv[j].faixa_q; Visao &w = viz[nv++]; w.j = j; preve(j, x, f, std::max(.75, std::min(1., drv[j].limit)), w.s, w.y, w.v); if (x > 1 && x < xf) { xf = x; frente = j; } }
        double melhor = -1e9; int mf = 0; double nota0 = 0; const double g = d.pers.agressividade; int mg = 9; const Curva *cv = proxima(c.s), *cv2 = cv ? proxima(Autopilot::wrap(cv->fim + 1, L_)) : nullptr; const double ap = cv ? Autopilot::wrap(cv->s - c.s, L_) : 1e9; const bool dacruz = cv && frente >= 0 && xf < 25 && ap > 5 && ap < 140 && clock > green + mh(Manha::MANDA_T, i);
        // Cruzar as linhas: entrar por um lado, sair pelo outro. Vale quando sai mais forte, ou ja por dentro para a curva seguinte
        static const int OPC[5][2] = {{0, 9}, {1, 9}, {-1, 9}, {1, -1}, {-1, 1}};
        const bool transito = frente >= 0 && ((ficha_[i].classe >= 0 && ficha_[frente].classe > ficha_[i].classe) || progress(i) - progress(frente) > L_ - 80);      // mais lento ou retardatario na frente: ele nao sai da linha, quem resolve sou eu
        bool perto = false;      // fica no vacuo: so sai da linha quando da para emparelhar logo (ou ja tem gente do lado)
        for (int k = 0; k < nv; k++) { const double x = dist(c.s, car[viz[k].j]->s), z = vao(i, viz[k].j, x); perto |= x > -z - 3 && x < z + mh(Manha::ALCANCE, i) + (transito ? mh(Manha::TRAFEGO, i) : 2.2) * std::max(0., c.speed() - car[viz[k].j]->speed()); }
        bool oc_e = false, oc_d = false;      // emparelhado: a metade dele e dele. Cada um fica na sua ate um dos dois ficar para tras
        for (int k = 0; k < nv; k++) { const int j = viz[k].j; const double x = dist(c.s, car[j]->s), dl = car[j]->lat - c.lat; if (std::fabs(x) < vao(i, j, x) + (d.faixa_q >= 100 ? 3.5 : 2.) && std::fabs(dl) > 1.2 && std::fabs(dl) < 7) (dl > 0 ? oc_e : oc_d) = true; }      // solta mais tarde do que pega: nao fica entrando e saindo da faixa
        const bool par = oc_e || oc_d; bool dono = par; for (int k = 0; k < nv && dono; k++) { const int j = viz[k].j; const double x = dist(c.s, car[j]->s), dl = std::fabs(car[j]->lat - c.lat); if (std::fabs(x) < vao(i, j, x) + 2. && dl > 1.2 && dl < 7) dono = manda(i, j, x); } const double s30 = Autopilot::wrap(c.s + 25, L_);
        // Do outro lado do vizinho nao serve; e lado a lado cada um fica numa faixa inteira, com a dele livre e uns 25 cm entre os dois, como na vida real
        auto serve = [&](int f, int gx) { if (gx < 2 && par) return false; if (!par) return true; if (f && f < 100) return false; for (int k = 0; k < nv; k++) { const int j = viz[k].j; const double x = dist(c.s, car[j]->s), dl = car[j]->lat - c.lat; if (std::fabs(x) > vao(i, j, x) + 2 || std::fabs(dl) < 1.2 || std::fabs(dl) > 7) continue; if (!f && manda(i, j, x)) continue;      /* na frente por um terco de carro: a linha ideal e dele, o outro que se arranje */ const int fj = drv[j].faixa_q >= 100 ? drv[j].faixa_q : manda(j, i, -x) ? 0 : faixa_em(j, car[j]->s, car[j]->lat); for (double q : {8., 30., 55., 85.}) { const double sq = Autopilot::wrap(c.s + q, L_); if ((linha_f(j, fj, sq) - linha_f(i, f, sq)) * (dl > 0 ? 1 : -1) < 1.96 + largura(i, j) + mh(Manha::FOLGA, i)) return false; } } return true; };
        // O que a rede ve: eu, a curva que vem, quem esta na frente, atras e ao lado. Lados contados a partir do lado de dentro da curva, para valer igual para direita e esquerda
        const int rn = transito ? 2 : clock < green + 20 && (Cerebro::k[Cerebro::banco(i)][3] > 0 || Cerebro::ruido[3] > 0) ? 3 : 0; const bool pensa = perto && cv && Cerebro::ativa(rn, i); float sit[Cerebro::NX] = {}, escolha[Cerebro::NX] = {}; const double li = cv ? cv->lado : 1; int tras = -1, aolado = -1; double xt = -60, xl = 99;
        if (pensa) {
            for (int k = 0; k < nv; k++) { const int j = viz[k].j; const double x = dist(c.s, car[j]->s), dl = std::fabs(car[j]->lat - c.lat); if (dl > 1.4 && std::fabs(x) < vao(i, j, x) + 1 && dl < xl) { xl = dl; aolado = j; } else if (x < 0 && x > xt) { xt = x; tras = j; } }
            const double v = c.speed(), me = .5 * (at(lo_, c.s) + at(hi_, c.s)), la = std::max(3., .5 * (at(hi_, c.s) - at(lo_, c.s))); auto q = [](double z) { return (float)std::clamp(z, -3., 3.); }; int n = 0;
            for (double z : {std::min(1., (clock - green) / 40), std::exp(-(clock - green) / 8), ap / 150, cv->v / 50, v / 50, (c.lat - me) / la * li, g, (double)d.pers.defesa, (double)c.quente_, nv / 6.,
                frente >= 0 ? 1. : 0., frente >= 0 ? xf / 25 : 3., frente >= 0 ? (v - car[frente]->speed()) / 5 : 0., frente >= 0 ? (car[frente]->lat - c.lat) * li / 4 : 0.,
                tras >= 0 ? 1. : 0., tras >= 0 ? -xt / 25 : 3., tras >= 0 ? (car[tras]->speed() - v) / 5 : 0., tras >= 0 ? (car[tras]->lat - c.lat) * li / 4 : 0.,
                aolado >= 0 ? 1. : 0., aolado >= 0 ? dist(c.s, car[aolado]->s) / 5 : 0., aolado >= 0 ? (car[aolado]->lat - c.lat) * li / 4 : 0., aolado >= 0 ? (v - car[aolado]->speed()) / 5 : 0.,
                cv2 ? Autopilot::wrap(cv2->ini - cv->fim, L_) / 200 : 3., cv2 ? (double)cv2->lado * li : 0.}) sit[n++] = q(z);
            if (transito) { int f2 = -1; double x2 = 75; for (int k = 0; k < nv; k++) if (viz[k].j != frente) { const double x = dist(c.s, car[viz[k].j]->s); if (x > xf - .1 && x < x2) { x2 = x; f2 = viz[k].j; } } sit[0] = q((ficha_[frente].classe - ficha_[i].classe) / 2.); sit[1] = q(x2 / 25); sit[8] = f2 >= 0 ? q((car[f2]->lat - c.lat) * li / 4) : 0; }      // na fila de lentos importa tambem o segundo
        }
        const bool pe = pe_embaixo() && reta_livre(i) && frente >= 0;      // em plena aceleracao, ficar atras esperando custa mais caro que sair para passar
        const uint64_t vez = (uint64_t)(clock / 2.2 + i * .37);
        auto avalia = [&](int f, int gx) { if (!serve(f, gx)) return;
            double s[PASSOS], y[PASSOS], v[PASSOS]; preve(i, 0, f, std::max(.75, std::min(1., d.limit)), s, y, v, gx, ap - 6); double pena = 0, atraso = 0; bool bate = false; uint32_t cedeu = 0;
            for (int p = 0; p < PASSOS && !bate; p++) for (int k = 0; k < nv; k++) {
                const Visao &w = viz[k]; const int j = w.j; const double dx = w.s[p] - (s[p] - atraso), dy = std::fabs(w.y[p] - y[p]), lij = vao(i, j, dx), lat = 1.98 + largura(i, j);
                // Emparelhou antes da tomada: o outro ve e deixa a largura de um carro (e o que ele tambem faz quando pensa). Mais agressivo conta com isso mais cedo
                if (f && !(transito && j == frente) && clock > green + mh(Manha::CEDE_T, i) && dx > -lij && dx < lij * (.45 + .35 * g) && dy > lat - .1 && s[p] - atraso < ap - 12) cedeu |= 1u << k; if (cedeu >> k & 1 || dy > lat + .55) continue;
                if (dx > lij * .55 && dx < lij + 1 + mh(Manha::CAUDA, i) * v[p]) { const double falta = lij + 1 + mh(Manha::CAUDA, i) * v[p] - dx; if (dy < lat + .1) atraso += std::min(falta, std::max(0., (v[p] - w.v[p]) * DT + falta * .25)); }      // ele na frente, na mesma faixa: tenho de esperar
                else if (std::fabs(dx) <= lij * .55 + .6 || (std::fabs(dx) < lij + .3 && dy > lat - .5)) { const double z = 1 - (double)p / PASSOS; if (dy < lat) { pena += 25 + 60 * z; bate = true; break; } pena += 1.2 * z * (lat + .55 - dy); }
            }
            const double muda = std::clamp(std::fabs(linha_f(i, f, s30) - linha_f(i, d.faixa_q, s30)) / 2.2, .15, 1.); double nota = s[PASSOS - 1] - atraso * (pe ? 1 + mh(Manha::ESPERA, i) : 1) - pena - 1.5 * std::max(0., std::fabs(linha_f(i, f, Autopilot::wrap(c.s + 25, L_)) - c.lat) - 3) * (f != d.faixa_q) - (f == 0 && oc_e != oc_d ? (dono ? -4. : 5) : 0) - muda * (f != d.faixa_q && clock < d.troca_f + 1.2 ? 5 : 0) - mh(Manha::CUSTO, i) * muda * (f != d.faixa_q ? (clock < green + 8 ? mh(Manha::SEGURA, i) : d.faixa_q && d.pass >= 0 && clock < d.troca_f + 2.5 ? 9 : d.faixa_q && clock < d.troca_f + 1.2 ? 4 : pista_->clima && pista_->agua >= .12 ? 3 : 1.4) : 0) - (f ? 1.1 - .9 * g : 0); if (frente >= 0 && f) for (int k = 0; k < nv; k++) if (viz[k].j == frente && s[PASSOS - 1] - atraso > viz[k].s[PASSOS - 1] + 1) nota += mh(Manha::GANHO, i) + mh(Manha::GANHO_G, i) * g; else if (viz[k].j == frente && (cedeu >> k & 1)) nota += (lado_f(i, f, cv->s) == cv->lado ? 6 : 2) * (1 + g);      /* chegar emparelhado na freada ja vale a curva, sobretudo por dentro */ if (cv2 && f && frente >= 0 && Autopilot::wrap(cv2->ini - cv->fim, L_) < 260 && (gx < 2 ? gx : lado_f(i, f, cv2->s)) == cv2->lado) nota += 1.2 + g; if (!f) nota0 = nota;
            float x[Cerebro::NX]; if (pensa) {      // e a manobra: para onde vai, quanto muda e o que a conta de fisica espera dela
                std::copy(sit, sit + Cerebro::NX, x); auto q = [](double z) { return (float)std::clamp(z, -3., 3.); }; const double y30 = linha_f(i, f, s30), yap = linha_f(i, gx < 2 ? gx : f, cv->s); int n = 24; bool passa = false; for (int k = 0; k < nv; k++) if (viz[k].j == frente) passa = s[PASSOS - 1] - atraso > viz[k].s[PASSOS - 1] + 1;
                for (double z : {f == 0 && gx > 1 ? 1. : 0., gx < 2 ? 1. : 0., (y30 - c.lat) * li / 4, (yap - ref(i).linha(cv->s)) * li / 4, f == d.faixa_q ? 1. : 0., (s[PASSOS - 1] - atraso - 6 * c.speed()) / 40, atraso / 20, std::min(3., pena / 10), passa ? 1. : 0., frente >= 0 && cedeu ? 1. : 0., tras >= 0 ? (car[tras]->lat - y30) * li / 4 : 0., frente >= 0 ? (car[frente]->lat - y30) * li / 4 : 0.}) x[n++] = q(z);
                nota += Cerebro::vale(rn, x, i) + Cerebro::tenta(rn, vez, i * 977 + sorte_ % 9973, f * 7 + gx + 50);
            }
            if (nota > melhor) { melhor = nota; mf = f; mg = gx; if (pensa) std::copy(x, x + Cerebro::NX, escolha); }
        };
        // Da freada a saida, quem esta lado a lado fica na faixa em que entrou. Trocar ali era o que jogava os dois para fora
        const bool firme = cv && d.faixa_q >= 100 && ((par && !dono && Autopilot::wrap(c.s - cv->ini, L_) < Autopilot::wrap(cv->fim - cv->ini, L_)) || (d.mescla > .5 && Autopilot::wrap(c.s - cv->ini, L_) < Autopilot::wrap(cv->s - cv->ini, L_)));      /* sozinho de novo: so depois do apice */
        const bool azul = d.azul == 2 && !par;      // mais rapido chegando: segue a linha normal; so divide a pista depois que ele emparelha. Com ele ja colado nao atravessa na frente dele: fica onde esta
        if (firme) mf = d.faixa_q; else if (azul) mf = d.azul_para >= 0 && dist(car[d.azul_para]->s, c.s) < 14 + .6 * c.speed() ? d.faixa_q : 0; else avalia(0, 9); if (perto && !firme && !azul) {
            if (dacruz) for (int o = 3; o < 5; o++) avalia(OPC[o][0], OPC[o][1]);
            if (d.faixa_q >= 100 && (d.faixa_q % 4 == 0 || !par)) avalia(d.faixa_q, 9);
            if (!par) { avalia(1, 9); avalia(-1, 9); }
            for (int f = 100; f <= ultima(); f += 4) if (f != d.faixa_q) avalia(f, 9);
            if (!par && mf >= 100) { const int m = mf; for (int q : {-2, -1, 1, 2}) if (m + q >= 100 && m + q <= ultima()) avalia(m + q, 9); }      // ninguem do lado: usa a largura toda, em qualquer posicao
            if (melhor < -1e8) { mf = faixa_em(i, c.s, c.lat); mg = 9; }      // espremido: fica onde esta
        }
        if (pensa && !firme && !azul && Cerebro::grava && melhor > -1e8 && clock > d.anota) { d.anota = clock + .5; Cerebro::Amostra a{i, rn, clock, {}}; std::copy(escolha, escolha + Cerebro::NX, a.x); Cerebro::grava->push_back(a); }
        (void)nota0; (void)L0; if (mg < 2) { if (d.curva_s != cv->s || d.tec != CRUZA) conta_tec[CRUZA]++; d.tec = CRUZA; d.curva_s = cv->s; } else if (d.tec == CRUZA && (!cv || cv->s != d.curva_s || ap < 200)) { if (!cv || cv->s != d.curva_s || !(Autopilot::wrap(c.s - d.curva_s, L_) < 90)) d.tec = NENHUMA; } if (mf != d.faixa_q) { if (mf && frente >= 0 && xf < 30 && clock > d.cool) { const Curva *k = proxima(c.s); d.pass = frente; d.passes++; d.cool = clock + 3; if (k) { const bool finta = d.faixa_q && lado_f(i, d.faixa_q, k->s) == -lado_f(i, mf, k->s) && clock < d.troca_f + 2.2; conta_tec[finta ? FINTA : lado_f(i, mf, k->s) == k->lado ? DENTRO_ : FORA_]++; } } d.faixa_q = mf; d.troca_f = clock; if (!mf) d.pass = -1; }
        if (d.pass >= 0) { const double x = dist(c.s, car[d.pass]->s); if (x < -vao(i, d.pass, x) - 2 || x > 45 || drv[d.pass].out) d.pass = -1; }
    }
    // Fora do trilho ha bolinhas e poeira: conta com a pista que vai pegar logo adiante, nao com a do trilho
    double sujeira(int i) const {
        const Car &c = *car[i]; const Driver &d = drv[i]; if (!pista_->piso || pista_->agua > .05 || std::fabs(c.lat - ref(i).linha(c.s)) < 1) return 1; const double v = c.speed(); double m = 1; for (double x : {6., .4 * v, .9 * v}) { const double s = Autopilot::wrap(c.s + x, L_), y = std::clamp(linha(i, s) + d.off, std::min(d.piso, d.teto), std::max(d.piso, d.teto)); m = std::min(m, pista_->piso->adere(s, y, 0)); } return std::sqrt(std::clamp(m, .7, 1.));
    }
    // Estilo: quem freia tarde ganha na entrada e devolve na saida; quem carrega velocidade faz o contrario
    double entrada(int i) const { static const bool SE = getenv("SEMESTILO"); if (SE || !auto_(i) || curvas_.empty() || phase != GREEN) return 1; const Curva *k = proxima(car[i]->s); return k ? 1 + .0105 * drv[i].estilo.entrada * std::tanh(dist(car[i]->s, k->s) / 25) : 1; }
    // Ninguem repete a volta no mesmo centimetro: a linha passeia devagar, diferente em cada curva e em cada volta; na reta mais, no apice menos
    double passeio(int i, double s) const {
        static const bool SP = getenv("SEMPASSEIO"); if (SP || !auto_(i) || phase != GREEN || k_.empty()) return 0; const Car &c = *car[i]; const Driver &d = drv[i]; const double seco = pista_->agua > .12 ? .4 : 1, volta = c.laps + (s < c.s - L_ / 2 ? 1 : s > c.s + L_ / 2 ? -1 : 0), P = L_ / std::max(1., std::floor(L_ / 125)), q = volta * std::floor(L_ / 125 + 1e-9) + s / P, f = std::floor(q);
        auto u = [&](double n) { const double z = std::sin(12.9898 * (i + 1) + 4.1414 * n + .531 * (sorte_ % 9973)) * 43758.5453; return 2 * (z - std::floor(z)) - 1; }; const double w = smooth(q - f), k = std::clamp(at(k_, s) * 90, -1., 1.), a = (.22 + .41 * (1 - std::fabs(k))) * (.6 + .8 * d.estilo.passeio), x = seco * (a * (u(f) * (1 - w) + u(f + 1) * w)) + d.def_l + seco * (.26 * d.estilo.linha * k);
        const double b = ref(i).linha(s), lo = std::min<double>(at(lo_, s) + .15, b), hi = std::max<double>(at(hi_, s) - .15, b); return std::clamp(b + x, lo, hi) - b;
    }
    static double TETO() { static const double v = getenv("TETO") ? atof(getenv("TETO")) : 1.025; return v; }
    // Defesa: com alguem na caixa e embalado, fecha a porta por dentro antes da freada. Um movimento so por curva, nunca em cima de quem ja esta ao lado, e volta a abrir para contornar
    void defende(int i, double T) {
        Driver &d = drv[i]; const Car &c = *car[i]; if (!auto_(i) || curvas_.empty() || phase != GREEN || clock < green + 12 || pista_->agua > .05 || d.azul == 2) { d.def_q = d.def_l = 0; return; }
        const Curva *k = proxima(c.s); const int q = (int)(k - curvas_.data()); const double ap = dist(c.s, k->s), v = c.speed(); bool lado = false, perto = false;
        for (int j : near_[i]) if (!drv[j].out && !drv[j].crash) { const double x = dist(car[j]->s, c.s), lij = vao(i, j, -x); if (std::fabs(x) < lij + .3) lado = true; else if (x > 0 && x < lij + (Cerebro::ativa(1, i) ? .45 : .28) * v && car[j]->speed() > v - 1.2 && std::fabs(car[j]->lat - c.lat) < 5) perto = true; }
        if (d.def_k != q && ap > (Cerebro::ativa(1, i) ? 35 : 60) && ap < 45 + 3.2 * v && perto && !lado && !d.faixa_q && d.pass < 0 && (Cerebro::ativa(1, i) || reta_livre(i))) { d.def_k = q; const double z = .5 + .5 * std::sin(7.13 * i + 3.7 * q + 11.9 * c.laps); d.def_q = z < .25 + .45 * d.pers.defesa + .3 * raiva ? k->lado * (1.1 + 1.1 * d.pers.defesa) : 0;
            if (Cerebro::ativa(1, i)) {      // a rede ve quem vem, a curva e a seguinte, e escolhe entre deixar, encostar e fechar a porta
                int t = -1, f = -1; double xt = 99, xf = 99; for (int j : near_[i]) if (!drv[j].out) { const double x = dist(c.s, car[j]->s); if (x < 0 && -x < xt) xt = -x, t = j; if (x > 0 && x < xf) xf = x, f = j; } const Curva *k2 = proxima(Autopilot::wrap(k->fim + 1, L_)); const double l = k->lado; double melhor = -1e9; float e[Cerebro::NX] = {}; auto lim = [](double z) { return (float)std::clamp(z, -3., 3.); };
                for (double m : {0., .7, 1.4, 2.1}) { float x[Cerebro::NX] = {}; int n = 0; const double la = ref(i).linha(c.s); for (double z : {ap / 150, v / 50, k->v / 50, xt / 20, t >= 0 ? (car[t]->speed() - v) / 5 : 0., t >= 0 ? (car[t]->lat - c.lat) * l / 4 : 0., (c.lat - la) * l / 4, f >= 0 ? xf / 30 : 3., f >= 0 ? (car[f]->speed() - v) / 5 : 0., (double)d.pers.defesa, (double)d.pers.agressividade, t >= 0 ? (double)drv[t].pers.agressividade : 0., k2 ? Autopilot::wrap(k2->ini - k->fim, L_) / 200 : 3., k2 ? (double)k2->lado * l : 0., (double)c.quente_, t >= 0 ? c.air.def : 0., m / 2, m > 0 ? 1. : 0., t >= 0 ? (la + l * m - car[t]->lat) * l / 4 : 0., m * ap / 300}) x[n++] = lim(z);
                    const double w = Cerebro::vale(1, x, i) + Cerebro::tenta(1, c.laps * 97 + q, i * 977 + sorte_ % 9973, (int)(m * 10) + 3) + (Cerebro::w[Cerebro::banco(i)][1].empty() && std::fabs(m - std::fabs(d.def_q)) < .4 ? 1 : 0); if (w > melhor) { melhor = w; d.def_q = l * m; std::copy(x, x + Cerebro::NX, e); } }
                if (Cerebro::grava) { Cerebro::Amostra a{i, 1, clock, {}}; std::copy(e, e + Cerebro::NX, a.x); Cerebro::grava->push_back(a); }
            } }
        if (d.def_q && (ap < 30 + .4 * v || d.faixa_q)) d.def_q = 0; const double alvo = lado && std::fabs(d.def_q) > std::fabs(d.def_l) ? d.def_l : d.def_q; d.def_l += std::clamp(alvo - d.def_l, -2.2 * T, 2.2 * T);
    }
    // Reta livre: nada para frear nos proximos metros. Ali se anda na caixa do outro, sem tocar no freio
public:
    double curva_em(double s) const { return std::fabs(at(k_, s)); }
    double ideal(int i, double s) const { return ref(i).envelope(Autopilot::wrap(s, L_)); }
    double na_faixa(int i, double s) const { return plano(i, s); }
    bool reta_livre(int i) const { const double v = car[i]->speed(); if (phase != GREEN || v < 15 || pista_->agua > .05) return false; for (double x = 0; x <= 25 + 1.3 * v; x += 12) if (plano(i, car[i]->s + x) * std::min(.95, drv[i].limit) < v + 1) return false; return true; }      // pela faixa em que ele esta: um S que na linha ideal e de pe embaixo pede freio para quem vai por fora
private:
    static double KN(int k, double v) { static double z[8]; static const bool ok = [] { for (double &q : z) q = -1; if (const char *e = getenv("KN")) std::sscanf(e, "%lf,%lf,%lf,%lf,%lf,%lf,%lf,%lf", z, z + 1, z + 2, z + 3, z + 4, z + 5, z + 6, z + 7); return true; }(); return ok && z[k] >= 0 ? z[k] : v; }
    // Cada piloto tem curvas em que anda bem e curvas em que sofre: sorteado por corrida, muda aos poucos de uma para outra. E dai que nasce a aproximacao num lugar e a defesa em outro
    double mao_na_curva(int i) const {
        if (!i || curvas_.empty() || phase != GREEN) return 1; const Curva *k = proxima(car[i]->s); const int q = (int)(k - curvas_.data()); const double z = std::sin(12.9898 * (i + 1) + 78.233 * (q + 1) + .731 * (sorte_ % 10007)) * 43758.5453, u = z - std::floor(z); return 1 + .022 * (u - .5) * (1.3 - .6 * drv[i].pers.consistencia);
    }
    // Trafego de outra classe (ou volta atras): se alcancaria no meio da curva, alivia antes e chega nele embalado na saida
    double trafego(int i, double v) const {
        const Driver &d = drv[i]; double vl = 200; if (phase != GREEN || clock < green + 25 || d.pass >= 0) return vl; for (int j : near_[i]) {
            if (drv[j].out || no_box(j) || na_vaga(j)) continue; const Car &o = *car[j]; const double x = dist(car[i]->s, o.s); if (x < 8 || x > 150) continue; const bool lento = (ficha_[i].classe >= 0 && ficha_[j].classe > ficha_[i].classe) || progress(i) - progress(j) > L_ - 200; if (!lento) continue;
            const Curva *k = proxima(o.s); if (!k) continue; const double ate = Autopilot::wrap(k->fim - o.s, L_), freia = dist(o.s, k->ini); if (freia > 60 || ate > 260) continue;      // ele esta perto de uma curva
            double to = 0; for (double q = 0; q < ate; q += 5) to += 5 / std::max(8., std::min(ref(j).planned(o.s + q) * ritmo_[j], o.speed() + 25)); double eu = 0; for (double q = 0; q < x + ate; q += 5) eu += 5 / std::max(8., ref(i).planned(car[i]->s + q) * ritmo_[i]);
            const double quero = to + (vao(i, j, x) + 5) / std::max(10., k->v); if (eu < quero) vl = std::min(vl, std::max(o.speed() * .97, v * std::max(.90, eu / quero)));      // no maximo 10% a menos: e so tirar o pe
        }
        return vl;
    }
public:
    long conta_tec[5] = {}, conta_alivia = 0;      // para teste: vezes que cada tecnica foi usada
private:
