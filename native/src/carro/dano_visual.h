// Dano visual contido, estilo iRacing: deformacao legivel por regiao (bico, laterais, traseira),
// peca torta/solta ja vem do dano fisico (asa/amassado/toe). Sem soft-body: a malha nao tem
// nos de deformacao, entao o shader empurra os vertices para dentro na regiao atingida,
// com teto pequeno para nao virar borracha. Soft-body de verdade e bancada do Claude.
#pragma once
#include <algorithm>
#include <cmath>
namespace dano_visual {
// Empacota 4 regioes 0..1 em 4 bits cada, num float >= 10 para o shader distinguir
// do m[3][3] livre (1) e da temperatura do disco (< 2).
inline float empacota(const double d[4]) { int c = 0; for (int i = 3; i >= 0; i--) c = c * 16 + (int)std::lround(std::clamp(d[i], 0., 1.) * 15); return 10.f + (float)c; }
inline void desempacota(float codigo, double d[4]) { int c = codigo >= 10 ? (int)std::lround(codigo - 10) : 0; for (int i = 0; i < 4; i++) { d[i] = (c % 16) / 15.; c /= 16; } }
// Deslocamento (m) de um vertice local do carro (x lado, y cima, z tras; frente em -z).
inline void desloca(double x, double y, double z, const double d[4], double &dx, double &dy, double &dz) {
    auto suave = [](double a, double b, double v) { double t = std::clamp((v - a) / (b - a), 0., 1.); return t * t * (3 - 2 * t); };
    dx = dy = dz = 0;
    dz += .18 * d[0] * suave(-.8, -1.9, z);                    // bico amassado para tras
    dx += .12 * d[1] * suave(-.35, -.85, x);                   // lateral esquerda para dentro
    dx -= .12 * d[2] * suave(.35, .85, x);                     // lateral direita para dentro
    dz -= .15 * d[3] * suave(.8, 1.9, z);                      // traseira para frente
    dy -= .04 * std::max({d[0], d[1], d[2], d[3]}) * suave(.55, .95, y);   // teto/capo cede um pouco
}
}  // namespace dano_visual
