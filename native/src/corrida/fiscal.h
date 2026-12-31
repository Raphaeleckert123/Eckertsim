// Fiscal do servidor: confere se cada participante corre com o mesmo carro, a mesma fisica e o mesmo acerto permitido, e se o que ele manda pela rede cabe nas leis do carro.
#pragma once
#include <algorithm>
#include <cmath>
#include <cstddef>
#include <cstring>
#include <string>
#include <vector>
#include "car.h"
// Acerto permitido: nome, valor de fabrica, minimo e maximo (os mesmos das reguas do menu e do painel a bordo)
struct LimiteAcerto { const char *nome; double fabrica, min, max; };
static constexpr LimiteAcerto ACERTOS[] = {{"asa_f", 1, .85, 1.2}, {"asa_t", 1, .85, 1.2}, {"mola_f", 1, .7, 1.4}, {"mola_t", 1, .7, 1.4}, {"amort", 1, .6, 1.6}, {"stagger", 0, -.003, .003}, {"marchas", 1, .92, 1.08}, {"jack", 0, -.0127, .0127}, {"barra_f", 1, .5, 1.5}, {"barra_t", 1, .5, 1.5}, {"freio", 0, -.05, .05}, {"mapa", 1, .84, 1}, {"camb_f", 0, -.05, .02}, {"camb_t", 0, -.05, .02}, {"conv_f", 0, -.012, .012}, {"conv_t", 0, -.012, .012}, {"alt_f", 0, -.025, .025}, {"alt_t", 0, -.025, .025}, {"psi_f", 1, .88, 1.12}, {"psi_t", 1, .88, 1.12}, {"dif", 1, .4, 1.8}};
// Unica conta que transforma acerto em carro: o jogo usa para montar, o servidor para conferir. g(nome, padrao) le o valor
template <class G> void acerta(CarSpec &c, const CarSpec &b, G g) {
    const double af = g("asa_f", 1.), ar = g("asa_t", 1.), lf = b.cla * b.aero_front * af, lr = b.cla * (1 - b.aero_front) * ar; c.cla = lf + lr; c.aero_front = lf / c.cla; c.cda = b.cda * (1 + .10 * (af - 1) + .22 * (ar - 1));
    c.kf = b.kf * g("mola_f", 1.); c.kr = b.kr * g("mola_t", 1.); c.cf = b.cf * g("amort", 1.); c.cr = b.cr * g("amort", 1.); c.arb_f = b.arb_f * g("barra_f", 1.); c.arb_r = b.arb_r * g("barra_t", 1.);
    c.brake_front = std::clamp(b.brake_front + g("freio", 0.), .40, b.fwd ? .90 : .75); c.stagger = b.stagger + g("stagger", 0.); c.jack = std::clamp(g("jack", 0.), -.0127, .0127); c.power = b.power * g("mapa", 1.); c.cam_f = b.cam_f + g("camb_f", 0.); c.cam_r = b.cam_r + g("camb_t", 0.); c.conv_f = b.conv_f + g("conv_f", 0.); c.conv_r = b.conv_r + g("conv_t", 0.); c.alt_f = b.alt_f + g("alt_f", 0.); c.alt_r = b.alt_r + g("alt_t", 0.); c.psi_f = b.psi_f * g("psi_f", 1.); c.psi_r = b.psi_r * g("psi_t", 1.); c.lsd_pre = b.lsd_pre * g("dif", 1.); c.lsd_k = b.lsd_k * g("dif", 1.); const double k = g("marchas", 1.); for (int i = 0; i < 6; i++) c.gear[i] = b.gear[i] * k;
}
// Todos os numeros do carro em fila (aderencia, massa, potencia, asa, suspensao, pneu...): nada fica de fora se um campo novo entrar em CarSpec
inline std::vector<double> ficha(const CarSpec &c) {
    static_assert(sizeof(CarSpec) % 8 == 0); const size_t n = sizeof(CarSpec) / 8, fs = offsetof(CarSpec, spool) / 8, fc = offsetof(CarSpec, cyl) / 8; std::vector<double> r(n); std::memcpy(r.data(), (const void *)&c, n * 8); r[fs] = c.spool + 2 * c.fwd; r[fc] = c.cyl;
    r[offsetof(CarSpec, cambio) / 8] = c.cambio * 100 + c.marchas; r[offsetof(CarSpec, pneu_rua) / 8] = c.pneu_rua;      // inteiros dividem a casa com outro inteiro ou com enchimento sem valor: vao por extenso, senao carro honesto cai
    return r;
}
template <class G> std::string confere_carro(const std::vector<double> &veio, const CarSpec &fabrica, G g) {
    for (const auto &a : ACERTOS) { const double x = g(a.nome, a.fabrica); if (!std::isfinite(x) || x < a.min - 1e-6 || x > a.max + 1e-6) return std::string("Acerto fora do permitido: ") + a.nome; }
    CarSpec c = fabrica; acerta(c, fabrica, g); const auto quer = ficha(c); if (veio.size() != quer.size()) return "Os dados do carro são de outra versão da física."; auto dif = [&](size_t i) { return !(std::fabs(veio[i] - quer[i]) <= 1e-6 * std::max(1., std::fabs(quer[i]))); };
    if (dif(offsetof(CarSpec, mu) / 8)) return "A aderência do carro é diferente da do servidor."; if (dif(offsetof(CarSpec, power) / 8)) return "A potência do carro é diferente da do servidor."; if (dif(offsetof(CarSpec, mass) / 8)) return "O peso do carro é diferente do do servidor.";
    for (size_t i = 0; i < quer.size(); i++) if (dif(i)) return "A física do carro é diferente da do servidor (parâmetro " + std::to_string(i) + ")."; return "";
}
// O que chega pela rede pode ser forjado; o movimento, nao. A cada meio segundo compara curva, arrancada e salto com o que o carro consegue, com folga.
class Movimento {
public:
    void comeca(const CarSpec &c, bool oval) { c_ = c; incl_ = oval ? 3.2 : 0; n_ = 0; nota_ = 0; motivo_.clear(); }
    // t: relogio da prova; ganhou: metros de pista avancados desde a amostra anterior; andou: metros de verdade no mapa. Verdadeiro: passou do aceitavel
    // Fora da pista, a posicao na volta pode pular para o trecho vizinho com o carro quase parado: so e salto se o carro tambem mudou de lugar
    bool ve(double t, const V3 &v, double ganhou, double andou = 1e9) {
        if (n_ && t <= t0_ + 1e-4) return false; if (n_ && std::min(ganhou, andou) > len(v) * (t - tu_) + 30) { marca(1.5, "O carro saltou para a frente na pista."); n_ = 0; } if (n_ && t - tu_ > .35) n_ = 0;      // pacotes perdidos: recomeca a janela
        tu_ = t; const double vh = std::hypot(v.x, v.y); if (!n_) { t0_ = t; v0_ = v; giro_ = 0; menor_ = vh; va_ = v; n_ = 1; return pego(); }
        const double cr = va_.x * v.y - va_.y * v.x, dt_ = va_.x * v.x + va_.y * v.y; if (vh > 3) giro_ += std::atan2(cr, dt_); menor_ = std::min(menor_, vh); va_ = v; n_++; const double T = t - t0_; if (T < .5) return pego();
        const double a = std::hypot(v0_.x, v0_.y), vm = .5 * (a + vh), q = .5 * c_.rho * c_.cla * vm * vm / c_.mass, lat = std::fabs(giro_) / T * vm, sobe = (vh - a) / T; bool ruim = false;
        const double disp = c_.eff * (c_.power + c_.hybrid) / (c_.mass * std::max(8., vm)), ar = .5 * c_.rho * c_.cda * .8 * vm * vm / c_.mass, tr = c_.mu * (9.81 + q), usa = sobe + ar; const bool inteiro = menor_ > .88 * a && vh > .88 * a; if (vm > 15 && inteiro) rl = std::max(rl, (lat - incl_) / tr); if (vm > 25) ra = std::max(ra, (usa - .6) / disp);
        if (inteiro && vm > 15 && lat > 1.15 * tr + incl_ + .8) { marca(1, "Aderência em curva acima do que o carro consegue."); ruim = true; }      // inteiro: sem batida no meio
        if (vm > 25 && usa > .98 * disp + .6) { marca(1, "Aceleração acima do que o motor consegue."); ruim = true; }
        if (vh > 1.18 * std::cbrt(2 * (c_.power + c_.hybrid) / (c_.rho * c_.cda * .62))) { marca(1, "Velocidade acima do que o carro consegue."); ruim = true; }
        if (!ruim) nota_ = std::max(0., nota_ - .12); n_ = 0; return pego();
    }
    const std::string &motivo() const { return motivo_; } double nota() const { return nota_; } double pior = 0, rl = 0, ra = 0;
private:
    void marca(double x, const char *m) { nota_ += x; pior = std::max(pior, nota_); motivo_ = m; } bool pego() const { return nota_ >= 4; }
    CarSpec c_; int n_ = 0; double incl_ = 0, t0_ = 0, tu_ = 0, giro_ = 0, menor_ = 0, nota_ = 0; V3 v0_, va_; std::string motivo_;
};

