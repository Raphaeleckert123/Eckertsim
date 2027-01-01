// Piloto automatico simples: testes e modo demonstracao.
#pragma once
#include <cstdio>
#include <filesystem>
#include <fstream>
#include <string>
#include <vector>
#include "car.h"
// Volante por previsao: o caminho mais suave que passa perto dos alvos laterais a frente (minimos quadrados com peso na curvatura).
struct Preview {
    static constexpr int N = 20; double h = 8, soft = 22, kus = .00004, ahead = .18, y[N + 1], c[N];      // y: afastamento previsto; c: curvatura em relacao a pista
    // y0, d0: afastamento e inclinacao atuais; g: alvos em h, 2h, ...
    // A matriz so depende de soft e h: e fatorada uma vez; a cada passo sobra a conta do lado direito
    void fatora() {
        const double q = soft / h, L = q * q * q * q; double b[N]; for (int i = 0; i < N; i++) { a[i] = 1; b[i] = e[i] = 0; }          // matriz pentadiagonal simetrica
        for (int k = 0; k < N; k++) {                                                         // curvatura no no k: y[k+1] - 2 y[k] + y[k-1]
            const double co[3] = {1, -2, 1}; const int id[3] = {k - 2, k - 1, k};  // indices das incognitas; -1 = y0, -2 = ponto anterior
            for (int m = 0; m < 3; m++) if (id[m] >= 0) { a[id[m]] += L * co[m] * co[m];
                for (int n = m + 1; n < 3; n++) (n - m == 1 ? b : e)[id[m]] += L * co[m] * co[n]; }
        }
        for (int i = 0; i < N; i++) {                                                         // eliminacao com meia banda 2
            m1[i] = m2[i] = 0; if (i + 1 < N) { const double m = m1[i] = b[i] / a[i]; a[i + 1] -= m * b[i]; if (i + 2 < N) b[i + 1] -= m * e[i]; }
            if (i + 2 < N) { const double m = m2[i] = e[i] / a[i]; a[i + 2] -= m * e[i]; }
        }
        std::copy(b, b + N, b_); soft_ = soft; h_ = h; L_ = L;
    }
    void plan(double y0, double d0, const double *g) {
        if (soft_ != soft || h_ != h) fatora(); double r[N]; const double *b = b_, ya = y0 - d0 * h; for (int i = 0; i < N; i++) r[i] = g[i];
        r[0] -= L_ * (1 * ya + -2 * y0); r[0] -= L_ * -2 * (1 * y0); r[1] -= L_ * (1 * y0);      // curvatura nos nos 0 e 1: os pontos que ja passaram vao para o lado direito
        for (int i = 0; i + 1 < N; i++) { r[i + 1] -= m1[i] * r[i]; if (i + 2 < N) r[i + 2] -= m2[i] * r[i]; }
        for (int i = N - 1; i >= 0; i--) r[i] = (r[i] - (i + 1 < N ? b[i] * r[i + 1] : 0) - (i + 2 < N ? e[i] * r[i + 2] : 0)) / a[i];
        y[0] = y0; for (int i = 0; i < N; i++) y[i + 1] = r[i];
        for (int k = 0; k < N; k++) c[k] = (y[k + 1] - 2 * y[k] + (k ? y[k - 1] : ya)) / (h * h);
    }
    double a[N], b_[N], e[N], m1[N], m2[N], soft_ = -1, h_ = -1, L_ = 0;
    double at(double d) const { double f = std::clamp(d / h, 0., N - 1.001); int i = (int)f; return c[i] * (1 - f + i) + c[i + 1] * (f - i); }
};

