// Cockpit do tubarao9: descritor do carro (conteudo). Layout generico da engine, identidade daqui.
#pragma once
#include "../../cockpit.h"
inline const Cockpit &cockpit_tubarao9() { static const Cockpit c{"tubarao9", 2, {.95f,.12f,.10f}, false,false,false, 10, 0.25f, 0}; return c; }
