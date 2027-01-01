// Ficha de cada motor para a simulacao de gases (gases.h), um bloco por carro. Serve para duas coisas: gerar a onda do carro (ondas/<carro>.h, por native/tests/gera_ondas.cpp)
// e a marcha lenta do carro do jogador. Diametro x curso, cilindrada e taxa sao do motor; coletor, escape, comando e admissao sao estimados (E) pelo tipo de montagem.
// eq: acerto final em dB nas frequencias EQ_F. Mudou a ficha, gere a onda de novo.
#pragma once
#include "../gases.h"
#include "perfil.h"
namespace gases {
static constexpr int EQ_N = 9; static constexpr double EQ_F[EQ_N] = {60, 120, 250, 500, 1000, 2000, 3500, 6000, 10000};
struct Ficha { EngineSpec s; double chiado = .5, eq[EQ_N] = {}; };      // chiado: quanto do ruido da simulacao entra
inline EngineSpec quatro(double litros, double dc, double taxa, double giro, std::initializer_list<double> coletor) {
    EngineSpec s; s.cyl = layout(even(4), {0}, coletor); s.litres = litros; s.boreStroke = dc; s.compression = taxa; s.redline = giro; s.idle = 1100; s.burnVar = .03; s.exNoise = 1.; s.mechLevel = .16; s.shiftTime = .07; return s;
}
inline void sopra(EngineSpec &s, double bar) { s.blown = Blown::Turbo; s.boostBar = bar; s.spool = .9; s.whistle = 0; s.bov = Valve::None; }      // sopro, apito e alivio vem de RaceSound
inline bool ficha(int som, Ficha &f) {
    EngineSpec &s = f.s;
    switch (som) {
    case SOM_SIGMA:      // Audi 1.9 20V turbo (81 x 92,8 mm): coletor curto desigual, turbina grande e cano longo; escuro e cheio
        s = quatro(1.91, .873, 8.8, 7900, {.30, .36, .44, .33}); s.idle = 1600; sopra(s, 1.6); s.headerDia = .040; s.breath = 1.05; s.evo = 124; s.exhaust = {{1.5, .076, 4200, .95}, {.35, .11, 3000, .93}, {.5, .076, 5000, .97}}; s.steep = .7; s.inLevel = .30;
        f = {s, .45, {3, 4, 3, -1, -3, -4, -4, -8, -13}}; return true;
    case SOM_MRX_TURBO:  // Audi 1.8 20V turbo (81 x 86,4 mm): turbina menor e cano reto curtissimo; coletor bem desigual, que da o ronco fora do compasso
        s = quatro(1.78, .9375, 9.0, 7600, {.32, .40, .78, .86}); s.idle = 1600; sopra(s, 1.1); s.headerDia = .038; s.evo = 120; s.exhaust = {{.55, .063, 9000, .97}}; s.steep = 1.15; s.inLevel = .45; s.burnVar = .045;
        f = {s, .5, {-16, -13, -9, -2, 1, 4, 4, 2, -7}}; return true;
    case SOM_MRX:        // Duratec 2.1 aspirado (88 x 86 mm): borboletas individuais, 4 em 1 longo e cano curto aberto; a admissao berra junto
        s = quatro(2.1, 1.02, 13, 7800, {.78, .80, .79, .81}); s.idle = 1300; s.headerDia = .044; s.breath = 1.2; s.evo = 116; s.evc = 388; s.ivo = 332; s.ivc = 606; s.exhaust = {{.55, .065, 12000, .98}}; s.steep = 1.35; s.inLevel = 1.2; s.runnerLen = .17; s.plenum = .5; s.ductLen = .12;
        f = {s, .5, {-26, -26, -21, -18, -12, -4, 2, 4, -1}}; return true;
    case SOM_AJR:        // V8 LS3 6.2 (103,25 x 92 mm), virabrequim em cruz: cada bancada sai por um escape lateral curto, sem se misturar; restritor de 44 mm
        s.cyl = layout(even(8), {0, 1, 1, 0, 1, 0, 0, 1}, {.52, .78, .60, .86, .70, .55, .90, .64}); s.litres = 6.16; s.boreStroke = 1.122; s.compression = 11; s.idle = 1000; s.redline = 6900; s.breath = .85; s.evo = 112; s.evc = 390; s.ivo = 334; s.ivc = 604; s.burnVar = .035; s.headerDia = .046;
        s.exhaust = {{.45, .070, 11000, .98}, {.55, .070, 10500, .98}}; s.steep = 1.35; s.exNoise = 1.; s.inLevel = .40; s.mechLevel = .16; s.shiftTime = .07;
        f = {s, .45, {-4, -2, -2, -1, 0, 2, 4, 4, -3}}; return true;
    case SOM_SIGMA_V8:   // V8 6.8 de Stock Car: canos mais longos que se encontram atras; mais grave, mais redondo
        s = v8(); s.redline = 6800; s.exhaust = {{1.5, .085, 5500, .97}, {1.55, .085, 5300, .97}, {.6, .085, 6500, .97}, {.6, .085, 6500, .97}}; s.crossAfter = 0; s.crossMix = .45; s.steep = .8;
        f = {s, .45, {4, 4, 2, 1, -2, -7, -11, -17, -20}}; return true;
    case SOM_VETTORE:    // Duratec 2.0 (87,5 x 83,1 mm) manso: coletor curto, abafador de competicao e admissao fechada
        s = quatro(2.0, 1.053, 10.8, 7000, {.42, .46, .50, .44}); s.idle = 1300; s.headerDia = .040; s.exhaust = {{1.2, .057, 6500, .96}, {.45, .14, 3000, .93}, {.3, .057, 7000, .97}}; s.steep = .9; s.inLevel = .45; s.runnerLen = .38;
        f = {s, .4, {-1, 1, 3, 4, -1, -6, -9, -13, -16}}; return true;
    case SOM_ALDEE:      // K20 aspirado (86 x 86 mm): 4 em 1 medio, cano reto, comando bravo; sem turbina para abafar
        s = quatro(1.998, 1., 12.5, 8200, {.58, .60, .59, .61}); s.idle = 1400; s.headerDia = .043; s.breath = 1.25; s.evo = 117; s.evc = 390; s.ivo = 330; s.ivc = 608; s.exhaust = {{1.3, .060, 11000, .98}}; s.steep = 1.25; s.inLevel = .75; s.runnerLen = .24; s.plenum = 2.5;
        f = {s, .4, {-6, -4, -2, -5, -5, 0, 4, 2, -1}}; return true;
    case SOM_SPYDER:     // VW AP 2.0 8V (82,5 x 92,8 mm): curso longo, biela curta e Weber; coletor desigual e queima irregular, rouco
        s = quatro(1.984, .889, 11, 7000, {.46, .58, .74, .50}); s.idle = 1200; s.rodRatio = 1.55; s.breath = .80; s.headerDia = .040; s.evo = 120; s.evc = 384; s.ivo = 336; s.ivc = 602; s.burnVar = .09; s.exhaust = {{1.7, .057, 5500, .96}}; s.steep = .85; s.inLevel = .95; s.runnerLen = .30; s.plenum = .4; s.ductLen = .1;
        f = {s, .6, {1, 2, 2, 3, 4, 4, 3, 1, -6}}; return true;
    case SOM_MINELLI:    // VW AP 1.6 a alcool (81 x 77,4 mm): 4 em 2 em 1 de inox, curto e aberto; os pares 1-4 e 2-3 andam separados ate o fim
        s = quatro(1.596, 1.047, 12.5, 7000, {.55, .57, .56, .58}); for (size_t i = 0; i < s.cyl.size(); i++) s.cyl[i].bank = i & 1; s.breath = .85; s.headerDia = .038; s.burnVar = .05; s.exhaust = {{.45, .045, 10000, .98}, {.50, .045, 9500, .98}, {.35, .057, 11000, .98}, {.35, .057, 11000, .98}}; s.crossAfter = 0; s.crossMix = .35; s.steep = 1.2; s.inLevel = .5; s.runnerLen = .26;
        f = {s, .5, {-15, -13, -8, 3, 4, 3, 1, -3, -9}}; return true;
    case SOM_TECHSPEED:  // mesmo AP 1.6, outra montagem (E): 4 em 1 e cano longo de uma saida so; mais oco e mais grave que o Minelli
        s = quatro(1.596, 1.047, 12.5, 7000, {.72, .74, .73, .75}); s.breath = .85; s.headerDia = .038; s.burnVar = .05; s.exhaust = {{1.9, .054, 7000, .97}}; s.steep = .95; s.inLevel = .55; s.runnerLen = .26;
        f = {s, .5, {-9, -6, -5, -9, 3, 4, -6, -8, -13}}; return true;
    case SOM_T14:        // Chevrolet 1.4 8V (77,6 x 73,4 mm), taxa 13:1: coletor curto, cano fino e comprido com abafador; pequeno, anasalado
        s = quatro(1.389, 1.057, 13, 6700, {.28, .34, .36, .30}); s.idle = 950; s.breath = .75; s.headerDia = .034; s.burnVar = .04; s.exhaust = {{2.5, .045, 7000, .96}, {.35, .10, 4000, .94}, {.4, .045, 8000, .97}}; s.steep = .95; s.inLevel = .5; s.runnerLen = .40; s.block = {{950, 1700, 3200}};
        f = {s, .5, {-21, -19, -12, -1, 4, 1, -6, -14, -22}}; return true;
    case SOM_MBR:        // Toyota 3ZR-FE 2.0 16V (80,5 x 97,6 mm): curso muito longo, abafador grande; redondo e grave, sem aspereza
        s = quatro(1.987, .825, 10.5, 6900, {.44, .46, .48, .45}); s.idle = 950; s.headerDia = .040; s.burnVar = .02; s.exhaust = {{2.3, .060, 5000, .96}, {.55, .16, 2400, .93}, {.5, .060, 6000, .97}}; s.steep = .7; s.inLevel = .35; s.runnerLen = .45;
        f = {s, .4, {1, 4, 2, -2, -5, -7, -11, -15, -22}}; return true;
    case SOM_PALIO:      // Fiat Fire 1.0 8V (70 x 64,9 mm), taxa 9,5: coletor de ferro curto, catalisador e dois abafadores num cano fino e comprido; manso e surdo, o giro alto vem da admissao
        s = quatro(.999, 1.079, 9.5, 6200, {.29, .30, .30, .29}); s.idle = 850; s.breath = .70; s.headerDia = .030; s.burnVar = .025; s.exhaust = {{1.3, .040, 4500, .95}, {.40, .12, 2400, .92}, {1.4, .040, 5000, .96}, {.45, .15, 2200, .92}, {.4, .038, 6000, .96}}; s.steep = .6; s.inLevel = .55; s.runnerLen = .42;
        f = {s, .35, {-6, -4, -1, 3, 4, -3, -12, -21, -26}}; return true;
    case SOM_TNBR:       // 2.0 16V de 200 cv (86 x 86 mm, E): 4 em 1 longo e cano reto sem abafador; aberto e metalico
        s = quatro(1.998, 1., 12, 7300, {.68, .70, .69, .71}); s.idle = 950; s.headerDia = .043; s.breath = 1.1; s.evo = 119; s.evc = 384; s.exhaust = {{2.5, .063, 11000, .98}}; s.steep = 1.2; s.inLevel = .6; s.runnerLen = .30;
        f = {s, .45, {-19, -17, -16, -17, -12, -2, 4, 2, -5}}; return true;
    case SOM_DTR01:      // Honda K20 turbo (86 x 86 mm): coletor tubular quase igual, turbina grande e dois canos curtos; sobe limpo e canta alto
        s = quatro(1.998, 1., 9.5, 7900, {.50, .54, .58, .52}); s.idle = 1500; s.breath = 1.2; sopra(s, 1.3); s.headerDia = .043; s.evo = 118; s.evc = 386; s.ivo = 334; s.ivc = 604; s.burnVar = .025; s.exhaust = {{.70, .076, 9500, .97}}; s.steep = 1.1; s.inLevel = .40; s.runnerLen = .22;
        f = {s, .4, {-5, -5, -4, -3, -8, -6, 3, 4, 1}}; return true;
    case SOM_MCR:        // VW AP 1.8 8V turbo (81 x 86,4 mm): duas valvulas, comando manso, coletor de ferro desigual e saida lateral de bom diametro; rouco e cheio
        s = quatro(1.781, .9375, 8.5, 7400, {.26, .34, .48, .38}); s.idle = 1500; s.rodRatio = 1.67; s.breath = .88; sopra(s, 1.4); s.headerDia = .038; s.evo = 122; s.evc = 382; s.burnVar = .07; s.exhaust = {{.95, .070, 6500, .96}}; s.steep = .95; s.inLevel = .38; s.runnerLen = .28;
        f = {s, .55, {-5, -5, -5, -5, 1, 4, 1, -2, -6}}; return true;
    default: return false;
    }
}
}
