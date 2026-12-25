// Compressao de textura para a placa: BC1 (cor, 8 vezes menor) e BC5 (relevo em x e y, 4 vezes menor).
#pragma once
#include "gpu.h"
std::vector<uint8_t> comprime(const Imagem &i, bool cor);
