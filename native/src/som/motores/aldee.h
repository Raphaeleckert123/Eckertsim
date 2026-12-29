// Som do aldee: arquivo do carro, padrao MC40 (onboard real/similar, sujeira e parte,
// carro na frente dos efeitos, troca audivel). Audio de terceiros nao entra no repo.
// sem onboard do carro; similar K20 aspirado 9.000 rpm onboard (youtube.com/watch?v=FTbcGRDtAHQ): grito agudo extremo, sem sopro. (E) Hewland sequencial
#pragma once
#include "perfil.h"
inline const SomMotor &som_aldee() { static const SomMotor p{"Aldee K20 aspirado", false, 1.12, .82, 1.25, 1.35, .85, 1.05}; return p; }
