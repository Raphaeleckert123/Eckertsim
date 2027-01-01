// Som do minelli_m3: VW AP 1.6 a alcool, injetado, comando 049G, escape 4 em 2 em 1 de inox (o 2 em 1 duplo e da Minelli Racing).
// Sem onboard medido: tudo (E). Mesma familia do AP 2.0 do Spyder, com cano mais curto, menos grave e mais brilho por ser aberto e girar mais solto.
#pragma once
#include "perfil.h"
inline const SomMotor &som_minelli() { static const SomMotor p{"Minelli VW AP 1.6", false, .96, 1.08, .92, .85, 1.30, .72, 0, 0, .012, 0, 1.6}; return p; }
