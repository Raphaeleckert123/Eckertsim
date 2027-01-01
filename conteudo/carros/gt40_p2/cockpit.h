// Cockpit do gt40_p2: descritor do carro (conteudo). Layout generico da engine, identidade daqui.
#pragma once
#include "../../cockpit.h"
inline const Cockpit &cockpit_gt40_p2() { static const Cockpit c{"gt40_p2", 2, {.95f,.12f,.10f}, true,true,false, 10, 0.30f, 1}; return c; }
