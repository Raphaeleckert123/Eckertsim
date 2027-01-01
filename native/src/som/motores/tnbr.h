// Som da Turismo Nacional BR: 2.0 16V aberto e Sadev de dentes retos, que canta dentro da cabine.
#pragma once
#include "perfil.h"
inline const SomMotor &som_tnbr() { static const SomMotor p{"TNBR 2.0 16V", false, 1.0, .95, 1.15, .95, 1.10, 1.25, 0, 0, .085, .25, .9}; return p; }
