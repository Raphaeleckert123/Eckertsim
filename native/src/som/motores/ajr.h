// Som do ajr no 46: V8 Chevrolet LS3 6.2 aspirado, virabrequim em cruz (Nivelando, "AJR"). Mesma sintese de ordens do Sigma V8 (sem gravacao de ninguem);
// escape lateral curto e restritor de 44 mm: um pouco mais agudo e com mais estalo. Tudo (E), a validar de ouvido.
#pragma once
#include "perfil.h"
inline const SomMotor &som_ajr() { static const SomMotor p{"AJR V8 LS3 6.2", false, .86, 1.24, .95, .42, 1.25, 1.10, 0, 0, .060, 0, 1.3}; return p; }
