// Som do vettore: arquivo do carro, padrao MC40 (onboard real/similar, sujeira e parte,
// carro na frente dos efeitos, troca audivel). Audio de terceiros nao entra no repo.
// sem onboard do carro; similar Caterham Duratec 2.0 onboard (instagram.com/reel/DbiIJuACiyw): admissao crua, estalo ao tirar o pe, sem assobio. (E) H manual, pancada menor que sequencial
#pragma once
#include "perfil.h"
inline const SomMotor &som_vettore() { static const SomMotor p{"Vettore Duratec 2.0", false, 1.08, .88, 1.12, .95, 1.0, .85}; return p; }
