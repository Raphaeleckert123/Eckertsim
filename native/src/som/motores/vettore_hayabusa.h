// Som do vettore_hayabusa: arquivo do carro, padrao MC40 (onboard real/similar, sujeira e parte,
// carro na frente dos efeitos, troca audivel). Audio de terceiros nao entra no repo.
// similar Radical SR3 XXR onboard Suzuka (instagram.com/reel/DY6c9PLysf2): rosnado agudo, troca sequencial com pancada, giro de moto. (E)
#pragma once
#include "perfil.h"
inline const SomMotor &som_vettore_hayabusa() { static const SomMotor p{"Vettore Hayabusa", false, 1.5, .6, 1.4, 1.55, .55, 1.3}; return p; }
