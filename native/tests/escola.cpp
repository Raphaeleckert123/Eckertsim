// Escola dos pilotos da IA. Uso: escola <trk> <carro> <segundos> [saida.txt] [faixa: 0 ideal, 1 esquerda, -1 direita]
#include <chrono>
#include <cstdlib>
#include "race.h"
#include "../src/rede/sala.h"
#include "../src/corrida/aprende.h"
int main(int n, char **a) {
    Track t; std::string e; if (n < 4 || !t.load(a[1], e)) { std::printf("pista? %s\n", e.c_str()); return 1; } const auto *mo = rede::modelo(a[2]); if (!mo) { std::puts("carro?"); return 1; } const CarSpec c = mo->faz();
    if (!t.has_line()) { std::puts("sem linha (oval)"); return 2; } Aprendiz p(t, c, 1, n > 5 ? atoi(a[5]) : 0); const auto t0 = std::chrono::steady_clock::now(); auto ja = [&] { return std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count(); };
    int marca = 1; while (ja() < atof(a[3])) { p.treina(); if (p.voltas == marca) { std::printf("  %s volta %d: %.3f (fora %.2f)\n", a[2], p.voltas, p.tempo, p.boa.fora); marca *= 2; } }
    if (n > 4 && a[4][0] != '-' && p.boa.vale) { p.melhor.volta = p.boa.tempo; if (!p.melhor.grava(a[4], c)) std::puts("nao gravou"); }
    std::printf("%s: %.3f -> %.3f em %d voltas (%d melhoras), %.2f s por volta simulada, vale %d\n", a[2], p.inicial, p.tempo, p.voltas, p.melhoras, ja() / p.voltas, p.boa.vale);
}
