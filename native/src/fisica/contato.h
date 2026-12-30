// ===== contato.h -- desgaste pela area de contato: a banda em 8 faixas, da borda de dentro para a de fora =====
// O que simula: so a parte da largura que encosta no chao gasta. Quem encosta sai do acerto do momento: quanto o pneu
// afunda (carga), cambagem (de fabrica + menu + curso), pressao (cheio demais apoia no meio; vazio, nos ombros), apoio
// lateral e o que cada faixa ja perdeu. Quem gasta mais fica mais baixo e passa trabalho para a vizinha.
// g: 0 = borracha nova, 1 = acabou. Com 10% de borracha (g = .90) a lona de aco aparece; com 0 o pneu estoura (car.cpp).
// Onde mexer: BORRACHA (espessura), COROA e CEDE (E).
#pragma once
#include <algorithm>
#include <cmath>
struct FaixasPneu {
    static constexpr int N = 8; static constexpr double BORRACHA = .008, COROA = .0025, CEDE = .75;      // m de borracha; queda da coroa na borda (m); quanto da cambagem a carcaca nao absorve (E)
    double g[N] = {}, parte[N] = {};      // desgaste; quanto da carga cada faixa leva agora (soma 1; 0 = fora do chao)
    void reinicia() { for (int i = 0; i < N; i++) g[i] = parte[i] = 0; }
    void iguala(double m) { for (double &x : g) x = m; }
    // Aderencia perdida: quase nada ate metade da borracha, depois despenca. O limite de uso (~70% gasto) chega muito antes do arame (90%) e do estouro (E).
    // Conta a borracha que esta apoiada agora: a borda gasta so pesa quando e nela que o carro se apoia.
    static double queda(double g) { const double x = std::max(0., g - .50) / .50; return .05 * g + .33 * std::pow(x, 1.6); }
    double perda() const { double s = 0, w = 0; for (int i = 0; i < N; i++) { s += parte[i] * queda(g[i]); w += parte[i]; } return w > .5 ? s : queda(media()); }
    double pior() const { return *std::max_element(g, g + N); }
    double media() const { double s = 0; for (double x : g) s += x; return s / N; }
    // Fracao do desenho que ja se foi, com o desenho durando 1/k do pneu
    double sem_desenho(double k) const { double s = 0; for (double x : g) s += std::min(1., x * k); return s / N; }
    // afunda, meia: m; cam: rad (negativa = topo para dentro); pr: pressao relativa; apoio: -1 (ombro de dentro) a 1 (de fora)
    bool toca(double afunda, double meia, double cam, double pr, double apoio) {
        const double m = media(), coroa = std::clamp(COROA + .010 * (pr - 1), -.004, .010); double s = 0;
        for (int i = 0; i < N; i++) { const double x = (i + .5) / N * 2 - 1; parte[i] = std::max(0., afunda - coroa * x * x + x * meia * CEDE * std::tan(cam) + .0035 * apoio * x - (g[i] - m) * BORRACHA); s += parte[i]; }
        if (s <= 0) { for (double &x : parte) x = 0; return false; } for (double &x : parte) x /= s; return true;
    }
    void gasta(double d) { for (int i = 0; i < N; i++) g[i] = std::min(1., g[i] + d * N * parte[i]); }      // d: desgaste medio do passo
    // As tres zonas de quem ainda pensa em dentro/meio/fora
    void zonas(double r[3]) const { r[0] = parte[0] + parte[1] + parte[2] * 2 / 3; r[1] = parte[2] / 3 + parte[3] + parte[4] + parte[5] / 3; r[2] = parte[5] * 2 / 3 + parte[6] + parte[7]; }
};
