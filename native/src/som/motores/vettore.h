// Som do vettore: arquivo do carro, padrao MC40 (onboard real/similar, sujeira e parte,
// carro na frente dos efeitos, troca audivel). Audio de terceiros nao entra no repo.
// sem onboard do carro; similar Caterham Duratec 2.0 onboard (instagram.com/reel/DbiIJuACiyw): admissao crua, estalo ao tirar o pe, sem assobio. (E) H manual, pancada menor que sequencial
// Diferenciacao 2026-12-29: mesmo Duratec do MRX, instalacao oposta — cockpit fechado
// abafa, preparacao P4 mais mansa, H manual sem whine forte. Diferenciar do MRX por
// abafamento+caixa, nao por timbre de bloco: 1.08/.88/1.12/.95/1.0/.85 -> 1.05/.90/1.05/.85/.90/.80 (E).
#pragma once
#include "perfil.h"
inline const SomMotor &som_vettore() { static const SomMotor p{"Vettore Duratec 2.0", false, 1.05, .90, 1.05, .85, .90, .80, 0, 0, .012, .65, .8}; return p; }
