// Cockpit do mrx: descritor do carro (conteudo). Layout generico da engine, identidade daqui.
#pragma once
#include "../../cockpit.h"
inline const Cockpit &cockpit_mrx() { static const Cockpit c{"mrx", 2, {1,.16f,.1f}, false,false,false, 8, 0.1f, 1}; return c; }
