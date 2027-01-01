// Som do mrx: arquivo do carro, padrao MC40 (onboard real/similar, sujeira e parte,
// carro na frente dos efeitos, troca audivel). Audio de terceiros nao entra no repo.
// MRX Duratec ASPIRADO (Raphael, 2026-12-28: sem turbo nenhum). Referencia corrigida:
// o onboard antes citado (youtube.com/watch?v=EDVELVaOP1w, MRX #12 Velopark) e do MRX
// Audi 20v TURBO de 2013 — por isso o perfil soava igual ao Sigma. Referencia certa:
// MRX #65 Duratec aspirado onboard Taruma (youtube.com/watch?v=UILo3N07AMc, Blog do
// Passatao 04/2013: "cambeia a 8 mil rpm") + ficha NC Racing (Duratec 2.1, +300 hp a
// 7.500 rpm, Hewland FTR200 sequencial). Medido no onboard a ~6.900 rpm: centroide
// ~2,6 kHz e ~32% da energia acima de 2 kHz (admissao crua, escape curto aberto,
// cockpit aberto) contra ~11% na previa antiga. (E) valores ate onboard proprio medido.
#pragma once
#include "perfil.h"
inline const SomMotor &som_mrx() { static const SomMotor p{"MRX Duratec 2.1 P3 aspirado", false, 1.18, .72, 1.55, 1.50, 1.15, 1.15, 0, 0, .070, 0, 1.1}; return p; }
