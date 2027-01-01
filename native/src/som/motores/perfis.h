// Registro do som por carro: so junta os arquivos de cada carro
// (native/src/som/motores/<carro>.h). Perfil novo entra no arquivo do carro, nao aqui.
#pragma once
#include "perfil.h"
#include "ir18.h"
#include "mc40.h"
#include "sigma.h"
#include "sigma_v8.h"
#include "vettore.h"
#include "vettore_hayabusa.h"
#include "spyder.h"
#include "aldee.h"
#include "mrx.h"
#include "minelli_m3.h"
#include "mr18.h"
#include "ajr.h"
#include "gt40_p2.h"
#include "mrx_turbo.h"
#include "techspeed.h"
#include "turismo14.h"
#include "mbr2000.h"
#include "tnbr.h"
#include "mcr.h"
#include "dtr01.h"
#include "palio.h"
#include "tubarao9.h"
inline const SomMotor &som_motor(int id) {
    switch (id) {
        case SOM_MC40: return som_mc40(); case SOM_SIGMA: return som_sigma(); case SOM_SIGMA_V8: return som_sigma_v8();
        case SOM_VETTORE: return som_vettore(); case SOM_VETTORE_HAYABUSA: return som_vettore_hayabusa();
        case SOM_SPYDER: return som_spyder(); case SOM_ALDEE: return som_aldee(); case SOM_MRX: return som_mrx(); case SOM_MINELLI: return som_minelli(); case SOM_MR18: return som_mr18(); case SOM_AJR: return som_ajr(); case SOM_GT40_P2: return som_gt40_p2();
        case SOM_MRX_TURBO: return som_mrx_turbo(); case SOM_TECHSPEED: return som_techspeed(); case SOM_T14: return som_turismo14(); case SOM_MBR: return som_mbr2000(); case SOM_TNBR: return som_tnbr();
        case SOM_MCR: return som_mcr();
        case SOM_DTR01: return som_dtr01();
        case SOM_TUBARAO9: return som_tubarao9();
        case SOM_PALIO: return som_palio();
        default: return som_ir18();
    }
}
