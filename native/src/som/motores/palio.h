// Som do Palio de rua: Fiat Fire 1.0 8V original, com catalisador e dois abafadores, cabine fechada, caixa de engrenagens helicoidais que quase nao canta.
#pragma once
#include "perfil.h"
inline const SomMotor &som_palio() { static const SomMotor p{"Palio Fire 1.0 8V", false, 1.20, .85, .70, .35, .15, .35, 0, 0, .002, .45, .8}; return p; }
