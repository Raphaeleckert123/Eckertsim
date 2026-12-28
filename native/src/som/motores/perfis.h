// Som de motor por carro: cada carro tem sua fonte/timbre. IR18 (V6 biturbo) e MC40 (K20 turbo)
// sao os medidos em onboard real (timbre.h, som/motores/k20.h) e ficam identidade (1 = como hoje).
// Os outros usam a mesma sintese por explosao com parametros proprios (E): turbo ou aspirado,
// ressonancia do escape, grave/brilho, grito em giro alto, estalos e pancada do cambio.
// Quando houver onboard de cada carro, o perfil vira tabela medida como a do K20.
#pragma once
enum SomMotorId { SOM_IR18, SOM_MC40, SOM_SIGMA, SOM_VETTORE, SOM_VETTORE_HAYABUSA, SOM_SPYDER, SOM_ALDEE, SOM_MRX, SOM_N };
struct SomMotor {
    const char *nome; bool turbo; double ressonancia, grave, brilho, grito, estalo, cambio;
    // ressonancia: escala das frequencias do escape (cano curto = mais alto); grave/brilho: EQ das faixas baixas/altas;
    // grito: quanto os agudos crescem em giro alto com o pe embaixo; estalo: estouros no escape; cambio: pancada/engrenamento
};
inline const SomMotor &som_motor(int id) {
    static const SomMotor P[SOM_N] = {
        {"IR18 V6 biturbo", true, 1, 1, 1, 1, 1, 1},              // medido: identidade
        {"MC40 K20 turbo", true, 1, 1, 1, 1, 1, 1},               // medido: identidade
        {"Sigma Audi 1.9 turbo", true, 1.0, 1.0, 1.05, .9, .9, .9},// (E) 4 cilindros turbo de corrida: sopro e estalo, sem grave de V8
        {"Vettore Duratec 2.0", false, 1.05, .9, 1.1, .9, .8, .9},// (E) 4 cilindros aspirado
        {"Vettore Hayabusa", false, 1.45, .65, 1.35, 1.5, .6, 1.2},// (E) motor de moto: gira alto, fino e gritado
        {"Spyder VW AP 2.0", false, .9, 1.15, .85, .7, 1.1, .8},  // (E) AP aspero, estala
        {"Aldee K20 aspirado", false, 1.1, .85, 1.2, 1.25, .8, .9},// (E) K20 sem turbo: grita mais, sem sopro
        {"MRX Duratec 2.1", false, 1.0, 1.05, 1.05, 1.0, .9, 1.0},// (E) Duratec maior, cheio
    };
    return P[id >= 0 && id < SOM_N ? id : SOM_IR18];
}
