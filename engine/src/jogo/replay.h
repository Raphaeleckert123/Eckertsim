// ===== replay.h -- replay estilo iRacing (grava, toca, salva, carrega) =====
// Grava a sessao inteira a taxa fixa (padrao 20 Hz): posicao/orientacao de
// todos os carros, velocidade, marcha, volta, lugar, dano e flags. Toca com
// play/pause, avanco/retrocesso, velocidade 0.25x-8x (e reverso), pulo pra
// incidente/volta, foco em qualquer carro e cameras TV/cockpit/perseguicao/
// livre. Salva/carrega em .ecrpl (binario proprio, versionado). Incidentes
// sao detectados na gravacao: contato forte, rodada (guinada brusca com
// perda de velocidade) e saida de pista prolongada. Tabela de tempos sai do
// quadro atual (lugar, volta, melhor volta, gap pro lider em metros).
// Teto honesto: nao e re-simulacao -- e o filme dos estados; fisica, som de
// motor por rpm e clima nao sao refeitos, so posicionados.
#pragma once
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <string>
#include <vector>

struct CarroReplay {
    float x = 0, y = 0, z = 0;          // posicao no mundo do desenho (m)
    float guinada = 0, arfagem = 0, rolagem = 0;  // rad (guinada p/ incidente)
    float base[9] = {1,0,0, 0,1,0, 0,0,1};       // eixos x/y/z do carro no mundo
    float v = 0;                        // velocidade (m/s)
    float ester = 0, rpm = 0;
    float dano[4] = {};
    int16_t marcha = 0, volta = 0, lugar = 0;
    uint8_t flags = 0;                  // 1 box, 2 freia, 4 contato, 8 fora da pista
    float melhor = 0, andou = 0;        // melhor volta (s), distancia total (m)
};
struct QuadroReplay { double t = 0; std::vector<CarroReplay> carros; };
struct Incidente { double t = 0; int carro = 0; int tipo = 0; };  // 0 contato, 1 rodada, 2 saida

struct Replay {
    std::string pista, sessao = "Corrida";
    std::vector<std::string> nomes;     // por indice de carro
    std::vector<QuadroReplay> q;
    std::vector<Incidente> incidentes;
    int hz = 20; bool gravando = false; double t0 = 0, prox = 0;
    // tocador
    bool tocando = false, tocando_play = false;
    double cursor = 0, velocidade = 1;  // velocidade pode ser negativa (reverso)
    int foco = 0, camera = 0;           // camera: 0 TV, 1 cockpit, 2 perseguicao, 3 livre
    static constexpr double VEL[] = {-4, -2, -1, -.5, -.25, .25, .5, 1, 2, 4, 8};

    double duracao() const { return q.empty() ? 0 : q.back().t; }
    void comeca(double t, const std::string &p, const std::vector<std::string> &n) {
        q.clear(); incidentes.clear(); pista = p; nomes = n; t0 = prox = t; gravando = true; tocando = false;
    }
    bool hora(double t) const { return gravando && t >= prox; }
    void grava(double t, std::vector<CarroReplay> carros) {
        if (!gravando) return;
        const double tt = t - t0;
        if (!q.empty()) {  // deteccao de incidente contra o quadro anterior
            const auto &a = q.back().carros;
            for (size_t i = 0; i < carros.size() && i < a.size(); i++) {
                const bool contato = (carros[i].flags & 4) && !(a[i].flags & 4);
                const float dg = std::fabs(carros[i].guinada - a[i].guinada);
                const bool rodada = dg > .55f && carros[i].v < a[i].v * .75f && a[i].v > 8;
                const bool saida = (carros[i].flags & 8) && !(a[i].flags & 8) && carros[i].v > 15;
                if (contato || rodada || saida) {
                    const int tipo = contato ? 0 : rodada ? 1 : 2;
                    if (incidentes.empty() || tt - incidentes.back().t > 2 || incidentes.back().carro != (int)i)
                        incidentes.push_back({tt, (int)i, tipo});
                }
            }
        }
        q.push_back({tt, std::move(carros)});
        prox = t0 + (double)q.size() / hz;
    }
    void para_gravar() { gravando = false; }

