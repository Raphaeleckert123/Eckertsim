// Netcode de disputa: interpolacao com buffer de jitter, extrapolacao curta com
// decaimento, contato permissivo para carro remoto e escala (interesse por
// distancia, equipe com troca de piloto, espectador). Conceitos publicos de
// snapshot interpolation / dead reckoning; nenhum codigo de outro jogo.
// Valores marcados (E) sao estimativas a validar entre casas.
#pragma once
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <vector>
#include "../base/vec.h"

namespace rede::net {

// ---- Buffer de interpolacao -------------------------------------------------
// O carro remoto e desenhado/simulado um pouco no passado, entre dois pacotes
// conhecidos (Hermite com velocidade), em vez de extrapolado do ultimo pacote
// ate o presente. O atraso se adapta ao jitter medido: rede limpa = atraso
// curto (disputa justa), rede suja = atraso maior (sem tremida nem catapulta).
struct AtrasoInterp {
    double atraso = .07;        // s (E): ~2 pacotes a 30 Hz
    double jitter = 0;          // desvio medio do intervalo entre pacotes
    double ultimo = -1;
    void pacote(double t) {
        if (ultimo >= 0) {
            const double dt = t - ultimo;
            if (dt > .005 && dt < .5) {
                jitter += (std::fabs(dt - 1. / 30) - jitter) * .08;
                const double quer = std::clamp(2. / 30 + 2.5 * jitter, .045, .16);
                atraso += (quer - atraso) * .05;   // muda devagar: atraso que respira vira tremida
            }
        }
        ultimo = t;
    }
};

// Hermite cubica entre dois snapshots com velocidade: sem salto de velocidade
// na fronteira do pacote (o defeito classico da interpolacao linear).
inline V3 hermite(const V3 &p0, const V3 &v0, const V3 &p1, const V3 &v1, double t0, double t1, double t) {
    const double h = std::max(1e-4, t1 - t0), u = std::clamp((t - t0) / h, 0., 1.);
    const double u2 = u * u, u3 = u2 * u;
    return p0 * (2 * u3 - 3 * u2 + 1) + v0 * (h * (u3 - 2 * u2 + u)) +
           p1 * (-2 * u3 + 3 * u2) + v1 * (h * (u3 - u2));
}

// Extrapolacao alem do ultimo pacote: curta e com decaimento. Aceleracao
// estimada entra amortecida; depois do teto o carro "congela" suave em vez de
// atravessar o outro e voltar de catapulta quando o pacote chega.
inline V3 extrapola(const V3 &p, const V3 &v, const V3 &a, double dt) {
    const double h = std::clamp(dt, 0., .25);                    // teto 250 ms (E)
    const double freio = 1 - std::exp(-h / .18);                 // velocidade efetiva decai
    return p + v * (h * (0.55 + 0.45 * freio)) + a * (.5 * h * h * .6);
}

// ---- Contato permissivo -----------------------------------------------------
// Porta a porta estilo AMS1/rF2/LMU: toque lateral leve encosta e empurra,
// nao lanca. Para carro remoto (posicao estimada) vale folga de penetracao,
// teto de forca menor e amortecimento maior: o erro de rede nao vira impulso.
struct ContatoRemoto {
    double folga_lat = .035, folga_long = .02;   // m de penetracao ignorados (E)
    double teto_lat = 22000, teto_long = 42000;  // N (E); local-local usa 60000
    double rigidez = .45;                        // fracao da mola local (E)
    double amortecimento = 1.8;                  // x o amortecedor local (E)
    double atrito = .10;                         // encostado desliza, nao agarra
    double sobe_roda = .25;                      // fracao da subida roda-com-roda
};
inline double forca_contato(double penetracao, double vn, bool lateral, bool remoto,
                            const ContatoRemoto &c = {}) {
    if (!remoto) return std::clamp((lateral ? 1.2e5 : 2.5e5) * penetracao - 9e3 * vn, 0., 6e4);
    const double pen = penetracao - (lateral ? c.folga_lat : c.folga_long);
    if (pen <= 0) return 0;   // dentro da folga: encostou no desenho, nao no carro
    const double k = (lateral ? 1.2e5 : 2.5e5) * c.rigidez;
    return std::clamp(k * pen - 9e3 * c.amortecimento * vn, 0.,
                      lateral ? c.teto_lat : c.teto_long);
}

// ---- Escala: interesse por distancia ---------------------------------------
// 100 carros nao cabem a 30 Hz para todo mundo: perto anda a 30 Hz, longe
// cai de taxa e o pacote encolhe. Espectador recebe o grid inteiro em taxa
// menor (relay), sem custar o mesmo que piloto.
enum class Faixa { Perto, Medio, Longe, Fora };
inline Faixa faixa(double dist_m) {
    return dist_m < 180 ? Faixa::Perto : dist_m < 600 ? Faixa::Medio
           : dist_m < 1800 ? Faixa::Longe : Faixa::Fora;
}
inline double taxa_hz(Faixa f, bool espectador) {
    if (espectador) return f == Faixa::Perto ? 15 : f == Faixa::Medio ? 8 : 4;
    return f == Faixa::Perto ? 30 : f == Faixa::Medio ? 12 : f == Faixa::Longe ? 5 : 2;
}
// Banda de saida estimada do servidor (Mbit/s), pacote de 31 B/carro +
// cabecalho/UDP ~58 B por pacote de ate 34 carros, prova/clima inclusos (E).
inline double banda_servidor_mbps(int carros, int pilotos, int espectadores,
                                  double fracao_perto = .18, double fracao_medio = .32) {
    auto por_cliente = [&](bool esp) {
        const double perto = carros * fracao_perto, medio = carros * fracao_medio;
        const double longe = std::max(0., carros - perto - medio);
        const double bytes_s = 31 * (perto * taxa_hz(Faixa::Perto, esp) +
                                     medio * taxa_hz(Faixa::Medio, esp) +
                                     longe * taxa_hz(Faixa::Longe, esp));
        const double pacotes_s = bytes_s / 1000 + 12;   // prova 10 Hz + clima/piso
        return (bytes_s + pacotes_s * 58) * 8 / 1e6;
    };
    return pilotos * por_cliente(false) + espectadores * por_cliente(true);
}

// ---- Equipe: ate 5 pilotos por carro ---------------------------------------
struct Equipe {
    static constexpr int MAX_PILOTOS = 5;
    int carro = -1;                 // lugar no grid
    uint64_t pilotos[MAX_PILOTOS] = {};
    int n = 0, ao_volante = -1;     // indice em pilotos, -1 = robo/ninguem
    double tempo_volante[MAX_PILOTOS] = {};
    bool entra(uint64_t id) {
        if (n >= MAX_PILOTOS) return false;
        for (int i = 0; i < n; i++) if (pilotos[i] == id) return true;
        pilotos[n++] = id; return true;
    }
    // Troca so com o carro parado no box (regra de endurance); quem entra
    // precisa ser da equipe. Devolve false sem mudar nada se nao pode.
    bool troca(int quem, bool parado_no_box) {
        if (!parado_no_box || quem < 0 || quem >= n || quem == ao_volante) return false;
        ao_volante = quem; return true;
    }
    bool pode_dirigir(uint64_t id) const {
        return ao_volante >= 0 && ao_volante < n && pilotos[ao_volante] == id;
    }
    int indice(uint64_t id) const { for (int i = 0; i < n; i++) if (pilotos[i] == id) return i; return -1; }
    bool na_equipe(uint64_t id) const { return indice(id) >= 0; }
    bool troca_por_id(uint64_t id, bool parado_no_box) { const int i = indice(id); return i >= 0 && troca(i, parado_no_box); }
};

} // namespace rede::net
