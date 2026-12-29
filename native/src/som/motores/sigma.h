// Som do sigma: arquivo do carro, padrao MC40 (onboard real/similar, sujeira e parte,
// carro na frente dos efeitos, troca audivel). Audio de terceiros nao entra no repo.
// Sigma Audi 1.9 TURBO (Overboost, transeixo Ricardo 6; Nivelando "Sigma P2 G5").
// Sem onboard limpo do carro; similar Audi 20v turbo de prototipo
// (instagram.com/reel/DZGmiASp2Y1, turbina enchendo audivel). Contraste com o MRX
// Duratec aspirado (2026-12-28): turbina abafa o escape — grave cheio, menos brilho
// e grito, sopro/alivio por cima. (E) ate onboard proprio medido.
#pragma once
#include "perfil.h"
inline const SomMotor &som_sigma() { static const SomMotor p{"Sigma Audi 1.9 turbo", true, .90, 1.18, .82, .70, .95, 1.0}; return p; }
