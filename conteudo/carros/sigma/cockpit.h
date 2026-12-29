// Cockpit do sigma: descritor do carro (conteudo). Layout generico da engine, identidade daqui.
#pragma once
#include "../../cockpit.h"
inline const Cockpit &cockpit_sigma() { static const Cockpit c{"sigma", 2, {.2f,.6f,1}, true,true,false, 10, 0.35f, 1}; return c; }
