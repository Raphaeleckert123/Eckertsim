// Tempo: ar, umidade, vento, nuvem, pressao e chuva durante a sessao. A chuva e um campo no espaco, em metros: faixas e pancadas que o vento de cima
// empurra por cima da pista. A borda da frente e marcada: por um ou dois minutos chove em uma curva e nao na outra. O asfalto (temperatura e agua por trecho) fica no Piso.
// Contas de fisica conhecida (gas ideal, balanco de calor); tamanhos tipicos (nucleo de 5 a 12 km, chuva fraca atras por mais 10 a 30 km, linha de temporal de dezenas de km) e coeficientes do asfalto sao ordem de grandeza (E).
#pragma once
#include <algorithm>
#include <cmath>
#include <cstdint>
struct Clima {
    enum Tipo { LIMPO, PARCIAL, NUBLADO, GAROA, CHUVA, TEMPORAL, TORRENCIAL, PANCADAS, ALEATORIO };      // ALEATORIO so existe no menu: sorteia o comeco e segue dinamico na sessao (dinamico=true), mudando de tipo com o tempo
    struct Pancada { double x = 0, y = 0, r = 0, pico = 0, id = 0, vida = 0, larga = 1; };      // r: do centro a borda no sentido do vento (m); larga: quantas vezes maior de lado
    int tipo = LIMPO, destino = -1; bool molha = true, dinamico = false; double mistura = 1;      // destino/mistura: transicao em curso do clima dinamico (0 = tipo atual, 1 = destino)            // molha: a pista corre com chuva (oval nao)
    double base = 22, vbase = 2.5, hora = 10, lat = -30, ritmo = 1;      // temperatura do ar pedida (C, ao meio da tarde), vento medio (m/s), hora do dia, latitude, velocidade do relogio
    double ar = 22, umid = .55, vento = 2.5, vdir = .8, nuvem = .1, chuva = 0, press = 1013, t = 0;      // nuvem e chuva (mm/h): media na area da pista
    double cx = 0, cy = 0, raio = 600; Pancada p[6];
    // dir: direcao de onde o vento vem, em radianos no mapa (x leste, y norte); -1 sorteia. Com k == ALEATORIO sorteia tipo, temperatura e vento (pesos e faixas sao ordem de grandeza (E)); em oval, so tempo seco.
    void comeca(int k, double temp, double v, double h, double la, bool m, unsigned sem, double dir = -1) { *this = Clima(); tipo = k; base = temp; vbase = v; hora = h; lat = la; molha = m; rng_ = sem * 2654435761u + 12345;
        if (tipo == ALEATORIO) { dinamico = true; static const double P[8] = {.25, .25, .15, .08, .12, .05, .02, .08}; double z = sorte(), soma = 0; tipo = PANCADAS; for (int i = 0; i < 8; i++) if ((soma += P[i]) > z) { tipo = i; break; } if (!molha && tipo > NUBLADO) tipo = sorte() < .45 ? LIMPO : sorte() < .64 ? PARCIAL : NUBLADO; base = 14 + 18 * sorte(); vbase = 9 * sorte() * sorte() + 4 * sorte(); base_alvo_ = base; vbase_alvo_ = vbase; troca_ = fica(tipo); }
        if (!molha && tipo > NUBLADO) tipo = NUBLADO;      // oval nao corre molhado, nem pedindo
        vdir = dir >= 0 ? dir : 6.2832 * sorte(); sx_ = 4e4 * sorte(); sy_ = 4e4 * sorte(); onde(0, 0, 600); }
    static double rumo(int i) { return 1.5708 - (i - 1) * .7854; }      // menu 1..8 (norte, nordeste, ..., noroeste) para o vdir interno
    const char *rosa() const { static const char *N[8] = {"N", "NE", "L", "SE", "S", "SO", "O", "NO"}; double a = 1.5708 - vd_; while (a < 0) a += 6.2832; return N[(int)std::lround(a / .7854) % 8]; }      // de onde o vento vem agora
    void onde(double x, double y, double r) {       // onde fica a pista no mapa e de que tamanho ela e
        cx = x; cy = y; raio = r; for (Pancada &q : p) q = {}; if (tipo == PANCADAS || tipo == TEMPORAL) { nasce(p[0], 60 + 260 * sorte()); p[0].id = 400; p[0].vida += 400; nasce(p[1], 3000 + 1800 * sorte()); prox_ = 3200 + 2400 * sorte(); }
        media(); vento = vbase; ar = alvo_ar(); umid = umido(); passo(1e-3);
    }
    void passo(double dt) {                         // dt em segundos de sessao
        const double d = dt * ritmo; t += d; hora += d / 3600; if (hora >= 24) hora -= 24;
        auto anda = [&](double &x, double a, double tau) { x += (a - x) * (1 - std::exp(-d / tau)); };
        raj_ += -raj_ / 9 * dt + std::sqrt(2 * dt / 9) * gauss(); gira_ += -gira_ / 60 * dt + std::sqrt(2 * dt / 60) * gauss(); vdir += .0025 * gauss() * std::sqrt(d);      // a direcao media roda devagar (uns 9 graus por hora (E)), sem sair do rumo escolhido de uma vez
        if (dinamico) evolui(d, anda);
        for (Pancada &q : p) if (q.r > 0) { q.x += ux() * d; q.y += uy() * d; q.id += d; if (q.id > q.vida) q = {}; }
        if (celula() > .05 && (prox_ -= d) < 0) { for (Pancada &q : p) if (q.r <= 0) { nasce(q, 2000 + 900 * sorte()); break; } prox_ = 2800 + 3000 * sorte(); }
        if ((conta_ += dt) > .05) { conta_ = 0; media(); }
        vento = std::max(0., vbase * (1 + .28 * raj_) + 5 * std::min(1., chuva / 25)); vd_ = vdir + .22 * gira_; anda(umid, umido(), 600); press = 1013 - 6 * nuvem - .3 * std::min(chuva, 20.); anda(ar, alvo_ar(), 500);
    }
    // Chuva (mm/h) e nuvem (0 a 1) em um lugar do mapa, daqui a dt segundos
    double chuva_em(double x, double y, double dt = 0) const {
        if (!molha) return 0; double s = chuva_tipo(tipo, x, y, dt) * (1 - peso()) + (destino >= 0 ? chuva_tipo(destino, x, y, dt) * peso() : 0);
        for (const Pancada &q : p) if (q.r > 0) s += celula() * forca(q, dt) * (q.pico * perfil(q, x, y, dt) * (.35 + 1.3 * campo(x * 1.6, y * 1.6, dt)) + (1 + .07 * q.pico) * cauda(q, x, y, dt) * (.4 + 1.2 * campo(x, y, dt))); return s < .04 ? 0 : s;
    }
    double nuvem_em(double x, double y, double dt = 0) const { double n = nuvem_tipo(tipo, x, y, dt) * (1 - peso()) + (destino >= 0 ? nuvem_tipo(destino, x, y, dt) * peso() : 0); for (const Pancada &q : p) if (q.r > 0) n = std::max(n, celula() * forca(q, dt) * teto(q, x, y, dt)); return std::clamp(n, 0., 1.); }
    double ux() const { return -std::cos(vdir) * (5 + 1.6 * vbase); } double uy() const { return -std::sin(vdir) * (5 + 1.6 * vbase); }      // vento la em cima, que leva a chuva (m/s)
    uint32_t semente() const { return (uint32_t)(sx_ * 7919) ^ (uint32_t)(sy_ * 104729) ^ 0x9e3779b9u; }      // nao muda durante a sessao e viaja com o clima: todos sorteiam as mesmas pocas
    double altura() const { const double G = .017453293, H = (hora - 12) * 15 * G, de = (lat < 0 ? -10 : 10) * G, f = lat * G; return std::max(0., std::sin(f) * std::sin(de) + std::cos(f) * std::cos(de) * std::cos(H)); }      // seno da altura do sol
    double calor(double n) const { const double e = altura(); return e <= 0 ? 0 : 1000 * e * std::exp(-.12 / std::max(e, .06)) * (1 - .78 * n * n); } double calor() const { return calor(nuvem); }      // W/m2 no chao
    double densidade() const { const double es = 6.11 * std::exp(17.3 * ar / (ar + 237)) * umid; return (press - .378 * es) / (287.05 * (ar + 273.15)) * 100 / 1.189; }      // em relacao ao ar de 22 C em que os carros foram acertados
    double orvalho() const { return ar - (1 - umid) * 21; }      // ponto de orvalho (C)
    double perde() const { return 45 + (altura() <= 0 ? 60 * (1 - .85 * nuvem) : 0); }      // calor que o chao manda para o ceu: noite limpa esfria mais
    double umido() const { return std::clamp(.50 + .22 * nuvem + .03 * chuva - .012 * (ar - 22) + (altura() <= 0 ? .34 : altura() < .25 ? .34 * (1 - altura() / .25) : 0), .2, .98); }
    double vx() const { return -vento * std::cos(vd_); } double vy() const { return -vento * std::sin(vd_); }      // para onde o ar anda no chao (m/s)
private:
    double raj_ = 0, gira_ = 0, vd_ = .8, prox_ = 600, conta_ = 0, sx_ = 0, sy_ = 0, troca_ = 0, dura_ = 1, base_alvo_ = 22, vbase_alvo_ = 2.5; uint32_t rng_ = 1;
    double peso() const { const double u = std::clamp(mistura, 0., 1.); return destino < 0 ? 0 : u * u * (3 - 2 * u); }      // transicao suave entre tipos
    double celula() const { auto tem = [](int k) { return k == PANCADAS || k == TEMPORAL ? 1. : 0.; }; return tem(tipo) * (1 - peso()) + (destino >= 0 ? tem(destino) * peso() : 0); }      // quanto as pancadas contam agora
    double chuva_tipo(int k, double x, double y, double dt) const { static const double C[8] = {0, 0, 0, 1.4, 7, 22, 75, 0}, L[8] = {0, 0, 0, .30, .16, .20, .02, 0}; if (C[k] <= 0) return 0; const double f = campo(x, y, dt), g = std::max(0., f - L[k]) / (1 - L[k]), m = (.5 - L[k]) / (1 - L[k]); return C[k] * std::pow(g / m, 1.4); }
    double nuvem_tipo(int k, double x, double y, double dt) const { static const double N[8] = {.04, .42, .93, .97, 1, 1, 1, .38}; return N[k] + (k == PARCIAL || k == PANCADAS ? .9 : .1) * (campo(x * 1.7 + 9e3, y * 1.7, dt) - .5); }
    double fica(int k) { static const double F[8][2] = {{720, 2100}, {720, 1800}, {600, 1500}, {600, 1500}, {600, 1500}, {360, 900}, {360, 900}, {600, 1200}}; return F[k][0] + (F[k][1] - F[k][0]) * sorte(); }      // quanto tempo cada tempo fica (s, E)
    // Clima dinamico: cadeia de transicoes entre tempos vizinhos (seco -> nublado -> pancada -> chuva -> abrindo), com mistura de minutos; temperatura e vento andam atras de alvos novos a cada troca. Pesos e tempos sao ordem de grandeza (E).
    template <class Anda> void evolui(double d, Anda anda) {
        anda(base, base_alvo_, 900); anda(vbase, vbase_alvo_, 600);
        if (destino >= 0) { mistura += d / dura_; if (mistura >= 1) { tipo = destino; destino = -1; mistura = 1; troca_ = fica(tipo); } return; }
        if ((troca_ -= d) > 0) return;
        static const struct { int para[4]; double peso[4]; } T[8] = {
            {{PARCIAL, PANCADAS, LIMPO, -1}, {.60, .15, .25, 0}}, {{LIMPO, NUBLADO, PANCADAS, -1}, {.35, .40, .25, 0}},
            {{PARCIAL, GAROA, PANCADAS, CHUVA}, {.30, .30, .25, .15}}, {{NUBLADO, CHUVA, PARCIAL, -1}, {.40, .35, .25, 0}},
            {{GAROA, TEMPORAL, NUBLADO, PANCADAS}, {.35, .25, .20, .20}}, {{CHUVA, PANCADAS, TORRENCIAL, -1}, {.50, .30, .20, 0}},
            {{TEMPORAL, CHUVA, -1, -1}, {.60, .40, 0, 0}}, {{PARCIAL, NUBLADO, CHUVA, LIMPO}, {.35, .30, .20, .15}}};
        double z = sorte(); destino = tipo; for (int i = 0; i < 4 && T[tipo].para[i] >= 0; i++) if ((z -= T[tipo].peso[i]) <= 0) { destino = T[tipo].para[i]; break; }
        if (!molha && destino > NUBLADO) destino = sorte() < .5 ? PARCIAL : NUBLADO;      // oval so muda entre secos
        if (destino == tipo) { destino = -1; troca_ = fica(tipo); return; }
        mistura = 0; dura_ = 180 + 420 * sorte();
        const bool molhado = destino >= GAROA && destino <= TORRENCIAL;
        base_alvo_ = std::clamp(base_alvo_ + (sorte() - .5) * 6 - (molhado ? 2.5 : 0), 12., 34.);
        vbase_alvo_ = std::clamp((destino == TEMPORAL || destino == TORRENCIAL ? 5 + 7 * sorte() : 9 * sorte() * sorte() + 3 * sorte()), 0., 13.);
        if ((destino == PANCADAS || destino == TEMPORAL) && prox_ > 900) prox_ = 300 + 600 * sorte();      // a celula nova ja vem a caminho durante a transicao
    }
    double sorte() { rng_ ^= rng_ << 13; rng_ ^= rng_ >> 17; rng_ ^= rng_ << 5; return (rng_ & 0xffffff) / 16777216.; } double gauss() { double s = -6; for (int i = 0; i < 12; i++) s += sorte(); return s; }
    static double h_(int i, int j) { uint32_t x = (uint32_t)(i * 73856093) ^ (uint32_t)(j * 19349663); x ^= x >> 13; x *= 0x5bd1e995; x ^= x >> 15; return (x & 0xffff) / 65535.; }
    static double onda(double x, double y) { const double a = std::floor(x), b = std::floor(y); double u = x - a, v = y - b; u = u * u * (3 - 2 * u); v = v * v * (3 - 2 * v); const int i = (int)a, j = (int)b; return (h_(i, j) * (1 - u) + h_(i + 1, j) * u) * (1 - v) + (h_(i, j + 1) * (1 - u) + h_(i + 1, j + 1) * u) * v; }
    double campo(double x, double y, double dt) const { const double T = t + dt, a = x - ux() * T + sx_, b = y - uy() * T + sy_; return std::clamp(.5 + 1.25 * (.55 * onda(a / 5200, b / 5200) + .30 * onda(a / 1700 + T / 900, b / 1700) + .15 * onda(a / 520, b / 520 - T / 300) - .5), 0., 1.); }      // manchas de 5 km a 500 m, que tambem mudam sozinhas
    double forca(const Pancada &q, double dt) const { const double i = q.id + dt; return std::clamp(i / 180, 0., 1.) * std::clamp((q.vida - i) / 240, 0., 1.); }
    // Distancia ate a borda (m, negativa dentro) e quanto o lugar esta atras do centro no sentido do vento
    double borda(const Pancada &q, double x, double y, double dt, double &tras) const { const double u = std::hypot(ux(), uy()), ex = ux() / u, ey = uy() / u, a = x - q.x - ux() * dt, b = y - q.y - uy() * dt, l = (b * ex - a * ey) / q.larga; tras = -(a * ex + b * ey); return std::sqrt(tras * tras + l * l) - q.r; }
    Pancada area(const Pancada &q) const { const double u = std::hypot(ux(), uy()), k = q.larga > 3 ? 2.5 : 1.35; return {q.x - ux() / u * (k - .9) * q.r, q.y - uy() / u * (k - .9) * q.r, k * q.r, 0, 0, 0, q.larga}; }      // linha de temporal arrasta dezenas de km de chuva fraca; pancada isolada, poucos km
    static double degrau(double d, double w) { return d > 9 * w ? 0 : 1 / (1 + std::exp(d / w)); }
    double perfil(const Pancada &q, double x, double y, double dt) const { double tr; const double d = borda(q, x, y, dt, tr); return degrau(d, 130 + .16 * q.r * std::clamp(.5 + tr / q.r, 0., 1.)); }      // frente em poucas centenas de metros, traseira se desfaz devagar
    double cauda(const Pancada &q, double x, double y, double dt) const { double tr; const Pancada g = area(q); const double d = borda(g, x, y, dt, tr); return degrau(d, 200 + .12 * g.r * std::clamp(.5 + tr / g.r, 0., 1.)); }      // chuva fraca e ampla que vem atras do nucleo
    double teto(const Pancada &q, double x, double y, double dt) const { double a, b; const Pancada g = area(q); return std::max(degrau(borda(q, x, y, dt, a) - 1500, 350), degrau(borda(g, x, y, dt, b) - 1200, 500)); }      // a nuvem chega antes da chuva
    void nasce(Pancada &q, double chega) { const bool li = tipo == TEMPORAL || destino == TEMPORAL; const double u = std::hypot(ux(), uy()), z = sorte(), r = 2500 + 3500 * z, a = li ? 4 + 4 * sorte() : 1 + 1.2 * sorte(), l = .75 * r * a * (2 * sorte() - 1), f = sorte(), fr = r * std::sqrt(1 - .5625 * std::pow(l / (.75 * r * a), 2)), d = u * chega + fr + raio; q = {cx - ux() / u * d - uy() / u * l, cy - uy() / u * d + ux() / u * l, r, (li ? 25 : 8) + (li ? 50 : 60) * f * f, 0, chega + (7 * r + 2 * raio) / u + 600, a}; }
    void media() { double c = 0, n = 0; for (int i = 0; i < 9; i++) { const double x = cx + (i % 3 - 1) * raio * .6, y = cy + (i / 3 - 1) * raio * .6; c += chuva_em(x, y); n += nuvem_em(x, y); } chuva = c / 9; nuvem = n / 9; }
    double alvo_ar() const { return base - 4.5 * (1 - std::cos((hora - 15) / 24 * 6.2832)) - 2.0 * (nuvem - .1) - .12 * std::min(chuva, 25.); }
};
