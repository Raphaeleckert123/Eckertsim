// O piloto da IA aprende cada pista com cada carro: da voltas no mesmo Car do jogador, com a mesma fisica e os mesmos pneus, sente em cada trecho
// quanto pneu sobrou ou faltou e guarda quanto da aderencia usar na curva, na freada e na saida. Nada aqui muda aderencia, peso, potencia ou arrasto.
// Volta com duas rodas do mesmo lado na grama, toque no muro ou dano nao vale.
#pragma once
#include <cstdint>
#include <cstdio>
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
            if ((k.wh[0].grass && k.wh[2].grass) || (k.wh[1].grass && k.wh[3].grass)) { m.fora += .001; m.grama[j] = k.wh[0].grass && k.wh[2].grass ? 1 : -1; }      // grama: 1 a da esquerda, -1 a da direita
            if (k.avaria() > .005) { m.toque = 1; m.lado[j] = 2; }
            if (i > 1500) { const double fr = std::max(k.wh[FL].slip, k.wh[FR].slip), tr = std::max(k.wh[RL].slip, k.wh[RR].slip), p = ap.planned(k.s); if (f.brake > .05) m.freia[j] = std::max(m.freia[j], std::max(fr, tr)); else if (f.throttle > .6) m.traz[j] = std::max(m.traz[j], tr); m.lado[j] = std::max(m.lado[j], std::max(fr, tr)); m.sobra[j] = std::max(m.sobra[j], p - k.speed()); }
            if (m.toque || (i > 5000 && k.speed() < 6)) { m.tempo = 900 - anda * .05; return m; } if (anda > L + 235) break;
        }
        m.tempo = k.last_lap > 0 ? k.last_lap : 900; m.vale = k.last_lap > 0 && m.fora < .05; return m;
    }
    // Uma volta de treino. Devolve verdadeiro se melhorou. As primeiras ESTUDO voltas seguem uma da outra (corrige o que sentiu na anterior); depois experimenta em cima da melhor
    static constexpr int ESTUDO = 36;
    bool treina() {
        if (!voltas) { ult = volta(melhor); inicial = tempo = nota(ult); voltas++; agora = melhor; return true; }
        const int n = (int)melhor.uso.size(); auto cl = [](double v, double a, double b) { return std::clamp(v, a, b); }; const bool estuda = voltas < ESTUDO; if (voltas == ESTUDO) agora = melhor; Saber s = estuda ? agora : melhor;
        if (estuda) {      // solta onde sobrou pneu, segura onde passou do pico; onde foi para a grama, chega mais devagar e muda a linha
            const double g = .12 / (1 + voltas * .06), alvo = .93;
            for (int j = 0; j < n; j++) { double q = 0, b = 0, tr = 0; for (int e = -1; e <= 2; e++) { const int i = (j + e + n) % n; q = std::max(q, ult.lado[i]); b = std::max(b, ult.freia[i]); tr = std::max(tr, ult.traz[i]); }
                if (q > .2) s.uso[j] = cl(s.uso[j] + g * cl(alvo - q, -.8, .5), .5, 1.05); if (b > .05) s.freia[j] = cl(s.freia[j] + g * cl(alvo - b, -.8, .5), .4, 1.); if (tr > .05) s.sai[j] = cl(s.sai[j] + g * cl(alvo - tr, -.8, .5), .4, 1.); }
            for (int i = 0; i < n; i++) if (ult.grama[i]) for (int e = -6; e <= 2; e++) { const int j = (i + e + n) % n; const double w = 1 - std::abs(e + 1) / 7.; s.uso[j] = cl(s.uso[j] - .02 * w, .5, 1.05); s.linha[j] = cl(s.linha[j] - ult.grama[i] * .08 * w, -2., 2.); }
            alisa(s.uso); alisa(s.freia); alisa(s.sai); alisa(s.linha);
        } else for (int r = 0; r < 1 + (int)(u() * 3); r++) {      // experimenta um pedaco por vez: linha, curva, freada ou saida
            const double qual = u(); auto &q = qual < .35 ? s.linha : qual < .7 ? s.uso : qual < .85 ? s.freia : s.sai; const bool li = &q == &s.linha; const int j = (int)(u() * n), w = 2 + (int)(u() * 10); const double d = li ? (u() - .5) * 1.2 : (u() < .65 ? 1 : -1) * (.01 + .06 * u());
            for (int i = 0; i <= w; i++) { double &z = q[(j + i) % n]; z = cl(z + d * std::sin(3.14159 * (i + .5) / (w + 1)), li ? -2. : .4, li ? 2. : 1.05); }
        }
        const Medida m = volta(s); voltas++; const double z = nota(m); if (estuda) { agora = s; ult = m; } if (z < tempo - 1e-4) { tempo = z; melhor = s; boa = m; melhoras++; return true; } return false;
    }
    static double nota(const Medida &m) { return m.tempo + 12 * m.fora + 30 * m.toque; }
    Medida ult, boa;      // a ultima volta e a melhor
private:
    static void alisa(std::vector<double> &q) { const int n = (int)q.size(); std::vector<double> r(n); for (int i = 0; i < n; i++) r[i] = .2 * q[(i + n - 1) % n] + .6 * q[i] + .2 * q[(i + 1) % n]; q = r; }
};