    // --- tocador ---
    void abre() { tocando = !q.empty(); tocando_play = false; cursor = std::min(cursor, duracao()); }
    void fecha() { tocando = false; tocando_play = false; }
    void avanca(double dt) {
        if (!tocando || !tocando_play) return;
        cursor += dt * velocidade;
        if (cursor >= duracao()) { cursor = duracao(); tocando_play = false; }
        if (cursor <= 0) { cursor = 0; tocando_play = false; }
    }
    void pula(double dt) { cursor = std::clamp(cursor + dt, 0., duracao()); }
    void vai(double t) { cursor = std::clamp(t, 0., duracao()); }
    void muda_velocidade(int d) {
        int k = 0; for (int i = 0; i < 11; i++) if (std::fabs(VEL[i] - velocidade) < .01) k = i;
        velocidade = VEL[std::clamp(k + d, 0, 10)];
    }
    bool proximo_incidente(int d) {
        double alvo = d > 0 ? duracao() + 1 : -1; bool achou = false;
        for (const auto &x : incidentes) {
            if (d > 0 && x.t > cursor + .05 && x.t < alvo) { alvo = x.t; achou = true; foco = x.carro; }
            if (d < 0 && x.t < cursor - .05 && x.t > alvo) { alvo = x.t; achou = true; foco = x.carro; }
        }
        if (achou) cursor = std::max(0., alvo - 2);  // chega 2 s antes, como no iRacing
        return achou;
    }
    // Quadro interpolado no cursor (posicao/angulos entre dois quadros).
    std::vector<CarroReplay> quadro() const {
        if (q.empty()) return {};
        if (cursor <= q.front().t) return q.front().carros;
        if (cursor >= q.back().t) return q.back().carros;
        size_t i = (size_t)(std::upper_bound(q.begin(), q.end(), cursor,
                     [](double v, const QuadroReplay &x) { return v < x.t; }) - q.begin());
        const auto &a = q[i - 1], &b = q[i];
        const double f = (cursor - a.t) / std::max(1e-9, b.t - a.t);
        std::vector<CarroReplay> r = a.carros;
        for (size_t k = 0; k < r.size() && k < b.carros.size(); k++) {
            auto L = [&](float u, float v) { return (float)(u + (v - u) * f); };
            auto A = [&](float u, float v) {  // angulo pelo caminho curto
                float d = v - u; while (d > 3.14159265f) d -= 6.2831853f; while (d < -3.14159265f) d += 6.2831853f;
                return (float)(u + d * f);
            };
            r[k].x = L(a.carros[k].x, b.carros[k].x); r[k].y = L(a.carros[k].y, b.carros[k].y);
            r[k].z = L(a.carros[k].z, b.carros[k].z);
            r[k].guinada = A(a.carros[k].guinada, b.carros[k].guinada);
            r[k].arfagem = L(a.carros[k].arfagem, b.carros[k].arfagem);
            r[k].rolagem = L(a.carros[k].rolagem, b.carros[k].rolagem);
            r[k].v = L(a.carros[k].v, b.carros[k].v); r[k].ester = L(a.carros[k].ester, b.carros[k].ester);
            r[k].rpm = L(a.carros[k].rpm, b.carros[k].rpm);
            r[k] = f < .5 ? r[k] : b.carros[k];  // campos discretos do mais perto
            r[k].x = L(a.carros[k].x, b.carros[k].x); r[k].y = L(a.carros[k].y, b.carros[k].y);
            r[k].z = L(a.carros[k].z, b.carros[k].z);
            r[k].guinada = A(a.carros[k].guinada, b.carros[k].guinada);
            r[k].v = L(a.carros[k].v, b.carros[k].v);
            for (int e = 0; e < 9; e++) r[k].base[e] = L(a.carros[k].base[e], b.carros[k].base[e]);
        }
        return r;
    }
    // Tabela de tempos no cursor: indices ordenados por lugar.
    std::vector<int> tabela() const {
        auto c = quadro(); std::vector<int> idx(c.size());
        for (size_t i = 0; i < c.size(); i++) idx[i] = (int)i;
        std::sort(idx.begin(), idx.end(), [&](int a, int b) {
            return c[a].lugar != c[b].lugar ? c[a].lugar < c[b].lugar : c[a].andou > c[b].andou;
        });
        return idx;
    }

    // --- salvar/carregar (.ecrpl v1) ---
    bool salva(const std::string &arq) const {
        FILE *f = std::fopen(arq.c_str(), "wb"); if (!f || q.empty()) return false;
        auto w = [&](const void *p, size_t n) { return std::fwrite(p, 1, n, f) == n; };
        auto ws = [&](const std::string &s) { uint16_t n = (uint16_t)std::min<size_t>(s.size(), 255); return w(&n, 2) && w(s.data(), n); };
        bool ok = w("ECRPL1\0\0", 8) && ws(pista) && ws(sessao);
        uint32_t nn = (uint32_t)nomes.size(), nq = (uint32_t)q.size(), ni = (uint32_t)incidentes.size();
        ok = ok && w(&hz, 4) && w(&nn, 4);
        for (auto &s : nomes) ok = ok && ws(s);
        ok = ok && w(&nq, 4);
        for (auto &x : q) { uint32_t nc = (uint32_t)x.carros.size(); ok = ok && w(&x.t, 8) && w(&nc, 4) && w(x.carros.data(), nc * sizeof(CarroReplay)); }
        ok = ok && w(&ni, 4);
        for (auto &x : incidentes) ok = ok && w(&x.t, 8) && w(&x.carro, 4) && w(&x.tipo, 4);
        std::fclose(f); return ok;
    }
    bool carrega(const std::string &arq) {
        FILE *f = std::fopen(arq.c_str(), "rb"); if (!f) return false;
        auto r = [&](void *p, size_t n) { return std::fread(p, 1, n, f) == n; };
        auto rs = [&](std::string &s) { uint16_t n; if (!r(&n, 2) || n > 255) return false; s.resize(n); return r(s.data(), n); };
        char mag[8]; bool ok = r(mag, 8) && !std::memcmp(mag, "ECRPL1\0\0", 8) && rs(pista) && rs(sessao);
        uint32_t nn = 0, nq = 0, ni = 0;
        ok = ok && r(&hz, 4) && r(&nn, 4) && nn <= 200;
        nomes.assign(nn, ""); for (auto &s : nomes) ok = ok && rs(s);
        ok = ok && r(&nq, 4) && nq <= 2000000;
        q.clear(); q.reserve(nq);
        for (uint32_t i = 0; ok && i < nq; i++) {
            QuadroReplay x; uint32_t nc = 0; ok = r(&x.t, 8) && r(&nc, 4) && nc <= 200;
            x.carros.resize(nc); ok = ok && r(x.carros.data(), nc * sizeof(CarroReplay));
            q.push_back(std::move(x));
        }
        ok = ok && r(&ni, 4) && ni <= 100000;
        incidentes.clear();
        for (uint32_t i = 0; ok && i < ni; i++) { Incidente x; ok = r(&x.t, 8) && r(&x.carro, 4) && r(&x.tipo, 4); incidentes.push_back(x); }
        std::fclose(f);
        if (!ok) { q.clear(); return false; }
        gravando = false; cursor = 0; foco = 0; return true;
    }
};
