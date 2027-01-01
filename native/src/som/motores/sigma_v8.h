// Som do Sigma V8 no 121: V8 Chevrolet 6.8 aspirado, virabrequim em cruz. Sem gravacao de ninguem: as ordens
// (sigma_v8_tab.h) saem da simulacao de gases do proprio jogo (third_party/firing-order), por native/tests/gera_v8.cpp.
// O ronco vem da ordem de explosao 1-8-4-3-6-5-7-2: cada bancada dispara em intervalos desiguais.
// Escalares (E), a validar de ouvido: grave cheio, sem sopro de turbina, estalo ao tirar o pe.
#pragma once
#include "perfil.h"
inline const SomMotor &som_sigma_v8() { static const SomMotor p{"Sigma V8 6.8", false, .80, 1.30, .85, .35, 1.15, 1.05, 0, 0, .030, .15, 1.}; return p; }
