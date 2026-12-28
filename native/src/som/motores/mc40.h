// Som do mc40: arquivo do carro, padrao MC40 (onboard real/similar, sujeira e parte,
// carro na frente dos efeitos, troca audivel). Audio de terceiros nao entra no repo.
// medido em onboard real (som/motores/k20.h): identidade, o padrao dos outros
#pragma once
#include "perfil.h"
inline const SomMotor &som_mc40() { static const SomMotor p{"MC40 K20 turbo", true, 1, 1, 1, 1, 1, 1}; return p; }
