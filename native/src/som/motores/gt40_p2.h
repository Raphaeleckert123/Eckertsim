// Som do GT40 P2: Audi 20V turbo (2.0) com Hewland TMT. O Raphael descreve a onboard: "AP 2000 com uma turbina insana apitando". Mesmo gerador do MR18,
// com o apito da turbina na frente e a descarga mais escura. Nenhum audio de terceiros entra no jogo. Tudo (E), a validar de ouvido.
#pragma once
#include "perfil.h"
inline const SomMotor &som_gt40_p2() { static const SomMotor p{"GT40 P2 Audi 20V turbo", true, .88, 1.22, .78, .60, 1.15, 1.15, 1.0, 1.0}; return p; }
