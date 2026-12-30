// ===== analise.h -- analise ingame da telemetria + compartilhamento =====
// Le os canais gravados (telemetria.h) e prepara: voltas pelos beacons,
// series por distancia da volta (velocidade, pedais, ABS/TC), estatisticas
// (max/min/media) e comparacao entre duas voltas (delta por distancia).
// Compartilhamento: pacote opt-in com destinatario selecionado, canais
// escolhidos e amostras decimadas; viaja em pedacos pelo servidor (relay
// 'W' em rede/cliente.h+servidor.h) so pro piloto selecionado. Nada sai
// sem o piloto mandar compartilhar.
#pragma once
#include "telemetria.h"
#include <algorithm>
#include <cmath>

struct VoltaAnalise { int numero = 0; double inicio = 0, tempo = 0; size_t de = 0, ate = 0; bool completa = false; };
struct StatsCanal { float min = 0, max = 0, media = 0; };

struct Analise {
    const Telemetria *t = nullptr;
    std::vector<VoltaAnalise> voltas;
    void monta(const Telemetria &tele) {
        t = &tele; voltas.clear();
        const size_t n = tele.amostras(); if (!n) return;
        double ant = 0; size_t de = 0;
        for (size_t i = 0; i <= tele.beacons.size(); i++) {
            const double fim = i < tele.beacons.size() ? tele.beacons[i] : (double)n / tele.hz;
            const size_t ate = std::min(n, (size_t)(fim * tele.hz));
            if (ate > de) voltas.push_back({(int)i + 1, ant, fim - ant, de, ate, i < tele.beacons.size()});
            ant = fim; de = ate;
        }
    }
    int canal(const std::string &curto) const {
        if (!t) return -1;
        for (size_t i = 0; i < t->canais.size(); i++) if (t->canais[i].curto == curto) return (int)i;
        return -1;
    }
    int melhor_volta() const {
        int m = -1; double bt = 1e18;
        for (size_t i = 0; i < voltas.size(); i++)
            if (voltas[i].completa && voltas[i].tempo > 5 && voltas[i].tempo < bt) { bt = voltas[i].tempo; m = (int)i; }
        return m;
    }
    StatsCanal stats(int c, const VoltaAnalise &v) const {
        StatsCanal s; if (!t || c < 0) return s;
        const auto &d = t->canais[c].d; double soma = 0; size_t n = 0;
        s.min = 1e30f; s.max = -1e30f;
        for (size_t i = v.de; i < v.ate && i < d.size(); i++) {
            s.min = std::min(s.min, d[i]); s.max = std::max(s.max, d[i]); soma += d[i]; n++;
        }
        if (n) s.media = (float)(soma / n); else s.min = s.max = 0;
        return s;
    }
    // Serie (distancia m, valor) da volta, decimada pra no maximo `pontos`.
    std::vector<std::pair<float, float>> serie(int c, const VoltaAnalise &v, size_t pontos = 400) const {
        std::vector<std::pair<float, float>> r;
        const int cd = canal("Dist"); if (!t || c < 0 || cd < 0) return r;
        const auto &d = t->canais[c].d, &dist = t->canais[cd].d;
        const size_t n = std::min(v.ate, d.size()) - std::min(v.de, d.size());
        const size_t passo = std::max<size_t>(1, n / std::max<size_t>(1, pontos));
        for (size_t i = v.de; i < v.ate && i < d.size(); i += passo)
            r.push_back({dist[i], d[i]});
        return r;
    }
    // Delta de tempo (s) da volta A contra B em `dist` metros da volta.
    // Positivo: A mais lenta ate ali. Interpolado pelo canal de distancia.
    double delta(const VoltaAnalise &a, const VoltaAnalise &b, double dist) const {
        const int cd = canal("Dist"); if (!t || cd < 0) return 0;
        auto tempo_em = [&](const VoltaAnalise &v) {
            const auto &d = t->canais[cd].d;
            for (size_t i = v.de + 1; i < v.ate && i < d.size(); i++)
                if (d[i] >= dist && d[i] > d[i - 1]) {
                    const double f = (dist - d[i - 1]) / (d[i] - d[i - 1]);
                    return v.inicio + ((i - 1 - v.de) + f) / t->hz - v.inicio;
                }
            return v.tempo;
        };
        return tempo_em(a) - tempo_em(b);
    }
    // Fracao da volta com ABS/TC atuando (canais separados).
    double fracao_atuando(const char *curto, const VoltaAnalise &v) const {
        const int c = canal(curto); if (!t || c < 0) return 0;
        const auto &d = t->canais[c].d; size_t n = 0, on = 0;
        for (size_t i = v.de; i < v.ate && i < d.size(); i++) { n++; if (d[i] > .5f) on++; }
        return n ? (double)on / n : 0;
    }
};

