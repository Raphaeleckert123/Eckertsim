// Cockpit do vettore: descritor do carro (conteudo). Layout generico da engine, identidade daqui.
#pragma once
#include "../../cockpit.h"
inline const Cockpit &cockpit_vettore() { static const Cockpit c{"vettore", 3, {.9f,.9f,.9f}, false,false,false, 6, 0.15f, 1}; return c; }
