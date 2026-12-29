#include "painel.h"
#include "../../../conteudo/carros/registro.h"
#include <algorithm>
static const Cor CIANO{.35f, .85f, 1}, VERDE{.15f, .9f, .35f}, AMAR{1, .85f, .1f}, VERM{1, .16f, .1f}, AZUL{.15f, .4f, 1}, ROXO{.62f, .3f, 1}, BR{1, 1, 1}, PRETO{0, 0, 0}, LAR{1, .42f, .05f}, CZ{.55f, .58f, .62f}, FU{.045f, .05f, .06f};
static Cor vezes(Cor c, float k) { return {c.r * k, c.g * k, c.b * k, 1}; }
static Cor meio(Cor a, Cor b, float k) { return {a.r + (b.r - a.r) * k, a.g + (b.g - a.g) * k, a.b + (b.b - a.b) * k, 1}; }
static std::string n(const char *f, double x) { char c[40]; std::snprintf(c, sizeof c, f, x); return c; }
static std::string tp(double s, const char *vazio) { if (s <= 0) return vazio; char c[40]; if (s < 60) std::snprintf(c, sizeof c, "%.3f", s); else std::snprintf(c, sizeof c, "%d:%06.3f", (int)(s / 60), std::fmod(s, 60)); return c; }
static void disco(Tela2D &t, float x, float y, float r, Cor c) { for (int k = 0; k < 20; k++) { const float a = k * .314159f, b = a + .314159f; t.tri(x, y, x + r * std::cos(a), y + r * std::sin(a), x + r * std::cos(b), y + r * std::sin(b), c); } }
static std::string marcha(int g) { return g == 0 ? "N" : g < 0 ? "R" : std::to_string(g); }
void Painel::desenha(Tela2D &t, const Tela &e, bool ir18, bool kmh, double dt) { desenha(t, e, ir18 ? cockpit_ir18() : cockpit_mc40(), kmh, dt); }
void Painel::desenha(Tela2D &t, const Tela &e, const char *carro_id, bool kmh, double dt) { const Cockpit *c = cockpit_do_carro(carro_id); desenha(t, e, c ? *c : cockpit_mc40(), kmh, dt); }
void Painel::desenha(Tela2D &t, const Tela &e, const Cockpit &ck, bool kmh, double dt) {
    const Car &c = e.eu; t_ += dt; lento_ += dt; if (lento_ > .08) { lento_ = 0; rpm_ = (int)std::lround(c.rpm / 10) * 10; } if (bat_ >= 0 && dt > 0) fluxo_ += ((c.battery - bat_) / dt - fluxo_) * .15; bat_ = c.battery;
    if (c.laps != volta_) { if (c.laps > volta_ && volta_ >= 0 && c.last_lap > 0 && c.last_lap == c.best_lap) melhor_ = agora_; if (c.laps < volta_) melhor_.clear(); volta_ = c.laps; std::fill(agora_.begin(), agora_.end(), -1.); tem_ = false; }      // delta: tempo de passagem a cada 10 m contra a melhor volta
    const size_t i = (size_t)(std::max(0., c.s) / 10); if (i >= agora_.size()) agora_.resize(i + 1, -1.); if (agora_[i] < 0) { agora_[i] = c.lap_time; tem_ = c.lap_valid && i < melhor_.size() && melhor_[i] >= 0; if (tem_) delta_ = c.lap_time - melhor_[i]; }
    t.fixo(LARG, ck.tipo == 0 ? 752 : ALT); if (ck.tipo == 0) indy(t, e, kmh); else if (ck.tipo == 1) ft(t, e, kmh); else simples(t, e, ck, kmh);
}
void Painel::caixa(Tela2D &t, float x, float y, const char *nome, const std::string &v, Cor c, Cor fundo) { t.ret(x, y, 350, 122, c); t.ret(x + 3, y + 3, 344, 116, fundo); t.ret(x, y, 350, 34, vezes(c, .55f)); t.texto(x + 175, y + 27, nome, 26, BR, true, Lado::MEIO); t.texto(x + 175, y + 100, v, 60, BR, true, Lado::MEIO); }
void Painel::indy(Tela2D &t, const Tela &e, bool kmh) {
    const Car &c = e.eu; const Cor esc{.02f, .03f, .05f}, vaz{.06f, .07f, .09f}; const float f = (float)(c.rpm / c.c.rpm_max); t.ret(0, 0, 1066, 860, PRETO); const float H = 623;
    t.texto(533, 250, marcha(c.gear), 300, AMAR, true, Lado::MEIO); t.texto(533, 372, n("%.0f", c.speed() * (kmh ? 3.6 : 2.23694)), 112, BR, true, Lado::MEIO); t.texto(533, 408, kmh ? "km/h" : "mph", 30, CIANO, false, Lado::MEIO);
    caixa(t, 18, 16, "ÚLTIMA", tp(c.last_lap, "--.---"), VERDE, esc); caixa(t, 18, 150, "MELHOR", tp(c.best_lap, "--.---"), ROXO, esc); caixa(t, 18, 284, ("VOLTA " + std::to_string(c.laps + 1)).c_str(), tp(c.lap_time, "--.---"), c.lap_valid ? CIANO : AMAR, esc);
    caixa(t, 698, 16, "DELTA", tem_ ? n("%+.2f", delta_) : "--.--", CIANO, !tem_ ? esc : delta_ <= 0 ? Cor{0, .35f, .1f} : Cor{.45f, .03f, .02f}); if (c.c.hybrid > 0) caixa(t, 698, 150, fluxo_ > .01 ? "RECARREGA" : fluxo_ < -.01 ? "ENTREGA" : "HÍBRIDO", n("%.0f %%", c.battery * 100), fluxo_ > .01 ? VERM : VERDE, esc); caixa(t, 698, 284, "RPM", std::to_string(rpm_), CIANO, esc);
    t.ret(18, 420, 1030, 24, vaz); t.ret(18, 420, 1030 * std::clamp(f, 0.f, 1.f), 24, f < .92f ? VERDE : f < .97f ? AMAR : VERM);
    for (int i = 0; i < 4; i++) { const float x = 18.f + (i % 2) * 180, y = 458.f + (i / 2) * 78, s = (float)std::clamp(std::fabs(c.wh[i].slip), 0., 1.5); t.ret(x, y, 170, 70, {.35f, .4f, .45f}); t.ret(x + 2, y + 2, 166, 66, meio(meio({.03f, .05f, .08f}, {.6f, .35f, 0}, std::min(s, 1.f)), {.7f, .05f, .03f}, std::clamp(s * 2 - 2, 0.f, 1.f))); t.texto(x + 85, y + 50, n("%.1f kN", c.wh[i].fz / 1000), 42, BR, true, Lado::MEIO); }
    for (int k = 0; k < 2; k++) { const float y = 458.f + k * 78; t.texto(398, y + 48, k ? "FREIO" : "ACEL", 34, CIANO, true); t.ret(528, y, 520, 70, vaz); t.ret(528, y, 520 * (float)std::clamp(k ? e.u.brake : e.u.throttle, 0., 1.), 70, k ? VERM : VERDE); }
    auto led = [&](int i, Cor q) { t.ret(i * 40.f, H + 3, 40, 37, q); }; const bool troca = f > (c.gear < 6 ? .975f : .995f); const int ac = (int)(std::clamp((f - .84f) / .13f, 0.f, 1.f) * 10); for (int i = 0; i < 10; i++) led(i, troca ? std::fmod(t_, .1) < .06 ? AZUL : PRETO : vezes(i < 3 ? VERDE : i < 6 ? AMAR : VERM, i < ac ? 1 : .04f));
    bool fora = c.hit > 0; for (auto &w : c.wh) fora |= w.grass; for (int i = 0; i < 3; i++) { led(10 + i, c.c.hybrid > 0 && std::fabs(fluxo_) > .01 ? fluxo_ > 0 ? VERM : VERDE : vezes(VERDE, .04f)); led(13 + i, vezes(AMAR, fora ? 1 : .04f)); } const Cor an[4] = {ROXO, {1, .2f, .15f}, {.2f, .6f, 1}, VERDE}; for (int i = 0; i < 4; i++) led(16 + i, vezes(an[i], .55f)); for (int i = 0; i < 8; i++) led(20 + i, vezes(i < 2 ? VERM : i < 4 ? AMAR : VERDE, c.battery * 8 > i + .5 ? 1 : .04f));
    static const std::pair<const char *, Cor> B[12] = {{"R", {.2f, .45f, 1}}, {"DRK", {1, .85f, .2f}}, {"WJ-", {.1f, .75f, .7f}}, {"PLC", {.2f, .85f, 1}}, {"-", {.62f, .35f, 1}}, {"HYB", {.15f, .85f, .35f}}, {"UP", {1, .55f, .15f}}, {"RAD", {.5f, .75f, 1}}, {"WJ+", {.5f, .75f, 1}}, {"NEU", {.2f, .45f, 1}}, {"+", {.62f, .35f, 1}}, {"OT", {1, .2f, .15f}}};
    for (int i = 0; i < 12; i++) { const float x = i * 88.f; t.ret(x, H + 41, 88, 88, vezes(B[i].second, .30f)); disco(t, x + 44, H + 85, 33, vezes(B[i].second, i == 5 && fluxo_ < -.01 ? 1 : .62f)); const std::string s = B[i].first; t.texto(x + 44, H + 97, s, s.size() > 1 ? 32 : 46, BR, true, Lado::MEIO); }
}
void Painel::bloco(Tela2D &t, float x, float y, float w, const std::string &nome, const std::string &v, Cor c, float tam) { t.ret(x, y, w, 80, FU); t.ret(x, y, 5, 80, LAR); t.texto(x + 14, y + 26, nome, 22, CZ, true); t.texto(x + w - 10, y + 66, v, tam, c, true, Lado::DIR); }
void Painel::ft(Tela2D &t, const Tela &e, bool kmh) {
    const Car &c = e.eu; const float f = (float)(c.rpm / c.c.rpm_max), x = 142, y = 128; const bool troca = f > (c.gear < 6 ? .975f : .995f), pisca = std::fmod(t_, .1) < .06; t.ret(0, 0, 1066, 860, PRETO); t.ret(0, 0, 1066, 672, {.022f, .023f, .026f}); t.ret(x - 8, y - 8, 798, 456, PRETO);
    t.ret(x + 10, y + 34, 762, 54, {.07f, .075f, .085f}); for (int i = 0; i < 60; i++) { const float q = (i + .5f) / 60; if (q <= f) t.ret(x + 10 + i * 12.7f, y + 34, 10.5f, 54, q < .78f ? VERDE : q < .92f ? AMAR : VERM); } for (int k = 0; k <= (int)(c.c.rpm_max / 1000); k++) { const float px = x + 10 + 762 * k * 1000 / (float)c.c.rpm_max; t.ret(px - 1, y + 26, 2, 8, CZ); t.texto(px, y + 24, std::to_string(k), 22, CZ, true, Lado::MEIO); }
    t.ret(x + 266, y + 98, 250, 332, troca && pisca ? VERM : Cor{.03f, .034f, .042f}); t.texto(x + 391, y + 288, marcha(c.gear), 230, BR, true, Lado::MEIO); t.texto(x + 391, y + 372, n("%.0f", c.speed() * (kmh ? 3.6 : 2.23694)), 84, LAR, true, Lado::MEIO); t.texto(x + 391, y + 416, kmh ? "km/h" : "mph", 26, CZ, false, Lado::MEIO);
    bloco(t, x + 10, y + 98, 248, "RPM", std::to_string(rpm_), f > .95f ? VERM : BR, 54); bloco(t, x + 10, y + 182, 122, "TPS %", n("%.0f", std::clamp(e.u.throttle, 0., 1.) * 100), BR, 46); bloco(t, x + 136, y + 182, 122, "FREIO %", n("%.0f", std::clamp(e.u.brake, 0., 1.) * 100), BR, 46); bloco(t, x + 10, y + 266, 122, "ABS", c.c.abs > 0 ? "ON" : "OFF", e.abs ? AMAR : BR, 46); bloco(t, x + 136, y + 266, 122, "TC", c.c.tc > 0 ? "ON" : "OFF", e.tc ? AMAR : BR, 46); bloco(t, x + 10, y + 350, 248, "COMBUSTÍVEL L", n("%.1f", c.tanque), BR, 46);
    bloco(t, x + 524, y + 98, 248, "VOLTA " + std::to_string(c.laps + 1), tp(c.lap_time, "--:--.---"), c.lap_valid ? BR : AMAR, 42); bloco(t, x + 524, y + 182, 248, "ÚLTIMA", tp(c.last_lap, "--:--.---"), BR, 42); bloco(t, x + 524, y + 266, 248, "MELHOR", tp(c.best_lap, "--:--.---"), VERDE, 42);
    t.ret(x + 524, y + 350, 248, 80, FU); t.ret(x + 524, y + 350, 5, 80, LAR); t.texto(x + 538, y + 376, "PNEUS", 22, CZ, true); for (int i = 0; i < 4; i++) { const float s = (float)std::clamp(std::fabs(c.wh[i].slip), 0., 1.5); t.ret(x + 650 + (i % 2) * 58, y + 356 + (i / 2) * 36, 50, 32, meio(meio(vezes(VERDE, .55f), AMAR, std::min(s, 1.f)), VERM, std::clamp(s * 2 - 2, 0.f, 1.f))); }
    auto led = [&](float px, float py, float r, Cor q, bool on) { disco(t, px, py, r + 5, PRETO); disco(t, px, py, r, on ? q : Cor{q.r * .09f + .03f, q.g * .09f + .03f, q.b * .09f + .03f}); if (on) disco(t, px, py, r / 2, meio(q, BR, .55f)); }; int k = (int)(std::clamp((f - .78f) / .18f, 0.f, 1.f) * 12); for (int i = 0; i < 12; i++) led(203.f + i * 60, 72, 17, troca ? AZUL : i < 4 ? VERDE : i < 8 ? AMAR : VERM, troca ? pisca : i < k);
    const bool on[4] = {c.hit > 0, e.u.brake > .05, c.wh[0].slip > 1 || c.wh[1].slip > 1, c.wh[2].slip > 1 || c.wh[3].slip > 1}; const Cor q4[4] = {VERM, AZUL, AMAR, AMAR}; for (int i = 0; i < 4; i++) for (float px : {70.f, 996.f}) led(px, 190.f + i * 104, 15, q4[i], on[i]);
    k = (int)(std::clamp((f - .78f) / .18f, 0.f, 1.f) * 15); for (int i = 0; i < 15; i++) t.ret(i * 50.f, 680, 50, 32, vezes(troca ? AZUL : i < 5 ? VERDE : i < 10 ? AMAR : VERM, (troca ? pisca : i < k) ? 1 : .10f));
    static const std::pair<const char *, Cor> B[8] = {{"N", {.05f, .55f, .2f}}, {"PIT", {.85f, .08f, .06f}}, {"TC-", {.9f, .75f, .1f}}, {"TC+", {.9f, .75f, .1f}}, {"FAR", {.12f, .25f, .8f}}, {"OK", {.12f, .25f, .8f}}, {"MARK", {.1f, .1f, .11f}}, {"RAD", {.75f, .76f, .78f}}}; for (int i = 0; i < 8; i++) { const std::string s = B[i].first; t.ret(i * 133.f, 718, 133, 133, vezes(B[i].second, .62f)); t.texto(i * 133.f + 66, 718 + 66 + (s.size() == 1 ? 30 : 16), s, s.size() == 1 ? 84 : 44, i == 2 || i == 3 || i == 7 ? PRETO : BR, true, Lado::MEIO); }
}

