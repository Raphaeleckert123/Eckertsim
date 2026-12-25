// Compressao de textura para a placa: BC1 (cor, 8 vezes menor) e BC5 (relevo em x e y, 4 vezes menor).
#pragma once
#include "gpu.h"
enum class Bloco { COR, RELEVO, FOLHA };                 // BC1; BC5; BC3 (cor com recorte)
std::vector<uint8_t> comprime(const Imagem &i, Bloco tipo);