// Pacote de compartilhamento (opt-in, destinatario selecionado).
// Formato texto+binario simples, versionado; pedacos de ate 1200 bytes pro
// relay do servidor nao estourar o datagrama.
struct PacoteCompartilha {
    std::string de, para, pista, carro;
    std::vector<uint8_t> dados;  // canais decimados serializados
    bool monta(const Telemetria &t, const std::string &remetente, const std::string &destinatario,
               const std::vector<std::string> &curtos, int decima = 5) {
        if (destinatario.empty() || !t.amostras()) return false;
        de = remetente; para = destinatario; pista = t.pista; carro = t.carro;
        dados.clear();
        auto ws = [&](const std::string &s) { uint16_t n = (uint16_t)std::min<size_t>(s.size(), 255);
            dados.insert(dados.end(), {(uint8_t)n, (uint8_t)(n >> 8)}); dados.insert(dados.end(), s.begin(), s.begin() + n); };
        auto w32 = [&](uint32_t v) { for (int i = 0; i < 4; i++) dados.push_back((uint8_t)(v >> 8 * i)); };
        dados.insert(dados.end(), {'E', 'C', 'S', 'H', '1', 0, 0, 0});
        ws(de); ws(para); ws(pista); ws(carro);
        std::vector<int> idx;
        for (auto &c : curtos) for (size_t i = 0; i < t.canais.size(); i++)
            if (t.canais[i].curto == c) idx.push_back((int)i);
        w32((uint32_t)idx.size()); w32((uint32_t)(t.hz / std::max(1, decima)));
        const size_t n = (t.amostras() + decima - 1) / decima; w32((uint32_t)n);
        for (int i : idx) { ws(t.canais[i].nome); ws(t.canais[i].unidade); }
        for (int i : idx) for (size_t k = 0; k < t.amostras(); k += decima) {
            float v = t.canais[i].d[k]; const uint8_t *p = (const uint8_t *)&v;
            dados.insert(dados.end(), p, p + 4);
        }
        return true;
    }
    // Pedaco i de total, com cabecalho pro receptor remontar.
    std::vector<uint8_t> pedaco(size_t i, size_t tam = 1100) const {
        const size_t total = (dados.size() + tam - 1) / tam;
        if (i >= total) return {};
        std::vector<uint8_t> r;
        auto w32 = [&](uint32_t v) { for (int k = 0; k < 4; k++) r.push_back((uint8_t)(v >> 8 * k)); };
        w32((uint32_t)i); w32((uint32_t)total); w32((uint32_t)dados.size());
        const size_t de_ = i * tam, ate = std::min(dados.size(), de_ + tam);
        r.insert(r.end(), dados.begin() + de_, dados.begin() + ate);
        return r;
    }
    size_t pedacos(size_t tam = 1100) const { return (dados.size() + tam - 1) / tam; }
};
// Nome vindo de fora vira pedaco de nome de arquivo: so letra, numero e traco. Sem isso "..\\" gravaria fora da pasta.
inline std::string nome_de_arquivo(const std::string &s) { std::string r; for (char c : s) { if (r.size() >= 32) break; r += (c >= '0' && c <= '9') || (c >= 'a' && c <= 'z') || (c >= 'A' && c <= 'Z') || c == '-' ? c : '_'; } return r.empty() ? "piloto" : r; }
// Receptor: remonta pedacos fora de ordem; completo() quando fechou.
struct RecebeCompartilha {
    std::vector<uint8_t> buf; std::vector<char> tenho; size_t total_bytes = 0, tam = 1100;
    bool poe(const uint8_t *p, size_t n) {
        if (n < 12) return false;
        auto r32 = [&](size_t o) { uint32_t v; std::memcpy(&v, p + o, 4); return v; };
        const uint32_t i = r32(0), total = r32(4), bytes = r32(8);
        if (bytes < 8 || bytes > 8u << 20 || total != (bytes + tam - 1) / tam || i >= total) return false;      // vem de outro PC: nada aqui e confiavel
        if (n - 12 != std::min(tam, bytes - (size_t)i * tam)) return false;
        if (buf.size() != bytes) { buf.assign(bytes, 0); tenho.assign(total, 0); total_bytes = bytes; }
        const size_t de_ = (size_t)i * tam, q = std::min(n - 12, bytes - de_);
        std::memcpy(buf.data() + de_, p + 12, q); tenho[i] = 1;
        return true;
    }
    bool completo() const {
        if (tenho.empty()) return false;
        for (char c : tenho) if (!c) return false;
        return buf.size() >= 8 && !std::memcmp(buf.data(), "ECSH1", 5);
    }
};
