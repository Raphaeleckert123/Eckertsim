// Registro de conteudo por carro: fisica, som, cockpit, modelo e pintura de cada carro
// num lugar so, como nos simuladores de mercado (iRacing/ACC/rF2: engine x conteudo).
// glb/pintura nullptr = carro ainda nao registrado no menu (falta modelo), nao inventar caminho.
#pragma once
#include <cstring>
#include "ir18/cockpit.h"
#include "mc40/cockpit.h"
#include "sigma/cockpit.h"
#include "sigma_v8/cockpit.h"
#include "vettore/cockpit.h"
#include "vettore_hayabusa/cockpit.h"
#include "spyder/cockpit.h"
#include "aldee/cockpit.h"
#include "mrx/cockpit.h"
#include "minelli_m3/cockpit.h"
#include "techspeed/cockpit.h"
#include "ajr/cockpit.h"
#include "gt40_p2/cockpit.h"
#include "mr18/cockpit.h"
#include "mcr/cockpit.h"
#include "dtr01/cockpit.h"
#include "tubarao9/cockpit.h"
struct CarroConteudo { const char *id, *glb, *ficha, *som, *pintura; const Cockpit *cockpit; };
inline const CarroConteudo *carros_conteudo(int &n) {
    static const CarroConteudo C[] = {
        {"ir18", "ir18_road", "native/src/carros/ir18.h", "SOM_IR18", nullptr, &cockpit_ir18()},
        {"mc40", "mc40", "native/src/carros/mc40.h", "SOM_MC40", nullptr, &cockpit_mc40()},
        {"sigma", "sigma", "native/src/carros/sigma.h", "SOM_SIGMA", nullptr, &cockpit_sigma()},
        {"sigma_v8", "sigma_v8", "native/src/carros/sigma_v8.h", "SOM_SIGMA_V8", nullptr, &cockpit_sigma_v8()},
        {"vettore", "vettore", "native/src/carros/vettore.h", "SOM_VETTORE", nullptr, &cockpit_vettore()},
        {"vettore_hayabusa", "vettore", "native/src/carros/vettore_hayabusa.h", "SOM_VETTORE_HAYABUSA", nullptr, &cockpit_vettore_hayabusa()},
        {"aldee_spyder", "aldee_spyder", "native/src/carros/spyder.h", "SOM_SPYDER", nullptr, &cockpit_spyder()},
        {"aldee118", "aldee118", "native/src/carros/aldee.h", "SOM_ALDEE", nullptr, &cockpit_aldee()},
        {"mrx", "mrx", "native/src/carros/mrx.h", "SOM_SIGMA", nullptr, &cockpit_mrx()},
        {"mrx_p3", "mrx", "native/src/carros/mrx.h", "SOM_MRX", nullptr, &cockpit_mrx()},
        {"minelli_m3", "minelli_m3", "native/src/carros/minelli_m3.h", "SOM_MINELLI", nullptr, &cockpit_minelli_m3()},
        {"techspeed", "techspeed", "native/src/carros/techspeed.h", "SOM_MINELLI", nullptr, &cockpit_techspeed()},
        {"mcr", "mcr", "native/src/carros/mcr.h", "SOM_MCR", nullptr, &cockpit_mcr()},
        {"dtr01", "dtr01", "native/src/carros/dtr01.h", "SOM_DTR01", nullptr, &cockpit_dtr01()},
        {"tubarao9", "tubarao9", "native/src/carros/tubarao9.h", "SOM_TUBARAO9", nullptr, &cockpit_tubarao9()},
        {"mr18", "mr18", "native/src/carros/mr18.h", "SOM_MR18", nullptr, &cockpit_mr18()},
        {"ajr", "ajr", "native/src/carros/ajr.h", "SOM_AJR", nullptr, &cockpit_ajr()},
        {"gt40_p2", "gt40_p2", "native/src/carros/gt40_p2.h", "SOM_GT40_P2", nullptr, &cockpit_gt40_p2()},
    };
    n = (int)(sizeof(C) / sizeof(C[0])); return C;
}
inline const Cockpit *cockpit_do_carro(const char *id) {
    int n; const CarroConteudo *c = carros_conteudo(n);
    for (int i = 0; i < n; i++) if (!std::strcmp(id, c[i].id)) return c[i].cockpit;
    // variantes do menu herdam o cockpit do carro base
    if (!std::strncmp(id, "ir18", 4)) return &cockpit_ir18();
    if (!std::strncmp(id, "mc40", 4)) return &cockpit_mc40();
    if (!std::strncmp(id, "minelli_m3", 10)) return &cockpit_minelli_m3();
    if (!std::strncmp(id, "techspeed", 9)) return &cockpit_techspeed();
    if (!std::strcmp(id, "mcr")) return &cockpit_mcr();
    if (!std::strcmp(id, "dtr01")) return &cockpit_dtr01();
    if (!std::strcmp(id, "tubarao9")) return &cockpit_tubarao9();
    if (!std::strncmp(id, "mr18", 4)) return &cockpit_mr18();
    if (!std::strncmp(id, "ajr", 3)) return &cockpit_ajr();
    if (!std::strncmp(id, "gt40_p2", 7)) return &cockpit_gt40_p2();
    return nullptr;
}
