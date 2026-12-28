// Som do spyder: arquivo do carro, padrao MC40 (onboard real/similar, sujeira e parte,
// carro na frente dos efeitos, troca audivel). Audio de terceiros nao entra no repo.
// o proprio carro, shakedown Taruma (instagram.com/p/Da3pe4GEdCd): AP aspero e grave. (E) pouco brilho, estala; H de 5
#pragma once
#include "perfil.h"
inline const SomMotor &som_spyder() { static const SomMotor p{"Spyder VW AP 2.0", false, .88, 1.2, .82, .65, 1.2, .75}; return p; }
