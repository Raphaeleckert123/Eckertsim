// Som do aldee: arquivo do carro, padrao MC40 (onboard real/similar, sujeira e parte,
// carro na frente dos efeitos, troca audivel). Audio de terceiros nao entra no repo.
// sem onboard do carro; similar K20 aspirado 9.000 rpm onboard (youtube.com/watch?v=FTbcGRDtAHQ): grito agudo extremo, sem sopro. (E) Hewland sequencial
// Diferenciacao 2026-12-29: o mais agudo do grid. Perfil calibrado contra o short do
// dinamometro K24/K20 (youtube.com/shorts/r87Z8JzjLfA, so referencia de medicao):
// centroide 874 Hz e 22% da energia acima de 1 kHz a 7.500 rpm; a previa procedural
// com 1.30/.55/2.0/2.6 subiu a faixa 2-5 kHz ~3x vs o perfil antigo 1.12/.82/1.25/1.35.
// Degrau de carater tipo VTEC ~5.800-6.000 e grito ate 8.200 sao receita a implementar
// no gerador. Validar medindo: se passar de 874 Hz/22% a 7.500, cortar brilho/grito.
#pragma once
#include "perfil.h"
inline const SomMotor &som_aldee() { static const SomMotor p{"Aldee K20 aspirado", false, 1.30, .55, 2.0, 2.6, .85, 1.05, 0, 0, .050, 0, .8}; return p; }