// Presets de acerto (ponto de partida, nao verdade): 0 fabrica, 1 chuva, 2 classificacao, 3 endurance.
inline double valor_preset(int preset, const char *nome) {
    double fab = 1; for (const auto &a : ACERTOS) if (!std::strcmp(nome, a.nome)) fab = a.fabrica;
    struct P { const char *n; double chuva, qualy, endu; };
    static const P T[] = {{"asa_f",1.12,1.05,1.02},{"asa_t",1.15,1.0,1.05},{"mola_f",.85,1.15,1.0},{"mola_t",.85,1.1,1.0},
        {"amort",.8,1.1,1.0},{"barra_f",.7,1.15,1.0},{"barra_t",.65,1.1,.95},{"freio",-.02,.01,0},{"marchas",.98,1.03,1.0},
        {"psi_f",.94,1.02,1.0},{"psi_t",.94,1.02,1.0},{"camb_f",-.01,-.03,-.02},{"camb_t",-.01,-.025,-.015},
        {"alt_f",.01,-.012,0},{"alt_t",.01,-.01,.002},{"dif",.7,1.2,1.0},{"mapa",.92,1, .97}};
    for (const auto &p : T) if (!std::strcmp(nome, p.n)) return preset == 1 ? p.chuva : preset == 2 ? p.qualy : preset == 3 ? p.endu : fab;
    return fab;
}
