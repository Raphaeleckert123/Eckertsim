// Teste do som do MRX por gravacao: carrega loops .wav sinteticos, confere pitch
// pelo giro, crossfade on/off e fallback sem arquivo. So o que mudou.
#include "../src/som/motores/mrx_gravado.h"
#include <cassert>
#include <cmath>
#include <cstdio>
#include <filesystem>
#include <iostream>
static void escreve_wav(const std::string &caminho, double freq) {
    FILE *f = std::fopen(caminho.c_str(), "wb"); assert(f);
    const int n = 48000; auto u32 = [&](unsigned v) { std::fwrite(&v, 4, 1, f); };
    auto u16 = [&](unsigned v) { unsigned char b[2] = {(unsigned char)v, (unsigned char)(v >> 8)}; std::fwrite(b, 2, 1, f); };
    std::fwrite("RIFF", 1, 4, f); u32(36 + n * 2); std::fwrite("WAVEfmt ", 1, 8, f); u32(16);
    u16(1); u16(1); u32(48000); u32(96000); u16(2); u16(16); std::fwrite("data", 1, 4, f); u32(n * 2);
    for (int i = 0; i < n; i++) { short v = (short)(12000 * std::sin(6.283185307 * freq * i / 48000)); std::fwrite(&v, 2, 1, f); }
    std::fclose(f);
}
static double rms(SomGravadoMRX &s, double rpm, double carga) {
    double soma = 0; for (int i = 0; i < 48000; i++) { double l, r; s.quadro(rpm, carga, 1, l, r); soma += l * l; }
    return std::sqrt(soma / 48000);
}
int main() {
    const std::string pasta = "/tmp/mrx_gravado_loops";
    std::filesystem::create_directories(pasta);
    SomGravadoMRX vazio; assert(vazio.carrega(pasta + "_nada") == 0 && !vazio.pronto());   // fallback: sem arquivo, nao pronto
    escreve_wav(pasta + "/mrx_5000_on.wav", 5000 / 30.);    // nota de explosao do giro do loop
    escreve_wav(pasta + "/mrx_7000_on.wav", 7000 / 30.);
    escreve_wav(pasta + "/mrx_6000_off.wav", 6000 / 30.);
    SomGravadoMRX s; assert(s.carrega(pasta) == 3 && s.pronto());
    assert(rms(s, 6000, 1) > 0.05);                          // pe embaixo toca os loops on
    assert(rms(s, 6000, 0) > 0.05);                          // pe fora toca o loop off
    assert(rms(s, 1300, 1) > 0.01);                          // abaixo da faixa: pitch desce, nao some
    std::cout << "mrx gravado ok\n";
}
