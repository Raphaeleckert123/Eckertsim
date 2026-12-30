    // Multijogador. Cada pessoa simula o proprio carro (o volante nao depende da rede); o servidor simula os bots, a direcao de prova e o resgate.
    // Na rede cada carro e o seu lugar no grid (k); aqui o carro do jogador e sempre o indice 0.
public:
    int papel = 0, meu_lugar = 0; bool entrei = false;                  // papel: 0 sozinho, 1 servidor, 2 jogador; entrei: ja recebi meu carro do servidor
    struct Remoto { bool on = false, via = false; double t = -1, t0 = -1; V3 p, v, w, ep, p0, v0, ac; Quat q, q0; double steer = 0, thr = 0, rpm = 0; int gear = 1, voltas = 0; double visto = 0; bool freia = false; rede::net::AtrasoInterp buf; };   // p0/v0/q0/t0: snapshot anterior, para interpolar entre pacotes
    std::vector<Remoto> rem;
    bool freando(int i) const { return drv[i].u.brake > .02; }
    bool fora(int i) const { return i < (int)rem.size() && rem[i].on; }
    bool bot(int i) const { return papel == 1 ? !fora(i) : i != 0; }
    int de_lugar(int k) const { return papel != 2 ? k : k == meu_lugar ? 0 : k < meu_lugar ? k + 1 : k; }
    int lugar(int i) const { return papel != 2 ? i : i == 0 ? meu_lugar : i - 1 < meu_lugar ? i - 1 : i; }
    void rede(int p, int lug) {
        toma = -1; papel = p; meu_lugar = lug; entrei = p != 2; rem.assign(car.size(), Remoto()); if (p == 2) for (size_t i = 0; i < rem.size(); i++) { rem[i].on = true; if (tipo) drv[i].box = 0; }       // ate o servidor mandar o estado, ninguem anda sozinho
    }
    // Entra no lugar de um bot (on) ou devolve o carro a ele.
    void humano(int k, bool on) {
        if (papel != 1 || k < 0 || k >= (int)rem.size()) return; Remoto &r = rem[k]; if (on == r.on) return; r = Remoto(); Driver &d = drv[k]; const Car &c = *car[k];
        if (on) { r.on = true; r.p = c.pos; r.v = c.vel; r.w = c.omg; r.q = c.q; r.t = r.visto = clock; r.rpm = c.rpm; r.gear = c.gear; r.steer = c.steer; r.thr = d.u.throttle; r.voltas = d.turns; if (!d.fin) d.crash = 0; d.box = 0; d.pass = -1; }
        else { Car &m = *car[k]; m.encaixa(*pista_); if (tipo && parado_dentro(k)) d.box = 5; else if (!tipo && !pista_->via && m.no_box(*pista_)) d.box = 4;      /* caiu dentro do box: o robo sai por ele */ d.sl = m.s; for (int w = 0; w < 4; w++) m.wh[w].w = len(m.vel) / (w < 2 ? m.c.rf : m.c.rr); m.gear = std::max(1, m.gear); d.still = 0;
            d.ap = Autopilot(); d.ap.tobs = .35; d.ap.pv.soft = soft; d.off = c.lat - at(base_, c.s); d.voff = 0; d.pass = -1; d.start = false; std::fill(d.ap.pv.y, d.ap.pv.y + Preview::N + 1, c.lat); std::fill(d.g, d.g + M, c.lat); }
    }
    // Quem ficou 0,4 s sem mandar nada: o bot segura o carro na mesma hora, em vez de ele congelar na pista
    void vigia() { if (papel == 1) for (int k = 0; k < (int)rem.size(); k++) if (rem[k].on && clock - rem[k].visto > .4) humano(k, false); }
    using Bytes = std::vector<uint8_t>;
    static constexpr int REC = 31, POR_PACOTE = 34;      // 34 carros por pacote: ate 1.100 bytes
