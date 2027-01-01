// Som do Tubarao IX: Ford Duratec 2.0 16V turbo. Sem onboard medida: gerador do MRX turbo, um pouco mais liso e com a turbina mais presente. Tudo (E), a validar de ouvido.
#pragma once
#include "perfil.h"
inline const SomMotor &som_tubarao9() { static const SomMotor p{"Tubarao IX Duratec turbo", true, 1.0, 1.08, .95, .72, 1.25, 1.10, .35, 0, .030, 0, 1.15, .9, 1.25, .60, 38}; return p; }
