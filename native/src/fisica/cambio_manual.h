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
inline double cambio_tempo_troca(bool subindo) { return subindo ? .26 : .30; }   // s, mao na alavanca em H (E)
// O pe esquerdo de quem nao tem pedal: robos, piloto automatico e jogador com cambio
// automatico, controle ou teclado. Abre na troca, casa o giro na reducao e patina na saida.
struct PeEsquerdo {
    double t = 0; bool reduz = false;
    void passo(bool sobe, bool desce, int marcha, double v, double dt, double &embreagem, double &acelerador) {
        if (sobe || desce) { t = .38; reduz = desce; }
        if (t > 0) { t -= dt; embreagem = 1; acelerador = reduz ? std::max(acelerador, .55) : std::min(acelerador, .15); }
        else if (marcha == 1 && v < 8) embreagem = std::max(embreagem, std::clamp(1 - v / 8, 0., .85) * (acelerador > .05 ? .55 : 1));
    }
};
// Dano de uma raspada forcada, conforme a carga no cambio (0..1). (E)
inline double cambio_dano_erro(double carga) { return .03 + .10 * std::clamp(carga, 0., 1.); }
