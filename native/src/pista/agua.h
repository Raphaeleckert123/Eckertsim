// Agua no terreno: aguas rasas (inercia local, Bates e outros, 2010) numa malha de 512 x 512 sobre o relevo da pista e dos 44 m em volta dela. Nada e sorteado: a agua so fica onde o chao faz bacia.
// GUIA DE LEITURA -- Agua (enxurrada, infiltracao e drenagem)
// Simula: chuva por celula, escoamento com gravidade, inercia e atrito de Manning, solo que bebe (Horton) e satura, bueiros e valetas com vazao limitada, saida livre na borda do mapa.
// Dois estados separados (Raphael, 31/12/2026): preso = umidade parada no grao do asfalto ou na folha, nao corre, nao empoca, so evapora; h = agua livre, a unica que escoa, entra no solo, no ralo e forma poca.
// Vinculo com o Piso, nos dois sentidos (track.cpp, liga_agua): a poca enche a lamina; o pneu que abre a lamina tira o mesmo volume daqui; a evaporacao no asfalto usa a temperatura viva do piso.
// Nao simula: a lamina fina do asfalto em meio metro (Piso), rede de tubos por baixo, muro barrando agua, respingo.
// Entradas: relevo (m) e solo por celula, Clima, dt. Saidas: h (m) e prof(x, y) em mm. Conservacao: caiu = parado + bebeu + drenou + saiu + secou + varreu (agua_test, vinculo_test).
// Valores (E): capacidade dos solos (faixas de livro para solo argiloso compactado e brita) e a nota de drenagem de cada pista (docs/agua-matematica.md); as pistas do RS nao publicam o projeto de drenagem.
#pragma once
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <vector>
#include "clima.h"
struct Agua {
    static constexpr int K = 512; static constexpr double G = 9.81, REF = 78;      // REF: mm/h, chuva de 20 min que Porto Alegre ve em media a cada 2 anos (IDF do 8o DISME). A nota de drenagem da pista (0 a 100, `drenagem` no .box) e quanto dela as valetas e bocas de lobo levam
    static constexpr uint8_t FORA = 255;      // solo: 0 grama, 1 asfalto, 2 brita, 3 terra
    double x0 = 0, y0 = 0, dx = 2; std::vector<float> z, h, qx, qy, umido, preso, evap; std::vector<uint8_t> solo; std::vector<int> ini, fim;      // qx, qy: vazao por metro na face direita e na de cima (m2/s); umido: mm ja bebidos
    struct Ralo { int c; float cap; }; std::vector<Ralo> ralo; double caiu = 0, bebeu = 0, drenou = 0, saiu = 0, secou = 0, varreu = 0;      // evap: mm/h que o asfalto daquele lugar seca, pela temperatura do Piso (-1: conta geral); varreu: m3 que os pneus tiraram
    bool pronta = false; long versao = 0;      // volumes em m3
    static double bebe0(int s) { return s == 0 ? 32 : s == 2 ? 260 : s == 3 ? 14 : 0; }      // mm/h com o chao seco
    static double bebe1(int s) { return s == 0 ? 5 : s == 2 ? 120 : s == 3 ? 2 : 0; }      // mm/h encharcado: grama sobre argila compactada
    static double guarda(int s) { return s == 0 ? 22 : s == 2 ? 80 : s == 3 ? 9 : 1; }      // mm ate encharcar
    static double grao(int s) { return s == 0 ? 1.5 : s == 2 ? 2. : s == 3 ? 1. : .5; }      // mm que ficam presos sem correr (E)
    static double manning(int s) { return s == 0 ? .10 : s == 2 ? .06 : s == 3 ? .035 : .014; }
    void comeca(double ax, double ay, double bx, double by) { dx = std::max(bx - ax, by - ay) / (K - 4); x0 = (ax + bx) / 2 - dx * K / 2; y0 = (ay + by) / 2 - dx * K / 2; const size_t n = (size_t)K * K; z.assign(n, 0); h.assign(n, 0); qx.assign(n, 0); qy.assign(n, 0); umido.assign(n, 0); preso.assign(n, 0); evap.assign(n, -1); solo.assign(n, FORA); ralo.clear(); caiu = bebeu = drenou = saiu = secou = varreu = 0; linha_ = 0; fase_ = 0; acum_ = 0; pronta = false; }
    int celula(double x, double y) const { const int i = (int)std::floor((x - x0) / dx), j = (int)std::floor((y - y0) / dx); return i < 1 || j < 1 || i >= K - 1 || j >= K - 1 ? -1 : j * K + i; }
    void fecha() { ini.assign(K, K); fim.assign(K, 0); for (int j = 1; j < K - 1; j++) for (int i = 1; i < K - 1; i++) if (solo[j * K + i] != FORA) { ini[j] = std::min(ini[j], i); fim[j] = std::max(fim[j], i + 1); } pronta = true; }
    double prof(double x, double y) const {      // mm, entre quatro celulas
        const double u = (x - x0) / dx - .5, v = (y - y0) / dx - .5; const int i = (int)std::floor(u), j = (int)std::floor(v); if (!pronta || i < 1 || j < 1 || i >= K - 2 || j >= K - 2) return 0; const double a = u - i, b = v - j; const size_t c = (size_t)j * K + i; return 1000 * ((h[c] * (1 - a) + h[c + 1] * a) * (1 - b) + (h[c + K] * (1 - a) + h[c + K + 1] * a) * b);
    }
    // O pneu tirou (mm > 0) ou jogou aqui (mm < 0) agua numa area de asfalto: primeiro a livre, depois a presa no grao
    void pneu(int c, double mm, double area) { const double v = mm * area / (dx * dx); if (v < 0) { h[c] -= (float)(v / 1000); varreu += v / 1000 * dx * dx; return; } const double l = std::min(v, h[c] * 1000.), p = std::min(v - l, (double)preso[c]); h[c] -= (float)(l / 1000); preso[c] -= (float)p; varreu += (l + p) / 1000 * dx * dx; }
    // Primeira metade do passo: quanto passa por cada face. Borda do mapa: escoa livre, como se o morro continuasse
    void vazoes(int j, double dt) {
        for (int i = ini[j] - 1; i < fim[j]; i++) for (int e = 0; e < 2; e++) {
            const int a = j * K + i, b = e ? a + K : a + 1; float &q = (e ? qy : qx)[a]; const bool fa = solo[a] == FORA, fb = solo[b] == FORA; if (fa && fb) { q = 0; continue; }
            if (fa || fb) { const int c = fa ? b : a; const double hc = h[c]; if (hc < 3e-4) { q = 0; continue; } const double v = std::pow(hc, 5. / 3) * .1 / manning(solo[c]); q = (float)((fa ? -1 : 1) * std::min(v, hc * dx / dt * .2)); continue; }
            const double na = z[a] + h[a], nb = z[b] + h[b], hf = std::max(na, nb) - std::max(z[a], z[b]); if (hf < 1.5e-4) { q = 0; continue; }
            const double n = std::max(manning(solo[a]), manning(solo[b])), p = std::max(hf, 1e-3); double r = (q - G * hf * dt * (nb - na) / dx) / (1 + G * dt * n * n * std::fabs(q) / (p * p * std::cbrt(p)));
            const double teto = std::min({hf * std::sqrt(G * hf) * 1.2, (r > 0 ? h[a] : h[b]) * dx / dt * .24, std::pow(hf, 5. / 3) / n * std::sqrt(std::fabs(nb - na) / dx) * 1.05 + 1e-7}); q = (float)std::clamp(r, -teto, teto);      // lamina rasa anda na velocidade de Manning; nunca sai mais agua do que ha
        }
    }
    void alturas(int j, double dt, const Clima &c) {
        auto es = [](double T) { return .6108 * std::exp(17.27 * T / (T + 237.3)); }; const double A = dx * dx, Ts = c.ar + .35 * .92 * c.calor() / (17 + 4 * c.vento), ev0 = .11 * (1 + .54 * c.vento) * std::max(0., es(Ts) - c.umid * es(c.ar));      // Dalton/Penman com a temperatura do gramado (35% do aquecimento do asfalto, E)
        const double cy = y0 + (j + .5) * dx; double ch = 0;
        for (int i = ini[j]; i < fim[j]; i++) { if ((i & 7) == 0 || i == ini[j]) ch = c.chuva_em(x0 + (i + 3.5) * dx, cy); const int k = j * K + i, s = solo[k]; if (s == FORA) continue;
            double v = h[k] + dt / dx * (qx[k - 1] - qx[k] + qy[k - K] - qy[k]); if (v < 0) v = 0; const double p = ch / 3.6e6 * dt; v += p; caiu += p * A;
            { const double t = std::min(v, std::max(0., grao(s) - preso[k]) / 1000); v -= t; preso[k] += (float)(t * 1000); } const double g = guarda(s), cheio = std::min(1., umido[k] / g), cap = (bebe1(s) + (bebe0(s) - bebe1(s)) * (1 - cheio)) / 3.6e6 * dt, b = std::min(v, cap); v -= b; bebeu += b * A; umido[k] = (float)std::clamp(umido[k] + b * 1000 - bebe1(s) / 3600 * dt * (ch > .2 ? .6 : .25), 0., g);
            const double ev = (s == 1 && evap[k] >= 0 ? evap[k] : ev0) / 3.6e6 * dt, e = std::min(v, ev), e2 = std::min((ev - e) * 1000, (double)preso[k]); v -= e; preso[k] -= (float)e2; secou += (e + e2 / 1000) * A; h[k] = (float)v; }
        for (int i = ini[j] - 1; i < fim[j]; i++) { const int a = j * K + i; for (int e = 0; e < 2; e++) { const int b = e ? a + K : a + 1; if ((solo[a] == FORA) != (solo[b] == FORA)) saiu += std::fabs((e ? qy : qx)[a]) * dx * dt; } }
    }
    void ralos(double dt) { const double A = dx * dx; for (const Ralo &r : ralo) { const double v = std::min<double>(r.cap * dt, std::max(0., h[r.c] - .001) * A * .8); h[r.c] -= (float)(v / A); drenou += v; } }
    double limite() const { float m = .02f; for (float v : h) m = std::max(m, v); return .55 * dx / std::sqrt(G * m); }      // maior passo estavel: agua funda corre depressa
    void passo(double dt, const Clima &c) { const int n = (int)std::ceil(dt / limite()); if (n > 1) { for (int k = 0; k < n; k++) passo_so(dt / n, c); return; } passo_so(dt, c); }
    void passo_so(double dt, const Clima &c) { for (int j = 0; j < K - 1; j++) vazoes(j, dt); for (int j = 1; j < K - 1; j++) alturas(j, dt, c); ralos(dt); versao++; }
    // Chamar a cada 1 ms: um pedaco da malha por vez, um passo inteiro a cada ~0,7 s. Com o relogio acelerado da mais passos curtos.
    void tempo(double dt, const Clima &c) {
        if (!pronta) return; acum_ += dt * c.ritmo; if (!fase_ && c.chuva < .05 && parada_ && linha_ == 0) { if (acum_ < 20) return; }
        for (int n = std::clamp((int)std::ceil(1.5 * c.ritmo * std::max(1., 1 / lim_)), 2, 24); n > 0; n--) {
            if (!fase_) { if (!linha_) { passo_ = std::clamp(acum_, .05, std::min(1.5, lim_)); acum_ = std::min(acum_ - passo_, 30.); if (acum_ < 0) acum_ = 0; } vazoes(linha_, passo_); if (++linha_ >= K - 1) { linha_ = 1; fase_ = 1; } }
            else { alturas(linha_, passo_, c); if (++linha_ >= K - 1) { linha_ = 0; fase_ = 0; ralos(passo_); versao++; float m = 0; for (float v : h) m = std::max(m, v); parada_ = m < 1e-3f; lim_ = .55 * dx / std::sqrt(G * std::max(m, .02f)); } } }
    }
    double parado() const { double s = 0; for (float v : h) s += v; for (float v : preso) s += v * .001; return s * dx * dx; }
private:
    int linha_ = 0, fase_ = 0; double acum_ = 0, passo_ = 1, lim_ = 1.5; bool parada_ = false;
};
