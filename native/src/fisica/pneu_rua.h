// Composto de rua dos P4 (composto 3; pedido do Raphael 2026-12-28). A P4 nao
// publica composto: o Spyder publica medidas 225/540 R13 e 265/540 R13 e o
// regulamento admite pneu de rua/semi-slick nas categorias de entrada; todos os
// fatores abaixo sao (E) de pneu de rua esportivo contra o slick da ficha:
// menos aderencia, pico de escorregamento mais largo (progressivo, avisa antes
// de escapar), carcaça mais mole (relaxacao longa), janela de temperatura mais
// baixa e larga, desgaste menor no uso normal e borracha que cozinha e esfarela
// se passar muito da temperatura. No molhado, sulco ajuda contra o slick, sem
// chegar no pneu de chuva.
#pragma once
struct PneuRua {
    double mu = .82;          // aderencia contra o slick (E)
    double pico_lat = 1.45;   // pico lateral mais largo: progressivo (E)
    double pico_lon = 1.35;   // pico longitudinal mais largo (E)
    double relax = 1.45;      // carcaça mole demora a responder (E)
    double t_bom = 68;        // C de trabalho (E)
    double janela = 20;       // C de folga em volta (E)
    double queda = 55;        // perda fora da janela, gentil (E)
    double esquenta = .75;    // gera menos calor que slick (E)
    double gasta = .55;       // dura mais no uso normal (E)
    double molhado = .34;     // perda no molhado: slick .50, chuva ~.20 (E)
    double lamina = .55;      // aquaplanagem contra o slick (E)
};
inline PneuRua pneu_rua_fatores() { return PneuRua{}; }
