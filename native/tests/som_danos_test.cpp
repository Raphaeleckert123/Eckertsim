// Testes do som por carro e do seletor de danos 0-100%. Rodar: compilar com car.cpp track.cpp -I native/src.
#include <cassert>
#include <cmath>
#include <cstdio>
#include "car.h"
int main() {
    // Cada carro aponta para o seu perfil; medidos (IR18/MC40) identidade, aspirados sem turbo
    assert(mc40_spec().som == SOM_MC40 && sigma_spec().som == SOM_SIGMA && vettore_spec().som == SOM_VETTORE);
    assert(vettore_hayabusa_spec().som == SOM_VETTORE_HAYABUSA && aldee_spyder_spec().som == SOM_SPYDER);
    assert(aldee118_spec().som == SOM_ALDEE && mrx_p3_spec().som == SOM_MRX && CarSpec().som == SOM_IR18);
    assert(som_motor(SOM_MC40).turbo && som_motor(SOM_IR18).turbo);
    assert(som_motor(SOM_SIGMA).turbo);      // Sigma do Gaucho: Audi 1.9 turbo, nao V8
    for (int i = SOM_VETTORE; i < SOM_N; i++) assert(som_motor(i).turbo == (i == SOM_MR18));
    assert(som_motor(SOM_VETTORE_HAYABUSA).grito > som_motor(SOM_SIGMA).grito);
    assert(som_motor(SOM_SIGMA).grave > som_motor(SOM_VETTORE_HAYABUSA).grave);
    // Regulamento/categoria: MRX P3 aspirado de slick (sem composto de rua), Spyder P4 8V com rua
    assert(mrx_p3_spec().pneu_rua == 0 && aldee_spyder_spec().pneu_rua == 1 && aldee_spyder_spec().marchas == 5);
    assert(som_motor(SOM_MRX).cambio > som_motor(SOM_VETTORE).cambio);   // Hewland sequencial x H manual
    assert(som_motor(SOM_MRX).grito > som_motor(SOM_ALDEE).grito);       // MRX Duratec aspirado medido no onboard grita mais (reajuste 2026-12-28)
    // Danos: 0 nao quebra nada, 50% quebra menos que 100%, 100% como antes
    Car a; a.danos = 0; a.bate(2, 0, 10); assert(a.asa[1] == 0 && a.amassado[0] == 0 && !a.furo[0]);
    Car b; b.danos = .5; b.bate(2, 0, 10);
    Car c; c.danos = 1; c.bate(2, 0, 10);
    assert(b.asa[1] > 0 && b.asa[1] < c.asa[1] && c.asa[1] == 1);
    std::printf("som e danos ok\n");
}
