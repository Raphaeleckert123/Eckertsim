// Controle (PS5, PS4, Xbox): leitura, botoes novos e vibracao. O volante e da Simulacao e nunca mexe nos menus.
#pragma once
#include "janela.h"
#include "sim.h"
enum Botoes { B_A = 1, B_B = 2, B_X = 4, B_Y = 8, B_LB = 16, B_RB = 32, B_START = 64, B_CIMA = 128, B_BAIXO = 256, B_ESQ = 512, B_DIR = 1024 };
class Entrada {
public:
    explicit Entrada(Sim &s); void le(); void vibra(float grosso, float fino); bool ha = false; float x = 0, y = 0, ace = 0, fre = 0; unsigned b = 0, novo = 0;
private:
    Sim &sim_; void *ler_ = nullptr, *vib_ = nullptr; int xi_ = -1, conta_ = 0; bool acordo_ = false;
};
