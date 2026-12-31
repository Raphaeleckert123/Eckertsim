// Tempo: ar, umidade, vento, nuvem, pressao e chuva durante a sessao. A chuva e um campo no espaco, em metros: faixas e pancadas que o vento de cima
// empurra por cima da pista. A borda da frente e marcada: por um ou dois minutos chove em uma curva e nao na outra. O asfalto (temperatura e agua por trecho) fica no Piso.
// Contas de fisica conhecida (gas ideal, balanco de calor); tamanhos tipicos (nucleo de 5 a 12 km, chuva fraca atras por mais 10 a 30 km, linha de temporal de dezenas de km) e coeficientes do asfalto sao ordem de grandeza (E).
// Regime climatico (docs/clima-regiao-e-meteorologia-real.md): com mes dado e latitude sul, o aleatorio sorteia um regime da regiao das pistas gauchas
// (convectivo de verao a tarde, frontal com sequencia abafamento -> linha -> chuva -> minuano, temporal de primavera, minuano pos-frontal, nevoeiro de
// manha de inverno, ciclone raro) e a evolucao segue o regime, nao uma cadeia unica. Pesos sao (E): a pesquisa sustenta o desenho e as faixas, nao
// probabilidades medidas. Sem mes (mes = 0) vale a cadeia antiga, intacta. Meteorologia real semeia o estado inicial (semeia/semeia_celula, vindos de
// meteo.h: Open-Meteo + radar RainViewer, sem chave, buscados antes da sessao); durante a corrida a engine evolui sozinha, sem rede.
// GUIA DE LEITURA -- Clima (atmosfera da sessao)
// Simula: temperatura/umidade do ar, vento, nuvem, pressao e chuva como campo no espaco (frentes e pancadas que andam).
// Nao simula: agua e temperatura do asfalto (isso e o Piso), rede (meteo.h so semeia o comeco) nem desenho do ceu.
// Entradas: comeca(tipo, temp C, vento m/s, hora, latitude, molha, semente, dir rad de onde o vento vem, mes, desconto C);
//   onde(x, y, raio) diz onde a pista fica no mapa (m); passo(dt) avanca dt segundos de sessao (vezes ritmo).
// Saidas: ar (C), umid/nuvem (0 a 1), vento (m/s), vdir (rad), chuva media (mm/h); chuva_em/nuvem_em por ponto do mapa;
//   calor (W/m2), densidade (relativa ao ar de acerto), orvalho (C), vx/vy e ux/uy (vento no chao e la em cima, m/s).
// Parametros: base = temperatura de referencia do meio da tarde (sobe: tarde mais quente); vbase = vento medio;
//   ritmo acelera o relogio do tempo; molha=false zera a chuva (oval); mes+latitude sul ligam o regime climatico regional.
// Onde mexer: intensidade por tipo em chuva_tipo, duracao em fica, sequencia do regime em sorteia_regime/proximo_regime,
//   nascimento e perfil das pancadas em nasce/perfil/cauda. Teto: pesos e tamanhos sao ordem de grandeza (E), nao previsao.
#pragma once
#include <algorithm>
#include <cmath>
#include <cstdint>
struct Clima {
    enum Tipo { LIMPO, PARCIAL, NUBLADO, GAROA, CHUVA, TEMPORAL, TORRENCIAL, PANCADAS, ALEATORIO, REAL };      // ALEATORIO e REAL so existem no menu: sorteiam/semeiam o comeco e seguem dinamicos na sessao (dinamico=true)
    enum Regime { REG_NENHUM, REG_CONVECTIVO, REG_FRONTAL, REG_TEMPORAL_PRIM, REG_MINUANO, REG_NEVOEIRO, REG_CICLONE };
    struct Pancada { double x = 0, y = 0, r = 0, pico = 0, id = 0, vida = 0, larga = 1; int semeada = 0; };      // r: do centro a borda no sentido do vento (m); larga: quantas vezes maior de lado; semeada: veio do radar, chove mesmo com tipo seco (celula chegando)
    int tipo = LIMPO, destino = -1; bool molha = true, dinamico = false; double mistura = 1;      // destino/mistura: transicao em curso do clima dinamico (0 = tipo atual, 1 = destino)            // molha: a pista corre com chuva (oval nao)
    double base = 22, vbase = 2.5, hora = 10, lat = -30, ritmo = 1;      // temperatura do ar pedida (C, ao meio da tarde), vento medio (m/s), hora do dia, latitude, velocidade do relogio
    double ar = 22, umid = .55, vento = 2.5, vdir = .8, nuvem = .1, chuva = 0, press = 1013, t = 0;      // nuvem e chuva (mm/h): media na area da pista
    double cx = 0, cy = 0, raio = 600; Pancada p[6];
    int mes = 0, regime = REG_NENHUM, fonte = 0;      // mes 1..12 (0 = sem regime, cadeia antiga); fonte: 0 procedural, 1 Open-Meteo, 2 Open-Meteo + radar, 3 cache
    Pancada pend[3]; int npend = 0; double umid0 = -1;      // celulas semeadas relativas a pista (x leste, y norte, id = segundos ate a borda chegar), materializadas depois; umidade semeada em umid0
    // dir: direcao de onde o vento vem, em radianos no mapa (x leste, y norte); -1 sorteia. Com k == ALEATORIO sorteia tipo, temperatura e vento (pesos e
    // faixas sao ordem de grandeza (E)); com mes e latitude sul o sorteio e por regime climatico da regiao; desconto: pista mais fria que a normal de
    // Porto Alegre (Guapore, ~2,5 C). Com k == REAL o comeco e o mesmo sorteio por regime (fallback offline) ate semeia() por o estado real por cima.
    // Em oval, so tempo seco.
    void comeca(int k, double temp, double v, double h, double la, bool m, unsigned sem, double dir = -1, int mes_ = 0, double desconto = 0) { *this = Clima(); tipo = k; base = temp; vbase = v; hora = h; lat = la; molha = m; mes = mes_; desconto_ = desconto; rng_ = sem * 2654435761u + 12345;
        if (tipo == ALEATORIO || tipo == REAL) { dinamico = true;
            if (mes >= 1 && mes <= 12 && lat < 0) sorteia_regime();
            else { static const double P[8] = {.25, .25, .15, .08, .12, .05, .02, .08}; double z = sorte(), soma = 0; tipo = PANCADAS; for (int i = 0; i < 8; i++) if ((soma += P[i]) > z) { tipo = i; break; } if (!molha && tipo > NUBLADO) tipo = sorte() < .45 ? LIMPO : sorte() < .64 ? PARCIAL : NUBLADO; base = 14 + 18 * sorte(); vbase = 9 * sorte() * sorte() + 4 * sorte(); base_alvo_ = base; vbase_alvo_ = vbase; troca_ = fica(tipo); }
        }
        if (!molha && tipo > NUBLADO) tipo = NUBLADO;      // oval nao corre molhado, nem pedindo
        vdir = dir >= 0 ? dir : vdir_sorteado_ ? vdir : 6.2832 * sorte(); if (dir >= 0) { vdir_alvo_ = dir; tem_vdir_alvo_ = regime != REG_NENHUM; } sx_ = 4e4 * sorte(); sy_ = 4e4 * sorte(); onde(0, 0, 600); }
    // Semeadura de meteorologia real (meteo.h): estado inicial medido, evolucao da engine dai em diante. base_ ja vem convertida para "meio da tarde";
    // dir_ em radianos no mapa (-1 mantem); ux_/uy_ e o vento de cima que desloca a chuva (radar/altitude), 0,0 mantem o derivado do vento de superficie.
    void semeia(int tipo_, double base_, double vento_, double dir_, double umid_, double nuvem_, int regime_, double ux_, double uy_, int fonte_, double rajada = 0) {
        dinamico = true; tipo = tipo_; destino = -1; mistura = 1; base = base_alvo_ = std::clamp(base_, 2., 42.); vbase = vbase_alvo_ = std::clamp(vento_, 0., 16.);
        if (dir_ >= 0) { vdir = dir_; vdir_alvo_ = dir_; tem_vdir_alvo_ = regime_ == REG_FRONTAL || regime_ == REG_MINUANO || regime_ == REG_CICLONE; }
        umid = umid0 = std::clamp(umid_, .1, .99); umid_base_ = std::clamp(umid_ - .22 * nuvem_, .22, .8); nuvem = std::clamp(nuvem_, 0., 1.);
        regime = regime_; fonte = fonte_; regime_on_ = true; ref_ = base; fase_ = regime == REG_FRONTAL ? (tipo == TEMPORAL ? 1 : tipo >= GAROA && tipo <= TORRENCIAL ? 2 : 0) : 0;
        if (std::hypot(ux_, uy_) >= 2) { ux0_ = ux_; uy0_ = uy_; tem_u_ = true; }
        raj_amp_ = rajada > vento_ && vento_ > .5 ? std::clamp(rajada / vento_, 1., 2.2) : 1;
        if (!molha && tipo > NUBLADO) tipo = NUBLADO; troca_ = fica(tipo); }
    void semeia_celula(double dx, double dy, double r, double pico, double larga, double chega) { if (npend >= 3 || !molha) return; pend[npend++] = {dx, dy, std::clamp(r, 800., 25000.), std::clamp(pico, 1., 90.), std::clamp(chega, 0., 7200.), 0, std::clamp(larga, 1., 8.), 1}; }
    static double rumo(int i) { return 1.5708 - (i - 1) * .7854; }      // menu 1..8 (norte, nordeste, ..., noroeste) para o vdir interno
    static double de_graus(double g) { return (90 - g) * .017453293; }      // graus de bussola (de onde o vento vem: N 0, L 90, S 180, O 270) para o vdir interno
    const char *rosa() const { static const char *N[8] = {"N", "NE", "L", "SE", "S", "SO", "O", "NO"}; double a = 1.5708 - vd_; while (a < 0) a += 6.2832; return N[(int)std::lround(a / .7854) % 8]; }      // de onde o vento vem agora
    void onde(double x, double y, double r) {       // onde fica a pista no mapa e de que tamanho ela e
        cx = x; cy = y; raio = r; for (Pancada &q : p) q = {};
        if (molha && npend > 0) { const double u = std::max(2., std::hypot(ux(), uy())); for (int i = 0; i < npend && i < 6; i++) { Pancada q = pend[i]; const double chega = q.id; q.x += cx; q.y += cy; q.id = 400; q.vida = 400 + chega + (7 * q.r + 2 * raio) / u + 900; p[i] = q; } prox_ = 2800 + 3000 * sorte(); }
        else if (tipo == PANCADAS || tipo == TEMPORAL) { nasce(p[0], 60 + 260 * sorte()); p[0].id = 400; p[0].vida += 400; nasce(p[1], 3000 + 1800 * sorte()); prox_ = 3200 + 2400 * sorte(); }
        media(); vento = vbase; ar = alvo_ar(); umid = umid0 >= 0 ? umid0 : umido(); passo(1e-3);
    }
    void passo(double dt) {                         // dt em segundos de sessao
        const double d = dt * ritmo; t += d; hora += d / 3600; if (hora >= 24) hora -= 24;
        auto anda = [&](double &x, double a, double tau) { x += (a - x) * (1 - std::exp(-d / tau)); };
        raj_ += -raj_ / 9 * dt + std::sqrt(2 * dt / 9) * gauss(); gira_ += -gira_ / 60 * dt + std::sqrt(2 * dt / 60) * gauss();
        if (tem_vdir_alvo_) { double dif = vdir_alvo_ - vdir; while (dif > 3.14159265) dif -= 6.2831853; while (dif < -3.14159265) dif += 6.2831853; vdir += dif * (1 - std::exp(-d / 1200)) + .0012 * gauss() * std::sqrt(d); }      // sequencia frontal: o vento vira N/NO -> S/SO ao longo da sessao
        else vdir += .0025 * gauss() * std::sqrt(d);      // a direcao media roda devagar (uns 9 graus por hora (E)), sem sair do rumo escolhido de uma vez
        if (tem_u_) { const double m = 5 + 1.6 * vbase; anda(ux0_, -std::cos(vdir) * m, 5400); anda(uy0_, -std::sin(vdir) * m, 5400); }      // o vento de cima semeado relaxa devagar para o derivado (a frente vira e ele acompanha)
        if (dinamico) { chegada(); evolui(d, anda); }
        for (Pancada &q : p) if (q.r > 0) { q.x += ux() * d; q.y += uy() * d; q.id += d; if (q.id > q.vida) q = {}; }
        if (celula() > .05 && (prox_ -= d) < 0) { if (regime == REG_CONVECTIVO && (hora < 12.5 || hora > 20.5)) prox_ = 600;      // pancada de verao nasce a tarde: de manha nao nasce celula nova
            else { for (Pancada &q : p) if (q.r <= 0) { nasce(q, 2000 + 900 * sorte()); break; } prox_ = 2800 + 3000 * sorte(); } }
        if ((conta_ += dt) > .05) { conta_ = 0; media(); }
        vento = std::max(0., vbase * (1 + .28 * raj_amp_ * raj_) + 5 * std::min(1., chuva / 25)); vd_ = vdir + .22 * gira_; anda(umid, umido(), 600); press = 1013 - 6 * nuvem - .3 * std::min(chuva, 20.); anda(ar, alvo_ar(), 500);
    }
    // Chuva (mm/h) e nuvem (0 a 1) em um lugar do mapa, daqui a dt segundos
    double chuva_em(double x, double y, double dt = 0) const {
        if (!molha) return 0; double s = chuva_tipo(tipo, x, y, dt) * (1 - peso()) + (destino >= 0 ? chuva_tipo(destino, x, y, dt) * peso() : 0);
        for (const Pancada &q : p) if (q.r > 0) { const double w = q.semeada ? 1 : celula(); if (w > 0) s += w * forca(q, dt) * (q.pico * perfil(q, x, y, dt) * (.35 + 1.3 * campo(x * 1.6, y * 1.6, dt)) + (1 + .07 * q.pico) * cauda(q, x, y, dt) * (.4 + 1.2 * campo(x, y, dt))); } return s < .04 ? 0 : s;
    }
    double nuvem_em(double x, double y, double dt = 0) const { double n = nuvem_tipo(tipo, x, y, dt) * (1 - peso()) + (destino >= 0 ? nuvem_tipo(destino, x, y, dt) * peso() : 0); for (const Pancada &q : p) if (q.r > 0) { const double w = q.semeada ? 1 : celula(); if (w > 0) n = std::max(n, w * forca(q, dt) * teto(q, x, y, dt)); } return std::clamp(n, 0., 1.); }
    double ux() const { return tem_u_ ? ux0_ : -std::cos(vdir) * (5 + 1.6 * vbase); } double uy() const { return tem_u_ ? uy0_ : -std::sin(vdir) * (5 + 1.6 * vbase); }      // vento la em cima, que leva a chuva (m/s)
    uint32_t semente() const { return (uint32_t)(sx_ * 7919) ^ (uint32_t)(sy_ * 104729) ^ 0x9e3779b9u; }      // nao muda durante a sessao e viaja com o clima: todos sorteiam as mesmas pocas
    double altura() const { const double G = .017453293, H = (hora - 12) * 15 * G, de = (lat < 0 ? -10 : 10) * G, f = lat * G; return std::max(0., std::sin(f) * std::sin(de) + std::cos(f) * std::cos(de) * std::cos(H)); }      // seno da altura do sol
    double calor(double n) const { const double e = altura(); return e <= 0 ? 0 : 1000 * e * std::exp(-.12 / std::max(e, .06)) * (1 - .78 * n * n); } double calor() const { return calor(nuvem); }      // W/m2 no chao
    double densidade() const { const double es = 6.11 * std::exp(17.3 * ar / (ar + 237)) * umid; return (press - .378 * es) / (287.05 * (ar + 237.15)) * 100 / 1.189; }      // em relacao ao ar de 22 C em que os carros foram acertados
    double orvalho() const { const double g = std::log(std::max(umid, .02)) + 17.27 * ar / (ar + 237.3); return 237.3 * g / (17.27 - g); }      // ponto de orvalho (C)
    double perde() const { return 45 + (altura() <= 0 ? 60 * (1 - .85 * nuvem) : 0); }      // calor que o chao manda para o ceu: noite limpa esfria mais
    double umido() const { return std::clamp((umid_base_ >= 0 ? umid_base_ : .50) + .22 * nuvem + .03 * chuva - .012 * (ar - 22) + (altura() <= 0 ? .34 : altura() < .25 ? .34 * (1 - altura() / .25) : 0), .2, .98); }      // umid_base_: regiao umida (0,6+) ou minuano seco (0,3)
    double vx() const { return -vento * std::cos(vd_); } double vy() const { return -vento * std::sin(vd_); }      // para onde o ar anda no chao (m/s)
    bool sao() const { for (double x : {raj_, gira_, vd_, prox_, conta_, sx_, sy_, troca_, dura_, base_alvo_, vbase_alvo_, desconto_, vdir_alvo_, ux0_, uy0_, umid_base_, raj_amp_, ref_, mistura, base, vbase, hora, lat, ritmo, ar, umid, vento, vdir, nuvem, chuva, press, t, cx, cy, raio}) if (!(std::fabs(x) < 1e9)) return false; for (auto *v : {p, pend}) for (int i = 0; i < (v == p ? 6 : 3); i++) for (double x : {v[i].x, v[i].y, v[i].r, v[i].pico, v[i].id, v[i].vida, v[i].larga}) if (!(std::fabs(x) < 1e9)) return false; return fase_ >= 0 && fase_ <= 8 && ritmo >= 0 && ritmo <= 1000; }      // estado que veio pela rede: nada absurdo entra na conta
private:
    double raj_ = 0, gira_ = 0, vd_ = .8, prox_ = 600, conta_ = 0, sx_ = 0, sy_ = 0, troca_ = 0, dura_ = 1, base_alvo_ = 22, vbase_alvo_ = 2.5; uint32_t rng_ = 1;
    int fase_ = 0; double desconto_ = 0, vdir_alvo_ = 0, ux0_ = 0, uy0_ = 0, umid_base_ = -1, raj_amp_ = 1; bool tem_vdir_alvo_ = false, tem_u_ = false, vdir_sorteado_ = false, regime_on_ = false; double ref_ = 0;      // ref_: temperatura de referencia do regime (normal do mes ou base semeada)
    double peso() const { const double u = std::clamp(mistura, 0., 1.); return destino < 0 ? 0 : u * u * (3 - 2 * u); }      // transicao suave entre tipos
    double celula() const { auto tem = [](int k) { return k == PANCADAS || k == TEMPORAL ? 1. : 0.; }; return tem(tipo) * (1 - peso()) + (destino >= 0 ? tem(destino) * peso() : 0); }      // quanto as pancadas sorteadas contam agora (semeadas contam sempre)
    double chuva_tipo(int k, double x, double y, double dt) const { static const double C[8] = {0, 0, 0, 1.4, 7, 22, 75, 0}, L[8] = {0, 0, 0, .30, .16, .20, .02, 0}; if (C[k] <= 0) return 0; const double f = campo(x, y, dt), g = std::max(0., f - L[k]) / (1 - L[k]), m = (.5 - L[k]) / (1 - L[k]); return C[k] * std::pow(g / m, 1.4); }
    double nuvem_tipo(int k, double x, double y, double dt) const { static const double N[8] = {.04, .42, .93, .97, 1, 1, 1, .38}; return N[k] + (k == PARCIAL || k == PANCADAS ? .9 : .1) * (campo(x * 1.7 + 9e3, y * 1.7, dt) - .5); }
    double fica(int k) { static const double F[8][2] = {{720, 2100}, {720, 1800}, {600, 1500}, {600, 1500}, {600, 1500}, {360, 900}, {360, 900}, {600, 1200}}; double a = F[k][0], b = F[k][1];
        if (regime == REG_FRONTAL) { if (k == CHUVA) { a = 1200; b = 2700; } else if (k == GAROA) { a = 900; b = 2100; } else if (k == TEMPORAL) { a = 600; b = 1200; } }
        else if (regime == REG_CONVECTIVO && k == PANCADAS) { a = 900; b = 1800; }
        else if (regime == REG_NEVOEIRO && (k == GAROA || k == NUBLADO)) { a = 1500; b = 2700; }      // nevoeiro de vale segura a manha, dissipa perto das 10h
        else if (regime == REG_MINUANO) { a = 1800; b = 3600; }
        else if (regime == REG_CICLONE && (k == CHUVA || k == TEMPORAL)) { a = 1500; b = 3000; }
        return a + (b - a) * sorte(); }      // quanto tempo cada tempo fica (s, E); chuva frontal e minuano ficam mais que pancada
    // Normais INMET 1991-2020 de Porto Alegre (proxy Taruma/Velopark; Guapore entra pelo desconto): maxima, minima e umidade medias por mes
    double normal_max() const { static const double M[12] = {31, 30.5, 29.2, 26.4, 22.6, 20.3, 19.7, 21.8, 22.8, 25.2, 27.7, 30}; return (mes >= 1 && mes <= 12 ? M[mes - 1] : 26) - desconto_; }
    double normal_umid() const { static const double U[12] = {.73, .749, .757, .778, .815, .828, .813, .782, .774, .76, .721, .714}; return mes >= 1 && mes <= 12 ? U[mes - 1] : .76; }
    int escolhe(const int *para, const double *peso_, int n) { double z = sorte(), soma = 0; for (int i = 0; i < n; i++) soma += peso_[i]; z *= soma; for (int i = 0; i < n; i++) if ((z -= peso_[i]) <= 0) return para[i]; return para[n - 1]; }
    // Sorteio do regime do dia pela estacao e hora (pesos E, docs secao 6): pancada so a tarde de verao, nevoeiro so manha de inverno, torrencial so
    // como cauda de ciclone. O resto e tempo firme comum de leste/sudeste (REG_NENHUM), que e o dia tipico da regiao.
    void sorteia_regime() {
        const bool verao = mes == 11 || mes == 12 || mes <= 3, inverno = mes >= 6 && mes <= 8, primavera = mes >= 9 && mes <= 11;
        const bool tarde = hora >= 13 && hora < 20, manha = hora >= 4.5 && hora < 10.5;
        const int R[7] = {REG_NENHUM, REG_CONVECTIVO, REG_FRONTAL, REG_TEMPORAL_PRIM, REG_MINUANO, REG_NEVOEIRO, REG_CICLONE};
        double w[7] = {1.0,
            verao ? (tarde ? .85 : .30) : .04,
            primavera ? .62 : verao ? .30 : .55,
            primavera ? .28 : .05,
            mes >= 4 && mes <= 9 ? .34 : .10,
            manha ? (inverno ? .55 : mes == 5 || (desconto_ >= 2 && (mes == 4 || mes == 8)) ? .30 : .06) : .01,
            .012};
        regime = escolhe(R, w, 7); fase_ = 0; regime_on_ = true; ref_ = normal_max();
        const double mx = normal_max(); umid_base_ = normal_umid() - .13; raj_amp_ = 1;
        auto vento_de = [&](double g0, double g1, double v0, double v1) { vdir = de_graus(g0 + (g1 - g0) * sorte()); vdir_sorteado_ = true; vbase = v0 + (v1 - v0) * sorte(); };
        switch (regime) {
        case REG_CONVECTIVO: { const int T[3] = {PANCADAS, PARCIAL, LIMPO}; const double P[3] = {tarde ? .45 : hora >= 20 && hora < 22 ? .15 : 0, .38, .40}; tipo =      /* de manha a pancada ainda nao nasceu */ escolhe(T, P, 3); base = mx + 1.5 + (sorte() - .5) * 4; vento_de(80, 160, 1.5, 4); vdir_alvo_ = de_graus(122); umid_base_ = .58; break; }
        case REG_FRONTAL: { const double f = sorte(); fase_ = f < .35 ? 0 : f < .55 ? 1 : 2;      // pre-frontal abafado, linha, ou chuva atras da frente
            if (fase_ == 0) { const int T[2] = {NUBLADO, PARCIAL}; const double P[2] = {.6, .4}; tipo = escolhe(T, P, 2); base = mx + 2 + (sorte() - .5) * 3; vento_de(310, 385, 4, 7); vdir_alvo_ = de_graus(337); }
            else if (fase_ == 1) { const int T[2] = {TEMPORAL, CHUVA}; const double P[2] = {.5, .5}; tipo = escolhe(T, P, 2); base = mx - 1 + (sorte() - .5) * 3; vento_de(270, 330, 6, 10); vdir_alvo_ = de_graus(280); raj_amp_ = 1.3; }
            else { const int T[3] = {CHUVA, GAROA, NUBLADO}; const double P[3] = {.6, .25, .15}; tipo = escolhe(T, P, 3); base = mx - 4 + (sorte() - .5) * 3; vento_de(225, 290, 5, 8); vdir_alvo_ = de_graus(247); }
            umid_base_ = .66; tem_vdir_alvo_ = true; break; }
        case REG_TEMPORAL_PRIM: { const int T[3] = {TEMPORAL, CHUVA, NUBLADO}; const double P[3] = {.45, .3, .25}; tipo = escolhe(T, P, 3); base = mx + 1 + (sorte() - .5) * 3; vento_de(300, 360, 5, 9); vdir_alvo_ = de_graus(330); tem_vdir_alvo_ = true; umid_base_ = .64; raj_amp_ = 1.4; break; }
        case REG_MINUANO: { const int T[2] = {LIMPO, PARCIAL}; const double P[2] = {.65, .35}; tipo = escolhe(T, P, 2); base = mx - 5 + (sorte() - .5) * 4; vento_de(175, 230, 6, 10); vdir_alvo_ = de_graus(202); tem_vdir_alvo_ = true; umid_base_ = .30; raj_amp_ = 1.35; break; }
        case REG_NEVOEIRO: { const int T[3] = {GAROA, NUBLADO, PARCIAL}; const double P[3] = {hora < 10 ? .45 : .05, .4, hora < 10 ? .15 : .55}; tipo = escolhe(T, P, 3); base = mx - 4 + (sorte() - .5) * 3; vento_de(0, 360, .5, 2); umid_base_ = .76; break; }
        case REG_CICLONE: { const int T[3] = {CHUVA, TEMPORAL, TORRENCIAL}; const double P[3] = {.55, .35, .10}; tipo = escolhe(T, P, 3); base = mx - 3 + (sorte() - .5) * 3; vento_de(90, 220, 9, 14); vdir_alvo_ = vdir; tem_vdir_alvo_ = true; umid_base_ = .70; raj_amp_ = 1.6; break; }
        default: { const int T[3] = {LIMPO, PARCIAL, NUBLADO}; const double P[3] = {.45, .4, .15}; tipo = escolhe(T, P, 3); base = mx + (sorte() - .5) * 6; vento_de(70, 165, 1.5, 4.5); vdir_alvo_ = de_graus(122); break; } }
        if (!molha && tipo > NUBLADO) { regime = sorte() < .4 ? REG_MINUANO : REG_NENHUM; tipo = sorte() < .6 ? LIMPO : PARCIAL; if (regime == REG_MINUANO) { umid_base_ = .30; raj_amp_ = 1.35; } }
        base = std::clamp(base, 8., 38.); base_alvo_ = base; vbase_alvo_ = vbase; troca_ = fica(tipo);
    }
    // Celula semeada (radar) alcancando a pista com o tipo ainda seco: a sessao vira para pancada/linha na chegada, nao antes
    void chegada() { if (destino >= 0 || tipo > NUBLADO) return; for (const Pancada &q : p) if (q.r > 0 && q.semeada && std::hypot(q.x - cx, q.y - cy) - q.r <= raio) { muda_para(regime == REG_FRONTAL || q.larga > 3 ? TEMPORAL : PANCADAS); if (regime == REG_FRONTAL) fase_ = std::max(fase_, 1); return; } }
    void muda_para(int dest) { if (!molha && dest > NUBLADO) dest = sorte() < .5 ? PARCIAL : NUBLADO; if (dest == tipo) { troca_ = fica(tipo); return; } destino = dest; mistura = 0; dura_ = 180 + 420 * sorte(); if ((destino == PANCADAS || destino == TEMPORAL) && prox_ > 900) prox_ = 300 + 600 * sorte(); }
    // Clima dinamico: cadeia de transicoes entre tempos vizinhos (seco -> nublado -> pancada -> chuva -> abrindo), com mistura de minutos; temperatura e vento andam atras de alvos novos a cada troca. Pesos e tempos sao ordem de grandeza (E). Com regime, a tabela e a do regime (docs secao 6.2).
    template <class Anda> void evolui(double d, Anda anda) {
        anda(base, base_alvo_, 900); anda(vbase, vbase_alvo_, 600);
        if (destino >= 0) { mistura += d / dura_; if (mistura >= 1) { tipo = destino; destino = -1; mistura = 1; troca_ = fica(tipo); } return; }
        if ((troca_ -= d) > 0) return;
        muda_para(regime_on_ ? proximo_regime() : proximo_legado());
    }
    int proximo_legado() {
        static const struct { int para[4]; double peso[4]; } T[8] = {
            {{PARCIAL, PANCADAS, LIMPO, -1}, {.60, .15, .25, 0}}, {{LIMPO, NUBLADO, PANCADAS, -1}, {.35, .40, .25, 0}},
            {{PARCIAL, GAROA, PANCADAS, CHUVA}, {.30, .30, .25, .15}}, {{NUBLADO, CHUVA, PARCIAL, -1}, {.40, .35, .25, 0}},
            {{GAROA, TEMPORAL, NUBLADO, PANCADAS}, {.35, .25, .20, .20}}, {{CHUVA, PANCADAS, TORRENCIAL, -1}, {.50, .30, .20, 0}},
            {{TEMPORAL, CHUVA, -1, -1}, {.60, .40, 0, 0}}, {{PARCIAL, NUBLADO, CHUVA, LIMPO}, {.35, .30, .20, .15}}};
        double z = sorte(); int dest = tipo; for (int i = 0; i < 4 && T[tipo].para[i] >= 0; i++) if ((z -= T[tipo].peso[i]) <= 0) { dest = T[tipo].para[i]; break; }
        const bool molhado = dest >= GAROA && dest <= TORRENCIAL;
        base_alvo_ = std::clamp(base_alvo_ + (sorte() - .5) * 6 - (molhado ? 2.5 : 0), 12., 34.);
        vbase_alvo_ = std::clamp((dest == TEMPORAL || dest == TORRENCIAL ? 5 + 7 * sorte() : 9 * sorte() * sorte() + 3 * sorte()), 0., 13.);
        return dest;
    }
    int proximo_regime() {
        const bool tarde = hora >= 13 && hora < 20.5;
        auto tab = [&](const int *para, const double *peso_, int n) { return escolhe(para, peso_, n); };
        int dest = tipo;
        switch (regime) {
        case REG_CONVECTIVO: {      // manha de sol, cumulus a tarde, pancada curta e abre de novo; chuva continua longa nao nasce sem frente
            if (tipo == LIMPO) { const int T[3] = {PARCIAL, PANCADAS, LIMPO}; const double P[3] = {.62, tarde ? .33 : 0, .30}; dest = tab(T, P, 3); }
            else if (tipo == PARCIAL) { const int T[3] = {PANCADAS, LIMPO, NUBLADO}; const double P[3] = {tarde ? .55 : 0, .30, .20}; dest = tab(T, P, 3); }
            else if (tipo == PANCADAS) { const int T[3] = {PARCIAL, LIMPO, PANCADAS}; const double P[3] = {.58, .27, tarde ? .22 : 0}; dest = tab(T, P, 3); }
            else if (tipo == NUBLADO) { const int T[2] = {PARCIAL, PANCADAS}; const double P[2] = {.6, tarde ? .4 : 0}; dest = tab(T, P, 2); }
            else { const int T[2] = {PANCADAS, PARCIAL}; const double P[2] = {.6, .4}; dest = tab(T, P, 2); }
            base_alvo_ = std::clamp(base_alvo_ + (sorte() - .5) * 2 - (dest == PANCADAS ? 2 : 0), ref_ - 6, 38.); vbase_alvo_ = 1.5 + 2.5 * sorte(); vdir_alvo_ = de_graus(122); umid_base_ = .58; break; }
        case REG_FRONTAL: {      // sequencia: abafamento N/NO -> linha -> chuva atras -> abre com vento virando S/SO e temperatura caindo (minuano)
            if (fase_ == 0) { if (tipo == PARCIAL) dest = NUBLADO; else { const int T[3] = {GAROA, CHUVA, TEMPORAL}; const double P[3] = {.35, .3, .35}; dest = tab(T, P, 3); }
                if (dest == TEMPORAL) { fase_ = 1; vdir_alvo_ = de_graus(280); raj_amp_ = 1.3; } else if (dest >= GAROA) { fase_ = 2; vdir_alvo_ = de_graus(247); base_alvo_ -= 3 + 3 * sorte(); }
                vbase_alvo_ = 5 + 3 * sorte(); }
            else if (fase_ == 1) { const int T[2] = {CHUVA, GAROA}; const double P[2] = {.75, .25}; dest = tab(T, P, 2); fase_ = 2; vdir_alvo_ = de_graus(247); base_alvo_ -= 3 + 3 * sorte(); vbase_alvo_ = 5 + 3 * sorte(); raj_amp_ = 1.15; }
            else { if (tipo == CHUVA) { const int T[3] = {GAROA, NUBLADO, CHUVA}; const double P[3] = {.45, .3, .25}; dest = tab(T, P, 3); }
                else if (tipo == GAROA) { const int T[3] = {NUBLADO, CHUVA, PARCIAL}; const double P[3] = {.55, .2, .25}; dest = tab(T, P, 3); }
                else if (tipo == TEMPORAL) dest = CHUVA;
                else { const int T[3] = {PARCIAL, GAROA, LIMPO}; const double P[3] = {.6, .2, .2}; dest = tab(T, P, 3); }
                if (dest == PARCIAL || dest == LIMPO) { regime = REG_MINUANO; fase_ = 3; vdir_alvo_ = de_graus(202); tem_vdir_alvo_ = true; umid_base_ = .30; raj_amp_ = 1.35; base_alvo_ -= 2; vbase_alvo_ = 6 + 4 * sorte(); }
                else vbase_alvo_ = 4.5 + 3 * sorte(); }
            base_alvo_ = std::clamp(base_alvo_, ref_ - 14, 38.); umid_base_ = regime == REG_FRONTAL ? .66 : umid_base_; break; }
        case REG_TEMPORAL_PRIM: {      // linha de primavera passa e vira chuva frontal atras dela
            if (tipo == TEMPORAL) { const int T[2] = {CHUVA, PANCADAS}; const double P[2] = {.65, .35}; dest = tab(T, P, 2); }
            else if (tipo == CHUVA || tipo == PANCADAS) { const int T[2] = {GAROA, NUBLADO}; const double P[2] = {.5, .5}; dest = tab(T, P, 2); }
            else { const int T[2] = {TEMPORAL, CHUVA}; const double P[2] = {.55, .45}; dest = tab(T, P, 2); }
            if (dest == GAROA || dest == NUBLADO) { regime = REG_FRONTAL; fase_ = 2; vdir_alvo_ = de_graus(247); }
            base_alvo_ = std::clamp(base_alvo_ - 1.5, ref_ - 12, 38.); vbase_alvo_ = 5 + 4 * sorte(); break; }
        case REG_MINUANO: {      // seco, frio e ventoso de S/SO: nao volta a chover na sessao, salvo nova frente horas depois
            if (t > 10800 && sorte() < .08) { regime = REG_FRONTAL; fase_ = 0; dest = NUBLADO; vdir_alvo_ = de_graus(337); umid_base_ = .6; base_alvo_ += 4; vbase_alvo_ = 4 + 3 * sorte(); break; }
            dest = tipo == LIMPO ? PARCIAL : LIMPO; if (sorte() < .35) dest = tipo;
            base_alvo_ = std::clamp(base_alvo_ + (sorte() - .5) * 1.5, ref_ - 14, ref_ - 1); vbase_alvo_ = 5.5 + 4 * sorte(); vdir_alvo_ = de_graus(202); tem_vdir_alvo_ = true; umid_base_ = .30; raj_amp_ = 1.35; break; }
        case REG_NEVOEIRO: {      // dissipa ao longo da manha e a pista seca; nunca vira temporal
            if (tipo == GAROA) { const int T[2] = {NUBLADO, PARCIAL}; const double P[2] = {hora >= 9.5 ? .25 : .5, hora >= 9.5 ? .75 : .5}; dest = tab(T, P, 2); }
            else if (tipo == NUBLADO) { const int T[2] = {PARCIAL, LIMPO}; const double P[2] = {.7, .3}; dest = tab(T, P, 2); }
            else { const int T[2] = {LIMPO, PARCIAL}; const double P[2] = {.7, .3}; dest = tab(T, P, 2); }
            if (hora >= 10 && (dest == LIMPO || dest == PARCIAL)) { regime = REG_NENHUM; umid_base_ = normal_umid() - .13; }
            else umid_base_ = hora >= 9.5 ? .6 : .76;
            base_alvo_ = std::clamp(base_alvo_ + 1, ref_ - 10, ref_ + 2); vbase_alvo_ = .5 + 2 * sorte(); break; }
        case REG_CICLONE: {      // sustentado e ventoso; depois de algumas trocas vira chuva frontal comum
            if (tipo == TEMPORAL) { const int T[3] = {CHUVA, TORRENCIAL, TEMPORAL}; const double P[3] = {.6, .12, .28}; dest = tab(T, P, 3); }
            else if (tipo == TORRENCIAL) dest = TEMPORAL;
            else { const int T[3] = {TEMPORAL, GAROA, CHUVA}; const double P[3] = {.4, .2, .4}; dest = tab(T, P, 3); }
            if (++fase_ >= 5) { regime = REG_FRONTAL; fase_ = 2; vdir_alvo_ = de_graus(247); }
            else vdir_alvo_ += .7;      // o vento gira com o ciclone perto da costa
            base_alvo_ = std::clamp(base_alvo_ - .5, ref_ - 12, 36.); vbase_alvo_ = 8 + 5 * sorte(); umid_base_ = .70; raj_amp_ = 1.6; break; }
        default: {      // tempo firme comum da regiao (L/SE): abre e fecha devagar, chuva so se um regime novo entrar pelo sorteio de outra sessao
            if (tipo == LIMPO) { const int T[2] = {PARCIAL, LIMPO}; const double P[2] = {.65, .35}; dest = tab(T, P, 2); }
            else if (tipo == PARCIAL) { const int T[3] = {LIMPO, NUBLADO, PARCIAL}; const double P[3] = {.45, .3, .25}; dest = tab(T, P, 3); }
            else if (tipo == NUBLADO) { const int T[3] = {PARCIAL, GAROA, LIMPO}; const double P[3] = {.68, .08, .24}; dest = tab(T, P, 3); }
            else { const int T[2] = {NUBLADO, PARCIAL}; const double P[2] = {.6, .4}; dest = tab(T, P, 2); }
            base_alvo_ = std::clamp(base_alvo_ + (sorte() - .5) * 3, ref_ - 8, 38.); vbase_alvo_ = 1.5 + 3 * sorte(); vdir_alvo_ = de_graus(122); umid_base_ = normal_umid() - .13; break; } }
        return dest;
    }
    double sorte() { rng_ ^= rng_ << 13; rng_ ^= rng_ >> 17; rng_ ^= rng_ << 5; return (rng_ & 0xffffff) / 16777216.; } double gauss() { double s = -6; for (int i = 0; i < 12; i++) s += sorte(); return s; }
    static double h_(int i, int j) { uint32_t x = (uint32_t)(i * 73856093) ^ (uint32_t)(j * 19349663); x ^= x >> 13; x *= 0x5bd1e995; x ^= x >> 15; return (x & 0xffff) / 65535.; }
    static double onda(double x, double y) { const double a = std::floor(x), b = std::floor(y); double u = x - a, v = y - b; u = u * u * (3 - 2 * u); v = v * v * (3 - 2 * v); const int i = (int)a, j = (int)b; return (h_(i, j) * (1 - u) + h_(i + 1, j) * u) * (1 - v) + (h_(i, j + 1) * (1 - u) + h_(i + 1, j + 1) * u) * v; }
    double campo(double x, double y, double dt) const { const double T = t + dt, a = x - ux() * T + sx_, b = y - uy() * T + sy_; return std::clamp(.5 + 1.25 * (.55 * onda(a / 5200, b / 5200) + .30 * onda(a / 1700 + T / 900, b / 1700) + .15 * onda(a / 520, b / 520 - T / 300) - .5), 0., 1.); }      // manchas de 5 km a 500 m, que tambem mudam sozinhas
    double forca(const Pancada &q, double dt) const { const double i = q.id + dt; return std::clamp(i / 180, 0., 1.) * std::clamp((q.vida - i) / 240, 0., 1.); }
    // Distancia ate a borda (m, negativa dentro) e quanto o lugar esta atras do centro no sentido do vento
    double borda(const Pancada &q, double x, double y, double dt, double &tras) const { const double u = std::hypot(ux(), uy()), ex = ux() / u, ey = uy() / u, a = x - q.x - ux() * dt, b = y - q.y - uy() * dt, l = (b * ex - a * ey) / q.larga; tras = -(a * ex + b * ey); return std::sqrt(tras * tras + l * l) - q.r; }
    Pancada area(const Pancada &q) const { const double u = std::hypot(ux(), uy()), k = q.larga > 3 ? 2.5 : 1.35; return {q.x - ux() / u * (k - .9) * q.r, q.y - uy() / u * (k - .9) * q.r, k * q.r, 0, 0, 0, q.larga, 0}; }      // linha de temporal arrasta dezenas de km de chuva fraca; pancada isolada, poucos km
    static double degrau(double d, double w) { return d > 9 * w ? 0 : 1 / (1 + std::exp(d / w)); }
    double perfil(const Pancada &q, double x, double y, double dt) const { double tr; const double d = borda(q, x, y, dt, tr); return degrau(d, 130 + .16 * q.r * std::clamp(.5 + tr / q.r, 0., 1.)); }      // frente em poucas centenas de metros, traseira se desfaz devagar
    double cauda(const Pancada &q, double x, double y, double dt) const { double tr; const Pancada g = area(q); const double d = borda(g, x, y, dt, tr); return degrau(d, 200 + .12 * g.r * std::clamp(.5 + tr / g.r, 0., 1.)); }      // chuva fraca e ampla que vem atras do nucleo
    double teto(const Pancada &q, double x, double y, double dt) const { double a, b; const Pancada g = area(q); return std::max(degrau(borda(q, x, y, dt, a) - 1500, 350), degrau(borda(g, x, y, dt, b) - 1200, 500)); }      // a nuvem chega antes da chuva
    void nasce(Pancada &q, double chega) { const bool li = tipo == TEMPORAL || destino == TEMPORAL; const double u = std::hypot(ux(), uy()), z = sorte(), r = 2500 + 3500 * z, a = li ? 4 + 4 * sorte() : 1 + 1.2 * sorte(), l = .75 * r * a * (2 * sorte() - 1), f = sorte(), fr = r * std::sqrt(1 - .5625 * std::pow(l / (.75 * r * a), 2)), d = u * chega + fr + raio;
        const double pico = li ? 20 + 40 * f * f : regime == REG_CONVECTIVO ? 8 + 24 * f * f + (f > .92 ? 30 * (f - .92) / .08 : 0) : 8 + 60 * f * f;      // pancada comum 10-30 mm/h, pico violento raro (docs 3.3); linha 20-60
        q = {cx - ux() / u * d - uy() / u * l, cy - uy() / u * d + ux() / u * l, r, pico, 0, chega + (7 * r + 2 * raio) / u + 600, a, 0}; }
    void media() { double c = 0, n = 0; for (int i = 0; i < 9; i++) { const double x = cx + (i % 3 - 1) * raio * .6, y = cy + (i / 3 - 1) * raio * .6; c += chuva_em(x, y); n += nuvem_em(x, y); } chuva = c / 9; nuvem = n / 9; }
    double alvo_ar() const { return base - 4.5 * (1 - std::cos((hora - 15) / 24 * 6.2832)) - 2.0 * (nuvem - .1) - .12 * std::min(chuva, 25.); }
};