private:
    static void p8(Bytes &b, int v) { b.push_back((uint8_t)v); }
    static void p16(Bytes &b, double v) { const int x = (int)std::lround(std::clamp(v, -32767., 32767.)); p8(b, x & 255); p8(b, (x >> 8) & 255); }
    static void p24(Bytes &b, double v) { const int x = (int)std::lround(std::clamp(v, -8388607., 8388607.)); p8(b, x & 255); p8(b, (x >> 8) & 255); p8(b, (x >> 16) & 255); }
    static void p32(Bytes &b, uint32_t v) { for (int i = 0; i < 4; i++) p8(b, v >> (8 * i) & 255); } static void ph(Bytes &b, double t) { p32(b, (uint32_t)std::llround(std::clamp(t, 0., 4e5) * 1e4)); }      // hora da prova em decimos de milesimo: exata por 24 h ou mais
    static void pd(Bytes &b, double f) { uint8_t x[8]; std::memcpy(x, &f, 8); b.insert(b.end(), x, x + 8); }
    static void pf(Bytes &b, float f) { uint8_t x[4]; std::memcpy(x, &f, 4); b.insert(b.end(), x, x + 4); }
    struct Le { const uint8_t *d; size_t n, i = 0; bool ok = true;
        int u8() { if (i >= n) { ok = false; return 0; } return d[i++]; } int i8() { return (int8_t)u8(); }
        double i16() { const int a = u8(), b = u8(); return (int16_t)(a | b << 8); } double i24() { const int a = u8(), b = u8(), c = u8(); return ((int)((unsigned)(a | b << 8 | c << 16) << 8)) >> 8; }
        double h() { uint32_t v = 0; for (int k = 0; k < 4; k++) v |= (uint32_t)u8() << (8 * k); return v * 1e-4; } double d8() { double x = 0; if (i + 8 > n) { ok = false; return 0; } std::memcpy(&x, d + i, 8); i += 8; if (!std::isfinite(x)) { ok = false; return 0; } return x; }
        float f() { float x = 0; if (i + 4 > n) { ok = false; return 0; } std::memcpy(&x, d + i, 4); i += 4; if (!std::isfinite(x)) { ok = false; return 0; } return x; } };
    // 30 bytes por carro (31 com o lugar): posicao de 2 em 2 mm, giro, velocidade, rotacao, comandos e danos
    void grava(Bytes &b, int i, const V3 &p, const Quat &q0, const V3 &v, const V3 &w, double steer, double thr, double rpm, int gear, bool freia) const {
        const Car &c = *car[i]; p24(b, p.x * 500); p24(b, p.y * 500); p24(b, p.z * 500); const double s = q0.w < 0 ? -32767 : 32767; p16(b, q0.x * s); p16(b, q0.y * s); p16(b, q0.z * s); p16(b, v.x * 200); p16(b, v.y * 200); p16(b, v.z * 200);
        p8(b, (int)std::lround(std::clamp(w.z * 20, -127., 127.))); p8(b, (int)std::lround(std::clamp(steer * 25, -127., 127.))); p8(b, (int)(std::clamp(thr, 0., 1.) * 255)); p8(b, (int)std::clamp(rpm / 60, 0., 255.)); p8(b, ((gear < 0 ? 7 : gear) & 7) | (drv[i].out ? 8 : 0) | ((fora(i) ? rem[i].via : c.via) ? 16 : 0) | (freia ? 32 : 0)); p16(b, drv[i].turns + 1);
        int a = 0; for (int k = 0; k < 3; k++) a |= (int)std::lround(std::clamp(c.asa[k], 0., 1.) * 3) << (2 * k); for (int k = 0; k < 4; k++) a |= (c.pneu[k] < .5 ? 1 : 0) << (6 + k); p8(b, a & 255); p8(b, a >> 8);
    }
    bool le(Le &b, int i, double t, bool meu) {
        Remoto r; r.on = true; r.t = t; r.p.x = b.i24() / 500; r.p.y = b.i24() / 500; r.p.z = b.i24() / 500; Quat q; q.x = b.i16() / 32767; q.y = b.i16() / 32767; q.z = b.i16() / 32767; q.w = std::sqrt(std::max(0., 1 - q.x * q.x - q.y * q.y - q.z * q.z)); r.q = q;
        r.v.x = b.i16() / 200; r.v.y = b.i16() / 200; r.v.z = b.i16() / 200; r.w.z = b.i8() / 20.; r.steer = b.i8() / 25.; r.thr = b.u8() / 255.; r.rpm = b.u8() * 60; const int g = b.u8(); r.gear = (g & 7) == 7 ? -1 : g & 7; r.via = g & 16; r.freia = g & 32; r.voltas = (int)b.i16() - 1; const int a = b.u8() | b.u8() << 8; if (!b.ok) return false;
        if (len(r.v) > 125 || std::fabs(r.p.x) > 12000 || std::fabs(r.p.y) > 12000) return true;      // pacote absurdo: ignora so este carro
        Car &c = *car[i]; Driver &d = drv[i];
        if (meu) { if (entrei) return true; c.pos = r.p; c.vel = r.v; c.q = r.q; c.omg = r.w; c.gear = std::max(1, r.gear); c.rpm = r.rpm; for (Wheel &w : c.wh) w.w = len(r.v) / c.c.rr; d.turns = r.voltas; c.encaixa(*pista_); d.sl = c.s; d.off = c.lat - at(base_, c.s); rem[0].on = false; entrei = true; d.ap = Autopilot(); d.ap.tobs = .35; d.ap.pv.soft = soft; d.voff = 0; d.pass = -1; d.crash = 0; if (phase != FORM) { d.start = false; toma = tipo && parado_dentro(0) ? -1 : clock + 4; } std::fill(d.ap.pv.y, d.ap.pv.y + Preview::N + 1, c.lat); std::fill(d.g, d.g + M, c.lat); if (!ya_.empty()) ya_[0] = c.lat; return true; }
        if (!fora(i) || rem[i].t > t) return true; const Remoto &o = rem[i]; const bool novo = o.t < 0; r.visto = clock; if (novo) { c.pos = preve(r, clock); c.q = r.q; }
        r.buf = o.buf; r.buf.pacote(t); r.p0 = o.p; r.v0 = o.v; r.q0 = o.q; r.t0 = o.t;   // buffer de jitter: guarda o snapshot anterior
        if (!novo && t > o.t) { const V3 a = (r.v - o.v) * (1. / std::max(.01, t - o.t)); const double la = len(a); r.ac = la > 28 ? a * (28 / la) : a; }   // aceleracao estimada, com teto
        const V3 e = c.pos - mostra(r); r.ep = novo || len(e) > 12 ? V3{} : e;      // a diferenca e medida no mesmo instante que aparece na tela: contra o presente, a folga do buffer se somava a cada pacote (0,07 s viravam 0,3 s)
        rem[i] = r; if (papel == 2) { d.turns = r.voltas; d.out = g & 8; } for (int k = 0; k < 3; k++) c.asa[k] = ((a >> (2 * k)) & 3) / 3.; for (int k = 0; k < 4; k++) c.pneu[k] = (a >> (6 + k)) & 1 ? .2 : 1; return true;
    }
    static V3 preve(const Remoto &r, double t) { const double h = std::clamp(t - r.t, 0., .6), a = .5 * r.w.z * h, x = r.v.x, y = r.v.y; return r.p + V3{x * std::cos(a) - y * std::sin(a), x * std::sin(a) + y * std::cos(a), r.v.z} * h; }
    // Onde o carro de outra maquina aparece agora, sem a correcao suave
    V3 mostra(const Remoto &r) const {
        if (papel != 2) return preve(r, clock); const double t = clock - r.buf.atraso; if (r.t0 >= 0 && t <= r.t) return rede::net::hermite(r.p0, r.v0, r.p, r.v, r.t0, r.t, std::max(t, r.t0));      // entre dois pacotes conhecidos
        return rede::net::extrapola(r.p, r.v, r.ac, t - r.t);      // alem do ultimo: curto, com decaimento
    }
    void situa(Car &c) const { double h = c.s; const TrackPoint k = pista_->query(c.pos.x, c.pos.y, h); c.s = k.s; c.lat = k.lat; c.dir = k.dir; }
    // Carro de outra maquina na via propria do box (rua): mesma conta de Car::step para a posicao na volta
    void situa_via(Car &c, bool via) const {
        if (!pista_->via) return; if (!via) { c.via = 0; return; } double h = c.via ? c.sp : -1; const TrackPoint k = pista_->via->query(c.pos.x, c.pos.y, h); const Box &b = pista_->box; c.via = 1; c.sp = k.s; c.lp = k.lat; c.dir = k.dir;
        c.s = std::fmod(b["s_sai"] + (c.sp - b["p_sai"]) / (b["p_volta"] - b["p_sai"]) * std::fmod(b["s_volta"] - b["s_sai"] + L_, L_) + L_, L_); c.lat = c.lp - 55;
    }
    // Carro de outra maquina: segue o ultimo pacote para a frente no tempo e absorve a diferenca em ~0,1 s
    void anda_remoto(int i, double dt) {
        Remoto &r = rem[i]; Car &c = *car[i]; if (r.t < 0 || drv[i].out) return; const double alvo_t = papel == 2 ? clock - r.buf.atraso : clock; const double h = std::clamp(alvo_t - r.t, 0., .25); r.ep = r.ep * std::exp(-dt / .12);
        c.pos = mostra(r) + r.ep;
        const double a = r.w.z * h * .5; Quat g; g.w = std::cos(a); g.z = std::sin(a); const Quat alvo = g * r.q; const double k = 1 - std::exp(-dt / .05), sg = c.q.w * alvo.w + c.q.x * alvo.x + c.q.y * alvo.y + c.q.z * alvo.z < 0 ? -1 : 1;
        c.q.w += (alvo.w * sg - c.q.w) * k; c.q.x += (alvo.x * sg - c.q.x) * k; c.q.y += (alvo.y * sg - c.q.y) * k; c.q.z += (alvo.z * sg - c.q.z) * k; const double n = 1 / std::sqrt(c.q.w * c.q.w + c.q.x * c.q.x + c.q.y * c.q.y + c.q.z * c.q.z); c.q.w *= n; c.q.x *= n; c.q.y *= n; c.q.z *= n;
        c.vel = r.v; c.omg = r.w; c.steer = r.steer; c.rpm += (r.rpm - c.rpm) * std::min(1., dt / .03); c.gear = r.gear; drv[i].u.throttle = r.thr; drv[i].u.brake = r.freia ? .5 : 0;      /* so acende a luz de freio */ const double v = len(r.v); for (int w = 0; w < 4; w++) c.wh[w].spin += v / (w < 2 ? c.c.rf : c.c.rr) * dt; if (tick_ % 5 == 0) { situa(c); situa_via(c, r.via); const double e = c.lat - at(base_, c.s); for (int j = 0; j <= Preview::N; j++) drv[i].ap.pv.y[j] = at(base_, c.s + j * H) + e; }      // os bots supoem que ele guarda a faixa
    }
