// Som do MRX com Audi 1.8 20V turbo. Ate 01/01/2027 usava o do Sigma. Turbina menor que a do Sigma, cano reto curto e cockpit aberto: mais aspero e mais claro, com espirro curto e seco.
#pragma once
#include "perfil.h"
inline const SomMotor &som_mrx_turbo() { static const SomMotor p{"MRX Audi 1.8 turbo", true, 1.05, 1.0, 1.0, .75, 1.35, 1.10, 0, 0, .030, 0, 1.3, .75, 1.35, .60, 38}; return p; }