// Layout generico dos carros sem painel proprio desenhado ainda: identidade vem do
// descritor do carro (cor, leds, ABS/TC que ele tem), nao do MC40. Digital (2) e
// analogico (3) dividem os campos; o analogico ganha a barra de giro larga.
void Painel::simples(Tela2D &t, const Tela &e, const Cockpit &ck, bool kmh) {
    const Car &c = e.eu; const Cor ac{ck.cor[0], ck.cor[1], ck.cor[2]}; const float f = (float)(c.rpm / c.c.rpm_max);
    t.ret(0, 0, 1066, 860, PRETO); t.ret(0, 0, 1066, 672, {.022f, .023f, .026f});
    const int nl = ck.leds > 0 ? ck.leds : 8; const int acesos = (int)(std::clamp((f - .78f) / .18f, 0.f, 1.f) * nl);
    for (int i = 0; i < nl; i++) t.ret(60.f + i * (946.f / nl), 40, 946.f / nl - 8, 34, vezes(i < nl / 3 ? VERDE : i < 2 * nl / 3 ? AMAR : VERM, i < acesos ? 1 : .10f));
    if (ck.tipo == 3) { t.ret(60, 110, 946, 70, {.07f, .075f, .085f}); t.ret(60, 110, 946 * std::clamp(f, 0.f, 1.f), 70, f < .85f ? ac : VERM); }
    t.texto(533, 430, marcha(c.gear), 300, BR, true, Lado::MEIO);
    t.texto(533, 540, n("%.0f", c.speed() * (kmh ? 3.6 : 2.23694)), 110, ac, true, Lado::MEIO);
    t.texto(533, 585, kmh ? "km/h" : "mph", 30, CZ, false, Lado::MEIO);
    bloco(t, 60, 220, 260, "RPM", std::to_string(rpm_), f > .95f ? VERM : BR, 54);
    bloco(t, 746, 220, 260, "VOLTA " + std::to_string(c.laps + 1), tp(c.lap_time, "--:--.---"), c.lap_valid ? BR : AMAR, 42);
    bloco(t, 60, 330, 260, "COMBUSTÍVEL L", n("%.1f", c.tanque), BR, 46);
    bloco(t, 746, 330, 260, "MELHOR", tp(c.best_lap, "--:--.---"), VERDE, 42);
    if (ck.abs) bloco(t, 60, 470, 122, "ABS", c.c.abs > 0 ? "ON" : "OFF", e.abs ? AMAR : BR, 46);
    if (ck.tc) bloco(t, 198, 470, 122, "TC", c.c.tc > 0 ? "ON" : "OFF", e.tc ? AMAR : BR, 46);
    if (ck.hibrido) bloco(t, 60, 470, 260, "HÍBRIDO", n("%.0f %%", c.battery * 100), VERDE, 46);
}
