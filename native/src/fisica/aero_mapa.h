// ===== aero_mapa.h -- aerodinamica por mapa, vento lateral, rajada, esteira e stall =====
// O que simula: como a carga das asas e o arrasto mudam com a altura do carro
// (curso da suspensao), a arfagem e a guinada do ar; a forca lateral do vento e
// seus momentos; a rajada do vento ambiente; a deriva da esteira; e o stall das
// asas com histerese. Quem chama e o passo do carro (car.cpp), uma vez por passo.
// Entradas: uf/ur = curso medio dianteiro/traseiro (m, + = roda subiu = carro
// desceu); guinada (rad); entre_eixos (m); rho = densidade do ar (kg/m3);
// vx/vy = velocidade contra o ar no referencial do carro (m/s); x/y = posicao no
// mundo (m); wx/wy = vento perto do chao (m/s); idade da esteira (s); dt (s).
// Saidas: AeroFatores frente/tras/arrasto (adimensionais, multiplicam cla/cda);
// fy (N) e mx/mz (Nm); rajada gx/gy (m/s); centro da esteira (m, lateral).
// Parametros (AeroMapa, na ficha do carro): k_alt_f/k_alt_r = ganho de carga por
// metro que a asa desce (efeito solo); k_arf = balanco frente/tras por rad de
// arfagem; k_guin_cda/k_guin_cla = quanto a guinada sobe o arrasto e derruba a
// carga; alt_ref = altura nominal (m). Constantes internas (E): saturacao do
// efeito solo, rake, centro de pressao lateral, escalas da rajada, limiares do
// stall -- mexer nelas muda o comportamento fora do nominal, nao a calibracao.
// Nominal neutro: uf = ur = alt_ref e guinada 0 => fatores 1; vy 0 => forca
// lateral 0; sem vento => rajada 0; fora do stall => fatores 1. E esse ponto que
// preserva a velocidade final e o ritmo ja calibrados.
// Onde mexer: balanco/efeito solo por carro, na ficha (c.aero); carater geral
// (saturacao, stall, rajada), nas constantes deste arquivo.
// Teto/limite: frente/tras travados em 0,55..1,6; perda por guinada no minimo
// 0,6; centro da esteira a no maximo +-6 m; stall derruba no maximo 28% na
// frente, 22% atras e sobe o arrasto no maximo 18%.
// Aero por mapa: carga e arrasto variam com altura (dianteira/traseira), arfagem,
// guinada (angulo de deriva do ar) — alem do ar sujo por asa que ja existia em car.cpp.
// No ponto nominal (altura de referencia, guinada zero) todos os fatores valem 1:
// a calibracao de velocidade final/ritmo nao muda. Coeficientes (E).
#pragma once
#include <algorithm>
#include <cmath>
#include <cstdint>
struct AeroMapa {
    double k_alt_f = 2.2, k_alt_r = 1.4;   // ganho de carga por metro que a asa desce (efeito solo) (E)
    double k_arf = .9;                     // balanco dianteiro por rad de arfagem (nariz p/ baixo = mais frente) (E)
    double k_guin_cda = 1.8, k_guin_cla = .55;  // guinada: arrasto sobe, carga cai (E)
    double alt_ref = 0;                    // altura nominal (m, relativa ao acerto de fabrica)
};
struct AeroFatores { double frente = 1, tras = 1, arrasto = 1; };
// uf/ur: curso medio da suspensao dianteira/traseira (m, + = roda subiu = carro desceu), ja
// descontado o quanto a propria carga aerodinamica afunda as molas: cla foi calibrado andando
// guinada: rad entre o eixo do carro e o ar; entre-eixos: so para a arfagem sair do curso
inline AeroFatores aero_mapa(const AeroMapa &m, double uf, double ur, double guinada, double entre_eixos = 2.8) {
    AeroFatores f;
    const double arf = std::atan2(uf - ur, std::max(1.5, entre_eixos));   // arfagem aproximada pelo curso
    // Efeito solo nao e linear: descendo, o ganho satura (o fluxo estrangula antes do
    // stall de verdade); subindo, a perda acelera (o assoalho/difusor descola do chao e
    // perde o selo). A derivada no nominal e a mesma de antes: hf - k*hf^2 (E).
    const double hf = uf - m.alt_ref, hr = ur - m.alt_ref;
    f.frente = std::clamp(1 + m.k_alt_f * (hf - 5. * hf * hf) + m.k_arf * arf, .55, 1.6);
    f.tras   = std::clamp(1 + m.k_alt_r * (hr - 3.5 * hr * hr) - m.k_arf * arf * .6, .55, 1.6);
    // Rake demais (nariz no chao, traseira alta) abre o angulo do difusor alem do que o
    // fluxo acompanha: a traseira perde carga antes de estolar de vez (E).
    f.tras *= 1 - .6 * std::min(.08, std::max(0., (uf - ur) - .035));
    // Guinada satura: de lado o arrasto e alto mas nao cresce com o quadrado para sempre,
    // e a carga nao some por completo. Perto do nominal vale o quadrado de antes (E).
    const double g2 = guinada * guinada, ge = .16 * std::tanh(g2 / .16);
    f.arrasto = 1 + m.k_guin_cda * ge;
    const double perda = std::clamp(1 - m.k_guin_cla * ge, .6, 1.);
    f.frente *= perda; f.tras *= perda;
    return f;
}

