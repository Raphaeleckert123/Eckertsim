// Som do sigma: arquivo do carro, padrao MC40 (onboard real/similar, sujeira e parte,
// carro na frente dos efeitos, troca audivel). Audio de terceiros nao entra no repo.
// Sigma Audi 1.9 TURBO (Overboost, transeixo Ricardo 6; Nivelando "Sigma P2 G5").
// Sem onboard limpo do carro; similar Audi 20v turbo de prototipo
// (instagram.com/reel/DZGmiASp2Y1, turbina enchendo audivel). Contraste com o MRX
// Duratec aspirado (2026-12-28): turbina abafa o escape — grave cheio, menos brilho
// e grito, sopro/alivio por cima. (E) ate onboard proprio medido.
// Diferenciacao 2026-12-29 (todos soavam iguais, excecao Hayabusa): medio-grave liso,
// harmonicos altos cortados, pouco pipoco. Assinatura que separa e o sopro/whistle
// modulado por carga/boost (bandpass ~2,5-5,5 kHz, entra na saida de curva antes do
// pico de giro) + "pssh" de alivio 80-180 ms — receita a implementar no gerador;
// aqui so os escalares: .90/1.18/.82/.70/.95 -> .85/1.25/.70/.55/.80 (E).
// Alvo centroide giro alto ~900-1.200 Hz (previa anterior mediu 827 Hz, 7,8% >2 kHz).
#pragma once
#include "perfil.h"
inline const SomMotor &som_sigma() { static const SomMotor p{"Sigma Audi 1.9 turbo", true, .85, 1.25, .70, .55, .80, 1.0, 0, 0, .045, .15, .8, 1.25, 1.6, 1.5, 19}; return p; }
