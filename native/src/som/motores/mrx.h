// Som do mrx: arquivo do carro, padrao MC40 (onboard real/similar, sujeira e parte,
// carro na frente dos efeitos, troca audivel). Audio de terceiros nao entra no repo.
// onboard do proprio MRX no Velopark (youtube.com/watch?v=EDVELVaOP1w): cockpit aberto, Duratec cheio, troca sequencial. (E) Hewland presente
#pragma once
#include "perfil.h"
inline const SomMotor &som_mrx() { static const SomMotor p{"MRX Duratec 2.1 P3", false, 1.02, 1.08, 1.08, 1.05, .95, 1.1}; return p; }
