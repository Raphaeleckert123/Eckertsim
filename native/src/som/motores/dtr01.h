// Som do DTR-01 no 110: Honda K20 turbo (motor publicado, docs/dtr01.md). Sem onboard medida: tudo (E). O mesmo motor do MC40, outra montagem: dois canos curtos atras, turbina maior e cabine fechada; agudo de quatro cilindros 16V por cima, espirro seco.
#pragma once
#include "perfil.h"
inline const SomMotor &som_dtr01() { static const SomMotor p{"DTR-01 Honda K20 turbo", true, 1.10, .95, 1.10, 1.05, .90, 1.10, 0, 0, .036, .35, .75, 1.30, 1.25, .75, 31}; return p; }
