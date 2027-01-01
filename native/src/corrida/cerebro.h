#pragma once
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <iterator>
#include <vector>
#include "cerebro_dados.h"
// Rede neural da disputa. Aprende so offline (tools/ensina_disputa.py): olha a situacao e uma manobra possivel e diz quanto costuma render nos segundos seguintes. Na corrida os pesos nunca mudam.
// Rede 0: escolha de linha (ataque, X, lado a lado, largada). Rede 1: defesa (quanto fechar por dentro antes da freada). Rede 2: transito (passar carro de classe mais lenta ou retardatario, que segura a linha dele). Rede 3: largada, os primeiros 20 s.
struct Cerebro {
    static constexpr int NX = 36, H1 = 32, H2 = 16, NW = (NX + 1) * H1 + (H1 + 1) * H2 + H2 + 1;
    struct Amostra { int i, rede; double t; float x[NX]; };
    static inline std::vector<float> w[2][4] = {{std::vector<float>(std::begin(CEREBRO_0), std::end(CEREBRO_0)), std::vector<float>(std::begin(CEREBRO_1), std::end(CEREBRO_1)), {}, std::vector<float>(std::begin(CEREBRO_3), std::end(CEREBRO_3))}, {std::vector<float>(std::begin(CEREBRO_0), std::end(CEREBRO_0)), std::vector<float>(std::begin(CEREBRO_1), std::end(CEREBRO_1)), {}, std::vector<float>(std::begin(CEREBRO_3), std::end(CEREBRO_3))}}; static inline double k[2][4] = {{7.082, 3.97, 0, 3.106}, {}}, ruido[4] = {}; static inline int dois = -1; static inline std::vector<Amostra> *grava = nullptr;      // k: quanto a opiniao dela pesa; ruido: so no treino, para experimentar manobra diferente
    static inline bool rua = false;      // pista de rua: o treino foi nos autodromos, e em St. Pete a IA treinada bateu mais (6 x 1 em 5 corridas); ali valem os numeros de antes, sem rede
    static int banco(int i) { return dois < 0 ? rua : (i ^ dois) & 1; }      // no duelo, metade do grid corre com um cerebro e metade com o outro
    static bool ativa(int r, int i) { const int b = banco(i); return (k[b][r] > 0 && (int)w[b][r].size() == NW) || ruido[r] > 0 || grava; }
    static float s_(float z) { return z / (1 + std::fabs(z)); }
    static double vale(int r, const float *x, int i_) { const int bc = banco(i_);
        if ((int)w[bc][r].size() != NW || k[bc][r] <= 0) return 0; const float *p = w[bc][r].data(); float a[H1], b[H2]; for (int i = 0; i < H1; i++, p += NX + 1) { float z = p[NX]; for (int j = 0; j < NX; j++) z += p[j] * x[j]; a[i] = s_(z); }
        for (int i = 0; i < H2; i++, p += H1 + 1) { float z = p[H1]; for (int j = 0; j < H1; j++) z += p[j] * a[j]; b[i] = s_(z); } float z = p[H2]; for (int j = 0; j < H2; j++) z += p[j] * b[j]; return std::clamp(k[bc][r] * z, -12., 12.);
    }
    static double tenta(int r, uint64_t a, uint64_t b, uint64_t c) { if (ruido[r] <= 0) return 0; uint64_t z = a * 0x9E3779B97F4A7C15ull ^ b * 0xC2B2AE3D27D4EB4Full ^ c * 0x165667B19E3779F9ull; double q = 0; for (int i = 0; i < 4; i++) { z ^= z >> 33; z *= 0xFF51AFD7ED558CCDull; z ^= z >> 33; q += (z >> 12) / 4503599627370496. - .5; } return ruido[r] * q * 1.73; }
};
