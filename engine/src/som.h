// Saida de som do Windows (WASAPI): uma linha propria pede amostras a simulacao, do ponto onde esta a camera.
#pragma once
#include "entorno.h"
// Sons do menu, todos sintetizados na hora: tique ao andar, batida ao confirmar, queda ao voltar, clique fino ao mexer num valor, arranque ao ir para a pista
class Bipes {
public:
    enum Tipo { NADA, ANDA, CONFIRMA, VOLTA, VALOR, PISTA_, AVISO }; void toca(int t) { if (t > NADA && t <= AVISO) fila_.store(t); }
    void mistura(float *x, int n, float vol) {
        if (const int t = fila_.exchange(NADA)) { Voz &v = v_[k_++ % 6]; v = {t, 0, 0, 0, 0, 0}; }
        for (int i = 0; i < n; i++) { float l = 0, r = 0; for (Voz &v : v_) if (v.tipo) { const float s = amostra(v), p = v.tipo == ANDA || v.tipo == VALOR ? .5f : .5f + .22f * std::sin(v.t * 9); l += s * (1 - p) * 2; r += s * p * 2; }
            // eco curto de garagem: tira o jeito de bipe seco
            const float el = d_[(q_ - 1693) & 8191][1], er = d_[(q_ - 2311) & 8191][0]; ab_[0] += (el - ab_[0]) * .22f; ab_[1] += (er - ab_[1]) * .22f; d_[q_][0] = l + ab_[0] * .38f; d_[q_][1] = r + ab_[1] * .38f; q_ = (q_ + 1) & 8191;
            x[2 * i] = std::clamp(x[2 * i] + vol * (l + ab_[0] * .42f), -1.f, 1.f); x[2 * i + 1] = std::clamp(x[2 * i + 1] + vol * (r + ab_[1] * .42f), -1.f, 1.f); }
    }
private:
    struct Voz { int tipo = 0; float t = 0, f1 = 0, f2 = 0, lp = 0, bp = 0; }; Voz v_[6]; std::atomic<int> fila_{0}; int k_ = 0, q_ = 0; float d_[8192][2] = {}, ab_[2] = {}; unsigned z_ = 0x9E3779B9u;
    float ruido() { z_ ^= z_ << 13; z_ ^= z_ >> 17; z_ ^= z_ << 5; return (int)z_ * (1 / 2147483648.f); }
    float amostra(Voz &v) {
        constexpr float P = 6.2831853f, DT = 1 / 48000.f; const float t = v.t; v.t += DT; const float w = ruido(); auto tom = [&](float &f, float hz) { f += hz * DT; if (f > 1) f -= 1; return std::sin(P * f); };
        auto corpo = [&](float corte, float q) { const float g = P * corte * DT; v.lp += g * v.bp; v.bp += g * (w - v.lp - q * v.bp); return v.bp; };
        switch (v.tipo) {
        case ANDA: if (t > .09f) v.tipo = 0; return .20f * corpo(2300, .5f) * std::exp(-t / .006f) + .10f * tom(v.f1, 640) * std::exp(-t / .014f);
        case VALOR: if (t > .06f) v.tipo = 0; return .16f * corpo(3600, .5f) * std::exp(-t / .004f) + .05f * tom(v.f1, 980) * std::exp(-t / .009f);
        case CONFIRMA: if (t > .5f) v.tipo = 0; return .42f * tom(v.f1, 62 + 95 * std::exp(-t / .022f)) * std::exp(-t / .085f) + .24f * corpo(1500, .7f) * std::exp(-t / .013f) + .07f * tom(v.f2, 392) * std::exp(-t / .11f);
        case VOLTA: if (t > .35f) v.tipo = 0; return .26f * tom(v.f1, 120 + 150 * std::exp(-t / .05f)) * std::exp(-t / .055f) + .13f * corpo(900, .8f) * std::exp(-t / .018f);
        case PISTA_: if (t > 1.6f) v.tipo = 0; return (.50f * tom(v.f1, 44 + 110 * std::exp(-t / .035f)) * std::exp(-t / .26f) + .30f * corpo(300 + 3800 * std::min(1.f, t / .7f), .55f) * std::min(1.f, t / .45f) * std::exp(-std::max(0.f, t - .45f) / .22f));      // ar comprimido subindo
        default: if (t > .4f) v.tipo = 0; return .20f * tom(v.f1, t < .11f ? 330 : 262) * std::exp(-(t < .11f ? t : t - .11f) / .09f);
        }
    }
};
class Som {
public:
    Som(Sim &s, Entorno &e) : sim_(s), ent_(e), fio_(&Som::toca, this) {} ~Som() { vivo_ = false; fio_.join(); }
    Bipes bipes; std::atomic<float> vol_menu{.7f};
    void ouvido(int mic, F3 pos, F3 dir, F3 vel, float volume) { std::lock_guard<std::mutex> l(mx_); mic_ = mic; pos_ = pos; dir_ = dir; vel_ = vel; vol_ = volume; }
private:
    void toca(); void saida(); Sim &sim_; Entorno &ent_; std::mutex mx_; int mic_ = 0; F3 pos_, dir_{1, 0, 0}, vel_; float vol_ = 0; std::atomic<bool> vivo_{true}; std::thread fio_;
};