// Forca lateral do ar e seus momentos, com centro de pressao unico: atras do CG
// (guinada restauradora: o vento lateral gira o nariz para o vento) e acima dele
// (o carro rola para o lado para onde e empurrado). vx/vy: velocidade do carro em
// relacao ao ar, no referencial do carro (x frente, y esquerda). Sem deriva lateral
// tudo vale zero; a forca e a mesma conta de antes, agora com os momentos dela (E).
struct AeroLateral { double fy = 0, mx = 0, mz = 0; };
inline AeroLateral aero_lateral(double rho, double vx, double vy) {
    AeroLateral l;
    l.fy = -.5 * rho * (1.6 * std::fabs(vx) + 2.2 * std::fabs(vy)) * vy;   // a lateral inteira do carro contra o ar (E)
    l.mx = -.28 * l.fy;        // centro de pressao ~28 cm acima do CG (E)
    l.mz = -.16 * l.fy;        // e ~16 cm atras dele (E)
    return l;
}

// Rajada do vento ambiente: turbulencia congelada no espaco (o carro atravessa o
// campo; dois carros no mesmo lugar pegam a mesma rajada, e a conta e deterministica
// para rede/replay). Intensidade proporcional ao vento medio, mais forte de lado do
// que ao longo dele; sem vento, zero — o nominal nao muda. Escalas de ~55 m e ~17 m
// (E). wx/wy: vento perto do chao (m/s, mundo); sai a rajada (m/s, mundo).
inline void aero_rajada(double x, double y, double wx, double wy, double &gx, double &gy) {
    gx = gy = 0;
    const double w = std::hypot(wx, wy);
    if (w < .1) return;
    auto ruido = [](double px, double py, uint32_t sal) {
        auto casa = [&](int i, int j) {
            uint32_t h = (uint32_t)i * 374761393u ^ (uint32_t)j * 668265263u ^ sal * 2246822519u;
            h = (h ^ (h >> 13)) * 1274126177u;
            return ((h ^ (h >> 16)) & 0xffff) / 32767.5 - 1;   // -1..1
        };
        const double a = std::floor(px), b = std::floor(py);
        double u = px - a, v = py - b;
        u = u * u * (3 - 2 * u); v = v * v * (3 - 2 * v);
        const int i = (int)a, j = (int)b;
        return (casa(i, j) * (1 - u) + casa(i + 1, j) * u) * (1 - v)
             + (casa(i, j + 1) * (1 - u) + casa(i + 1, j + 1) * u) * v;
    };
    auto campo = [&](uint32_t sal) {
        return .65 * ruido(x / 55, y / 55, sal) + .35 * ruido(x / 17, y / 17, sal + 7);
    };
    const double ao_longo = .22 * w * campo(1), de_lado = .30 * w * campo(2);   // (E)
    gx = (wx * ao_longo - wy * de_lado) / w;
    gy = (wy * ao_longo + wx * de_lado) / w;
}

// Centro da esteira de quem passou: o ar sujo deriva com o vento lateral enquanto
// envelhece, entao o vacuo nem sempre esta atras do rastro — com vento de lado, sair
// para o lado do vento pode ser entrar na esteira, nao sair dela. idade: s desde que
// o carro da frente passou pelo ponto; w_lat: vento lateral perto do chao (m/s, no
// sinal do afastamento da pista). Sem vento o centro e o rastro, como antes (E).
inline double aero_esteira_centro(double rastro, double w_lat, double idade) {
    return rastro + std::clamp(.45 * w_lat * std::clamp(idade, 0., 3.), -6., 6.);
}

// Stall aerodinamico com histerese: asa dianteira colada no chao (efeito solo
// estrangulado), traseira alta demais ou guinada grande descolam o fluxo; a carga
// cai e o arrasto sobe. Entra num limiar e so sai bem abaixo dele, e demora mais
// para recolar do que para descolar. Fora do stall os fatores valem 1 (calibracao
// intacta). Limiares, perdas e tempos sao (E). uf/ur e guinada como em aero_mapa.
struct AeroStall {
    double frente = 0, tras = 0;        // 0 colado, 1 estolado
    void reinicia() { frente = tras = 0; }
    AeroFatores passo(double uf, double ur, double guinada, double dt) {
        const double g = std::fabs(guinada);
        auto persegue = [&](double &s, bool entra, bool sai) {
            const double alvo = entra ? 1 : sai ? 0 : s;                            // entre os limiares fica como esta: histerese
            s += (alvo - s) * std::min(1., dt / (alvo > s ? .08 : .35));            // descola rapido, recola devagar (E)
        };
        persegue(frente, uf > .045 || g > .30, uf < .028 && g < .18);
        persegue(tras, ur < -.040 || g > .34, ur > -.022 && g < .20);
        AeroFatores f;
        f.frente = 1 - .28 * frente; f.tras = 1 - .22 * tras;                       // (E)
        f.arrasto = 1 + .18 * std::max(frente, tras);
        return f;
    }
};
