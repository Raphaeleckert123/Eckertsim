// ===== pneu_dano.h -- dano da borracha: desgaste por setor, graining, blistering =====
// O que simula: o desgaste separado por setor (interno/centro/externo), o
// graining (borracha fria forcada rasga e enrola; sai rodando quente) e o
// blistering (carcaca cozida levanta bolha; quase nao volta no stint).
// Entradas do passo: dgasto = desgaste medio deste passo (fracao); rep[3] =
// reparticao de carga/calor por setor (soma 1); tb/tc = borracha/carcaca (C);
// tbom/jan = janela do composto (C); Ps = potencia de escorregamento (W);
// va (m/s); agua (0 seco, 1 encharcado); dt (s).
// Estado/saidas: setor[3] (1 = lona); grao e bolha (0..1); medio()/pior() do
// desgaste; fator() = perda de aderencia do dano (o desgaste em si entra pelo
// gd do car.cpp, pelo setor pior misturado com a media).
// Parametros/constantes (E): grao cheio custa 10% e bolha cheia 14% de
// aderencia; graining entra a 0,012/s forcando frio e limpa a 0,005/s quente
// rodando; blistering entra a 0,007/s com a carcaca cozida e volta a 0,0004/s;
// bolha acelera o desgaste dos setores em ate 80%.
// Nominal neutro: sem dano o fator vale 1 e a calibracao nao muda; o desgaste
// medio continua sendo a media dos setores, como o gasto[] de antes.
// Onde mexer: taxas e perdas, nas constantes daqui; ritmo geral de desgaste e
// janela do composto, na ficha (c.gasta, c.t_bom/c.janela).
// Teto/limite: setor travado em 1,2 (passou da lona); grao/bolha travados em
// 0..1; a forca sobre a borracha satura em Ps = 37500 W (1,5x a referencia).
// Dano da borracha alem do desgaste medio: desgaste por setor (interno/centro/
// externo, a mesma reparticao do termo_pneu.h), graining e blistering separados.
// Graining: borracha fria forcada rasga a superficie e enrola; sai rodando quente.
// Blistering: carcaca cozida por dentro levanta bolha; quase nao volta no stint.
// Taxas e perdas sao (E). Sem dano o fator vale 1 e a calibracao nao muda; o
// desgaste medio continua sendo a media dos setores, como o gasto[] de antes.
#pragma once
#include <algorithm>
#include <cmath>
struct DanoPneu {
    double setor[3] = {0, 0, 0};    // desgaste por setor (1 = lona)
    double grao = 0, bolha = 0;     // graining e blistering, 0..1
    void reinicia() { setor[0] = setor[1] = setor[2] = grao = bolha = 0; }
    double medio() const { return (setor[0] + setor[1] + setor[2]) / 3; }
    double pior() const { return std::max({setor[0], setor[1], setor[2]}); }
    // Perda de aderencia do dano (o desgaste em si ja entra pelo gd do car.cpp,
    // agora pelo setor pior misturado com a media).
    double fator() const { return (1 - .10 * grao) * (1 - .14 * bolha); }          // (E)
    // dgasto: desgaste medio deste passo (a conta antiga); rep[3]: reparticao do
    // calor/carga por setor (soma 1); tb/tc: borracha/carcaca (C); tbom/jan: janela
    // do composto; Ps: potencia de escorregamento (W); va: velocidade (m/s);
    // agua: 0 seco, 1 encharcado.
    void passo(double dgasto, const double rep[3], double tb, double tc, double tbom, double jan,
               double Ps, double va, double agua, double dt) {
        for (int s = 0; s < 3; s++) setor[s] = std::min(1.2, setor[s] + dgasto * 3 * rep[s] * (1 + .8 * bolha));
        const double forca = std::clamp(Ps / 25000, 0., 1.5);                       // quanto esta forcando a borracha (E)
        const double frio = std::clamp((tbom - jan - tb) / 30, 0., 1.);             // superficie abaixo da janela
        grao = std::clamp(grao + dt * (.012 * frio * forca * (1 - .7 * agua)        // frio forcado enrola (E)
                                      - .005 * (1 - frio) * std::clamp(va / 20, 0., 1.)), 0., 1.);   // quente rodando limpa
        const double cozida = std::max(std::clamp((tc - (tbom + jan + 10)) / 20, 0., 1.),
                                       std::clamp((tb - (tbom + jan + 35)) / 25, 0., 1.));
        bolha = std::clamp(bolha + dt * (.007 * cozida * (.4 + .6 * forca)          // carcaca cozida levanta bolha (E)
                                         - .0004 * (1 - cozida)), 0., 1.);          // volta quase nada
    }
};
