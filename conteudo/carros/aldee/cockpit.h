// Cockpit do aldee: descritor do carro (conteudo). Layout generico da engine, identidade daqui.
#pragma once
#include "../../cockpit.h"
inline const Cockpit &cockpit_aldee() { static const Cockpit c{"aldee118", 2, {.15f,.9f,.35f}, false,false,false, 8, 0.1f, 1}; return c; }
