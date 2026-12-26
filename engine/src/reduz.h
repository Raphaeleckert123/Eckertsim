// Reduz malha pelo erro da superficie: tira ponto por ponto enquanto a forma, o brilho e a pintura ficam dentro da tolerancia.
#pragma once
#include "glb.h"
struct Tolerancia { float erro, giro = 9, uv = 9; };      // erro: metros; giro: desvio da normal, em radianos; uv: desvio da pintura, em fracao da imagem
Parte reduz(const Parte &p, const Tolerancia &t);         // so usa pontos que ja existiam: nenhum ponto e inventado
void ordena(Parte &p);                                   // poe os triangulos na ordem que reaproveita pontos ja calculados na placa
