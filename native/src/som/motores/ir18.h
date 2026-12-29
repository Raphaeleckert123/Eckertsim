// Som do ir18: arquivo do carro, padrao MC40 (onboard real/similar, sujeira e parte,
// carro na frente dos efeitos, troca audivel). Audio de terceiros nao entra no repo.
// medido em onboard real (timbre.h): identidade, nao mexer sem medir de novo
#pragma once
#include "perfil.h"
inline const SomMotor &som_ir18() { static const SomMotor p{"IR18 V6 biturbo", true, 1, 1, 1, 1, 1, 1}; return p; }
