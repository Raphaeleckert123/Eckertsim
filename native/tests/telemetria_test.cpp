// Telemetria MoTeC: exporta .ld/.ldx e le de volta conferindo cabecalho,
// canais, amostras e beacons (formato que o MoTeC i2 abre).
#include "../../engine/src/jogo/telemetria.h"
#include <cassert>
#include <cmath>
#include <cstdio>
int main() {
    Telemetria t; t.pista = "Taruma"; t.carro = "MC40"; t.sessao = "Treino";
    t.define({{"Ground Speed", "Speed", "km/h", {}}, {"Throttle Pedal", "ThrPed", "%", {}},
              {"Throttle Applied", "ThrApp", "%", {}}, {"ABS Cut", "ABSCut", "%", {}}}, 50);
    t.comeca(0);
    for (int i = 0; i < 500; i++) { float v[4] = {i * .2f, 100, 80, 20}; t.amostra(i / 50., v, 4); }
    t.beacons = {4.0, 8.0};
    assert(t.exporta("/tmp/tele_teste", "29/12/2026", "23:16:00"));
    FILE *f = std::fopen("/tmp/tele_teste.ld", "rb"); assert(f);
    std::fseek(f, 0, SEEK_END); const long tam = std::ftell(f); std::fseek(f, 0, SEEK_SET);
    std::vector<uint8_t> b(tam); assert(std::fread(b.data(), 1, tam, f) == (size_t)tam); std::fclose(f);
    auto u32 = [&](size_t o) { uint32_t v; std::memcpy(&v, &b[o], 4); return v; };
    assert(u32(0) == 0x40);                       // marcador LD
    assert(u32(86) == 4);                         // 4 canais
    const uint32_t meta = u32(8), dados = u32(12);
    assert(meta == 1762 + 1154 && dados == meta + 4 * 124);
    assert(tam == (long)(dados + 4 * 500 * 4));
    assert(std::string((char *)&b[meta + 32]) == "Ground Speed");
    assert(u32(meta + 12) == 500);                // amostras do canal 0
    float ultimo; std::memcpy(&ultimo, &b[dados + 499 * 4], 4);
    assert(std::fabs(ultimo - 99.8f) < .01f);
    FILE *x = std::fopen("/tmp/tele_teste.ldx", "r"); assert(x);
    char txt[4096] = {}; std::fread(txt, 1, sizeof txt - 1, x); std::fclose(x);
    assert(std::string(txt).find("Time=\"4000000.000000\"") != std::string::npos);
    std::printf("TELEMETRIA_MOTEC_OK canais=4 amostras=500 bytes=%ld\n", tam);
    return 0;
}
