// Cockpit do spyder: descritor do carro (conteudo). Layout generico da engine, identidade daqui.
#pragma once
#include "../../cockpit.h"
inline const Cockpit &cockpit_spyder() { static const Cockpit c{"aldee_spyder", 3, {1,.16f,.1f}, false,false,false, 6, 0.15f, 1}; return c; }
