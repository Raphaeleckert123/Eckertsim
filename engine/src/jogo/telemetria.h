// ===== telemetria.h -- log continuo compativel com MoTeC i2 (.ld + .ldx) =====
// O que faz: grava canais a taxa fixa em memoria (float32) e exporta no
// formato binario .ld que o MoTeC i2 abre direto, com o .ldx ao lado
// carregando os beacons de volta (mesmo nome, mesma pasta). Formato
// reverso documentado publicamente (ldparser): cabecalho de 1762 bytes,
// evento de 1154, metas de canal de 124 bytes em lista ligada, dados
// float32 por canal. Sem custo no quadro: uma amostra e copiar ~130 floats.
// Taxa padrao 50 Hz; 1 h = 180 mil amostras (~99 MB em RAM e em disco).
#pragma once
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <string>
#include <vector>

struct CanalTele { std::string nome, curto, unidade; std::vector<float> d; };

struct Telemetria {
    std::vector<CanalTele> canais;
    std::vector<double> beacons;      // segundos de sessao de cada cruzamento
    int hz = 50; bool gravando = false; double t0 = 0, prox = 0;
    std::string pista, carro, piloto = "Raphael", sessao = "Treino";
    void define(const std::vector<CanalTele> &c, int taxa) { canais = c; hz = taxa; for (auto &x : canais) x.d.reserve(180000); }
    void comeca(double t) { for (auto &x : canais) x.d.clear(); beacons.clear(); t0 = prox = t; gravando = true; }
    bool hora(double t) const { return gravando && t >= prox; }
    void amostra(double t, const float *v, size_t n) {
        if (!gravando || n != canais.size()) return;
        for (size_t i = 0; i < n; i++) canais[i].d.push_back(v[i]);
        prox = t0 + (double)canais[0].d.size() / hz;
    }
    size_t amostras() const { return canais.empty() ? 0 : canais[0].d.size(); }

    static void poe16(std::vector<uint8_t> &b, size_t off, uint16_t v) { std::memcpy(&b[off], &v, 2); }
    static void poe32(std::vector<uint8_t> &b, size_t off, uint32_t v) { std::memcpy(&b[off], &v, 4); }
    static void poe_txt(std::vector<uint8_t> &b, size_t off, size_t cap, const std::string &s) {
        std::memcpy(&b[off], s.data(), std::min(cap - 1, s.size()));
    }
    // Exporta .ld e .ldx (base sem extensao). Devolve false se nao gravou.
    bool exporta(const std::string &base, const std::string &data, const std::string &hora_txt) const {
        const size_t n = amostras(); if (!n || canais.empty()) return false;
        const uint32_t cab = 1762, evento = cab, meta = evento + 1154;
        const uint32_t dados = meta + (uint32_t)canais.size() * 124;
        std::vector<uint8_t> b(dados + (uint32_t)(canais.size() * n * 4), 0);
        poe32(b, 0, 0x40); poe32(b, 8, meta); poe32(b, 12, dados); poe32(b, 36, evento);
        poe16(b, 64, 1); poe16(b, 66, 0x4240); poe16(b, 68, 0xf);
        poe32(b, 70, 0x1f44); poe_txt(b, 74, 8, "ADL"); poe16(b, 82, 420); poe16(b, 84, 0xadb0);
        poe32(b, 86, (uint32_t)canais.size());
        poe_txt(b, 94, 16, data); poe_txt(b, 126, 16, hora_txt);
        poe_txt(b, 158, 64, piloto); poe_txt(b, 222, 64, carro); poe_txt(b, 350, 64, pista);
        poe32(b, 1442, 0xc81a4); poe_txt(b, 1512, 64, "Eckert Motorsport Simulator");
        poe_txt(b, evento, 64, pista); poe_txt(b, evento + 64, 64, sessao);
        poe_txt(b, evento + 128, 1024, "Telemetria do Eckert Motorsport Simulator (0.6.1.2)");
        for (size_t i = 0; i < canais.size(); i++) {
            const size_t m = meta + i * 124;
            poe32(b, m, i ? meta + (uint32_t)(i - 1) * 124 : 0);
            poe32(b, m + 4, i + 1 < canais.size() ? meta + (uint32_t)(i + 1) * 124 : 0);
            poe32(b, m + 8, dados + (uint32_t)(i * n * 4)); poe32(b, m + 12, (uint32_t)n);
            poe16(b, m + 16, (uint16_t)(0x2ee1 + i)); poe16(b, m + 18, 0x07); poe16(b, m + 20, 4);
            poe16(b, m + 22, (uint16_t)hz);
            poe16(b, m + 24, 0); poe16(b, m + 26, 1); poe16(b, m + 28, 1); poe16(b, m + 30, 0);  // shift/mul/scale/dec
            poe_txt(b, m + 32, 32, canais[i].nome); poe_txt(b, m + 64, 8, canais[i].curto); poe_txt(b, m + 72, 12, canais[i].unidade);
            std::memcpy(&b[dados + i * n * 4], canais[i].d.data(), n * 4);
        }
        FILE *f = std::fopen((base + ".ld").c_str(), "wb"); if (!f) return false;
        const bool ok = std::fwrite(b.data(), 1, b.size(), f) == b.size(); std::fclose(f); if (!ok) return false;
        FILE *x = std::fopen((base + ".ldx").c_str(), "w"); if (!x) return false;
        std::fprintf(x, "<?xml version=\"1.0\" encoding=\"utf-8\"?>\n<LDXFile Version=\"1.5\">\n<Layers>\n<Layer>\n<MarkerBlock>\n<MarkerGroup Name=\"Beacons\" Index=\"3\">\n");
        std::fprintf(x, "<Marker Version=\"100\" ClassName=\"BCN\" Name=\"Manual.1\" Flags=\"77\" Time=\"0.000000\"/>\n");
        double melhor = 0; int volta_melhor = 0;
        for (size_t i = 0; i < beacons.size(); i++) {
            std::fprintf(x, "<Marker Version=\"100\" ClassName=\"BCN\" Name=\"Manual.%zu\" Flags=\"77\" Time=\"%.0f.000000\"/>\n", i + 2, beacons[i] * 1e6);
            const double volta = beacons[i] - (i ? beacons[i - 1] : 0);
            if (i && volta > 5 && (!melhor || volta < melhor)) { melhor = volta; volta_melhor = (int)i; }
        }
        std::fprintf(x, "</MarkerGroup>\n</MarkerBlock>\n</Layer>\n<Details>\n");
        if (melhor) std::fprintf(x, "<String Id=\"Fastest Time\" Value=\"%d:%06.3f\"/>\n<String Id=\"Fastest Lap\" Value=\"%d\"/>\n",
                                 (int)melhor / 60, melhor - 60 * ((int)melhor / 60), volta_melhor);
        std::fprintf(x, "<String Id=\"Total Laps\" Value=\"%zu\"/>\n</Details>\n</Layers>\n</LDXFile>\n", beacons.size() + 1);
        std::fclose(x); return true;
    }
};
