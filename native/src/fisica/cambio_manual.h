// ===== cambio_manual.h -- cambio manual em H, embreagem de pedal e pe esquerdo =====
// O que simula: o acoplamento da embreagem pelo pedal, quando a alavanca aceita
// engatar sem embreagem, o tempo da troca, o dano de raspada forcada e o "pe
// esquerdo" automatico de quem nao tem pedal (robos, piloto automatico, teclado).
// Entradas: pedal/ponto/faixa/acelerador (0..1; ponto e faixa vem da ficha,
// emb_ponto/emb_faixa); thr (0..1); dif_giro = diferenca de giro normalizada
// pelo giro maximo (fracao); marcha (inteiro, 0 neutro); v (m/s); dt (s).
// Saidas: acoplamento 0 (aberta) a 1 (fechada); pode_engatar (sim/nao); tempo
// de troca (s); dano da raspada (fracao, 1 = cambio quebrado); embreagem e
// acelerador ajustados por referencia (0..1).
// Parametros/constantes (E): pedal acima de 0,62 conta como embreagem aberta;
// subida sem embreagem pede thr < 0,18 e dif_giro < 0,18; reducao pede giro
// casado, dif_giro < 0,06; tempos 0,26 s subindo e 0,30 s reduzindo; pe
// esquerdo abre por 0,38 s e patina na saida abaixo de 8 m/s.
// Nominal neutro: carro sequencial (c.cambio = 0) nao usa nada daqui; no manual,
// pedal no fundo desacopla e pedal solto acopla cheio, sem meio-termo fora da
// faixa do ponto.
// Onde mexer: ponto/faixa/capacidade por carro, na ficha (emb_*); limiares e
// tempos gerais, nas constantes daqui.
// Teto/limite: acoplamento travado em 0..1 com curva suave; dano por raspada
// entre 0,03 e 0,13 conforme a carga; quem acumula e quebra e o car.cpp.
// Cambio manual em H com embreagem de pedal (Vettore Duratec e Spyder, pedido do
// Raphael 2026-12-28). O pedal tem ponto de acoplamento: acima dele a embreagem
// esta aberta, abaixo fecha progressivo na faixa do ponto. Engatar sem abrir a
// embreagem so vai com carga tirada (subida) ou giro casado (reducao, heel-and-toe);
// forcando, a alavanca recusa, raspa e acumula dano. Tempos e limiares sao (E).
#pragma once
#include <algorithm>
#include <cmath>
// pedal: 0 solto, 1 fundo. Devolve 0 (aberta) a 1 (fechada), suave na faixa do ponto.
inline double embreagem_acoplamento(double pedal, double ponto, double faixa) {
    const double x = std::clamp((ponto + faixa - pedal) / (2 * faixa), 0., 1.);
    return x * x * (3 - 2 * x);
}
// dif_giro: |giro alvo - giro atual| / giro maximo. thr: acelerador 0..1.
inline bool cambio_pode_engatar(double pedal, double thr, bool subindo, double dif_giro) {
    if (pedal > .62) return true;                    // embreagem aberta (E)
    if (subindo) return thr < .18 && dif_giro < .18; // tirou a carga: entra sem embreagem (E)
    return dif_giro < .06;                           // reducao so com giro casado no heel-and-toe (E)
}
inline bool cambio_sai(double pedal, double thr) { return pedal > .62 || thr < .18; }      // sair da marcha: embreagem aberta ou sem carga (E)
inline double cambio_tempo_troca(bool subindo) { return subindo ? .26 : .30; }   // s, mao na alavanca em H (E)
// O pe esquerdo de quem nao tem pedal: robos, piloto automatico e jogador com cambio
// automatico, controle ou teclado. Abre na troca, casa o giro na reducao e patina na saida.
struct PeEsquerdo {
    double t = 0; bool reduz = false; int alvo = 0;      // alvo: marcha pedida
    bool pisa = true, blip = true, lift = true;          // ajudas do jogador: embreagem automatica, autoblip (casa o giro na reducao) e autolift (tira a carga na subida)
    void passo(bool sobe, bool desce, int marcha, double v, double dt, double &embreagem, double &acelerador, double giro = 0, double giro_alvo = 0) {
        if ((sobe || desce) && !(alvo > 0 && marcha == 0 && t > -.6)) { t = .38; reduz = desce; alvo = marcha + (desce ? -1 : 1); }
        const bool solta = marcha == 0 && alvo > 0;      // alavanca em neutro, entre uma marcha e outra
        if (t > 0 || (solta && t > -.6)) {
            t -= dt; if (pisa) embreagem = 1; const bool aberta = solta || embreagem > .62;
            if (reduz && blip) acelerador = !aberta ? (marcha == alvo ? acelerador : 0.) : giro_alvo > 0 ? (giro < giro_alvo * .98 ? 1. : giro > giro_alvo * 1.03 ? 0. : std::min(acelerador, .3)) : std::max(acelerador, .55);      // engrenado alivia para a marcha sair; solto, sobe o giro
            else if (!reduz && lift && (aberta || marcha != alvo)) acelerador = solta && giro > giro_alvo ? 0. : std::min(acelerador, .15);      // ja entrou a marcha: devolve o pe na hora
        }
        else if (pisa && marcha == 1 && v < 8) embreagem = std::max(embreagem, std::clamp(1 - v / 8, 0., .85) * (acelerador > .05 ? .55 : 1));
    }
};
// Dano de uma raspada forcada, conforme a carga no cambio (0..1). (E)
inline double cambio_dano_erro(double carga) { return .03 + .10 * std::clamp(carga, 0., 1.); }
