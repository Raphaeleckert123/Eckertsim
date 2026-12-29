// Som do MRX por GRAVACAO (teste pedido pelo Raphael, 2026-12-28): loops .wav
// dissecados de onboard, um por faixa de giro e carga, como normalmente se faz em
// jogo de corrida — pitch pelo giro, crossfade entre faixas vizinhas e entre
// pe embaixo (on) e pe fora (off). So o MRX usa; os outros carros seguem no
// sintetizador (fonte_motor.h), que tambem e o fallback se os .wav nao existirem.
//
// Convencao de arquivo: <pasta>/mrx_<rpm>_on.wav e mrx_<rpm>_off.wav
// (ex.: mrx_6500_on.wav), mono ou estereo, PCM 16/24 ou float, qualquer taxa
// (reamostra linear pra 48 kHz). Loop ja vem com crossfade de emenda do
// dissecador; aqui so toca em loop.
//
// ATENCAO asset: audio capturado de video de terceiro NAO entra no repo MIT como
// asset distribuivel. O teste prova o metodo com loops locais (game/som/mrx/,
// fora do git); o asset final precisa de gravacao propria/autorizada do carro.
#pragma once
#include <algorithm>
#include <cmath>
#include <cstdio>
#include <cstring>
#include <string>
#include <vector>

