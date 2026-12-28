// Cockpit do mc40: descritor do carro (conteudo). Layout generico da engine, identidade daqui.
#pragma once
#include "../../cockpit.h"
inline const Cockpit &cockpit_mc40() { static const Cockpit c{"mc40", 1, {1,.42f,.05f}, false,false,false, 12, 0f}; return c; }
