// Som do mr18: Audi 20V turbo com Hewland sequencial (Nivelando, "Metalmoro MR18"). Sem onboard medido: parte do mesmo gerador do Sigma,
// menos abafado (cabine de tubo com motor nas costas) e com mais pancada de troca. Tudo (E).
// Apito: o Raphael descreve a onboard do GT40 P2 (mesmo conjunto Audi 20V turbo) como turbina apitando alto e disse que vale para o MR18 (01/01/2027).
#pragma once
#include "perfil.h"
inline const SomMotor &som_mr18() { static const SomMotor p{"MR18 Audi 20V turbo", true, .93, 1.15, .82, .66, 1.0, 1.15, .75, 1.0}; return p; }
