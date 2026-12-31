// Cockpit do mr18: descritor do carro (conteudo). Layout generico da engine, identidade daqui.
#pragma once
#include "../../cockpit.h"
inline const Cockpit &cockpit_mr18() { static const Cockpit c{"mr18", 2, {.95f,.2f,.15f}, false,true,false, 10, 0.25f, 1}; return c; }
