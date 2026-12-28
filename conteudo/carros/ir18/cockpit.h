// Cockpit do ir18: descritor do carro (conteudo). Layout generico da engine, identidade daqui.
#pragma once
#include "../../cockpit.h"
inline const Cockpit &cockpit_ir18() { static const Cockpit c{"ir18", 0, {.35f,.85f,1}, false,false,true, 10, 0.f, 1}; return c; }
