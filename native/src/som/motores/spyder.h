// Som do spyder: arquivo do carro, padrao MC40 (onboard real/similar, sujeira e parte,
// carro na frente dos efeitos, troca audivel). Audio de terceiros nao entra no repo.
// o proprio carro, shakedown Taruma (instagram.com/p/Da3pe4GEdCd): AP aspero e grave. (E) pouco brilho, estala; H de 5
// Diferenciacao 2026-12-29: o mais grave e rouco do grid. Fundamental 233 Hz a 7.000,
// corpo em 233/467/700 Hz, harmonicos caindo rapido, admissao Weber presente, estalo
// irregular so em alivio/reducao, teto 6.500-7.000 (parece fazer forca, nao girar
// livre). Escalares: .88/1.2/.82/.65/1.2/.75 -> .82/1.35/.65/.45/1.35/.70 (E).
#pragma once
#include "perfil.h"
inline const SomMotor &som_spyder() { static const SomMotor p{"Spyder VW AP 2.0", false, .82, 1.35, .65, .45, 1.35, .70, 0, 0, .010, 0, 2.2}; return p; }
