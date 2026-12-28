// Cockpit do vettore_hayabusa: descritor do carro (conteudo). Layout generico da engine, identidade daqui.
#pragma once
#include "../../cockpit.h"
inline const Cockpit &cockpit_vettore_hayabusa() { static const Cockpit c{"vettore_hayabusa", 2, {1,.85f,.1f}, false,false,false, 8, 0.15f, 1}; return c; }
