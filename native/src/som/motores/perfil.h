// Interface do som de motor por carro. O perfil de cada carro mora no arquivo dele
// (native/src/som/motores/<carro>.h), como a fisica em native/src/carros/<carro>.h.
// Raphael, 2026-12-28: som de todo mundo num arquivo so, nao.
#pragma once
enum SomMotorId { SOM_IR18, SOM_MC40, SOM_SIGMA, SOM_VETTORE, SOM_VETTORE_HAYABUSA, SOM_SPYDER, SOM_ALDEE, SOM_MRX, SOM_SIGMA_V8, SOM_MINELLI, SOM_MR18, SOM_AJR, SOM_GT40_P2, SOM_MRX_TURBO, SOM_TECHSPEED, SOM_T14, SOM_MBR, SOM_TNBR, SOM_MCR, SOM_DTR01, SOM_PALIO, SOM_TUBARAO9, SOM_N };
struct SomMotor {
    const char *nome; bool turbo; double ressonancia, grave, brilho, grito, estalo, cambio, apito = 0, gases = 0;
    double canta = 0, cabina = 0, rouco = 1, sopra = 1, alivio = 1, espirro = 1, chuchu = 27;      // so quem tem onda propria usa os tres primeiros. canta: dentes retos da caixa; cabina: carro fechado abafa (0 a 1); rouco: quanto uma explosao difere da outra;
                                                                                                  // sopra, alivio: ar e espirro da turbina; espirro: duracao (1 = 0,15 s); chuchu: tremida do espirro, Hz
    // ressonancia: escala das frequencias do escape (cano curto = mais alto); grave/brilho: EQ das faixas baixas/altas;
    // grito: quanto os agudos crescem em giro alto com o pe embaixo; estalo: estouros no escape; cambio: pancada/engrenamento; apito: tom puro da turbina grande, sobe com o eixo; gases: pancada e ronco na reducao
};
