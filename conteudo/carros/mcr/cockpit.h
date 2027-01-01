// Cockpit do mcr: descritor do carro (conteudo). Layout generico da engine, identidade daqui.
#pragma once
#include "../../cockpit.h"
inline const Cockpit &cockpit_mcr() { static const Cockpit c{"mcr", 2, {.95f,.2f,.15f}, false,true,false, 10, 0.25f, 1}; return c; }
