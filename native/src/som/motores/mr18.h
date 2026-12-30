// Som do mr18: Audi 20V turbo com Hewland sequencial (Nivelando, "Metalmoro MR18"). Sem onboard medido: parte do mesmo gerador do Sigma,
// menos abafado (cabine de tubo com motor nas costas) e com mais pancada de troca. Tudo (E).
#pragma once
#include "perfil.h"
inline const SomMotor &som_mr18() { static const SomMotor p{"MR18 Audi 20V turbo", true, .93, 1.15, .82, .66, 1.0, 1.15}; return p; }
