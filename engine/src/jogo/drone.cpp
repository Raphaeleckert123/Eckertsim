// Modo drone (tecla F na pista): voa livre por qualquer pista para conferir e corrigir. O mundo para enquanto se voa; online ele continua, entao so abre com o carro parado.
// Desenha por cima da cena o que a fisica usa (eixo, bordas, zebras, muros, linha dos carros, pit lane e vagas) e grava pontos a corrigir em config/correcoes_<pista>.csv.
#include "jogo.h"
#include <algorithm>
#include <cmath>
#include <fstream>
#include <filesystem>
using namespace cores;
static const char *TIPOS[8] = {"geral", "borda da pista", "zebra", "muro ou barreira", "altura do chão", "linha pintada", "pit lane", "objeto ou prédio"};
static const char *CAMADAS[4] = {"todas", "só a pista", "só o pit lane", "desligadas"};
static F3 frente(double giro, double inc) { return {(float)(std::sin(giro) * std::cos(inc)), (float)std::sin(inc), (float)(-std::cos(giro) * std::cos(inc))}; }

void Jogo::drone_liga(bool on) {
    if (on == drone_) return;
    if (on && online_ && t_.eu.speed() > 1.5) { hud_.aviso("Pare o carro para usar o drone"); return; }
    drone_ = livre_ = on; vlivre_ = F3{0, 0, 0};
    if (!on) { drone_salva(); if (dr_parou_) sim_.parado(false); dr_parou_ = false; return; }
    if (t_.c.empty()) { drone_ = livre_ = false; return; }
    const M4 &m = t_.c[0].m; const F3 f = m.linha(2) * -1; dr_giro_ = std::atan2(f.x, -f.z); dr_inc_ = -.45; dr_p_ = m.linha(3) - F3{f.x, 0, f.z} * 14 + F3{0, 9, 0}; dr_s_ = t_.eu.s; dr_puxa_ = false;
    if (!online_) { sim_.teclado(0, 0, 1, true); sim_.parado(true); dr_parou_ = true; }
    if (marcas_de_ != pista_) {      // retoma as marcas da ultima vez
        marcas_.clear(); marcas_de_ = pista_; std::ifstream a("config/correcoes_" + pista_ + ".csv"); std::string l; std::getline(a, l);
        while (std::getline(a, l)) { Marca q{}; int t = 0; std::replace(l.begin(), l.end(), ';', ' '); if (std::sscanf(l.c_str(), "%d %lf %lf %lf %lf %lf", &t, &q.s, &q.lat, &q.p.x, &q.p.y, &q.p.z) == 6) { q.tipo = std::clamp(t, 0, 7); marcas_.push_back(q); } }
    }
}
void Jogo::drone_salva() {
    if (marcas_de_.empty()) return; const std::string n = "config/correcoes_" + marcas_de_ + ".csv"; std::error_code er; if (marcas_.empty() && !std::filesystem::exists(n, er)) return; std::filesystem::create_directories("config", er);
    std::ofstream a(n); a << "tipo;s_m;lateral_m;x_m;y_m;altura_m;nome\n"; for (const Marca &q : marcas_) { char b[200]; std::snprintf(b, sizeof b, "%d;%.2f;%.2f;%.2f;%.2f;%.2f;%s\n", q.tipo, q.s, q.lat, q.p.x, q.p.y, q.p.z, TIPOS[q.tipo]); a << b; }
}
void Jogo::drone_marca() {
    if (!dr_ha_) { hud_.aviso("Mire no chão para marcar"); return; } const Track &p = sim_.pista(); const V3 q{dr_mira_.x, -dr_mira_.z, dr_mira_.y}; double h = -1; const TrackPoint k = p.query(q.x, q.y, h); marcas_.push_back({k.s, k.lat, q, dr_tipo_}); drone_salva();
}
void Jogo::drone_teclas() {      // com o drone no ar, nenhuma tecla chega ao carro
    const unsigned n = ent_.novo; const Track &p = sim_.pista(); const double L = p.length();
    if (jan_.tecla('F') || jan_.tecla(VK_ESCAPE) || (n & (B_B | B_START))) { drone_liga(false); return; }
    if (jan_.tecla('L') || (n & B_Y)) dr_linhas_ = (dr_linhas_ + 1) % 4;
    if (jan_.tecla('N') || (n & B_X)) dr_tipo_ = (dr_tipo_ + 1) % 8;
    if (jan_.tecla('M') || (n & B_A)) drone_marca();
    if (jan_.tecla(VK_BACK) && !marcas_.empty()) { marcas_.pop_back(); drone_salva(); }
    if (jan_.tecla('G')) { char a[96]; std::snprintf(a, sizeof a, "config/drone_%s_%04.0f.png", pista_.c_str(), dr_s_); grava_png(a, des_.foto()); }
    if (jan_.tecla('T')) { const V3 a = p.at(dr_s_, 0), b = p.at(dr_s_ + 1, 0); dr_giro_ = std::atan2(b.x - a.x, b.y - a.y); dr_inc_ = -1.5607; dr_p_ = g(a) + F3{0, 70, 0}; }      // vista de cima, com o sentido da pista para cima
    const int salto = (jan_.tecla(VK_NEXT) || (n & B_DIR) ? 1 : 0) - (jan_.tecla(VK_PRIOR) || (n & B_ESQ) ? 1 : 0);
    if (salto || jan_.tecla(VK_HOME)) {      // anda pela pista em passos de 50 m, olhando para a frente
        dr_s_ = salto ? std::fmod(std::floor(dr_s_ / 50 + .5) * 50 + salto * 50 + L, L) : 0; const bool cima = dr_inc_ < -1.4; const V3 a = p.at(dr_s_, 0), b = p.at(dr_s_ + 12, 0), o = p.at(std::fmod(dr_s_ - 14 + L, L), 0); dr_giro_ = std::atan2(b.x - a.x, b.y - a.y); if (cima) dr_p_ = g(a) + F3{0, 70, 0}; else { dr_p_ = g(o) + F3{0, 7, 0}; dr_inc_ = -.38; }
    }
}
void Jogo::drone_quadro(double dt) {
    const auto seg = [&](int k) { return jan_.segura(k) ? 1. : 0.; }; const Track &p = sim_.pista();
    if (jan_.preso) { if (dr_puxa_) { const double k = .0032; dr_giro_ -= (jan_.mx - dr_mx_) * k; dr_inc_ += (jan_.my - dr_my_) * k; } dr_puxa_ = true; dr_mx_ = jan_.mx; dr_my_ = jan_.my; } else dr_puxa_ = false;      // arrasta a cena com o botao esquerdo
    dr_giro_ += (seg(VK_RIGHT) - seg(VK_LEFT) + ((ent_.b & B_RB) ? 1. : 0.) - ((ent_.b & B_LB) ? 1. : 0.)) * 1.4 * dt; dr_inc_ = std::clamp(dr_inc_ + (seg(VK_UP) - seg(VK_DOWN) + ((ent_.b & B_CIMA) ? 1. : 0.) - ((ent_.b & B_BAIXO) ? 1. : 0.)) * 1.1 * dt, -1.5607, 1.2);
    const F3 o0 = dr_p_, f{(float)std::sin(dr_giro_), 0, (float)-std::cos(dr_giro_)}, r{-f.z, 0, f.x}; double h = dr_s_; const V3 v{o0.x, -o0.z, 0}; const TrackPoint perto = p.query(v.x, v.y, h); double alto = std::max(.4, o0.y - perto.z);
    const double vel = std::clamp(4 + alto * .9, 5., 90.) * (jan_.segura(VK_SHIFT) ? 4 : jan_.segura(VK_CONTROL) ? .2 : 1), a = seg('W') - seg('S') + ent_.y, l = seg('D') - seg('A') + ent_.x, c = seg('E') - seg('Q') + ent_.ace - ent_.fre;
    dr_p_ = o0 + (f * (float)a + r * (float)l + F3{0, (float)c, 0}) * (float)(vel * dt); if (jan_.roda) dr_p_ = dr_p_ + frente(dr_giro_, dr_inc_) * (float)(jan_.roda * std::max(1.5, alto * .15));
    const V3 w{dr_p_.x, -dr_p_.z, 0}; h = -1; const TrackPoint k = p.query(w.x, w.y, h); dr_s_ = k.s; dr_lat_ = k.lat; dr_p_.y = (float)std::clamp((double)dr_p_.y, k.z + .35, k.z + 600.);
    const F3 d = frente(dr_giro_, dr_inc_); solta_ = {M4::olha(dr_p_, dr_p_ + d), 60};
    // ponto do chao no centro da tela
    dr_ha_ = false; if (d.y < -.01f) { double t = std::max(.1, (dr_p_.y - k.z) / -d.y); for (int i = 0; i < 6; i++) { const F3 q = dr_p_ + d * (float)t; double hh = -1; const TrackPoint z = p.query(q.x, -q.z, hh); t = std::max(.1, (dr_p_.y - z.z) / -d.y); } if (t < 900) { dr_mira_ = dr_p_ + d * (float)t; dr_ha_ = true; } }
}
void Jogo::drone_desenha() {
    const Track &p = sim_.pista(); const Box &bx = p.box; const float ty = std::tan(solta_.fov * .00872665f), esc = 540 / ty, cx = ui_.larg / 2; const F3 R = solta_.m.linha(0), U = solta_.m.linha(1), T = solta_.m.linha(2), O = solta_.m.linha(3);
    const auto olho = [&](F3 q) { const F3 d = q - O; return F3{dot(d, R), dot(d, U), -dot(d, T)}; };      // z = distancia a frente
    const auto risco = [&](F3 a, F3 b, Cor c, float g_) { F3 x = olho(a), y = olho(b); const float n = .4f; if (x.z < n && y.z < n) return; if (x.z < n) x = x + (y - x) * ((n - x.z) / (y.z - x.z)); if (y.z < n) y = y + (x - y) * ((n - y.z) / (x.z - y.z)); const float ax = cx + x.x / x.z * esc, ay = 540 - x.y / x.z * esc, bx_ = cx + y.x / y.z * esc, by = 540 - y.y / y.z * esc; if (std::max(ax, bx_) < 0 || std::min(ax, bx_) > ui_.larg || std::max(ay, by) < 0 || std::min(ay, by) > 1080) return; ui_.linha(ax, ay, bx_, by, g_, c); };
    const auto rotulo = [&](F3 a, const std::string &s, Cor c, float tam = 17) { const F3 x = olho(a); if (x.z < .5f || x.z > 260) return; ui_.texto(cx + x.x / x.z * esc, 540 - x.y / x.z * esc, s, tam, c, true, Lado::MEIO); };
    const double L = p.length(), longe = std::clamp((double)O.y * 6 + 220, 260., 900.); const F3 sobe{0, .05f, 0};
    const auto cerca = [&](const F3 &a) { const F3 d = a - O; return dot(d, d) < longe * longe; };
    if (dr_linhas_ == 0 || dr_linhas_ == 1) {
        const int n = (int)(L / 2.5); const double ds = L / n; F3 ant[8]; bool ha = false; double zd = 0, ze = 0;
        for (int i = 0; i <= n; i++) {
            const double s = std::fmod(i * ds, L); const V3 c = p.at(s, 0); if (!cerca(g(c))) { ha = false; continue; } double h = s; const TrackPoint k = p.query(c.x, c.y, h); double wr, wl, li, v; p.walls(s, wr, wl); p.racing(s, li, v);
            const F3 q[6] = {g(c), g(p.at(s, k.outer)), g(p.at(s, k.inner)), g(p.at(s, k.outer - std::min(wr, 60.))), g(p.at(s, k.inner + std::min(wl, 60.))), g(p.at(s, li))}; const double kd = p.zebra_alta(s, false), ke = p.zebra_alta(s, true);
            if (ha) { if (i % 2) risco(ant[0] + sobe, q[0] + sobe, AMARELO.com(.8f), 1.5f); risco(ant[1] + sobe, q[1] + sobe, {.25f, .60f, 1, 1}, 2.2f); risco(ant[2] + sobe, q[2] + sobe, {1, .30f, .25f, 1}, 2.2f); if (wr < 60) risco(ant[3] + F3{0, 1, 0}, q[3] + F3{0, 1, 0}, {1, .25f, 1, .85f}, 1.8f); if (wl < 60) risco(ant[4] + F3{0, 1, 0}, q[4] + F3{0, 1, 0}, {1, .25f, 1, .85f}, 1.8f); if (p.has_line()) risco(ant[5] + sobe, q[5] + sobe, VERDE.com(.55f), 1.3f); if (kd > .003 && zd > .003) risco(ant[1] + F3{0, .10f, 0}, q[1] + F3{0, .10f, 0}, {1, 1, 1, .9f}, 4); if (ke > .003 && ze > .003) risco(ant[2] + F3{0, .10f, 0}, q[2] + F3{0, .10f, 0}, {1, 1, 1, .9f}, 4); }
            for (int j = 0; j < 6; j++) ant[j] = q[j]; ha = true; zd = kd; ze = ke;
        }
        for (double s = 0; s < L; s += 50) { const F3 a = g(p.at(s, 0)); if (cerca(a)) rotulo(a + F3{0, .6f, 0}, s < 1 ? "LARGADA" : std::to_string((int)s) + " m", s < 1 ? MARCA : CLARO); }
        { double h = 0; const V3 c = p.at(0, 0); const TrackPoint k = p.query(c.x, c.y, h); risco(g(p.at(0, k.outer)) + sobe, g(p.at(0, k.inner)) + sobe, MARCA, 4); }
    }
    if ((dr_linhas_ == 0 || dr_linhas_ == 2) && bx.ok()) {
        const bool via = p.via != nullptr; const Track &q = via ? *p.via : p; const Cor ci{.15f, .95f, .95f, 1}; const double A = via ? 1 : bx["s_ent"] > 0 ? bx["s_ent"] : bx["s_in"], B = via ? q.length() - 2 : bx["s_volta"], D = via ? B - A : std::fmod(B - A + L, L), M = q.length(); const auto em = [&](double s, double l) { return g(q.at(via ? s : std::fmod(s + 2 * M, M), l)); };
        F3 an[3]; bool ha = false; for (double x = 0; x <= D; x += 2.5) { const double s = A + x; double l0 = bx["lat_via"], e = l0 - 3.5, f = l0 + 3.5; if (via) { const V3 c = q.at(s, 0); double h = s; const TrackPoint k = q.query(c.x, c.y, h); e = k.outer; f = k.inner; } else { const double sm = std::fmod(s + L, L); double y; if (bx.entrada(sm, y) || bx.saida(sm, y)) { l0 = y; e = y - 3.5; f = y + 3.5; } } const F3 z[3] = {em(s, l0), em(s, e), em(s, f)}; if (!cerca(z[0])) { ha = false; continue; } if (ha) { if ((int)(x / 2.5) % 2) risco(an[0] + sobe, z[0] + sobe, ci.com(.8f), 1.5f); risco(an[1] + sobe, z[1] + sobe, ci, 2.4f); risco(an[2] + sobe, z[2] + sobe, ci, 2.4f); } for (int j = 0; j < 3; j++) an[j] = z[j]; ha = true; }
        const double lv = bx["lat_vaga"]; for (int k = 0; k < (int)bx["vagas"]; k++) { const double s = bx.vaga(k); const F3 a = em(s - 2.5, lv - 1.2), b = em(s + 2.5, lv - 1.2), c = em(s + 2.5, lv + 1.2), d = em(s - 2.5, lv + 1.2); if (!cerca(a)) continue; for (auto &x : {std::pair<F3, F3>{a, b}, {b, c}, {c, d}, {d, a}}) risco(x.first + sobe, x.second + sobe, AMARELO, 1.8f); rotulo(em(s, lv) + F3{0, .5f, 0}, std::to_string(k + 1), AMARELO, 15); }
        for (const char *n : {"lim0", "lim1"}) { const double s = bx[n], l = bx["lat_via"]; const F3 a = em(s, l - 3.5), b = em(s, l + 3.5); if (cerca(a)) { risco(a + sobe, b + sobe, VERMELHO, 4); rotulo((a + b) * .5f + F3{0, .8f, 0}, n[3] == '0' ? "início do limite" : "fim do limite", VERMELHO); } }
    }
    for (size_t i = 0; i < marcas_.size(); i++) { const F3 a = g(marcas_[i].p); risco(a, a + F3{0, 3, 0}, MARCA, 3); risco(a + F3{-.6f, .05f, 0}, a + F3{.6f, .05f, 0}, MARCA, 3); risco(a + F3{0, .05f, -.6f}, a + F3{0, .05f, .6f}, MARCA, 3); rotulo(a + F3{0, 3.4f, 0}, std::to_string(i + 1) + ". " + TIPOS[marcas_[i].tipo], MARCA); }
    if (sem_hud_ || sem_painel_) return;
    ui_.ret(cx - 13, 539, 10, 2, CLARO); ui_.ret(cx + 3, 539, 10, 2, CLARO); ui_.ret(cx - 1, 527, 2, 10, CLARO); ui_.ret(cx - 1, 543, 2, 10, CLARO);
    char b[200]; double h = -1; TrackPoint m{}; double wr = 0, wl = 0; if (dr_ha_) { m = p.query(dr_mira_.x, -dr_mira_.z, h); p.walls(m.s, wr, wl); } static const char *SOLO[4] = {"grama", "asfalto", "brita", "terra"};
    ui_.placa(40, 40, 560, 158, FUNDO, 10); ui_.texto(66, 78, "DRONE   " + std::string(pista_info(pista_).nome), 26, CLARO, true); std::snprintf(b, sizeof b, "drone a %.1f m do chão, em %.0f m da volta", dr_p_.y - (float)p.at(dr_s_, std::clamp(dr_lat_, -40., 40.)).z, dr_s_); ui_.texto(66, 106, b, 18, FRACO);
    if (dr_ha_) { const bool na = m.lat >= m.outer && m.lat <= m.inner; std::snprintf(b, sizeof b, "mira: %.1f m, %.1f m para a %s, %s", m.s, std::fabs(m.lat), m.lat >= 0 ? "esquerda" : "direita", na ? "pista" : SOLO[std::clamp(p.classe(m.s, m.lat), 0, 3)]); ui_.texto(66, 134, b, 18, CLARO); std::snprintf(b, sizeof b, "largura da pista %.1f m, altura %.2f m, muro a %.1f m da borda", m.inner - m.outer, m.z, m.lat >= 0 ? wl : wr); ui_.texto(66, 160, b, 18, CLARO); }
    std::snprintf(b, sizeof b, "marcar: %s   (%d marcas)   linhas: %s", TIPOS[dr_tipo_], (int)marcas_.size(), CAMADAS[dr_linhas_]); ui_.texto(66, 186, b, 18, MARCA);
    ui_.placa(40, 1000, ui_.larg - 80, 56, FUNDO, 10); ui_.texto(cx, 1035, "WASD voa   E/Q sobe e desce   setas ou mouse olham   Shift rápido   Ctrl devagar   PgDn/PgUp anda 50 m   T de cima   L linhas   N tipo   M marca   Backspace apaga   G foto   F sai", 17, CLARO, false, Lado::MEIO);
}
