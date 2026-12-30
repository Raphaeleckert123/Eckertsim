// Cockpit do sigma V8 (no 121): o do sigma, sem os dados de turbo. Descritor do carro (conteudo).
#pragma once
#include "../../cockpit.h"
inline const Cockpit &cockpit_sigma_v8() { static const Cockpit c{"sigma_v8", 2, {.2f,.6f,1}, true,true,false, 10, 0.35f, 1}; return c; }
