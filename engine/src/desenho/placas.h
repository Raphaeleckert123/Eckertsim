// Gerado por tools/placas.py: onde a placa de numero cabe em cada carro (m, no eixo do carro). Lado: altura, comprimento, tamanho e onde a lataria comeca; cima: x, comprimento, tamanho e altura.
#pragma once
#include <string>
struct LugarPlaca { const char *glb; float ly, lz, lh, lx, tx, tz, th, ty; };
inline const LugarPlaca *lugar_placa(const std::string &glb) { static const LugarPlaca L[] = {
    {"ajr", 0.255f, -0.908f, 0.42f, 0.81f, 0.000f, -0.658f, 0.46f, 0.79f},
    {"gt40_p2", 0.354f, -0.254f, 0.42f, 0.73f, 0.000f, -1.904f, 0.46f, 0.33f},
    {"gt40_p2_azul", 0.354f, -0.254f, 0.42f, 0.73f, 0.000f, -1.904f, 0.46f, 0.33f},
    {"tubarao9", 0.278f, -0.196f, 0.38f, 0.69f, 0.000f, -1.636f, 0.46f, 0.29f},
    {"aldee118", 0.397f, -0.226f, 0.42f, 0.73f, 0.000f, -1.246f, 0.46f, 0.46f},
    {"aldee_spyder", 0.266f, -0.275f, 0.42f, 0.74f, 0.000f, -1.065f, 0.46f, 0.51f},
    {"ir18_road", 0.376f, 0.050f, 0.30f, 0.65f, 0.000f, -1.950f, 0.24f, 0.40f},
    {"ir18_short", 0.376f, 0.050f, 0.30f, 0.65f, 0.000f, -1.950f, 0.24f, 0.40f},
    {"ir18_speedway", 0.376f, 0.050f, 0.30f, 0.65f, 0.000f, -1.950f, 0.24f, 0.40f},
    {"mc40", 0.353f, -0.182f, 0.42f, 0.84f, 0.000f, -1.472f, 0.46f, 0.53f},
    {"mc40_2022", 0.353f, -0.182f, 0.42f, 0.84f, 0.000f, -2.352f, 0.46f, 0.24f},
    {"minelli_m3", 0.538f, 0.130f, 0.42f, 0.14f, 0.000f, 0.490f, 0.46f, 0.45f},
    {"minelli_m3_azul", 0.538f, 0.130f, 0.42f, 0.14f, 0.000f, 0.490f, 0.46f, 0.45f},
    {"mcr", 0.315f, -0.318f, 0.42f, 0.76f, 0.000f, -1.558f, 0.42f, 0.31f},
    {"dtr01", 0.330f, -0.284f, 0.34f, 0.73f, 0.000f, -1.364f, 0.46f, 0.50f},
    {"mr18", 0.327f, -0.098f, 0.42f, 0.61f, 0.000f, -1.388f, 0.46f, 0.45f},
    {"mrx", 0.300f, -0.450f, 0.40f, 0.75f, 0.000f, -1.470f, 0.46f, 0.38f},
    {"sigma", 0.268f, -0.456f, 0.42f, 0.79f, 0.000f, -1.776f, 0.46f, 0.45f},
    {"sigma_v8", 0.268f, -0.456f, 0.42f, 0.79f, 0.000f, -1.766f, 0.46f, 0.45f},
    {"techspeed", 0.626f, 0.011f, 0.42f, 0.08f, 0.000f, 0.401f, 0.38f, 0.60f},
    {"techspeed_05", 0.626f, 0.001f, 0.42f, 0.08f, 0.000f, 0.381f, 0.38f, 0.61f},
    {"techspeed_08", 0.626f, 0.011f, 0.42f, 0.08f, 0.000f, 0.391f, 0.38f, 0.60f},
    {"techspeed_12", 0.606f, -0.056f, 0.38f, 0.10f, 0.000f, 0.394f, 0.38f, 0.60f},
    {"techspeed_21", 0.626f, 0.001f, 0.42f, 0.08f, 0.000f, 0.401f, 0.38f, 0.60f},
    {"techspeed_33", 0.606f, -0.056f, 0.38f, 0.10f, 0.000f, 0.384f, 0.38f, 0.61f},
    {"techspeed_44", 0.606f, -0.056f, 0.38f, 0.10f, 0.000f, 0.424f, 0.38f, 0.60f},
    {"techspeed_77", 0.626f, 0.001f, 0.42f, 0.08f, 0.000f, 0.381f, 0.38f, 0.61f},
    {"vettore", 0.570f, -0.260f, 0.46f, 0.74f, 0.000f, -1.050f, 0.42f, 0.64f}};
    for (auto &l : L) if (glb == l.glb) return &l; return nullptr; }
