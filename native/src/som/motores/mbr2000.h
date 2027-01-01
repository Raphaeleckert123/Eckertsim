// Som da MBR2000: Toyota 3ZR-FE 2.0, cabine fechada, cambio VW em H.
#pragma once
#include "perfil.h"
inline const SomMotor &som_mbr2000() { static const SomMotor p{"MBR2000 Toyota 2.0", false, .90, 1.25, .75, .35, .45, .65, 0, 0, .006, .60, .7}; return p; }
