// Som do sigma: arquivo do carro, padrao MC40 (onboard real/similar, sujeira e parte,
// carro na frente dos efeitos, troca audivel). Audio de terceiros nao entra no repo.
// sem onboard limpo do carro; similar Audi 20v turbo de prototipo (instagram.com/reel/DZGmiASp2Y1, turbina enchendo audivel) + ficha P2 Nivelando. (E) sopro/estalo de turbo, grave cheio, Ricardo sequencial presente
#pragma once
#include "perfil.h"
inline const SomMotor &som_sigma() { static const SomMotor p{"Sigma Audi 1.9 turbo", true, .95, 1.1, 1.0, .85, 1.05, 1.0}; return p; }
