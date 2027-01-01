#pragma once
#include "cerebro.h"
// Numeros da largada e da disputa. Saem do treino offline (tools/treina_disputa.py), nunca mudam durante a corrida. Trocar aqui separa quem corre junto online.
struct Manha {
    enum { TRAVA_M, TRAVA_T, MANDA_T, CEDE_T, GANHO, GANHO_G, CUSTO, FOLGA, CAUDA, VIRA, EMPURRA_T, ALCANCE, SEGURA, ANTES, TRAFEGO, N };
    static constexpr const char *NOME[N] = {"trava_m", "trava_t", "manda_t", "cede_t", "ganho", "ganho_g", "custo", "folga", "cauda", "vira", "empurra_t", "alcance", "segura", "antes", "trafego"};
    // trava: metros depois da primeira curva e segundos em que cada fila guarda o seu lado; manda_t: quando quem esta na frente passa a ser dono da linha; cede_t: quando se conta com o outro dando espaco;
    // ganho: valor de sair na frente; custo: preco de trocar de faixa; folga: ar entre dois carros lado a lado (m); cauda: distancia de quem segue (s); vira: m/s de lado na largada; alcance: a quantos metros comeca a pensar em passar; segura: preco de trocar nos primeiros 8 s; trafego: segundos antes de chegar no mais lento em que ja escolhe o lado; antes: metros antes da curva 1 em que ja decide
    static inline double v[2][N] = {{900, 45, 8, 6, 7, 8, 1, .25, .10, .8, 25, 6, 5, 110, 2.2}, {900, 45, 8, 6, 7, 8, 1, .25, .10, .8, 25, 6, 5, 110, 2.2}};      // segundo jogo de numeros: so nos duelos do treino
};
static inline double mh(int k, int i) { return Manha::v[Cerebro::banco(i)][k]; }
