// ===== referencia.h -- efeitos finos de pneu, suspensao, diferencial e freio =====
// O que simula: um pacote de efeitos pequenos, cada um em funcao pura: pressao
// otima e comprimento da area de contato, calor do freio chegando na carcaca
// pelo aro, resistencia ao rolamento variavel, batente de suspensao progressivo,
// diferencial autoblocante com rampa potencia/coast, migracao de bias pelo fade
// e ciclo termico do pneu (esquentou e esfriou, volta um pouco pior).
// Entradas: pr = pressao relativa; carga = fz/fz0; setor[3] e temperaturas (C);
// agua (0..1); frente (bool); u = curso (m); k_mola (N/m); torque_eixo (Nm);
// fator_frente/fator_tras do freio termico (fracao); tb/t_bom (C).
// Saidas: fatores adimensionais multiplicando aderencia/relaxacao/rolamento/
// trava do diferencial; aro_calor_w em W; batente_forca em N; migracao_bias em
// fracao do bias total; CicloPneu guarda pico/ciclos e devolve fator().
// Parametros/constantes (E): pressao otima sobe 0,08 por carga; ombro muito
// mais quente que os vizinhos perde ate 3%; batente livre ate 52 mm de curso e
// depois cubico; diferencial trava 1,18 acelerando e 0,72 tirando o pe; bias
// migra no maximo 3 pontos; cada ciclo termico custa 0,8%.
// Nominal neutro: no ponto calibrado cada fator vale 1 (ou 0 de forca extra) --
// pressao 1, carga 1, setores parelhos, freios na faixa, pneu novo -- para nao
// mexer na calibracao existente.
// Onde mexer: nas constantes de cada funcao (vale para todos os carros); os
// valores-base que elas multiplicam ficam na ficha e no car.cpp.
// Teto/limite: contato 0,90..1; comprimento 0,75..1,35; rolamento 0,75..1,8;
// migracao +-0,03; ciclo termico no maximo -3,5%; batente e calor do aro sem
// teto proprio (crescem com o curso e com a diferenca de temperatura).
// Conceitos publicos dos simuladores de referencia (iRacing, ACC, rFactor 2,
// Le Mans Ultimate, AMS2), reimplementados do zero, sem copiar codigo/asset:
// distribuicao de pressao na area de contato, calor do aro vindo do freio,
// resistencia ao rolamento variavel, batente progressivo, diferencial com
// rampa potencia/coast, migracao de bias pelo fade e ciclo termico do pneu.
// Valores (E). No ponto nominal calibrado cada fator vale 1 (ou 0 de forca
// extra), para nao mexer na calibracao existente.
#pragma once
#include <algorithm>
#include <cmath>

// Area de contato: a pressao otima sobe um pouco com a carga (patch nao
// achata) e setor muito mais quente que os vizinhos perde aderencia -- a
// media de temperatura sozinha escondia isso. pr=1, carga=1, setores
// parelhos => 1.
inline double contato_fator(double pr, double carga, const double setor[3]) {
    const double pr_otima = 1 + .08 * std::clamp(carga - 1, -1., 1.5);       // (E)
    const double dpr = pr - pr_otima;
    double f = 1 - .55 * dpr * dpr;                                          // (E) fora da pressao otima o patch encolhe/abaula
    const double espalha = std::max({setor[0], setor[1], setor[2]}) - std::min({setor[0], setor[1], setor[2]});
    f -= std::min(.030, std::max(0., espalha - 18) * .0012);                 // (E) ombro cozido nao segura igual
    return std::clamp(f, .90, 1.);
}
// Comprimento do patch: mais carga e menos pressao alongam; patch longo
// demora mais para formar forca (relaxacao) e da mais trail pneumatico.
inline double contato_comprimento(double pr, double carga) {
    return std::clamp(std::sqrt(std::max(carga, .05) / std::max(pr, .3)), .75, 1.35);   // (E), 1 no nominal
}
// Calor do disco -> aro -> carcaca (W). Freio quente cozinha o pneu por
// dentro e sobe a pressao mesmo sem escorregar; spray/molhado corta.
inline double aro_calor_w(double t_disco, double t_carcaca, double agua, bool frente) {
    const double g = (frente ? 1.15 : .85) * (1 - .55 * std::clamp(agua, 0., 1.));       // W/C (E)
    return g * std::max(0., t_disco - t_carcaca);
}
// Resistencia ao rolamento: murcho, frio e muito carregado rola pesado;
// quente na faixa e na pressao rola leve. Nominal => 1.
inline double rolamento_fator(double pr, double tb, double t_bom, double carga) {
    double f = 1 + .9 * std::max(0., 1 - pr) - .25 * std::max(0., pr - 1)
             + .35 * std::clamp((t_bom - 25 - tb) / 60, 0., 1.)
             + .18 * std::clamp(carga - 1, -1., 1.5);                        // (E)
    return std::clamp(f, .75, 1.8);
}
// Batente de suspensao progressivo: livre ate 52 mm de curso, depois a
// borracha entra cubica. Curso normal de calibracao nao encosta nele.
inline double batente_forca(double u, double k_mola) {
    const double d = std::max(0., u - .052);                                 // m alem do batente (E)
    return k_mola * 2600 * d * d * d;                                         // (E) ~4,2 kN a 20 mm alem com mola de 200 kN/m
}
// Diferencial autoblocante com rampa: trava mais acelerando (potencia) que
// tirando o pe (coast), transicao suave pelo sinal do torque no eixo.
inline double diferencial_fator(double torque_eixo) {
    return .95 + .23 * std::tanh(torque_eixo / 300);                         // (E) 1,18 potencia / 0,72 coast
}
// Migracao de bias: eixo em fade entrega menos, o bias migra um pouco para
// o outro eixo em vez de o piloto perder a freada inteira. Faixa cheia nos
// dois eixos (fator 1) => migracao 0.
inline double migracao_bias(double fator_frente, double fator_tras) {
    return std::clamp(.10 * (fator_frente - fator_tras), -.03, .03);         // (E) fracao do bias total
}
// Ciclo termico: pneu que esquentou de verdade e esfriou volta um pouco
// pior a cada ciclo (endurance, chuva, safety car). Pneu novo => 1.
struct CicloPneu {
    double pico = 0; int ciclos = 0; bool quente = false;
    void reinicia() { pico = 0; ciclos = 0; quente = false; }
    void passo(double tb, double t_bom) {
        pico = std::max(pico, tb);
        if (tb > t_bom - 10) quente = true;
        else if (quente && tb < t_bom - 35) { quente = false; ciclos++; pico = tb; }
    }
    double fator() const { return 1 - std::min(.035, ciclos * .008); }       // (E) teto -3,5%
};
