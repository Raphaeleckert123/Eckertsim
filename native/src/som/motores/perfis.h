// Som de motor por carro: cada carro tem sua fonte/timbre. IR18 (V6 biturbo) e MC40 (K20 turbo)
// sao os medidos em onboard real (timbre.h, som/motores/k20.h) e ficam identidade (1 = como hoje).
// Os outros usam a mesma sintese por explosao com parametros proprios (E): turbo ou aspirado,
// ressonancia do escape, grave/brilho, grito em giro alto, estalos e pancada do cambio.
// Quando houver onboard de cada carro, o perfil vira tabela medida como a do K20.
// Calibracao 2026-12-28 (Raphael: padrao do MC40 — onboard real, sujeira e parte, carro na
// frente dos efeitos, troca audivel): referencias ouvidas/consultadas por carro abaixo; audio
// de terceiros NAO entra no repo, so calibra o sintetizador. Valores seguem (E) ate haver
// onboard proprio medido como o do MC40.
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
        // Sigma: sem onboard limpo do carro; motor similar Audi 20v turbo de prototipo
        // (instagram.com/reel/DZGmiASp2Y1, turbina enchendo audivel) + ficha P2 Nivelando.
        {"Sigma Audi 1.9 turbo", true, .95, 1.1, 1.0, .85, 1.05, 1.0}, // (E) sopro/estalo de turbo, grave cheio, Ricardo sequencial presente
        // Vettore Duratec: sem onboard do carro; similar Caterham Duratec 2.0 onboard
        // (instagram.com/reel/DbiIJuACiyw): admissao crua, estalo ao tirar o pe, sem assobio.
        {"Vettore Duratec 2.0", false, 1.08, .88, 1.12, .95, 1.0, .85}, // (E) aspirado cru; H manual pancada menor que sequencial
        // Hayabusa: similar Radical SR3 XXR onboard Suzuka (instagram.com/reel/DY6c9PLysf2):
        // rosnado agudo, troca sequencial com pancada, giro de moto.
        {"Vettore Hayabusa", false, 1.5, .6, 1.4, 1.55, .55, 1.3},     // (E) fino, gritado, cambio audivel
        // Spyder AP: o proprio carro, shakedown Taruma (instagram.com/p/Da3pe4GEdCd):
        // partida/saida de box e passagem externa, AP aspero e grave.
        {"Spyder VW AP 2.0", false, .88, 1.2, .82, .65, 1.2, .75},     // (E) grave cheio, pouco brilho, estala; H de 5
        // Aldee K20: sem onboard do carro; similar K20 aspirado 9.000 rpm onboard
        // (youtube.com/watch?v=FTbcGRDtAHQ): grito agudo extremo, sem sopro.
        {"Aldee K20 aspirado", false, 1.12, .82, 1.25, 1.35, .85, 1.05},// (E) grito/brilho no topo, Hewland sequencial
        // MRX P3 aspirado (Raphael): onboard do proprio MRX no Velopark
        // (youtube.com/watch?v=EDVELVaOP1w): cockpit aberto, Duratec cheio, troca sequencial.
        {"MRX Duratec 2.1 P3", false, 1.02, 1.08, 1.08, 1.05, .95, 1.1},// (E) maior/cheio que o Vettore, Hewland presente
    };
    return P[id >= 0 && id < SOM_N ? id : SOM_IR18];
}
