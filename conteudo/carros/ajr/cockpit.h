// Cockpit do ajr: descritor do carro (conteudo). Layout generico da engine, identidade daqui.
#pragma once
#include "../../cockpit.h"
inline const Cockpit &cockpit_ajr() { static const Cockpit c{"ajr", 2, {1.f,.45f,.05f}, true,true,false, 10, 0.35f, 1}; return c; }
