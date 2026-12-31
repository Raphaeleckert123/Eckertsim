// Piso vivo: borracha depositada no tracado e bolinhas de borracha soltas fora dele. Um mapa (distancia x afastamento) que os pneus escrevem e leem.
// Valores (E): nao ha medida publica por pista; a ordem de grandeza e a que pilotos relatam (tracado emborrachado ~5% mais aderente que o asfalto limpo; fora dele, com bolinhas, ate ~17% menos; molhado o tracado perde ~44% e manda sair da linha).
// GUIA DE LEITURA -- Piso (asfalto vivo: borracha, bolinhas, agua, temperatura)
// Simula: um mapa distancia x afastamento que os pneus escrevem (rola/corta) e leem (adere, lamina, temperatura).
// Nao simula: o pneu em si (quem le e a fisica do carro), a chuva no ar (Clima) nem drenagem alem do escoamento local.
// Entradas: comprimento da volta (m), Clima, e por pneu: s/lat (m), energia de escorregamento, anda (m), lado de fora, sorte (0 a 1).
// Saidas: b/m (borracha/bolinhas, 0 a 1), a (lamina de agua, mm), T (asfalto, C), media (mm), tmed (C) e
//   adere() como multiplicador de aderencia do lugar (1 = tracado usado de sempre).
// Parametros: N fatias na volta x M faixas de DL=0,5 m (lat de -16 a +16 m); GRAO = mm que o asfalto segura sem escorrer;
//   ritmo acelera a evolucao; os coeficientes de adere() dizem quanto borracha/bolinha ajudam no seco e atrapalham no molhado.
// Onde mexer: aderencia em adere, deposito/varredura em rola, escoamento em corre, balanco termico/evaporacao em tempo.
// Teto: resolucao do mapa (1024 fatias, faixa lateral limitada) e valores (E); tempo() atualiza uma fatia por chamada de 1 ms.
#pragma once
#include <algorithm>
#include <cmath>
#include <algorithm>
#include <vector>
#include "clima.h"
struct Piso {
    static constexpr int N = 1024, M = 64; static constexpr double DL = .5, GRAO = .08;      /* GRAO: mm que o asfalto segura sem escorrer; com ele a lamina fica perto da formula de Flintsch e outros (FHWA) */      // fatias na volta; faixas de meio metro, de -16 a +16 m
    double L, ds, ritmo = 1; std::vector<float> b, m;                            // b: borracha 0..1; m: bolinhas 0..1; ritmo: quantas vezes mais depressa a pista evolui
    std::vector<float> a, T, z, fl, tirou;      // tirou: mm que os pneus levaram (ou jogaram, negativo) desde a ultima conta com a agua do terreno
    std::vector<float> ralo;      // ralo: mm/s que a grelha no pe da zebra ou do muro leva; o resto fica preso ali
    std::vector<char> fora, solo; double px[N] = {}, py[N] = {};      // px, py: lugar de cada fatia no mapa; solo: 0 asfalto, 1 grama/terra, 2 brita
    struct Nasce { int i, j; float area; }; std::vector<Nasce> nasc;      // onde a enxurrada do gramado entra na pista: fatia, faixa e quantas vezes a chuva que cai na celula
    static double enxurra(double ch) { return std::max(0., ch - 3); }      // chuva fraca a terra bebe
    int vez_ = 0; double entorno = 0, charco = 0, media = 0, tmed = 37;      /* entorno: agua (mm, ate 0,5) no que nao e pista: muro, zebra, grama, telhado, arvore; ninguem passa ali, so o tempo seca */      // a: lamina de agua (mm); T: temperatura do asfalto (C); z: altura do piso (mm); fl: agua correndo; fora: lugar que ja nao e asfalto
    explicit Piso(double comp) : L(comp), ds(comp / N), b(N * M, 0.f), m(N * M, 0.f), a(N * M, 0.f), T(N * M, 37.f), z(N * M, 0.f), fl(N * M, 0.f), tirou(N * M, 0.f), ralo(N * M, 0.f), fora(N * M, 0), solo(N * M, 0) {}
    static double faixa(double lat) { return std::clamp((lat + 16) / DL - .5, 0., M - 1.001); }
    struct Lugar { int a, b; double f, g; };      // a, b: celulas das duas fatias; f, g: quanto entre elas. O pneu le varias camadas no mesmo ponto
    Lugar lugar(double s, double lat) const { double x = s / ds - .5; x -= std::floor(x / N) * N; const int i = (int)x % N, k = (i + 1) % N; const double y = faixa(lat); const int j = (int)y; return {i * M + j, k * M + j, x - std::floor(x), y - j}; }
    static double le(const std::vector<float> &v, const Lugar &q) { return (v[q.a] * (1 - q.g) + v[q.a + 1] * q.g) * (1 - q.f) + (v[q.b] * (1 - q.g) + v[q.b + 1] * q.g) * q.f; }
    double le(const std::vector<float> &v, double s, double lat) const { return le(v, lugar(s, lat)); }
    int celula(double s) const { int i = (int)std::floor(s / ds) % N; return i < 0 ? i + N : i; }
    // Aderencia do lugar em relacao a pista usada de sempre (tracado com 0,5 de borracha = 1). No molhado a borracha vira sabao
    // (Raphael, 2026-12-28: muito escorregadio): o tracado todo emborrachado perde uns 44% contra o asfalto molhado ao lado, por isso na chuva se corre fora dele; bolinha molhada tambem escorrega (E).
    double adere(const Lugar &q, double agua) const { const double x = le(b, q), seco = 1 - std::min(1., agua / .15); return 1 + seco * (.095 * (x - .5) - .17 * le(m, q)) - (1 - seco) * (.44 * x + .15 * le(m, q)); } double adere(double s, double lat, double agua) const { return adere(lugar(s, lat), agua); }
    // Um pneu passando: a energia do escorregamento gruda borracha e solta bolinhas, que saem para fora da curva; a passagem varre o que esta embaixo.
    void rola(double s, double lat, double energia, double anda, double fora, double sorte) {
        const int i = celula(s); const double y = faixa(lat); const int j = (int)y; const double g = y - j, e = energia * ritmo;
        for (int k = 0; k < 2; k++) { const double w = k ? g : 1 - g; float &x = b[i * M + j + k]; x += (float)((1 - x) * e * w * 9e-7); float &q = m[i * M + j + k]; const double sai = q * std::min(1., anda / ds * .30 * w); q -= (float)sai; const int o = std::clamp(j + k + (fora > 0 ? 2 : -2), 0, M - 1); float &z = m[i * M + o]; z += (float)((1 - z) * sai * .6); }
        const int o = std::clamp((int)faixa(lat + fora * (1.3 + 2.4 * sorte)), 0, M - 1); float &z = m[i * M + o]; z += (float)((1 - z) * e * 3.5e-7);
    }
    // Pista ja usada: borracha na linha de corrida e bolinhas por fora das curvas. linha(s, lat, v, curva)
    double equilibrio(const Clima &c) const { return c.ar + (.92 * c.calor() - c.perde()) / (17 + 4 * c.vento) * (c.chuva > 0 ? .3 : 1); }      // sol e ceu contra o vento
    void comeca(const Clima &c) {
        const float t = (float)equilibrio(c); std::fill(T.begin(), T.end(), t); tmed = t; entorno = c.chuva > .3 ? .5 : 0; charco = std::clamp(.22 * c.chuva, 0., 6.);      // charco: mm parados no gramado; a terra bebe uns 5 mm/h (E), acima disso empoca
        double s = 0; std::fill(fl.begin(), fl.end(), 0.f); std::fill(tirou.begin(), tirou.end(), 0.f);
        for (int i = 0; i < N * M; i++) a[i] = c.chuva_em(px[i / M], py[i / M]) > 0 ? (float)GRAO : (float)(.16 * std::clamp((c.orvalho() + 2.5 - t) / 3., 0., 1.) * std::max(0., 1 - 1.6 * b[i]));      // sereno: onde os carros passam o piso ja esta seco
        if (c.chuva > 0) for (int k = 0; k < 160; k++) for (int i = 0; i < N; i++) { const float ch = (float)(c.chuva_em(px[i], py[i], (k - 160) * 4.) / 3600 * 4); for (int j = 0; j < M; j++) a[i * M + j] += ch; for (const Nasce &q : nasc) if (q.i == i) a[i * M + q.j] += (float)(enxurra(ch * 900) / 900 * q.area); corre(i, 4); }      // ja vinha chovendo ha uns dez minutos
        for (float x : a) s += x; media = s / (N * M);
    }
    // Agua escorrendo: cada lugar passa para o vizinho mais baixo (altura do piso + lamina). Onde e fundo vira poca, onde inclina vira veio. Velocidade pela formula de Manning.
    void corre(int i, double dt) {
        const int n = ((i + 1) % N) * M, o = i * M; auto passa = [&](int x, int y, double dist) {
            double H = (z[x] + a[x]) - (z[y] + a[y]); if (H < 0) { std::swap(x, y); H = -H; } const double h = a[x] - GRAO; if (h <= 0 || H < .02) return; const double S = H / (dist * 1000), v = std::pow(h * .001, .6667) * std::sqrt(S) / .012 * (1 + std::min(1.5, fl[x] * 2.5)), q = std::min({h * std::min(.62, v * dt / dist), .38 * H});   // veio aberto puxa a agua vizinha: concentra em fios em vez de lamina uniforme (E)
            a[x] -= (float)q; a[y] += (float)q; fl[x] += (float)((h * v - fl[x]) * .15); };
        for (int j = 0; j < M; j++) { if (j + 1 < M) passa(o + j, o + j + 1, DL); passa(o + j, n + j, ds); } for (int j = 0; j < M; j++) { if (ralo[o + j] > 0 && a[o + j] > GRAO) a[o + j] -= (float)std::min((a[o + j] - GRAO) * .8, ralo[o + j] * dt); if (a[o + j] < 0) a[o + j] = 0; else if (fora[o + j]) a[o + j] *= (float)std::exp(-dt / (solo[o + j] == 2 ? 150. : 750.)); if (a[o + j] <= GRAO + .01f) fl[o + j] *= .9f; }      // fora do asfalto a terra bebe
    }
    // Evaporacao (mm/h) pela diferenca de vapor entre o asfalto molhado e o ar (Dalton; vento como na formula de Penman). Sol esquenta o piso e seca em minutos; nublado leva muito mais;
    // em noite fria e umida a diferenca some e fora do trilho nao seca: so os pneus tiram a agua. Coeficiente .11: Penman, agua aberta.
    static double satura(double T) { return .6108 * std::exp(17.27 * T / (T + 237.3)); }      // kPa
    static double seca(double piso, double ar, double umid, double vento) { return .11 * (1 + .54 * vento) * std::max(0., satura(piso) - umid * satura(ar)); }
    // Balanco de calor do asfalto (W/m2): sol .92 - ceu - vento e irradiacao - agua da chuva (4186 J/kg K, na temperatura do ar) - evaporacao inteira (2,45 MJ/kg). 1,1e5 J/m2 K = 5 cm de asfalto. Contas em docs/agua-matematica.md
    // Chamar a cada 1 ms: atualiza uma fatia por vez, a volta inteira em ~1 s.
    void tempo(const Clima &c) {
        const int i = vez_; vez_ = (vez_ + 1) % N; const double dt = N * 1e-3 * c.ritmo, ch = c.chuva_em(px[i], py[i]), q = .92 * c.calor(c.nuvem_em(px[i], py[i])), h = 12 + 4 * c.vento; double s = 0, g = 0; float *A = &a[i * M], *t = &T[i * M];
        for (int j = 0; j < M; j++) {
            const double frio = c.orvalho() - t[j], w = A[j], es = seca(t[j], c.ar, c.umid, c.vento), evap = w > 0 ? std::min(w, dt / 3600 * es) : 0;
            A[j] = (float)std::clamp(w + (ch + (frio > 0 && w < .2 ? .06 * std::min(frio, 4.) : 0)) / 3600 * dt - evap, 0., 80.);
            t[j] += (float)std::clamp((q - c.perde() - h * (t[j] - c.ar) - 5 * (t[j] - c.ar) - ch / 3600 * 4186 * (t[j] - c.ar) - evap * 2.45e6 / dt) * dt / 1.1e5, -3., 3.);
            if (ch > 0) { m[i * M + j] *= (float)std::exp(-dt * ch * 4e-4); b[i * M + j] *= (float)std::exp(-dt * ch * 2.2e-5); } s += A[j]; g += t[j];
        }
        if (ch > 3) for (const Nasce &q : nasc) if (q.i == i) A[q.j] = (float)std::min(80., A[q.j] + enxurra(ch) / 3600 * dt * q.area);
        for (int k = 0; k < std::clamp((int)(dt / 2), 1, 8); k++) corre(i, std::min(dt, 8.)); entorno = std::clamp(entorno + dt / 3600 / N * (ch - .7 * seca(c.ar + .35 * (tmed - c.ar), c.ar, c.umid, c.vento)), 0., .5); charco = std::clamp(charco + dt / 3600 / N * (ch - 5 - .3 * seca(c.ar, c.ar, c.umid, c.vento)), 0., 6.); media += (s / M - media) * 1.5 / N; tmed += (g / M - tmed) * 1.5 / N;
    }
    // Pneu na agua: empurra a lamina para os lados e aquece o piso. E assim que nasce o trilho seco.
    double varre = .45, volta = .25; int longe = 5;      // cada pneu tira 45% da lamina e metade disso cai a 2,5 m, fora do trilho; o resto vira nevoa (E, acertado para o trilho secar antes do lado: seca_test)
    void corta(double s, double lat, double anda, double energia) { const int i = celula(s), j = (int)faixa(lat); float &x = a[i * M + j]; if (x > 0) { const float q = (float)(x * std::min(1., anda / ds * varre)); x -= q; tirou[i * M + j] += q; const float d = q * (float)volta; for (int k : {std::max(0, j - longe), std::min(M - 1, j + longe)}) { a[i * M + k] += d; tirou[i * M + k] -= d; } } T[i * M + j] += (float)(energia / (ds * DL * 1.1e5)); }
    template <class F> void usada(double nivel, F linha, double meia = 1.9) {      // meia: meia largura emborrachada; no oval sao duas faixas
        const double longe = meia + 2.3;
        for (int i = 0; i < N; i++) { double la, v, k; linha((i + .5) * ds, la, v, k); const double g = std::min(1., v * v * std::fabs(k) / 16), sg = k > 0 ? -1 : 1;
            for (int j = 0; j < M; j++) { const double y = (j + .5) * DL - 16, d = y - la, f = d * sg; b[i * M + j] = (float)std::min(.95, nivel * std::exp(-std::pow(std::fabs(d) / meia, 4)) + .25 * nivel * std::exp(-d * d / 14)); m[i * M + j] = (float)(std::min(1., nivel * 1.1) * .55 * (g * std::exp(-(f - longe) * (f - longe) / 2.2) + .12 * (std::fabs(d) > meia + 1.5 ? 1 : 0))); } }
    }
};
