// Eco do MC40. Ambiente: reflexos soltos do muro, do barranco e da mata, e a cauda que eles deixam (oito linhas cruzadas). Cano: a onda bate na boca do escape e volta.
#pragma once
#include <cmath>
#include <vector>
class Ambiente {
    static constexpr int N = 8; std::vector<float> d_[N], pre_; int i_[N] = {}, p_ = 0; double lp_[N] = {}, hp_ = 0, e_[2] = {}; double fb_[N] = {};
public:
    // t60 em segundos; as distancias sao estimadas para autodromo aberto (12 a 45 m ate o que devolve o som)
    void prepara(double t60 = 1.25, double sr = 48000) { const int L[N] = {1693, 2111, 2539, 2903, 3331, 3767, 4211, 4657}; for (int k = 0; k < N; k++) { d_[k].assign(L[k], 0); fb_[k] = std::pow(10., -3. * L[k] / sr / t60); } pre_.assign(16384, 0); }
    bool pronto() const { return !pre_.empty(); }
    void roda(double x, double &l, double &r) {
        hp_ += (x - hp_) * .012; x -= hp_; pre_[p_ & 16383] = (float)x; auto t = [&](int a) { return (double)pre_[(p_ - a) & 16383]; }; p_++;      // sem o grave parado, que so embola
        e_[0] += (t(3360) * .62 + t(6050) * .44 + t(9410) * .30 - e_[0]) * .42; e_[1] += (t(4130) * .58 + t(7230) * .40 + t(11020) * .27 - e_[1]) * .42;
        double y[N], s = 0; for (int k = 0; k < N; k++) { const double v = d_[k][i_[k]]; lp_[k] += (v - lp_[k]) * .46; y[k] = lp_[k] * fb_[k]; s += y[k]; } s *= 2. / N;
        const double in = t(1700) * .30; double a = 0, b = 0; for (int k = 0; k < N; k++) { d_[k][i_[k]] = (float)(y[k] - s + (k & 2 ? -in : in)); if (++i_[k] == (int)d_[k].size()) i_[k] = 0; (k & 1 ? a : b) += k & 4 ? -y[k] : y[k]; }
        l = e_[0] + a; r = e_[1] + b;
    }
};
class Cano {      // onda ida e volta num cano de ~1,9 m com gas quente (estimado): 7,3 ms, volta invertida na boca aberta
    float b_[512] = {}; unsigned i_ = 0; double lp_ = 0;
public:
    double roda(double x, double k) { const double v = b_[(i_ - 350) & 511]; lp_ += (v - lp_) * .40; const double y = x - .62 * k * lp_; b_[i_++ & 511] = (float)y; return y * (1 - .16 * k); }
};
