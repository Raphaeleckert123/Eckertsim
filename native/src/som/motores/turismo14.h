// Som da Turismo 1.4: Chevrolet 1.4 8V, cabine fechada, cambio em H.
#pragma once
#include "perfil.h"
inline const SomMotor &som_turismo14() { static const SomMotor p{"Turismo 1.4 8V", false, 1.15, .75, .95, .55, .70, .65, 0, 0, .010, .35, 1.2}; return p; }
