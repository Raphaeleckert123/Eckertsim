// Quando o assoalho raspa no chao. So para o som: a fisica trata o fundo do carro apenas capotando, e mexer nela separa versoes no online.
// GUIA DE LEITURA -- Assoalho (raspagem do fundo, so para o som)
// Simula: apenas um sinal de quanto o fundo do carro esta raspando, para o audio. Nao aplica forca, nao danifica,
//   nao levanta o carro: a fisica trata o fundo so no capotamento, e mexer nela separaria versoes no online.
// Entradas: posicao/orientacao e ficha do Car, superficie da Track. Saidas: vao() preenche g[3] com a folga (m) na
//   frente, no meio e atras (negativo = penetrou); forca() resume em intensidade 0 a 1 (apesar do nome, nao e Newton).
// Parametros: folga() e a altura parada estimada (E, m); penetracao de 0,012 m ja satura o sinal em 1.
// Onde mexer: folga parada em folga(), pontos amostrados (x ao longo do carro, y = +-0,6 m) em vao().
// Teto: 6 pontos amostrados e folga por heuristica de cilindros; nao usar como contato fisico.
#pragma once
#include "car.h"
namespace Assoalho {
    // Altura do fundo sobre o chao (m) na frente, no meio e atras, com a suspensao e a inclinacao do momento. A folga parada e estimada (E)
    inline double folga(const Car &c) { return c.c.cyl == 4 ? .043 : .045; }
    inline void vao(const Track &t, const Car &c, double *g) { const M3 R = c.q.m(); const double x[3] = {c.c.wheelbase * (1 - c.c.front) + .55, 0, -c.c.wheelbase * c.c.front - .35}; for (int i = 0; i < 3; i++) { g[i] = 9; for (double y : {-.6, .6}) { const V3 w = c.pos + R * V3{x[i], y, -c.c.cg + folga(c)}; double h = c.s; const TrackPoint p = t.query(w.x, w.y, h); g[i] = std::min(g[i], (w.z - p.z) * p.n.z); } } }
    inline double forca(const Track &t, const Car &c) { double g[3], m = 0; vao(t, c, g); for (double x : g) m = std::max(m, std::clamp(-x / .012, 0., 1.)); return m; }
}