public:
    // Jogador -> servidor: hora do servidor (estimada) e o proprio carro
    Bytes manda_estado() const { Bytes b; if (papel != 2 || !entrei || car.empty()) return b; const Car &c = *car[0]; ph(b, clock); grava(b, 0, c.pos, c.q, c.vel, c.omg, c.steer, drv[0].u.throttle, c.rpm, c.gear, freando(0)); return b; }
    bool recebe_estado(int k, const uint8_t *d, size_t n) { if (papel != 1 || k < 0 || k >= (int)rem.size()) return false; if (!fora(k)) humano(k, true); Le b{d, n}; const double t = b.h(); if (!b.ok || std::fabs(t - clock) > 1.5) return false; return le(b, k, std::min(t, clock), false); }
    static bool onde(const uint8_t *d, size_t n, V3 &p) { Le b{d, n}; b.h(); p.x = b.i24() / 500; p.y = b.i24() / 500; p.z = b.i24() / 500; return b.ok; }
    // Servidor -> jogador, 20 a 30 vezes por segundo: todos os carros, ja no instante do pacote
    Bytes manda_todos(int ini = 0, int quantos = MAX) const {
        Bytes b; const int ate = std::min((int)car.size(), ini + quantos); ph(b, clock); p8(b, (int)car.size()); p8(b, std::max(0, ate - ini)); for (int i = ini; i < ate; i++) { const Car &c = *car[i]; p8(b, i); if (fora(i)) { const Remoto &r = rem[i]; const double a = r.w.z * std::clamp(clock - r.t, 0., .6) * .5; Quat g; g.w = std::cos(a); g.z = std::sin(a); grava(b, i, preve(r, clock), g * r.q, r.v, r.w, r.steer, r.thr, r.rpm, r.gear, r.freia); } else grava(b, i, c.pos, c.q, c.vel, c.omg, c.steer, drv[i].u.throttle, c.rpm, c.gear, freando(i)); } return b;
    }
    // Servidor -> um jogador: so os carros da lista (interesse por distancia, escala 100 carros)
    Bytes manda_lista(const std::vector<int> &lista) const {
        Bytes b; ph(b, clock); p8(b, (int)car.size()); p8(b, (int)lista.size());
        for (int i : lista) { const Car &c = *car[i]; p8(b, i); if (fora(i)) { const Remoto &r = rem[i]; const double a = r.w.z * std::clamp(clock - r.t, 0., .25) * .5; Quat g; g.w = std::cos(a); g.z = std::sin(a); grava(b, i, preve(r, clock), g * r.q, r.v, r.w, r.steer, r.thr, r.rpm, r.gear, r.freia); } else grava(b, i, c.pos, c.q, c.vel, c.omg, c.steer, drv[i].u.throttle, c.rpm, c.gear, freando(i)); }
        return b;
    }
    // atraso: metade do tempo de ida e volta (s). O relogio daqui persegue o do servidor.
    bool recebe_todos(const uint8_t *d, size_t n, double atraso) {
        if (papel != 2) return false; Le b{d, n}; const double t = b.h(); const int m = b.u8(), q = b.u8(); if (!b.ok || m != (int)car.size() || q > m || n != 6 + (size_t)q * REC) return false; const double e = t + atraso - clock; if (std::fabs(e) > .4 || !entrei) clock += e; else clock += e * .05;
        for (int j = 0; j < q; j++) { const int k = b.u8(); if (k >= m) return false; const int i = de_lugar(k); if (!le(b, i, t, i == 0)) return false; } return true;
    }
    // Bagagem: o que o carro gastou e quebrou. O jogador manda de segundo em segundo; o servidor guarda, usa se o bot assumir e devolve a quem voltar.
    template <class C, class F> static void bagagem(C &c, F f) { f(c.tanque); f(c.battery); for (int i = 0; i < 4; i++) { f(c.tb[i]); f(c.ti[i]); f(c.tc[i]); f(c.gasto[i]); f(c.sujo[i]); f(c.pr[i]); f(c.pneu[i]); f(c.plat[i]); f(c.platg[i]); f(c.toe[i]); f(c.amassado[i]); f(c.freio[i].t); f(c.freio[i].desgaste); } for (int i = 0; i < 3; i++) { f(c.asa[i]); f(c.pla[i]); } }
    static Bytes faz_mala(const Car &c) { Bytes b; int a = c.composto & 3; for (int i = 0; i < 4; i++) a |= c.furo[i] << (2 + i) | c.sem_roda[i] << (6 + i); for (int i = 0; i < 3; i++) a |= c.queb[i] << (10 + i); p8(b, a & 255); p8(b, a >> 8); bagagem(c, [&](const double &x) { pf(b, (float)x); }); return b; }
    static bool abre_mala(Car &c, const uint8_t *d, size_t n) {
        Le b{d, n}; Car q = c; const int a = b.u8() | b.u8() << 8; bagagem(q, [&](double &x) { x = b.f(); }); if (!b.ok || b.i != n) return false; auto cabe = [](double x, double lo, double hi) { return x >= lo && x <= hi; }; if (!cabe(q.tanque, 0, q.c.tanque + .01) || !cabe(q.battery, 0, 1.01)) return false;
        for (int i = 0; i < 4; i++) if (!cabe(q.tb[i], -30, 400) || !cabe(q.ti[i], -30, 400) || !cabe(q.tc[i], -30, 400) || !cabe(q.gasto[i], 0, 1.5) || !cabe(q.sujo[i], 0, 5) || !cabe(q.pr[i], 0, 3) || !cabe(q.pneu[i], 0, 1.01) || !cabe(q.plat[i], 0, .1) || !cabe(q.toe[i], -1, 1) || !cabe(q.amassado[i], 0, 10) || !cabe(q.freio[i].t, -30, 1000) || !cabe(q.freio[i].desgaste, 0, 1.01)) return false; for (int i = 0; i < 3; i++) if (!cabe(q.asa[i], 0, 1.01) || !cabe(q.pla[i], -3, 3)) return false;
        std::vector<double> v; bagagem(q, [&](double &x) { v.push_back(x); }); size_t k = 0; bagagem(c, [&](double &x) { x = v[k++]; }); c.composto = (a & 3) == 3 && !c.c.pneu_rua ? 0 : a & 3; for (int i = 0; i < 4; i++) for (int j = 0; j < 3; j++) { c.termo[i].tb[j] = c.tb[i]; c.termo[i].ti[j] = c.ti[i]; c.termo[i].tc[j] = c.tc[i]; c.faixa[i].iguala(std::min(c.gasto[i], .99)); }      /* tb e tc sao a media dos setores: sem repor os setores o pneu voltava frio */ for (int i = 0; i < 4; i++) { c.furo[i] = a >> (2 + i) & 1; c.sem_roda[i] = a >> (6 + i) & 1; } for (int i = 0; i < 3; i++) c.queb[i] = a >> (10 + i) & 1; return true;
    }
    // Servidor -> jogador, 10 vezes por segundo: bandeira, fila, resgate, chegada
    Bytes manda_prova() const {
        Bytes b; const int n = (int)car.size(); p8(b, phase); p8(b, step_y); p8(b, (over ? 1 : 0) | (clear_ ? 2 : 0) | (picked_ ? 4 : 0) | (full ? 8 : 0) | (rule ? 16 : 0)); for (double x : {green, (double)laps, (double)yellows, inc_s, inc_lat, ref_, pv_, go_s_, t_yellow, inicio_, jan_mais_[std::max(0, janela_aberta())]}) pd(b, x);
        p8(b, (int)queue.size()); for (int q : queue) p8(b, q); p8(b, n); for (int i = 0; i < n; i++) { pd(b, drv[i].fin); if (tipo) { pf(b, (float)drv[i].melhor); p8(b, std::min(255, drv[i].giros)); } p8(b, (int)std::min(255., drv[i].pen)); if (camp) { p8(b, drv[i].jfeitas); p8(b, std::min(255, drv[i].jvoltas)); } p8(b, drv[i].crash | (drv[i].volta ? 16 : 0) | (estado_box(i) >= 2 ? 32 : 0)); }
        p8(b, (int)crew.size()); for (auto &o : crew) { p8(b, o.kind | o.mode << 2 | (o.lights ? 16 : 0) | (o.via ? 32 : 0)); pf(b, (float)o.s); pf(b, (float)o.lat); pf(b, (float)o.v); } return b;
    }
    bool recebe_prova(const uint8_t *d, size_t n) {
        if (papel != 2) return false; Le b{d, n}; const int ph = b.u8(), st = b.u8(), fl = b.u8(); double x[11]; for (double &v : x) v = b.d8(); if (!(std::fabs(x[3]) < 1e6) || !(std::fabs(x[1]) < 1e6) || !(std::fabs(x[2]) < 1e6)) return false; std::vector<int> q(std::min(b.u8(), (int)MAX)); const int m = (int)car.size(); for (int &k : q) { k = b.u8(); if (k >= m) return false; k = de_lugar(k); } if (b.u8() != m || !b.ok || ph > 2) return false;
        const int antes = phase; const bool limpou = !clear_ && (fl & 2) && ph == YELLOW; phase = (decltype(phase))ph; step_y = st; over = fl & 1; clear_ = fl & 2; picked_ = fl & 4; full = fl & 8; rule = fl & 16; green = x[0]; laps = (int)x[1]; yellows = (int)x[2]; inc_s = x[3]; inc_lat = x[4]; ref_ = x[5]; pv_ = x[6]; go_s_ = x[7]; t_yellow = x[8]; inicio_ = x[9]; if (const int j = janela_aberta(); j >= 0) jan_mais_[j] = x[10]; queue = q;
        if (antes == YELLOW && ph != YELLOW) { Driver &e = drv[0]; e.off = car[0]->lat - at(base_, car[0]->s) - e.bias; e.voff = 0; } for (int k = 0; k < m; k++) { Driver &e = drv[de_lugar(k)]; e.fin = b.d8(); if (tipo) { e.melhor = b.f(); e.giros = b.u8(); } e.pen = b.u8(); if (camp) { e.jfeitas = b.u8(); e.jvoltas = b.u8(); } const int a = b.u8(); if (de_lugar(k)) { e.crash = a & 15; e.box = a & 32 ? 3 : 0; } e.volta = a & 16; }
        const int c = b.u8(); if (!b.ok || c > 16 || (!c && !crew.empty())) return false; crew.resize(c); for (auto &o : crew) { const int a = b.u8(); o.kind = a & 3; o.mode = a >> 2 & 3; o.lights = a & 16; o.via = a >> 5 & 1; const double s = b.f(), l = b.f(); o.v = std::clamp((double)b.f(), -200., 200.); o.s = std::fabs(s) < 1e5 ? s : 0; o.lat = std::clamp(l, -500., 500.); } if (limpou && car[0]->speed() < 14 && entrei) rejoin(*pista_); return b.ok;       // carro parado no acidente: volta no fim da fila
    }
    // Servidor reserva que assume: monta a corrida a partir dos ultimos pacotes do principal. O relogio segue de onde parou, para ninguem perder tempo; todos os carros ficam com os bots ate cada pessoa voltar.
    bool assume(const std::vector<Bytes> &carros, const Bytes &prova) {
        rede(2, 0); clear_ = true; for (auto &b : carros) if (!b.empty() && !recebe_todos(b.data(), b.size(), 0)) return false; if (!entrei || prova.empty() || !recebe_prova(prova.data(), prova.size())) return false;
        for (size_t i = 0; i < car.size(); i++) { if (i && rem[i].t < 0) return false; if (i) { Car &c = *car[i]; const Remoto &r = rem[i]; c.pos = r.p; c.vel = r.v; c.omg = r.w; c.q = r.q; c.gear = std::max(1, r.gear); c.rpm = r.rpm; situa(c); situa_via(c, r.via); } }
        papel = 1; toma = -1; for (size_t i = 0; i < car.size(); i++) { rem[i].on = true; humano((int)i, false); } return true;
    }
private:
    void anda_cliente(double T) { if (phase == FORM) ref_ += pv_ * T; for (auto &o : crew) { o.s = o.via ? o.s + o.v * T : Autopilot::wrap(o.s + o.v * T, L_); o.spin += o.v * T / .36; } }
