// Cockpit do MC40: painel FT do carro. Boneco ainda generico fixo (piloto=0, Raphael 2026-12-28:
// "defasado com o boneco fixo generico") — engine esconde o boneco nas vistas de dentro ate o
// modelo ganhar bracos animados (manga/ante/punho/luva, como o MRX da beta). Falta modelo 3D.
#pragma once
#include "../../cockpit.h"
inline const Cockpit &cockpit_mc40() { static const Cockpit c{"mc40", 1, {1,.42f,.05f}, false,false,false, 12, 0.f, 0}; return c; }
