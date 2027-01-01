// Som do Techspeed: o mesmo AP 1.6 da Formula 1.6, com 4 em 1 e cano longo de uma saida (E): mais oco que o Minelli.
#pragma once
#include "perfil.h"
inline const SomMotor &som_techspeed() { static const SomMotor p{"Techspeed VW AP 1.6", false, .90, 1.15, .85, .60, 1.05, .72, 0, 0, .008, 0, 1.5}; return p; }