// O que o piloto aprendeu de uma pista com um carro: fracao da aderencia usada por trecho igual da pista (ver aprende.h)
struct Saber {
    std::vector<double> uso, freia, sai, linha; double volta = 0;      // linha: m para a esquerda da linha calculada
    bool ok() const { return uso.size() > 7 && uso.size() == freia.size() && uso.size() == sai.size() && uso.size() == linha.size(); }
int faixa = 0;      // faixa: 0 a linha ideal, 1 a metade esquerda da pista, -1 a direita (lado a lado)
    static double em(const std::vector<double> &q, double fr) { const int m = (int)q.size(); double f = (fr - std::floor(fr)) * m; const int j = (int)f; f -= j; return q[j % m] * (1 - f) + q[(j + 1) % m] * f; }
    // A ficha do carro com que treinou: se a ficha mudar, o que aprendeu nao vale mais e o piloto volta ao jeito generico ate treinar de novo
    static std::string ficha(const CarSpec &c) { char b[160]; std::snprintf(b, sizeof b, "%.5g/%.5g/%.5g/%.5g/%.5g/%.5g/%.5g", c.mass, c.power, c.mu, c.cla, c.cda, c.wheelbase, c.front); return b; }
    static bool serve(const std::string &q, const CarSpec &c) { const std::string f = ficha(c); const size_t a = q.find('/'), b = f.find('/'); return a != std::string::npos && q.substr(a) == f.substr(b) && std::fabs(std::atof(q.c_str()) / c.mass - 1) < .15; }      // o lastro da classe muda so o peso
    bool grava(const std::string &arq, const CarSpec &c) const { std::ofstream f(arq, std::ios::binary); f << "escola 2 " << ficha(c) << ' ' << faixa << ' ' << volta << ' ' << uso.size() << '\n'; char z[24]; for (auto *q : {&uso, &freia, &sai, &linha}) { for (double v : *q) { std::snprintf(z, sizeof z, "%.3f ", v); f << z; } f << '\n'; } return (bool)f; }
    bool le(const std::string &arq, const CarSpec &c) { std::ifstream f(arq); std::string t, q; int ver = 0, fx = 0; size_t n = 0; if (!(f >> t >> ver >> q >> fx >> volta >> n) || t != "escola" || ver != 2 || fx != faixa || !serve(q, c) || n < 8 || n > 4000) return false; for (auto *v : {&uso, &freia, &sai, &linha}) { v->assign(n, 0); for (double &x : *v) if (!(f >> x) || !(std::fabs(x) < 9)) { uso.clear(); return false; } } return true; }
    static Saber de(const Track &t, const CarSpec &c, int faixa) { Saber s; s.faixa = faixa; std::error_code e; const auto p = std::filesystem::u8path(t.arquivo).parent_path() / "ia"; for (auto &a : std::filesystem::directory_iterator(p, e)) if (a.path().extension() == ".txt") { const auto n = a.path().u8string(); if (s.le(std::string(n.begin(), n.end()), c)) return s; } s.uso.clear(); return s; }
};
// A mao do piloto passando do limite: frente escapando, abre o volante e alivia o pe ate ela voltar a morder; traseira saindo, contra-esterco e pe leve.
// So usa volante e pedais, como quem joga
struct Mao {
    double solta = 1, be0 = 0, vbe = 0;
    void corrige(const Car &c, Controls &u, double dt) {
        const double fs = std::max(c.wh[FL].slip, c.wh[FR].slip), rs = std::max(c.wh[RL].slip, c.wh[RR].slip); const V3 vb = c.q.m().t(c.vel); const double be = vb.y / std::max(10., vb.x); vbe += ((be - be0) / dt - vbe) * std::min(1., dt / .04); be0 = be;
        solta = std::clamp(solta + dt * (fs > rs * .9 ? std::clamp(5 * (1.1 - fs), -6., 2.) : 2.), .25, 1.);      /* vai abrindo ate a frente voltar ao pico, em vez de parar no meio do caminho */ u.steer *= solta; if (solta < .97 && u.throttle > 0) u.throttle *= std::clamp(1 - 4 * (.97 - solta), .1, 1.);
        const double ex = be - std::clamp(be, -.05, .05); u.steer += (ex + (std::fabs(be) > .04 ? .10 * std::clamp(vbe, -1.5, 1.5) : 0)) * c.c.steer_ratio; if (std::fabs(be) > .09) u.throttle *= std::clamp(1.8 - 9 * std::fabs(be), .25, 1.);
    }
};
struct Autopilot {
    Mao mao;
    Preview pv;
    double target = 90, lane = 0, pace = .95; bool race = false; bool up = false, dn = false; PeEsquerdo pe;      // embreagem do manual
    // Linha de corrida: por fora nas retas, por dentro no meio da curva, conforme a curvatura media a frente.
    static double line(const Track &t, double s) {
        if (t.has_groove()) { double a, b; t.racing(s, a, b); return a; }
        double k = 0; for (int i = -4; i <= 4; i++) { V3 p = t.at(s + i * 22, 0); double h = std::fmod(s + i * 22 + t.length(), t.length()); k += t.query(p.x, p.y, h).curv / 9; }
        double u = std::clamp(k * 262, 0., 1.); u = u * u * (3 - 2 * u); V3 p = t.at(s, 0); double h = std::fmod(s + t.length(), t.length()); TrackPoint q = t.query(p.x, p.y, h);
        return (q.outer + 2.7) * (1 - u) + (q.inner - 2.7) * u;
    }
    // Perfil de velocidade do carro sobre a linha ideal: aderencia com carga aerodinamica, freada e potencia.
    Saber saber; std::vector<double> plan, env, quanto, lat;      // lat: onde passa a linha deste piloto (m do eixo), nos mesmos pontos do plano
    double trilho = -1;      // 0..1: em vez da linha aprendida, segue paralelo a pista nessa fracao da largura (0 = beira direita)
    double step = 2;      // quanto: volta de classificacao aprendida; quanto da aderencia usar em cada pedaco igual da pista (vazio: o do carro na volta inteira)
    static bool de_rua(const Track &t) { int perto = 0, m = 0; for (double s = 0; s < t.length(); s += 10, m++) { double r, l; t.walls(s, r, l); perto += std::min(r, l) < 4; } return perto > m / 2; }      // muro a menos de 4 m em mais da metade da volta
    static bool &escola() { static bool b = true; return b; }      // falso: ignora o que aprendeu (comparacao em teste)
    void prepare(const Track &t, const CarSpec &carro) {
        plan.clear(); if (!t.has_line()) return; if (!saber.ok() && quanto.empty() && escola()) saber = Saber::de(t, carro, saber.faixa); CarSpec c = carro; if (c.rua < 1 && de_rua(t)) { c.uso *= c.rua; c.freia *= c.rua; c.traciona *= c.rua; } t.margem = c.margem;
        lat.assign(t.n(), 0); const int n = t.n(); const double ds = step = t.length() / n, g = 9.81; std::vector<V3> p(n); std::vector<double> k(n), q(n), v(n, 95.), sl(n); double a, b;
        for (int i = 0; i < n; i++) { t.racing(i * ds, a, b); a += saber.ok() ? Saber::em(saber.linha, (double)i / n) : 0; if (saber.faixa) { double h = i * ds; const V3 e = t.at(h, 0); const TrackPoint z = t.query(e.x, e.y, h); const double m = .5 * (z.inner + z.outer); a = saber.faixa > 0 ? std::clamp(a, m + 1.45, std::max(m + 1.5, z.inner - 1.4)) : std::clamp(a, std::min(m - 1.5, z.outer + 1.4), m - 1.45); } if (trilho >= 0) { double h = i * ds; const V3 e = t.at(h, 0); const TrackPoint z = t.query(e.x, e.y, h); a = z.outer + 1.3 + trilho * (z.inner - z.outer - 2.6); } lat[i] = a; }
        if (saber.faixa || trilho >= 0) for (int r = 0; r < 8; r++) { std::vector<double> z = lat; for (int i = 0; i < n; i++) lat[i] = (z[(i - 3 + n) % n] + z[(i - 1 + n) % n] + 2 * z[i] + z[(i + 1) % n] + z[(i + 3) % n]) / 6; }      // a troca de lado da ideal vira uma transicao suave
        for (int i = 0; i < n; i++) p[i] = t.at(i * ds, lat[i]);
        for (int i = 0; i < n; i++) { V3 A = p[(i - 6 + n) % n], B = p[i], C = p[(i + 6) % n], u = B - A, w = C - B, z = C - A; k[i] = 2 * std::fabs(u.x * w.y - u.y * w.x) / std::max(1e-9, std::hypot(u.x, u.y) * std::hypot(w.x, w.y) * std::hypot(z.x, z.y)); sl[i] = z.z / std::hypot(z.x, z.y); }
        for (int r = 0; r < 3; r++) { for (int i = 0; i < n; i++) q[i] = (k[(i - 2 + n) % n] + k[(i - 1 + n) % n] + k[i] + k[(i + 1) % n] + k[(i + 2) % n]) / 5; k = q; }
        auto grip = [&](double x, int i) { double q = saber.ok() ? Saber::em(saber.uso, (double)i / n) : c.uso; if (const int m = (int)quanto.size()) { const double f = ((i + n) % n) * (double)m / n; const int j = (int)f; q = quanto[j % m] * (1 - f + j) + quanto[(j + 1) % m] * (f - j); } return q * c.mu * (g + .5 * c.rho * c.cla * x * x / c.mass); };
        for (int it = 0; it < 60; it++) for (int i = 0; i < n; i++) v[i] = std::min(95., std::sqrt(grip(v[i], i) / std::max(k[i], 1e-5)));
        // Envelope: so o que a curva, a freada e a tracao permitem, sem o motor. Na corrida cada piloto usa uma parte dele; na reta o pe vai ate o fundo e quem manda e motor, arrasto e vacuo
        env = v; for (int r = 0; r < 2; r++) {
            for (int i = n - 1; i >= 0; i--) { double u = env[(i + 1) % n], ay = u * u * k[(i + 1) % n], gr = grip(u, i + 1), ax = (saber.ok() ? Saber::em(saber.freia, (double)i / n) : c.freia) * std::sqrt(std::max(0., gr * gr - ay * ay)) + .5 * c.rho * c.cda * u * u / c.mass + g * sl[i]; env[i] = std::min(env[i], std::sqrt(u * u + 2 * std::max(1., ax) * ds)); }
            for (int i = 0; i < n; i++) { double u = env[i], ay = u * u * k[i], gr = grip(u, i), ax = (saber.ok() ? Saber::em(saber.sai, (double)i / n) : c.traciona) * std::sqrt(std::max(0., gr * gr - ay * ay)); env[(i + 1) % n] = std::min(env[(i + 1) % n], std::sqrt(std::max(25., u * u + 2 * ax * ds))); }
        }
        for (int r = 0; r < 2; r++) {
            for (int i = n - 1; i >= 0; i--) { double u = v[(i + 1) % n], ay = u * u * k[(i + 1) % n], gr = grip(u, i + 1), ax = (saber.ok() ? Saber::em(saber.freia, (double)i / n) : c.freia) * std::sqrt(std::max(0., gr * gr - ay * ay)) + .5 * c.rho * c.cda * u * u / c.mass + g * sl[i]; v[i] = std::min(v[i], std::sqrt(u * u + 2 * std::max(1., ax) * ds)); }
            for (int i = 0; i < n; i++) { double u = v[i], ay = u * u * k[i], gr = grip(u, i), ax = std::min((saber.ok() ? Saber::em(saber.sai, (double)i / n) : c.traciona) * std::sqrt(std::max(0., gr * gr - ay * ay)), .9 * c.power / std::max(u, 20.) / c.mass) - .5 * c.rho * c.cda * u * u / c.mass - g * sl[i]; v[(i + 1) % n] = std::min(v[(i + 1) % n], std::sqrt(std::max(25., u * u + 2 * ax * ds))); }
        }
        plan = v;
    }
    double linha(double s) const { return em_(lat, s); } double envelope(double s) const { return em_(env, s); }
    double em_(const std::vector<double> &q, double s) const { const int n = (int)q.size(); if (!n) return 0; const double f = s / step, i = std::floor(f); int j = (int)i; if (j < 0 || j >= n) j = (j % n + n) % n; return q[j] * (1 - f + i) + q[j + 1 < n ? j + 1 : 0] * (f - i); }
    double planned(double s) const { const int n = (int)plan.size(); double f = s / step, i = std::floor(f); int j = (int)i; if (j < 0 || j >= n) j = (j % n + n) % n; return plan[j] * (1 - f + i) + plan[j + 1 < n ? j + 1 : 0] * (f - i); }
    // Volante para a curvatura pedida. kus: saida de frente medida em curva estabilizada (carro quase neutro ate perto do limite).
    // obs: o que falta para a curvatura real bater com a pedida (pneu direito maior e eixo travado puxam para a esquerda; vacuo tira frente).
    double desvio = 0, lag = 0, obs = 0, taulag = .05, tobs = .8;
    double steer_for(const Car &c, double k, double dt) {
        const double v = std::max(5., c.speed()), w = c.omg.z / v, sl = std::max(c.wh[FL].slip, c.wh[FR].slip); lag += (k - lag) * std::min(1., dt / taulag);
        if (v > 25 && (sl < .95 || (lag - w) * k < 0)) obs = std::clamp(obs + (lag - w) * dt / tobs, -.0015, .0015);
        return (k + obs) * (c.c.wheelbase + pv.kus * v * v) * c.c.steer_ratio;
    }
    static double wrap(double s, double L) { if (!(std::fabs(s) < L)) s = std::fmod(s, L); return s < 0 ? s + L : s; }
    Controls drive(const Track &t, const Car &c, double dt = .0005) {
        const double v = std::max(5., c.speed()); const double sa = c.s + 6 + v * .32; V3 l = c.q.m().t(t.at(sa, race ? line(t, sa) : lane) - c.pos);
        Controls u; u.steer = 2 * l.y / (l.x * l.x + l.y * l.y) * (c.c.wheelbase + .0009 * v * v) * c.c.steer_ratio;
        double goal = target;
        if (race && t.has_groove()) {                             // oval: linha da borracha com volante por previsao
            double hint = c.s, g[Preview::N], a, b; TrackPoint q = t.query(c.pos.x, c.pos.y, hint); const V3 left{-q.dir.y, q.dir.x, 0};
            for (int i = 0; i < Preview::N; i++) { t.racing(c.s + (i + 1) * pv.h, a, b); g[i] = a; }
            pv.plan(q.lat, dot(c.vel, left) / std::max(5., dot(c.vel, q.dir)), g);
            const double d = v * pv.ahead; double h2 = wrap(c.s + d, t.length()); V3 p = t.at(h2, q.lat); const double kt = t.query(p.x, p.y, h2).curv;
            u.steer = steer_for(c, kt / std::max(.5, 1 - kt * q.lat) + pv.at(d), dt);
        }
        if (t.has_line()) {                                       // misto: linha e velocidade calculadas
            double a, b; t.racing(c.s, a, b); if (!lat.empty()) a = linha(c.s); const double er = c.lat - a; if (std::fabs(er - desvio) > 1.6) desvio = er; desvio -= std::clamp(desvio, -2.2 * dt, 2.2 * dt);      // fora da linha: volta aos poucos, sem tranco no volante
            double la = 4 + v * .24; t.racing(c.s + la, a, b); if (!lat.empty()) a = linha(c.s + la); V3 g = c.q.m().t(t.at(c.s + la, a + desvio) - c.pos);
            u.steer = 2 * g.y / (g.x * g.x + g.y * g.y) * (c.c.wheelbase + .0011 * v * v) * c.c.steer_ratio; t.racing(c.s + v * .06, a, goal); if (!plan.empty()) goal = planned(c.s + v * .06); goal = std::min(goal * pace * (1 - .03 * std::min(6., std::fabs(desvio))), target);
        }
        const bool molhada = t.agua > .02; if (molhada) { const V3 vb = c.q.m().t(c.vel); const double be = vb.y / std::max(10., vb.x), ex = be - std::clamp(be, -.05, .05); u.steer += ex * c.c.steer_ratio; }      // traseira saindo na chuva: contra-esterco
        const double e = goal - v, k = c.patina();
        u.throttle = std::clamp(.5 + e * .5, 0., 1.) * (molhada ? std::clamp(1.8 - 2 * k, .03, 1.) : std::clamp(1.9 - k, .12, 1.));      /* na chuva para antes do pico de aderencia, senao a traseira perde o lado */ u.brake = std::clamp(-e * (t.has_line() ? .22 : .1) - (t.has_line() ? .15 : .3), 0., 1.) * std::clamp(2.2 - 1.2 * std::max({c.wh[FL].slip, c.wh[FR].slip, k}), .15, 1.);
        if (race && t.has_line() && !molhada) mao.corrige(c, u, dt);
        up = !up && giro_troca(c) > c.c.rpm_max * .98 && c.gear < c.c.marchas && k < 1.3; u.up = up;
        dn = !dn && want_down(c); u.down = dn;
        if (c.c.cambio == 1) pe.passo(up, dn, c.gear, v, dt, u.clutch, u.throttle);      // manual em H
        return u;
    }
};
