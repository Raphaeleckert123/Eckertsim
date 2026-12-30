// ===== pneu_rua.h -- composto de rua dos P4 (composto 3) =====
// O que simula: nao simula sozinho -- e a tabela de fatores do pneu de rua
// esportivo contra o slick da ficha, aplicada pelo car.cpp quando o composto 3
// esta montado num carro que a ficha libera (c.pneu_rua = 1).
// Entradas: nenhuma (pneu_rua_fatores devolve a tabela). Saidas: os fatores
// abaixo, quase todos adimensionais multiplicando os valores da ficha.
// Parametros e efeito (E): mu = 0,82 de aderencia; pico_lat/pico_lon =
// 1,45/1,35, pico de escorregamento mais largo (progressivo, avisa antes de
// escapar); relax = 1,45, carcaca mole que demora a responder; t_bom = 68 C,
// janela = 20 C e queda = 55 (janela mais baixa e larga, perda gentil fora
// dela); esquenta = 0,75 e gasta = 0,55 (gera menos calor, dura mais no uso
// normal); molhado = 0,34 de perda no molhado (sulco ajuda contra o slick,
// sem chegar no pneu de chuva); lamina = 0,55 de aquaplanagem contra o slick.
// Nominal neutro: nao ha -- e um composto alternativo, de proposito diferente
// do slick; o neutro de referencia e a ficha do carro com composto 0, e carro
// sem c.pneu_rua nunca ve estes fatores.
// Onde mexer: nos valores do struct (vale para todos os P4); liberar ou nao o
// composto por carro, c.pneu_rua na ficha.
// Teto/limite: nao ha clamp aqui; os tetos vem de quem aplica (temperatura,
// desgaste e aderencia no car.cpp). Borracha de rua quente demais cozinha e
// esfarela -- essa conta de desgaste extra mora no car.cpp, nao aqui.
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
    double gomo = 0;      // vida dos gomos contra a do pneu: quantas vezes mais rapido o desenho some (0: nao acompanha) (E)
    // Sem gomo o radial vira quase um liso: responde mais firme e agarra um pouco mais no seco, e perde a drenagem na chuva. g: 0 novo, 1 sem gomo
    PneuRua com_gomo(double g) const { PneuRua p = *this; if (gomo <= 0) return p; p.mu *= 1 + .02 * g; p.pico_lat -= .5 * (pico_lat - 1) * g; p.pico_lon -= .5 * (pico_lon - 1) * g; p.relax -= .5 * (relax - 1) * g; p.molhado += (.50 - molhado) * g; p.lamina += (1 - lamina) * g; return p; }
};
// Radial da Formula RS (tipo 2, c.pneu_rua = 2; Raphael, 2026-12-30): semi-slick
// radial na mesma roda e medida do slick. Carcaca radial firme: perto do slick na
// resposta, pico um pouco mais largo, trabalha mais frio e dura mais. Tudo (E).
inline PneuRua pneu_rua_fatores(int tipo = 1) {
    PneuRua p; if (tipo != 2) return p;
    p.mu = .90; p.pico_lat = 1.22; p.pico_lon = 1.18; p.relax = 1.20; p.t_bom = 70; p.janela = 22; p.queda = 50; p.esquenta = .85; p.gasta = .60; p.molhado = .36; p.lamina = .60; p.gomo = 30; return p;
}
