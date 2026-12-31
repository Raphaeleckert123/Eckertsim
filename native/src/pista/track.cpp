// GUIA DE LEITURA -- Track, implementacao (carga do arquivo e consultas)
// Faz: le o binario da pista (TRK1/TRK2), o .box em texto e a via de box; prepara splines, rugosidade, relevo para a
//   agua (faz_tempo/sorteia_agua), muros/pavimento e as consultas query/at/racing/confia declaradas em track.h.
// Nao faz: gerar nem editar pista (isso e ferramenta de fora), desenhar, nem decidir aderencia do pneu.
// Entradas: caminho .trk, Clima para faz_tempo, dt (s) em tempo. Saidas: estado da Track, piso/clima ligados e
//   err em texto quando o arquivo nao serve (load devolve false sem meia pista pronta).
// Unidades: m e m/s nas consultas; no .box, rug vem em mm e vira m; relevo do Piso (z) e guardado em mm.
// Parametros: COL = colunas por fatia da linha (layout do TRK2); perfil_() e a rugosidade sorteada fixa (igual em todo PC);
//   em confia(), composto muda quanto da lamina/borracha molhada o piloto teme. Mudar layout quebra pista ja gravada.
// Onde mexer: validacao em load, textura em rugosidade, pocas/veios em sorteia_agua, geometria em line/height/query/at.
// Teto: formato sem versao alem da assinatura e do tamanho exato; spline nao inventa detalhe que o arquivo nao tem.
#include <filesystem>
#include "track.h"
#include "fisica/pneu_rua.h"
#include <cstdio>
#include <cstring>
#include <cstdint>
#include <fstream>
#include <iterator>
bool Track::load(const std::string &p, std::string &err) { arquivo = p;
    std::ifstream f(std::filesystem::u8path(p), std::ios::binary);           // u8path: pasta de usuario com acento
    std::vector<char> b((std::istreambuf_iterator<char>(f)), {});
    const bool v2 = b.size() > 80 && !std::memcmp(b.data(), "TRK2", 4);
    if (b.size() < 48 || (!v2 && std::memcmp(b.data(), "TRK1", 4))) { err = "pista invalida: " + p; return false; }
    int32_t h[2]; float g[3]; std::memcpy(h, &b[4], 8); std::memcpy(g, &b[12], 12);
    if (h[0] < 8 || h[1] < 4 || h[0] > 100000 || h[1] > 1000 || b.size() != (v2 ? 80 : 48) + 4ull * h[0] * (4 + h[1] + (v2 ? COL : 0)) + (v2 && *(const float *)&b[68] > 0 ? (size_t)h[0] * h[1] : 0)) { err = "pista corrompida: " + p; return false; }
    n_ = h[0]; m_ = h[1]; ds_ = g[0]; o0_ = g[1]; do_ = g[2];
    c_.resize(4ull * n_); z_.resize((size_t)n_ * m_);
    const size_t o = v2 ? 80 : 48; line_.clear(); mask_.clear(); wall_r = 0; wall_l = 1e9; grass_r = .5; grass_l = 12.7; kit = 0; kerb0 = rib = 0; zebra_ = false;
    std::memcpy(c_.data(), &b[o], c_.size() * 4); std::memcpy(z_.data(), &b[o + c_.size() * 4], z_.size() * 4);
    if (v2) { float x[8]; std::memcpy(x, &b[48], 32); wall_r = x[0]; wall_l = x[1]; grass_r = x[2]; grass_l = x[3]; kit = (int)x[4]; zebra_ = x[5] > 1; kerb0 = x[6]; rib = x[7]; mid_t = !kit && x[0] > .3 && x[0] < 4 ? x[0] : .9;
        line_.resize((size_t)COL * n_); std::memcpy(line_.data(), &b[o + (c_.size() + z_.size()) * 4], line_.size() * 4);
        if (x[5] > 0) { const char *p0 = &b[o + (c_.size() + z_.size() + line_.size()) * 4]; mask_.assign(p0, p0 + (size_t)n_ * m_); }
        groove_ = false; for (int i = 0; i < n_ && !groove_; i++) groove_ = line_[(size_t)COL * i] != 0;
        // Oval: a borracha mostra onde passam todos; o carro rapido entra e sai mais perto do muro, fica uns 4 m dele na reta e encosta na linha branca no meio da curva (E, onboards)
        if (groove_ && !kit) for (int i = 0; i < n_; i++) { float &y = line_[(size_t)COL * i]; static const double X[7] = {-5.6, -4.7, -2.2, 0, 2.5, 6.6, 8.1}, Y[7] = {-5.95, -5.5, -3.6, -.6, 2.6, 7.5, 8.7}; int k = 0; while (k < 5 && y > X[k + 1]) k++; const double z = Y[k] + (y - X[k]) * (Y[k + 1] - Y[k]) / (X[k + 1] - X[k]); y = (float)std::clamp(z, (double)c_[4 * i + 2] + 1.5, (double)c_[4 * i + 3] - 1.25); }
        if (groove_ && !kit) for (int r = 0; r < 2; r++) { std::vector<float> q(n_); const int h = std::max(1, (int)(26 / ds_)); double m = 0; for (int i = -h; i <= h; i++) m += line_[(size_t)COL * ((i + n_) % n_)]; for (int i = 0; i < n_; i++) { q[i] = (float)(m / (2 * h + 1)); m += line_[(size_t)COL * ((i + h + 1) % n_)] - line_[(size_t)COL * ((i - h + n_) % n_)]; } for (int i = 0; i < n_; i++) line_[(size_t)COL * i] = q[i]; } }      // sem quina
    if (p.size() > 4 && p.find("_box.") == std::string::npos) {
        const std::string raiz = p.substr(0, p.size() - 4); box.v.clear(); via.reset(); std::ifstream g(std::filesystem::u8path(raiz + ".box")); std::string k; double x; while (g >> k >> x) box.v[k] = x; box.le_entrada(); rug = box["rug"] * .001;
        sals_.clear(); for (int i = 0; i < std::clamp((int)box["salsichas"], 0, 64); i++) { const std::string q = "sal" + std::to_string(i) + "_"; const double L = length(), a = box[(q + "ini").c_str()]; Salsicha z{a, std::fmod(std::fmod(box[(q + "fim").c_str()] - a, L) + L, L), box[(q + "lado").c_str()], box[(q + "pos").c_str()], box[(q + "larg").c_str()], box[(q + "alt").c_str()]}; if (z.larg > .05 && z.alt > 0 && z.comp > 1) sals_.push_back(z); }
        if (box["via"] > 0) { via = std::make_shared<Track>(); std::string e2; if (!via->load(raiz + "_box.trk", e2)) { err = e2; return false; } }
    }
    prepara(); marca_quinas(); return true;
}
// Perfil do asfalto como na norma ISO 8608 (energia cai com o quadrado da frequencia). Sorteio fixo: igual em todo PC, para o online bater.
static const std::vector<float> &perfil_() {
    static const std::vector<float> t = [] {
        const int N = 8192, W = 16; std::vector<float> r((size_t)N * W); uint32_t x = 2463534242u; auto rnd = [&] { x ^= x << 13; x ^= x >> 17; x ^= x << 5; return x / 4294967296. - .5; };
        for (int j = 0; j < W; j++) {
            std::vector<double> w(N), y(N); for (double &q : w) q = rnd(); double a = 0, b = 0, m = 0, e = 0;
            for (int v = 0; v < 2; v++) for (int i = 0; i < N; i++) { a += w[i] - a * .063; b += (a - b) * .02; y[i] = a - b; }      // integra o ruido e corta acima de 10 m; duas voltas para emendar
            for (int i = 0; i < N; i++) { const double q = (y[(i + N - 1) % N] + y[i] + y[(i + 1) % N]) / 3; r[(size_t)j * N + i] = (float)q; m += q / N; } for (int i = 0; i < N; i++) { const double q = r[(size_t)j * N + i] - m; e += q * q / N; }
            for (int i = 0; i < N; i++) r[(size_t)j * N + i] = (float)((r[(size_t)j * N + i] - m) / std::sqrt(e));
        }
        return r;
    }();
    return t;
}
double Track::rugosidade(double s, double lat) const {
    if (rug <= 0) return 0; const std::vector<float> &t = perfil_(); const double L = length(), voltas = std::max(1., std::round(L / 819.2)), u = s / L * voltas * 8192, v = lat + 64, fu = std::floor(u), fv = std::floor(v), a = u - fu, b = v - fv;
    const int i = (int)((long)fu & 8191), k = (i + 1) & 8191, j = ((int)fv & 15) * 8192, l = (((int)fv + 1) & 15) * 8192; return rug * ((t[j + i] * (1 - a) + t[j + k] * a) * (1 - b) + (t[l + i] * (1 - a) + t[l + k] * a) * b);
}
double Track::col(double s, int k) const {
    double f = s / ds_, i0 = std::floor(f), t = f - i0; const size_t i = volta_((long)i0), j = i + 1 < (size_t)n_ ? i + 1 : 0;
    return line_[COL * i + k] * (1 - t) + line_[COL * j + k] * t;
}
void Track::racing(double s, double &lat, double &v) const {
    lat = col(s, 0); v = col(s, 1); if (!zebra_ || margem <= 0) return;                 // linha que sobe na zebra: cada carro ataca ate a sua margem
    double f = s / ds_, i0 = std::floor(f), t = f - i0; const size_t i = ((long)i0 % n_ + n_) % n_, j = (i + 1) % n_;
    lat = std::clamp(lat, (double)(c_[4 * i + 2] * (1 - t) + c_[4 * j + 2] * t) + margem, (double)(c_[4 * i + 3] * (1 - t) + c_[4 * j + 3] * t) - margem);
}
// Relevo para a agua: altura medida da superficie, mais depressoes sorteadas de ate 7 mm e o trilho gasto pelos pneus (E)
void Track::faz_tempo(const Clima &c) {
    clima = std::make_shared<Clima>(c); if (!piso) emborracha(.5, 1); Piso &p = *piso; auto h = [](int i, int j) { uint32_t x = (uint32_t)(i * 73856093) ^ (uint32_t)(j * 19349663); x ^= x >> 13; x *= 0x5bd1e995; x ^= x >> 15; return (x & 0xffff) / 65535.; };
    const bool sorteio = box["sorteio"] > 0;      // pista sem laser: o relevo fino nao foi medido, entao pocas e veios sao sorteados a cada sessao
    for (int i = 0; i < Piso::N; i++) { const double s = (i + .5) * p.ds; const V3 o = at(s, 0); double hi = s; const TrackPoint q = query(o.x, o.y, hi); for (int j = 0; j < Piso::M; j++) { const double l0 = (j + .5) * Piso::DL - 16, l = std::clamp(l0, q.outer - 1, q.inner + 1), x = i / 5., y = j / 7.; const int a = (int)x, b = (int)y; const double u = x - a, v = y - b, n = sorteio ? 0 : (h(a, b) * (1 - v) + h(a, b + 1) * v) * (1 - u) + (h(a + 1, b) * (1 - v) + h(a + 1, b + 1) * v) * u;
        const double canto = std::min(std::fabs(l0 - q.outer), std::fabs(l0 - q.inner));      // valeta do canto: junto a zebra o piso rebaixa e a agua fica (Raphael, 2026-12-29)
        const double trecho = .30 + .70 * std::pow(.5 + .5 * std::sin(i / 23. + 2.1 * std::sin(i / 61.)), 2);      // valeta so em trechos, nao a volta inteira
        const double valeta = trecho * (4.5 * std::exp(-std::pow((canto - .55) / .85, 2)) + 2.5 * std::exp(-std::pow((canto - 1.8) / 1.1, 2)));
        p.z[i * Piso::M + j] = (float)(at(s, l).z * 1000 - 7 * std::max(0., n - .55) / .45 - 1.8 * p.b[i * Piso::M + j] - valeta);
        p.fora[i * Piso::M + j] = l0 < q.outer - .2 || l0 > q.inner + .2;
        const int cl = classe(s, l0); p.solo[i * Piso::M + j] = cl == 2 ? 2 : (p.fora[i * Piso::M + j] || cl == 3) ? 1 : 0; } }
    p.nasc.clear(); if (sorteio) sorteia_agua(c.semente());
    double x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9; for (int i = 0; i < Piso::N; i++) { const V3 o = at((i + .5) * p.ds, 0); p.px[i] = o.x; p.py[i] = o.y; x0 = std::min(x0, o.x); x1 = std::max(x1, o.x); y0 = std::min(y0, o.y); y1 = std::max(y1, o.y); }
    clima->onde((x0 + x1) / 2, (y0 + y1) / 2, std::hypot(x1 - x0, y1 - y0) / 2); p.comeca(*clima); agua = std::min(1., p.media / 1.2);
}
// Poca: o piso fica plano e rebaixado ali, por isso segura agua mesmo com a pista inclinada. Veio: a enxurrada entra pela borda alta e atravessa num sulco raso. Quantidade e tamanho (E)
void Track::sorteia_agua(uint32_t x) {
    Piso &p = *piso; auto u = [&] { x ^= x << 13; x ^= x >> 17; x ^= x << 5; return (x & 0xffffff) / 16777216.; }; const int M = Piso::M; for (int k = 0; k < 8; k++) u();
    const int np = (int)(length() / 150), nv = (int)(length() / 105); auto borda = [&](double s, double &e, double &d) { const long i = ((long)(s / ds_) % n_ + n_) % n_; e = c_[4 * i + 2]; d = c_[4 * i + 3]; };
    for (int k = 0; k < np; k++) { const double s = length() * u(), cs = 2 + 3 * u(), cl = .45 + .6 * u(), f = 1.5 + 2.5 * u() * u(); double e, d; borda(s, e, d); const double l = e + .6 + (d - e - 1.2) * u(); const int i0 = (int)(s / p.ds), j0 = std::clamp((int)Piso::faixa(l), 0, M - 1), r = (int)(cs * 1.4 / p.ds) + 1; const double z0 = p.z[i0 % Piso::N * M + j0];
        for (int a = -r; a <= r; a++) for (int j = 0; j < M; j++) { const int c = ((i0 + a + Piso::N) % Piso::N) * M + j; const double q = std::hypot(a * p.ds / cs, ((j + .5) * Piso::DL - 16 - l) / cl), w = 1 - std::clamp((q - .6) / .7, 0., 1.); if (w > 0 && !p.fora[c]) p.z[c] = (float)(p.z[c] * (1 - w) + (z0 - f) * w); } }
    const int nc = (int)(length() / 130);      // pocas de canto: encostadas na zebra, um pouco para dentro e para fora dela
    for (int k = 0; k < nc; k++) { const double s = length() * u(), cs = 3 + 5 * u(), cl = .5 + .7 * u(), f = 2.5 + 3.5 * u() * u(); double e, d; borda(s, e, d); const double l = (u() < .5 ? e : d) + (u() - .38) * 2.2; const int i0 = (int)(s / p.ds), j0 = std::clamp((int)Piso::faixa(l), 0, M - 1), r = (int)(cs * 1.4 / p.ds) + 1; const double z0 = p.z[i0 % Piso::N * M + j0];
        for (int a = -r; a <= r; a++) for (int j = 0; j < M; j++) { const int c = ((i0 + a + Piso::N) % Piso::N) * M + j; const double q = std::hypot(a * p.ds / cs, ((j + .5) * Piso::DL - 16 - l) / cl), w = 1 - std::clamp((q - .6) / .7, 0., 1.); if (w > 0) p.z[c] = (float)(p.z[c] * (1 - w) + (z0 - f) * w); } }
    for (int k = 0; k < nv; k++) { const double s = length() * u(), area = 16 + 34 * u(), f = 2.2 + 2.2 * u(), fase = 6.28 * u(); double e, d; borda(s, e, d); const int i = (int)(s / p.ds) % Piso::N, a = (int)Piso::faixa(e + .4), b = (int)Piso::faixa(d - .4); const bool dir = p.z[i * M + a] > p.z[i * M + b]; p.nasc.push_back({i, dir ? a : b, (float)area});
        for (int j = a; j <= b; j++) { const double t = (double)(j - a) / std::max(1, b - a), desvio = std::sin(fase + t * 5.2) * 1.6;      // veio fino (1-2 faixas) serpenteando ao atravessar, nao sulco na largura inteira
            for (int di = -2; di <= 2; di++) { const int ii = ((i + (int)std::lround(desvio) + di) % Piso::N + Piso::N) % Piso::N; p.z[ii * M + j] -= (float)(f * std::exp(-di * di / 1.4)); } } }
}
int Track::liso(const TrackPoint &p) const {
    for (int e = 0; e < 2; e++) { const double x = (e ? 1 : -1) * p.lat - (e ? p.inner : -p.outer); if (x > -.16 && x < .02) return 1; if (x >= .02 && x < 3 && !line_.empty() && col(p.s, 6 + e) > .004 && x < kerb0 + col(p.s, 8 + e)) return 2; } return 0;
}
double Track::sente(double s, double lat, int comp) const {
    if (!clima || !piso) return 1; const double w = .5 * (piso->le(piso->a, s, lat - .7) + piso->le(piso->a, s, lat + .7)); if (w < .004) return comp == 2 ? .775 : 1;
    const double ag = std::min(1., w / 1.2); return (comp == 2 ? .80 - .07 * ag : 1 - .50 * std::sqrt(ag)) * .96;      // mesmos numeros de confia()
}
double Track::confia(double s, double lat, double v, int comp) const {
    if (!clima || !piso) return 1; double w = .5 * std::max(piso->le(piso->a, s + 15, lat - 1.2), piso->le(piso->a, s + 15, lat + 1.2)); /* o que esta em volta do pneu, nao a media da pista: ela conta a grama, que demora muito mais para secar */ for (double x : {8., 25., 50., 80., 115., 150.}) if (x < 12 + 3.2 * v) w = std::max(w, piso->le(piso->a, s + x, lat)); if (w < .004) return comp == 2 ? .775 : 1; const double ag = std::min(1., w / 1.2), se = 1 - std::min(1., ag / .15);
    const PneuRua prua = pneu_rua_fatores();
    const double lam = std::clamp((w - .12) / 1.35, 0., 1.) * std::clamp((v - 12) / 26, 0., 1.) * (comp == 2 ? .38 : comp == 3 ? prua.lamina : 1);
    const double sabao = (1 - se) * (.44 * piso->le(piso->b, s + 25, lat) + .15 * piso->le(piso->m, s + 25, lat));   // emborrachado molhado a frente, igual ao adere()
    return (comp == 2 ? .80 - .07 * ag : comp == 3 ? 1 - prua.molhado * std::sqrt(ag) : 1 - .50 * std::sqrt(ag)) * (1 - sabao) * (1 - .92 * lam) * .96;
}
void Track::tempo(double dt) { if (!clima) return; clima->passo(dt); if (via && via->clima != clima) via->clima = clima; if (via) via->agua = agua; if (piso) { piso->tempo(*clima); agua = std::min(1., piso->media / 1.2); } }
void Track::emborracha(double nivel, double ritmo) {
    piso = std::make_shared<Piso>(length()); piso->ritmo = ritmo; if (nivel <= 0) return; if (!has_line() && !has_groove()) { std::fill(piso->b.begin(), piso->b.end(), .5f); return; }
    piso->usada(nivel, [&](double s, double &la, double &v, double &k) { racing(s, la, v); const double h = 9; double a[3], w; for (int i = 0; i < 3; i++) racing(s + (i - 1) * h, a[i], w); const V3 p = at(s - h, a[0]), q = at(s, a[1]), r = at(s + h, a[2]); const double x1 = q.x - p.x, y1 = q.y - p.y, x2 = r.x - q.x, y2 = r.y - q.y; k = 2 * (x1 * y2 - y1 * x2) / std::max(1e-6, std::hypot(x1, y1) * std::hypot(x2, y2) * std::hypot(r.x - p.x, r.y - p.y)); }, has_groove() ? 4.6 : 1.9);
}
void Track::walls(double s, double &r, double &l) const {
    r = wall_r; l = wall_l; if (!line_.empty()) { const double f = s / ds_, i0 = std::floor(f), t = f - i0; const size_t i = volta_((long)i0), j = i + 1 < (size_t)n_ ? i + 1 : 0; const float *a = &line_[COL * i], *b = &line_[COL * j]; r = a[2] * (1 - t) + b[2] * t; l = a[3] * (1 - t) + b[3] * t; }
}
void Track::marca_quinas() {
    quina_.clear(); if (!kit || line_.empty()) return; const long m = std::lround(6 / ds_); std::vector<uint8_t> v(n_, 0); bool ha = false;
    for (long i = 0; i < n_; i++) { double r0, l0, r1, l1; walls(i * ds_, r0, l0); walls((i + 1) * ds_, r1, l1); if (std::fabs(r1 - r0) > 1.2 || std::fabs(l1 - l0) > 1.2 || (barranco() && r0 > 34)) { ha = true; for (long k = i - m; k <= i + 1 + m; k++) v[(k % n_ + n_) % n_] = 1; } }
    if (ha) quina_ = v;
}
bool Track::quina(double s) const { return !quina_.empty() && quina_[(std::lround(s / ds_) % n_ + n_) % n_]; }
double Track::no_muro(V3 p, double s, bool dir, V3 &nw) const {
    double h = s; const TrackPoint q = query(p.x, p.y, h); if (dir != (q.lat < 0)) return 0;
    const auto muro = [&](double u) { double r, l; walls(u, r, l); const long i = ((std::lround(u / ds_)) % n_ + n_) % n_; const int pn = pneus(i * ds_); return dir ? c_[4 * i + 2] - r - (pn & 1 ? PNEU_FUNDO : 0) : c_[4 * i + 3] + l + (pn & 2 ? PNEU_FUNDO : 0); };
    const long i = (long)std::floor(q.s / ds_); const double f = q.s / ds_ - i, w = muro(i * ds_) * (1 - f) + muro((i + 1) * ds_) * f; if (dir ? q.lat >= w : q.lat <= w) return 0;
    double m = 1e9; V3 a = at((i - 6) * ds_, muro((i - 6) * ds_)); a.z = 0;
    for (long k = i - 5; k <= i + 7; k++) { V3 b = at(k * ds_, muro(k * ds_)); b.z = 0; const V3 e = b - a, d{p.x - a.x, p.y - a.y, 0}; const V3 g = a + e * std::clamp(dot(d, e) / std::max(1e-9, dot(e, e)), 0., 1.) - V3{p.x, p.y, 0}; const double c = len(g); if (c < m) { m = c; if (c > 1e-6) nw = g * (1 / c); } a = b; }
    return m;
}
int Track::classe(double s, double lat) const {
    if (mask_.empty()) return 0; const long i = (((long)std::lround(s / ds_)) % n_ + n_) % n_, j = std::clamp(std::lround((lat - o0_) / do_), 0L, (long)m_ - 1); return mask_[(size_t)i * m_ + j];
}
bool Track::grass(double s, double lat, double outer, double inner) const {
    if (!mask_.empty()) {                                      // mapa de pavimento (1 m) feito dos vetores do circuito
        if (lat >= outer && lat <= inner) return false;
        const long i = (((long)std::lround(s / ds_)) % n_ + n_) % n_, j = std::clamp(std::lround((lat - o0_) / do_), 0L, (long)m_ - 1); return mask_[(size_t)i * m_ + j] != 1;
    }
    const bool own = !line_.empty(); return lat > inner + (own ? col(s, 5) : grass_l) || lat < outer - (own ? col(s, 4) : grass_r);
}
double Track::mid(double s) const { if (line_.empty()) return 0; const long i = (((long)std::lround(s / ds_)) % n_ + n_) % n_; return line_[COL * i + 10]; }
double Track::soft(double s) const { return line_.empty() || kit ? 0 : col(s, 11); }
int Track::pneus(double s) const { if (line_.empty() || !kit) return 0; const long i = ((std::lround(s / ds_) % n_) + n_) % n_; return (int)std::lround(line_[i * COL + 11]); }
// Superficie pronta: a mesma B-spline escrita como polinomio, um por fatia (linha e bordas) e um por celula (altura). Gasta memoria para o carro nao refazer a conta em cada roda, 2 mil vezes por segundo
static void cubico(const double p[4], double c[4]) { c[0] = (p[0] + 4 * p[1] + p[2]) / 6; c[1] = (p[2] - p[0]) / 2; c[2] = (p[0] - 2 * p[1] + p[2]) / 2; c[3] = (p[3] - p[0] + 3 * (p[1] - p[2])) / 6; }
void Track::prepara() {
    pl_.resize(16ull * n_); pz_.resize(16ull * n_ * (m_ - 1)); auto viz = [&](int i, int k) { return (size_t)((i + k - 1 + n_) % n_); };
    for (int i = 0; i < n_; i++) for (int j = 0; j < 4; j++) { double p[4], c[4]; for (int k = 0; k < 4; k++) p[k] = c_[4 * viz(i, k) + j]; cubico(p, c); for (int k = 0; k < 4; k++) pl_[16ull * i + 4 * k + j] = c[k]; }
    std::vector<double> w(4ull * n_ * (m_ - 1));      // primeiro atravessado, depois ao longo da pista
    for (int i = 0; i < n_; i++) { const float *z = &z_[(size_t)i * m_]; auto v = [&](int c) { return c < 0 ? 2. * z[0] - z[1] : c >= m_ ? 2. * z[m_ - 1] - z[m_ - 2] : (double)z[c]; }; for (int j = 0; j < m_ - 1; j++) { const double p[4] = {v(j - 1), v(j), v(j + 1), v(j + 2)}; cubico(p, &w[4 * ((size_t)i * (m_ - 1) + j)]); } }
    for (int i = 0; i < n_; i++) { const double *r[4]; for (int k = 0; k < 4; k++) r[k] = &w[4 * viz(i, k) * (m_ - 1)]; double *o = &pz_[16ull * i * (m_ - 1)]; for (int j = 0; j < m_ - 1; j++, o += 16) for (int l = 0; l < 4; l++) { const double p[4] = {r[0][4 * j + l], r[1][4 * j + l], r[2][4 * j + l], r[3][4 * j + l]}; double c[4]; cubico(p, c); for (int k = 0; k < 4; k++) o[4 * k + l] = c[k]; } }
}
void Track::line(double s, double o[4], double d1[2], double d2[2]) const {
    const double f = s / ds_, i0 = std::floor(f), t = f - i0, *c = &pl_[16ull * volta_((long)i0)];
    for (int j = 0; j < 4; j++) o[j] = c[j] + t * (c[4 + j] + t * (c[8 + j] + t * c[12 + j]));
    for (int j = 0; j < 2; j++) { d1[j] = (c[4 + j] + t * (2 * c[8 + j] + t * 3 * c[12 + j])) / ds_; d2[j] = (2 * c[8 + j] + 6 * t * c[12 + j]) / (ds_ * ds_); }
}
double Track::height(double s, double lat, double &zs, double &zl) const {
    const double f = s / ds_, i0 = std::floor(f), t = f - i0, g = std::clamp((lat - o0_) / do_, 0., m_ - 1.0001), j0 = std::floor(g), u = g - j0, *c = &pz_[16ull * ((size_t)volta_((long)i0) * (m_ - 1) + (int)j0)]; double a[4], b[4];
    for (int l = 0; l < 4; l++) { a[l] = c[l] + t * (c[4 + l] + t * (c[8 + l] + t * c[12 + l])); b[l] = c[4 + l] + t * (2 * c[8 + l] + t * 3 * c[12 + l]); }
    zs = (b[0] + u * (b[1] + u * (b[2] + u * b[3]))) / ds_; zl = (a[1] + u * (2 * a[2] + u * 3 * a[3])) / do_; return a[0] + u * (a[1] + u * (a[2] + u * a[3]));
}
TrackPoint Track::query(double x, double y, double &hint) const {
    double s = hint;
    if (!(s >= 0)) {
        double best = 1e30;
        for (int i = 0; i < n_; i++) { double dx = c_[4 * i] - x, dy = c_[4 * i + 1] - y, d = dx * dx + dy * dy; if (d < best) { best = d; s = i * ds_; } }
    }
    double o[4], d[2], c[2], lat = 0, k = 0, L = length();
    for (int it = 0; it < 6; it++) {
        line(s, o, d, c); double h = std::hypot(d[0], d[1]), tx = d[0] / h, ty = d[1] / h;
        k = (d[0] * c[1] - d[1] * c[0]) / (h * h * h);
        double e = (x - o[0]) * tx + (y - o[1]) * ty; lat = -(x - o[0]) * ty + (y - o[1]) * tx;
        double st = e / (h * std::max(.3, 1 - k * lat)); s += std::clamp(st, -20., 20.);
        if (std::fabs(st) < 1e-7) break;
    }
    s = std::fmod(std::fmod(s, L) + L, L); hint = s;
    TrackPoint p; p.s = s; p.lat = lat; p.curv = k; p.outer = o[2]; p.inner = o[3];
    double h = std::hypot(d[0], d[1]), tx = d[0] / h, ty = d[1] / h, zs, zl;
    p.z = height(s, lat, zs, zl);
    if (!line_.empty()) { const double f_ = s / ds_, i0 = std::floor(f_), t = f_ - i0; const size_t i = volta_((long)i0), j = i + 1 < (size_t)n_ ? i + 1 : 0; const float *A = &line_[COL * i], *B = &line_[COL * j]; for (int e = 0; e < 2; e++) {              // zebra: rampa, topo e queda, com derivada continua
        const double hk = A[6 + e] * (1 - t) + B[6 + e] * t; if (hk < .002) continue; const double sg = e ? 1 : -1, wk = A[8 + e] * (1 - t) + B[8 + e] * t, u = (sg * lat - (e ? p.inner : -p.outer) - kerb0) / std::max(wk, .1);
        if (u <= 0 || u >= 1) continue;
        const double a = std::min(1., u / .35), b = std::min(1., (1 - u) / .35), fa = a * a * (3 - 2 * a), fb = b * b * (3 - 2 * b);
        p.z += (hk + rib * std::sin(s * 2 * 3.14159265 / .45)) * fa * fb; zl += sg * hk / wk / .35 * (6 * a * (1 - a) * fb - 6 * b * (1 - b) * fa);
    } }
    for (const Salsicha &z : sals_) { const double L_ = length(), a = std::fmod(p.s - z.ini + L_, L_); if (a >= z.comp) continue; const double sg = z.lado > 0 ? 1 : -1, x = (sg * lat - (sg > 0 ? p.inner : -p.outer) - z.pos) / (z.larg * .5); if (std::fabs(x) >= 1) continue;
        const double e = std::min(1., std::min(a, z.comp - a) / .8), q = 1 - x * x, fe = e * e * (3 - 2 * e); p.z += z.alt * fe * q; zl += sg * z.alt * fe * -2 * x / (z.larg * .5); }      // topo arredondado, pontas em rampa
    p.dir = {tx, ty, 0};
    double gs = zs / (h * std::max(.3, 1 - k * lat));
    p.n = unit({-(gs * tx - zl * ty), -(gs * ty + zl * tx), 1});
    return p;
}
V3 Track::at(double s, double lat) const {
    double o[4], d[2], c[2], a, b; line(s, o, d, c); double h = std::hypot(d[0], d[1]);
    return {o[0] - lat * d[1] / h, o[1] + lat * d[0] / h, height(s, lat, a, b)};
}
