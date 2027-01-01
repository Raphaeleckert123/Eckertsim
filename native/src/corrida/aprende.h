// O piloto da IA aprende cada pista com cada carro: da voltas no mesmo Car do jogador, com a mesma fisica e os mesmos pneus, sente em cada trecho
// quanto pneu sobrou ou faltou e guarda quanto da aderencia usar na curva, na freada e na saida. Nada aqui muda aderencia, peso, potencia ou arrasto.
// Volta com duas rodas do mesmo lado na grama, toque no muro ou dano nao vale.
#pragma once
#include <cstdint>
#include <cstdio>
#include <ctime>
#include <fstream>
#include <string>
#include <vector>
#include "autopilot.h"
struct Aprendiz {
    static constexpr double CASA = 15;      // m por trecho
    struct Medida { double tempo = 1e9, fora = 0, toque = 0; bool vale = false; std::vector<double> lado, freia, traz, sobra, grama; };      // por trecho: maior escorregamento (1 = pico do pneu) na curva, na freada e na tracao; sobra: quanto a velocidade ficou abaixo do plano
    Saber melhor, agora; double tempo = 1e9, inicial = 1e9; int voltas = 0, melhoras = 0;
    const Track &t; CarSpec c; uint32_t x; Aprendiz(const Track &t, const CarSpec &c, uint32_t semente = 1, int faixa = 0) : t(t), c(c), x(semente * 2654435761u + 7) { const int n = std::max(20, (int)std::lround(t.length() / CASA)); melhor.uso.assign(n, c.uso * (Autopilot::de_rua(t) ? c.rua : 1)); melhor.freia.assign(n, c.freia * (Autopilot::de_rua(t) ? c.rua : 1)); melhor.sai.assign(n, c.traciona * (Autopilot::de_rua(t) ? c.rua : 1)); melhor.linha.assign(n, 0); melhor.faixa = faixa; agora = melhor; }
    double u() { x ^= x << 13; x ^= x >> 17; x ^= x << 5; return (x >> 8) / 16777216.; }
    Medida volta(const Saber &s) const {
        const int n = (int)s.uso.size(); const double L = t.length(); Medida m; m.lado.assign(n, 0); m.freia.assign(n, 0); m.traz.assign(n, 0); m.sobra.assign(n, 0); m.grama.assign(n, 0); Autopilot ap; ap.saber = s; ap.prepare(t, c); ap.race = true; ap.target = 110; ap.pace = 1;
        Car k; k.c = c; double la, v; const double s0 = L - 220; la = ap.linha(s0); (void)v; k.reset(t, s0, la, std::min(ap.planned(s0) * .92, 60.)); k.tanque = .5 * c.tanque; k.pneus_novos(0); double anda = 0, ps = k.s, tt = 0;
        for (int i = 0; i < 400000; i++) {
            const Controls f = ap.drive(t, k, .001); k.step(t, f, .0005); k.step(t, f, .0005); tt += .001; double d = k.s - ps; if (d < -L / 2) d += L; if (d > L / 2) d -= L; ps = k.s; anda += d; const int j = std::clamp((int)(k.s / L * n), 0, n - 1);
            if (beira_e.empty()) for (double h = 0; h < t.length(); h += 5) { const V3 q = t.at(h, 0); const TrackPoint z = t.query(q.x, q.y, h); double b, w; t.racing(h, b, w); beira_e.push_back(std::max(z.inner - 1.15, b + .1)); beira_d.push_back(std::min(z.outer + 1.15, b - .1)); }
            { const size_t h = std::min(beira_e.size() - 1, (size_t)(k.s / 5)); if (k.lat > beira_e[h] || k.lat < beira_d[h]) { m.fora += .001; m.grama[j] = k.lat > 0 ? 1 : -1; } }      // a linha aprendida guarda um palmo da borda: em corrida ha ar sujo e gente do lado
            if ((k.wh[0].grass && k.wh[2].grass) || (k.wh[1].grass && k.wh[3].grass)) { m.fora += .001; m.grama[j] = k.wh[0].grass && k.wh[2].grass ? 1 : -1; }      // grama: 1 a da esquerda, -1 a da direita
            if (k.avaria() > .005) { m.toque = 1; m.lado[j] = 2; }
            if (i > 1500) { const double fr = std::max(k.wh[FL].slip, k.wh[FR].slip), tr = std::max(k.wh[RL].slip, k.wh[RR].slip), p = ap.planned(k.s); if (f.brake > .05) m.freia[j] = std::max(m.freia[j], std::max(fr, tr)); else if (f.throttle > .6) m.traz[j] = std::max(m.traz[j], tr); m.lado[j] = std::max(m.lado[j], std::max(fr, tr)); m.sobra[j] = std::max(m.sobra[j], p - k.speed()); }
            if (m.toque || (i > 5000 && k.speed() < 6)) { m.tempo = 900 - anda * .05; return m; } if (anda > L + 235) break;
        }
        m.tempo = k.last_lap > 0 ? k.last_lap : 900; m.vale = k.last_lap > 0 && m.fora < .05; return m;
    }
    // Desenha a linha mais rapida para este carro usando a pista toda: conta de velocidade com aderencia mais downforce (rapida, sem simular), mexendo pedaco por pedaco. A simulacao de verdade refina depois
    mutable std::vector<double> beira_e, beira_d;
    double tracado(double segundos, double borda = 1.3) {
        const int n = (int)melhor.uso.size(), N = (int)(t.length() / 5); const double L = t.length(), ds = L / N; std::vector<double> base(N), lo(N), hi(N), y(N), v(N), k(N); std::vector<V3> o(N), e(N);
        for (int i = 0; i < N; i++) { double b, w; t.racing(i * ds, b, w); base[i] = b; o[i] = t.at(i * ds, 0); e[i] = t.at(i * ds, 1) - o[i]; double h = i * ds; const TrackPoint z = t.query(o[i].x, o[i].y, h); lo[i] = std::min(z.outer + borda, b); hi[i] = std::max(z.inner - borda, b); y[i] = b; }
        const double q = std::min(1.05, c.uso * 1.1), g = 9.81, G = q * c.mu * g, A = q * c.mu * .5 * c.rho * c.cla / c.mass, D = .5 * c.rho * c.cda / c.mass;
        auto conta = [&](const std::vector<double> &y) {
            std::vector<V3> p(N); for (int i = 0; i < N; i++) p[i] = o[i] + e[i] * y[i]; std::vector<double> c0(N), d(N);
            for (int i = 0; i < N; i++) { const V3 a = p[(i - 3 + N) % N], b = p[i], f = p[(i + 3) % N]; const double ux = b.x - a.x, uy = b.y - a.y, wx = f.x - b.x, wy = f.y - b.y, zx = f.x - a.x, zy = f.y - a.y; c0[i] = 2 * std::fabs(ux * wy - uy * wx) / std::max(1e-9, std::hypot(ux, uy) * std::hypot(wx, wy) * std::hypot(zx, zy)); const V3 z = p[(i + 1) % N] - p[i]; d[i] = std::hypot(z.x, z.y); }
            for (int i = 0; i < N; i++) k[i] = .25 * c0[(i + N - 1) % N] + .5 * c0[i] + .25 * c0[(i + 1) % N]; for (int i = 0; i < N; i++) v[i] = k[i] > A + 1e-6 ? std::min(95., std::sqrt(G / (k[i] - A))) : 95;
            auto sobra = [&](int i) { const double u = v[i], m = G + A * u * u, l = u * u * k[i]; return std::sqrt(std::max(0., m * m - l * l)); };
            for (int r = 0; r < 2; r++) { for (int i = N - 1; i >= 0; i--) { const int j = (i + 1) % N; v[i] = std::min(v[i], std::sqrt(v[j] * v[j] + 2 * (c.freia * sobra(j) + D * v[j] * v[j]) * d[i])); } for (int i = 0; i < N; i++) { const int j = (i + 1) % N; const double u = v[i], a = std::min(c.traciona * sobra(i), .9 * c.power / std::max(u, 20.) / c.mass) - D * u * u; v[j] = std::min(v[j], std::sqrt(std::max(25., u * u + 2 * a * d[i]))); } }
            double T = 0; for (int i = 0; i < N; i++) T += 2 * d[i] / (v[i] + v[(i + 1) % N]); return T; };
        double T = conta(y); const double T0 = T; const clock_t c0 = clock(); int seco = 0; double passo = 2.5; while ((double)(clock() - c0) / CLOCKS_PER_SEC < segundos && passo > .02) {
            const int j = (int)(u() * N), w = 6 + (int)(u() * u() * 50); const double a = (u() - .5) * 2 * passo; std::vector<double> z = y; for (int i = -w; i <= w; i++) { const int r = (j + i + N) % N; z[r] = std::clamp(z[r] + a * .5 * (1 + std::cos(3.14159 * i / (w + 1.))), lo[r], hi[r]); }
            const double x = conta(z); if (x < T - 1e-5) T = x, y = z, seco = 0; else if (++seco > 1500) seco = 0, passo *= .6; }
        for (int i = 0; i < n; i++) { const double f = (double)i / n * N; const int a = (int)f; const double r = f - a; melhor.linha[i] = std::clamp((y[a % N] - base[a % N]) * (1 - r) + (y[(a + 1) % N] - base[(a + 1) % N]) * r, -9., 9.); }
        return T0 - T;
    }
    // Uma volta de treino. Devolve verdadeiro se melhorou. As primeiras ESTUDO voltas seguem uma da outra (corrige o que sentiu na anterior); depois experimenta em cima da melhor
    static constexpr int ESTUDO = 36;
    bool treina() {
        if (!voltas) { ult = volta(melhor); inicial = tempo = nota(ult); voltas++; agora = melhor; return true; }
        const int n = (int)melhor.uso.size(); auto cl = [](double v, double a, double b) { return std::clamp(v, a, b); }; const bool estuda = voltas < ESTUDO; if (voltas == ESTUDO) agora = melhor; Saber s = estuda ? agora : melhor;
        if (estuda) {      // solta onde sobrou pneu, segura onde passou do pico; onde foi para a grama, chega mais devagar e muda a linha
            const double g = .12 / (1 + voltas * .06), alvo = .93;
            for (int j = 0; j < n; j++) { double q = 0, b = 0, tr = 0; for (int e = -1; e <= 2; e++) { const int i = (j + e + n) % n; q = std::max(q, ult.lado[i]); b = std::max(b, ult.freia[i]); tr = std::max(tr, ult.traz[i]); }
                if (q > .2) s.uso[j] = cl(s.uso[j] + g * cl(alvo - q, -.8, .5), .5, 3.); if (b > .05) s.freia[j] = cl(s.freia[j] + g * cl(alvo - b, -.8, .5), .4, 1.); if (tr > .05) s.sai[j] = cl(s.sai[j] + g * cl(alvo - tr, -.8, .5), .4, 1.); }
            for (int i = 0; i < n; i++) if (ult.grama[i]) { if (ult.lado[i] > 1) for (int e = -6; e <= 2; e++) { double &z = s.uso[(i + e + n) % n]; z = cl(z - .02 * (1 - std::abs(e + 1) / 7.), .5, 3.); } for (int e = -2; e <= 2; e++) { double &z = s.linha[(i + e + n) % n]; z = cl(z - ult.grama[i] * .1 * (1 - std::abs(e) / 3.), -9., 9.); } }      // so tira velocidade se escorregou; sem escorregar, o erro e da linha, e so ali
            alisa(s.uso); alisa(s.freia); alisa(s.sai); alisa(s.linha);
        } else if (!boa.vale && boa.grama.size() == (size_t)n && u() < .7) {      // a melhor volta ainda pisa fora: conserta so esses trechos, senao ela nunca vale e nada e gravado
            const double f = .05 + .35 * u(), g = .03 * u(); const int r = 1 + (int)(u() * 3); for (int i = 0; i < n; i++) if (boa.grama[i] && u() < .7) { if (boa.lado[i] > 1) for (int e = -6; e <= 2; e++) { double &z = s.uso[(i + e + n) % n]; z = cl(z - g * (1 - std::abs(e + 1) / 7.), .5, 3.); } for (int e = -r; e <= r; e++) { double &z = s.linha[(i + e + n) % n]; z = cl(z - boa.grama[i] * f * (1 - std::abs(e) / (r + 1.)), -9., 9.); } }
        } else for (int r = 0; r < 1 + (int)(u() * 3); r++) {      // experimenta um pedaco por vez: linha, curva, freada ou saida
            const double qual = u(); auto &q = qual < .35 ? s.linha : qual < .7 ? s.uso : qual < .85 ? s.freia : s.sai; const bool li = &q == &s.linha; const int j = (int)(u() * n), w = 2 + (int)(u() * 10); const double d = li ? (u() - .5) * 1.2 : (u() < .65 ? 1 : -1) * (.01 + .06 * u());
            for (int i = 0; i <= w; i++) { double &z = q[(j + i) % n]; z = cl(z + d * std::sin(3.14159 * (i + .5) / (w + 1)), li ? -9. : .4, li ? 9. : &q == &s.uso ? 3. : 1.05); }
        }
        const Medida m = volta(s); voltas++; const double z = nota(m); if (estuda) { agora = s; ult = m; } if (z < tempo - 1e-4) { tempo = z; melhor = s; boa = m; melhoras++; return true; } return false;
    }
    static double nota(const Medida &m) { return m.tempo + 12 * m.fora + 30 * m.toque; }
    Medida ult, boa;      // a ultima volta e a melhor
private:
    static void alisa(std::vector<double> &q) { const int n = (int)q.size(); std::vector<double> r(n); for (int i = 0; i < n; i++) r[i] = .2 * q[(i + n - 1) % n] + .6 * q[i] + .2 * q[(i + 1) % n]; q = r; }
};