class SomGravado {   // generico por carro (MRX, Aldee K20): prefixo do arquivo muda, metodo e o mesmo
    struct Loop { double rpm; bool on; std::vector<float> s; double fase = 0; };
    std::vector<Loop> loops_;
    double lp_[2][2] = {};   // passa-baixa anti-apito (2 polos ~6,5 kHz): loop de onboard traz pico tonal ~8,6 kHz (camera/vento) que o pitch varre; a sujeira boa fica abaixo disso (E)
    static unsigned u32(const unsigned char *p) { return p[0] | p[1] << 8 | p[2] << 16 | (unsigned)p[3] << 24; }
    static unsigned u16(const unsigned char *p) { return p[0] | p[1] << 8; }
    static bool le_wav(const std::string &caminho, std::vector<float> &out) {
        FILE *f = std::fopen(caminho.c_str(), "rb"); if (!f) return false;
        std::vector<unsigned char> b; unsigned char tmp[65536]; size_t n;
        while ((n = std::fread(tmp, 1, sizeof tmp, f)) > 0) b.insert(b.end(), tmp, tmp + n);
        std::fclose(f);
        if (b.size() < 44 || std::memcmp(b.data(), "RIFF", 4) || std::memcmp(b.data() + 8, "WAVE", 4)) return false;
        int formato = 0, canais = 0, bits = 0; unsigned taxa = 0; const unsigned char *dados = nullptr; size_t tam = 0;
        for (size_t i = 12; i + 8 <= b.size();) {
            const size_t sz = u32(&b[i + 4]);      // 64 bits: tamanho mentiroso no arquivo nao da a volta na conta
            if (!std::memcmp(&b[i], "fmt ", 4) && i + 8 + 16 <= b.size()) {
                formato = (int)u16(&b[i + 8]); canais = (int)u16(&b[i + 10]); taxa = u32(&b[i + 12]); bits = (int)u16(&b[i + 22]);
                if (formato == 0xFFFE && i + 8 + 40 <= b.size()) formato = (int)u16(&b[i + 8 + 24]);   // extensivel: subformato
            } else if (!std::memcmp(&b[i], "data", 4)) { dados = &b[i + 8]; tam = std::min<size_t>(sz, b.size() - i - 8); }
            i += 8 + sz + (sz & 1);
        }
        if (!dados || canais < 1 || !taxa || (formato != 1 && formato != 3)) return false;
        const int bytes = bits / 8; if (bytes < 2 || bytes > 4 || (formato == 3 && bits != 32)) return false;
        const size_t quadros = tam / (bytes * canais);
        if (quadros < 2) return false; std::vector<float> mono(quadros);
        for (size_t q = 0; q < quadros; q++) {
            double soma = 0;
            for (int c = 0; c < canais; c++) {
                const unsigned char *p = dados + (q * canais + c) * bytes;
                if (formato == 3) { float v; std::memcpy(&v, p, 4); soma += v; }
                else if (bits == 16) soma += (short)u16(p) / 32768.;
                else if (bits == 24) soma += ((int)(p[0] | p[1] << 8 | p[2] << 16) << 8 >> 8) / 8388608.;
                else soma += (int)u32(p) / 2147483648.;
            }
            mono[q] = (float)(soma / canais);
        }
        if (taxa == 48000) { out = mono; return out.size() > 4800; }
        const size_t m = (size_t)(quadros * 48000. / taxa); out.resize(m);
        for (size_t i = 0; i < m; i++) { const double x = i * (double)taxa / 48000; const size_t i0 = (size_t)x; const double fr = x - i0; out[i] = (float)(mono[i0] * (1 - fr) + mono[std::min(i0 + 1, quadros - 1)] * fr); }
        return out.size() > 4800;
    }
public:
    bool pronto() const { return loops_.size() >= 2; }
    int n_loops() const { return (int)loops_.size(); }
    // Procura <prefixo>_<rpm>_on/off.wav de 1500 a 10000 (passo 100) na pasta. Retorna quantos loops entraram.
    int carrega(const std::string &pasta, const std::string &prefixo = "mrx") {
        loops_.clear();
        for (int rpm = 1500; rpm <= 10000; rpm += 100) for (int on = 0; on < 2; on++) {
            std::vector<float> s;
            if (le_wav(pasta + "/" + prefixo + "_" + std::to_string(rpm) + (on ? "_on.wav" : "_off.wav"), s))
                loops_.push_back({(double)rpm, on == 1, std::move(s), rpm * 0.00137});   // fase inicial espalhada: crossfade nao soma em fase
        }
        return n_loops();
    }
    // Um quadro estereo (mono duplicado com leve diferenca de fase entre lados).
    // carga: 0 = pe fora, 1 = pe embaixo. ganho: envelope do chamador (corte etc.).
    void quadro(double rpm, double carga, double ganho, double &l, double &r) {
        l = r = 0; if (!pronto()) return;
        carga = std::clamp(carga, 0., 1.);
        for (auto &lp : loops_) {
            // peso: triangulo em log(rpm) entre vizinhos da mesma carga, vezes carga/(1-carga)
            double peso = 0;
            const double x = std::log(std::max(rpm, 800.));
            double lo = 0, hi = 0;   // vizinhos na mesma carga
            for (auto &o : loops_) if (o.on == lp.on) { if (o.rpm < lp.rpm) lo = std::max(lo, o.rpm); if (o.rpm > lp.rpm && (!hi || o.rpm < hi)) hi = o.rpm; }
            const double c = std::log(lp.rpm);
            if (x <= c) peso = lo ? std::clamp((x - std::log(lo)) / (c - std::log(lo)), 0., 1.) : 1.;
            else peso = hi ? std::clamp((std::log(hi) - x) / (std::log(hi) - c), 0., 1.) : 1.;
            peso = std::sqrt(peso) * (lp.on ? std::sqrt(carga) : std::sqrt(1 - carga));   // equal-power
            const double passo = std::clamp(rpm, 800., 9000.) / lp.rpm;
            lp.fase += passo; if (lp.fase >= (double)lp.s.size()) lp.fase -= lp.s.size();
            if (peso <= 0.001) continue;
            auto amostra = [&](double fase) {
                fase = std::fmod(fase, (double)lp.s.size()); if (fase < 0) fase += lp.s.size();
                const size_t i0 = (size_t)fase; const double fr = fase - i0;
                return lp.s[i0] * (1 - fr) + lp.s[(i0 + 1) % lp.s.size()] * fr;
            };
            l += peso * amostra(lp.fase);
            r += peso * amostra(lp.fase - 31);   // ~0,65 ms: largura sem cancelar agudo
        }
        const double a = .573;   // 1-exp(-2pi*6500/48000)
        lp_[0][0] += (l - lp_[0][0]) * a; lp_[0][1] += (lp_[0][0] - lp_[0][1]) * a; l = lp_[0][1];
        lp_[1][0] += (r - lp_[1][0]) * a; lp_[1][1] += (lp_[1][0] - lp_[1][1]) * a; r = lp_[1][1];
        l *= ganho; r *= ganho;
    }
};
using SomGravadoMRX = SomGravado;   // nome original do teste do MRX
