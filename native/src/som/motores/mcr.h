// Som do MCR no 71: VW 1.8 8V turbo (motor publicado em curvados.com.br, 2026). Sem onboard medida: tudo (E). Turbina pequena num oito valvulas que respira pouco: cheio embaixo, rouco no meio, espirro longo e grosso; cockpit aberto.
#pragma once
#include "perfil.h"
inline const SomMotor &som_mcr() { static const SomMotor p{"MCR VW 1.8 8V turbo", true, .90, 1.20, .85, .50, 1.10, 1.05, 0, 0, .026, 0, 1.45, 1.05, 1.45, 1.10, 23}; return p; }
