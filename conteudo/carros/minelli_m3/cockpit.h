// Cockpit do minelli_m3: descritor do carro (conteudo). Layout generico da engine, identidade daqui.
#pragma once
#include "../../cockpit.h"
inline const Cockpit &cockpit_minelli_m3() { static const Cockpit c{"minelli_m3", 2, {1,.16f,.1f}, false,false,false, 6, 0.f, 1}; return c; }
