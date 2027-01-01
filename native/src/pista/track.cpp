// GUIA DE LEITURA -- Track, implementacao (carga do arquivo e consultas)
// Faz: le o binario da pista (TRK1/TRK2), o .box em texto e a via de box; prepara splines, rugosidade, relevo para a
//   agua (faz_tempo/enche_relevo), muros/pavimento e as consultas query/at/racing/confia declaradas em track.h.
// Nao faz: gerar nem editar pista (isso e ferramenta de fora), desenhar, nem decidir aderencia do pneu.
// Entradas: caminho .trk, Clima para faz_tempo, dt (s) em tempo. Saidas: estado da Track, piso/clima ligados e
//   err em texto quando o arquivo nao serve (load devolve false sem meia pista pronta).
// Unidades: m e m/s nas consultas; no .box, rug vem em mm e vira m; relevo do Piso (z) e guardado em mm.
// Parametros: COL = colunas por fatia da linha (layout do TRK2); perfil_() e a rugosidade sorteada fixa (igual em todo PC);
//   em confia(), composto muda quanto da lamina/borracha molhada o piloto teme. Mudar layout quebra pista ja gravada.
// Onde mexer: validacao em load, textura em rugosidade, agua do terreno em enche_relevo/liga_agua, geometria em line/height/query/at.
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
        placas_.clear(); for (int i = 0; i < std::clamp((int)box["placas"], 0, 64); i++) { const std::string q = "pla" + std::to_string(i) + "_"; const double g = box[(q + "ang").c_str()], a = box[(q + "comp").c_str()] * .5, b = box[(q + "larg").c_str()] * .5; if (a > .1 && b > .1) placas_.push_back({box[(q + "x").c_str()], box[(q + "y").c_str()], std::cos(g), std::sin(g), a, b, box[(q + "alt").c_str()], a * a + b * b}); }      // placas de concreto da chicane, para impedir o corte
        rampa_.clear(); if (const int nr = (int)box["rampas"]; nr > 0) { rampa_.assign(n_, 0); for (int r = 0; r < nr; r++) { const std::string k = "rampa" + std::to_string(r); const int bit = box[(k + "_lado").c_str()] > 0 ? 2 : 1; for (int q = 0; q < n_; q++) if (const double w = q * ds_; w >= box[(k + "_a").c_str()] && w <= box[(k + "_b").c_str()]) rampa_[q] |= bit; } }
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
// Caimento para escoar: o relevo publico nao resolve a secao da pista e as retas saem planas; toda pista e feita com 1,5 a 2% de caimento (E). So a agua usa: 1,2% no minimo, para o lado que ja e mais baixo, mudando de lado aos poucos
double Track::seco_z(double s, double l, const TrackPoint &q) const {
    const double f = s / length() * caimento_.size() - .5; const long n = (long)caimento_.size(), i = ((long)std::floor(f) % n + n) % n; const double t = f - std::floor(f), e = caimento_[i] * (1 - t) + caimento_[(i + 1) % n] * t; return at(s, l).z + e * (std::clamp(l, q.outer - 2.5, q.inner + 2.5) - .5 * (q.outer + q.inner));
}
// Relevo para a agua: so a altura medida da superficie e o trilho gasto pelos pneus. Nada sorteado (Raphael, 31/12/2026: agua so onde a gravidade deixa).
bool Track::na_faixa(double s, double a, double b) const { return a <= b ? s >= a && s <= b : s >= a || s <= b; }
// Chuva (mm/h) que a drenagem daquele trecho leva: nota da pista, ou a do trecho dren_a..dren_b (dren_nota). s < 0: nota geral
double Track::nota_dreno(double s) const { double n = box["drenagem"] > 0 ? box["drenagem"] : 45; if (s >= 0 && box["dren_nota"] > 0 && na_faixa(s, box["dren_a"], box["dren_b"])) n = box["dren_nota"]; return Agua::REF * std::clamp(n, 1., 100.) / 100; }
void Track::faz_tempo(const Clima &c) {
    clima = std::make_shared<Clima>(c); if (!piso) emborracha(.5, 1); Piso &p = *piso; p.nasc.clear();
    { const int n = 512; std::vector<double> tem(n), alvo(n), m(n); std::vector<char> coroa(n); for (int i = 0; i < n; i++) { const double s = (i + .5) * length() / n; const V3 o = at(s, 0); double h = s; const TrackPoint q = query(o.x, o.y, h); tem[i] = (at(s, q.inner - .5).z - at(s, q.outer + .5).z) / std::max(4., q.inner - q.outer - 1); const double fora_ = (at(s, q.inner + 5).z - at(s, q.outer - 5).z) / (q.inner - q.outer + 10); m[i] = tem[i] * 3 + fora_; const double me = .5 * (q.inner + q.outer), ml = .5 * (q.inner - q.outer); coroa[i] = at(s, me).z - .5 * (at(s, q.inner - .3).z + at(s, q.outer + .3).z) > .005 * ml; }      // centro mais alto: ja escoa para os dois lados
        for (int i = 0; i < n; i++) { double v = 0; for (int k = -8; k <= 8; k++) v += m[(i + k + n) % n]; alvo[i] = v >= 0 ? .012 : -.012; } caimento_.assign(n, 0); for (int i = 0; i < n; i++) { double v = 0; for (int k = -5; k <= 5; k++) { const int j = (i + k + n) % n; v += coroa[j] || std::fabs(tem[j]) >= .012 && tem[j] * alvo[j] > 0 ? 0 : alvo[j] - tem[j]; } caimento_[i] = (float)(v / 11); } }
    for (int i = 0; i < Piso::N; i++) { const double s = (i + .5) * p.ds; const V3 o = at(s, 0); double hi = s; const TrackPoint q = query(o.x, o.y, hi); for (int j = 0; j < Piso::M; j++) { const double l0 = (j + .5) * Piso::DL - 16, l = std::clamp(l0, q.outer - 1, q.inner + 1); const int k = i * Piso::M + j, cl = classe(s, l0);
        p.z[k] = (float)(seco_z(s, l, q) * 1000 - 1.8 * p.b[k]); p.fora[k] = l0 < q.outer - .2 || l0 > q.inner + .2; p.solo[k] = cl == 2 ? 2 : (p.fora[k] || cl == 3) ? 1 : 0; p.ralo[k] = 0; }
        // Zebra e muro colado na pista seguram a agua: ela so sai pela grelha do pe (nota de drenagem), por cima da zebra ou correndo ao longo dela. Curva inclinada para dentro junta a pista inteira ali
        double wr, wl; walls(s, wr, wl); for (int e = 0; e < 2; e++) { const double b = e ? q.inner : -q.outer, hk = line_.empty() ? 0 : col(s, 6 + e), muro = e ? wl : wr; if (hk < .004 && muro > 1.2) continue; int pe = -1; double xp = -9;
            for (int j = 0; j < Piso::M; j++) { const double l0 = (j + .5) * Piso::DL - 16, x = (e ? l0 : -l0) - b; const int k = i * Piso::M + j; if (x < 0) { if (x > xp) { xp = x; pe = j; } continue; } if (hk >= .004 && x < std::max(Piso::DL, kerb0 + col(s, 8 + e))) p.z[k] += (float)(hk * 1000); if (muro <= 1.2 && x >= std::max(0., muro - .3)) p.z[k] += 1000; }
            if (pe < 0) continue; p.ralo[i * Piso::M + pe] = (float)(nota_dreno(s) / 3600 * .5 * (q.inner - q.outer) / Piso::DL);
            if (e && box["vem_m"] > 0 && na_faixa(s, box["dren_a"], box["dren_b"])) p.nasc.push_back({i, pe, (float)(box["vem_m"] * box["vem_parte"] / Piso::DL)}); } }
    double x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9; for (int i = 0; i < Piso::N; i++) { const V3 o = at((i + .5) * p.ds, 0); p.px[i] = o.x; p.py[i] = o.y; x0 = std::min(x0, o.x); x1 = std::max(x1, o.x); y0 = std::min(y0, o.y); y1 = std::max(y1, o.y); }
    clima->onde((x0 + x1) / 2, (y0 + y1) / 2, std::hypot(x1 - x0, y1 - y0) / 2); if (!mask_.empty()) { if (!enxurrada || !enxurrada->pronta) { enxurrada = std::make_shared<Agua>(); enxurrada->comeca(x0 - 44, y0 - 44, x1 + 44, y1 + 44); enche_relevo(); } Agua &w = *enxurrada; std::fill(w.h.begin(), w.h.end(), 0.f); std::fill(w.qx.begin(), w.qx.end(), 0.f); std::fill(w.qy.begin(), w.qy.end(), 0.f); std::fill(w.umido.begin(), w.umido.end(), 0.f); std::fill(w.preso.begin(), w.preso.end(), 0.f);
        if (c.chuva > .3) { for (size_t k = 0; k < w.h.size(); k++) if (w.solo[k] != Agua::FORA) w.umido[k] = (float)(Agua::guarda(w.solo[k]) * std::min(.9, .25 + c.chuva / 60)); for (int k = 0; k < 400; k++) w.passo(1.5, *clima); } }      // ja vinha chovendo ha uns dez minutos
    p.comeca(*clima); if (enxurrada) for (int i = 0; i < Piso::N; i++) liga_agua(i); agua = std::min(1., p.media / 1.2);
}
// Malha do terreno: cada celula fica com a altura do ponto mais perto do eixo que cai nela. Drenagem estimada (E): grelha no pe do muro onde ele cola na pista, valetas e bocas de lobo
void Track::enche_relevo() {
    Agua &w = *enxurrada; const double L = length(); std::vector<float> perto((size_t)Agua::K * Agua::K, 1e9f);
    for (double s = 0; s < L; s += .7) { const V3 m_ = at(s, 0); double h_ = s; const TrackPoint q_ = query(m_.x, m_.y, h_); for (double l = -43; l <= 43.01; l += 1.) { const V3 o = at(s, l); const int c = w.celula(o.x, o.y); if (c < 0 || std::fabs(l) >= perto[c]) continue; perto[c] = (float)std::fabs(l); w.z[c] = (float)seco_z(s, l, q_); w.solo[c] = (uint8_t)classe(s, l); } }
    for (int v = 0; v < 2; v++) for (int j = 1; j < Agua::K - 1; j++) for (int i = 1; i < Agua::K - 1; i++) { const int c = j * Agua::K + i; if (w.solo[c] != Agua::FORA) continue; int n = 0; double z = 0; int so = 0; for (int d : {-1, 1, -Agua::K, Agua::K}) if (w.solo[c + d] != Agua::FORA) { n++; z += w.z[c + d]; so = w.solo[c + d]; } if (n >= 3) { w.z[c] = (float)(z / n); w.solo[c] = (uint8_t)so; } }      // furo entre amostras no lado de fora da curva
    const double PASSO = 4, FAIXA = 26;      // valeta corrida dos dois lados, de 1,5 a 4 m da borda, com grelha a cada 4 m: cada lado atende meia pista e o talude dele, ate a nota da pista sobre a chuva de referencia
    for (double s = 0; s < L; s += PASSO) { const V3 o = at(s, 0); double h = s; const TrackPoint q = query(o.x, o.y, h); double r, e; walls(s, r, e); for (int k = 0; k < 2; k++) { const double ini_ = k ? q.inner : -q.outer, vao = k ? e : r; int m = -1; for (double u = vao < .9 ? -.5 : std::min(1.5, vao * .7); u <= std::clamp(vao, -.4, 4.); u += .8) { const V3 x = at(s, (k ? 1 : -1) * (ini_ + u)); const int c = w.celula(x.x, x.y); if (c >= 0 && w.solo[c] != Agua::FORA && (m < 0 || w.z[c] < w.z[m])) m = c; } if (m >= 0) w.ralo.push_back({m, (float)(nota_dreno(s) / 3.6e6 * PASSO * FAIXA)}); } }
    // ponto baixo junto do asfalto, onde a agua nao teria para onde ir: ali o projetista poe uma boca de lobo
    for (int j = 2; j < Agua::K - 2; j++) for (int i = 2; i < Agua::K - 2; i++) { const int c = j * Agua::K + i; if (w.solo[c] == Agua::FORA) continue; bool baixo = true, asf = w.solo[c] == 1; for (int b = -1; b <= 1 && baixo; b++) for (int a = -1; a <= 1; a++) { const int k = c + b * Agua::K + a; if (k == c) continue; if (w.solo[k] == Agua::FORA || w.z[k] < w.z[c]) { baixo = false; break; } asf |= w.solo[k] == 1; } if (baixo && asf) w.ralo.push_back({c, (float)(nota_dreno(-1) / 3.6e6 * 350)}); }
    w.fecha();
}
// Poca do terreno alcancando a pista: a faixa fina (Piso) enche ate a altura que a malha deu; quem anda nela abre o sulco e a agua volta em segundos
void Track::liga_agua(int i) {
    Agua &w = *enxurrada; Piso &p = *piso; const V3 a = at((i + .5) * p.ds, 0), b = at((i + .5) * p.ds, 1); const double dx = b.x - a.x, dy = b.y - a.y;
    for (int j = 0; j < Piso::M; j++) {
        const int k = i * Piso::M + j; const double l = (j + .5) * Piso::DL - 16, X = a.x + dx * l, Y = a.y + dy * l; const int c = w.celula(X, Y); float &x = p.a[k];
        if (c >= 0 && w.solo[c] == 1 && !p.fora[k]) { if (p.tirou[k] != 0) w.pneu(c, p.tirou[k], p.ds * Piso::DL); const float ev = (float)Piso::seca(p.T[k], clima->ar, clima->umid, clima->vento); w.evap[c] = w.evap[c] < 0 ? ev : w.evap[c] + (ev - w.evap[c]) * .2f; } p.tirou[k] = 0;      // varios lugares do piso por celula: a media anda
        if (p.fora[k]) continue;      // fora do asfalto a conta e so do terreno: encher aqui tambem fazia a grama devolver agua a pista sem fim (seca_test)
        const double d = w.prof(X, Y); if (d > 2.5 && x < d) x += (float)((std::min(d, 12.) - x) * std::min(1., .22 * std::max(1., clima->ritmo))); }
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
void Track::tempo(double dt) { if (!clima) return; clima->passo(dt); if (via && via->clima != clima) via->clima = clima; if (via) via->agua = agua; if (piso) { const int i = piso->vez_; piso->tempo(*clima); if (enxurrada) { enxurrada->tempo(dt, *clima); liga_agua(i); } agua = std::min(1., piso->media / 1.2); } }
void Track::emborracha(double nivel, double ritmo) {
    piso = std::make_shared<Piso>(length()); piso->ritmo = ritmo; if (nivel <= 0) return; if (!has_line() && !has_groove()) { std::fill(piso->b.begin(), piso->b.end(), .5f); return; }
    piso->usada(nivel, [&](double s, double &la, double &v, double &k) { racing(s, la, v); const double h = 9; double a[3], w; for (int i = 0; i < 3; i++) racing(s + (i - 1) * h, a[i], w); const V3 p = at(s - h, a[0]), q = at(s, a[1]), r = at(s + h, a[2]); const double x1 = q.x - p.x, y1 = q.y - p.y, x2 = r.x - q.x, y2 = r.y - q.y; k = 2 * (x1 * y2 - y1 * x2) / std::max(1e-6, std::hypot(x1, y1) * std::hypot(x2, y2) * std::hypot(r.x - p.x, r.y - p.y)); }, has_groove() ? 4.6 : 1.9);
}
void Track::walls(double s, double &r, double &l) const {
    r = wall_r; l = wall_l; if (!line_.empty()) { const double f = s / ds_, i0 = std::floor(f), t = f - i0; const size_t i = volta_((long)i0), j = i + 1 < (size_t)n_ ? i + 1 : 0; const float *a = &line_[COL * i], *b = &line_[COL * j]; r = a[2] * (1 - t) + b[2] * t; l = a[3] * (1 - t) + b[3] * t; }
}
void Track::marca_quinas() {
    quina_.clear(); if (!kit || line_.empty()) return; const long m = std::lround(6 / ds_); std::vector<uint8_t> v(n_, 0); bool ha = false;
    for (long i = 0; i < n_; i++) { double r0, l0, r1, l1; walls(i * ds_, r0, l0); walls((i + 1) * ds_, r1, l1); const int p0 = pneus(i * ds_), p1 = pneus((i + 1) * ds_); if (((p0 ^ p1) & 3) || std::fabs(r1 - r0) > 1.2 || std::fabs(l1 - l0) > 1.2 || (barranco() && (r0 > 34 || l0 > 34))) { ha = true; for (long k = i - m; k <= i + 1 + m; k++) v[(k % n_ + n_) % n_] = 1; } }
    if (ha) quina_ = v;
}
bool Track::quina(double s) const { return !quina_.empty() && quina_[(std::lround(s / ds_) % n_ + n_) % n_]; }
double Track::no_muro(V3 p, double s, bool dir, V3 &nw, bool *pneu) const {
    double h = s; const TrackPoint q = query(p.x, p.y, h); if (dir != (q.lat < 0)) return 0;
    const auto muro = [&](double u) { double r, l; walls(u, r, l); const long i = ((std::lround(u / ds_)) % n_ + n_) % n_; const int pn = pneus(i * ds_); return dir ? c_[4 * i + 2] - r - (pn & 1 ? PNEU_FUNDO : 0) : c_[4 * i + 3] + l + (pn & 2 ? PNEU_FUNDO : 0); };
    const long i = (long)std::floor(q.s / ds_); const double f = q.s / ds_ - i, w = muro(i * ds_) * (1 - f) + muro((i + 1) * ds_) * f; if (dir ? q.lat >= w : q.lat <= w) return 0;
    double m = 1e9; V3 a = at((i - 6) * ds_, muro((i - 6) * ds_)); a.z = 0;
    for (long k = i - 5; k <= i + 7; k++) { V3 b = at(k * ds_, muro(k * ds_)); b.z = 0; const V3 e = b - a, d{p.x - a.x, p.y - a.y, 0}; const V3 g = a + e * std::clamp(dot(d, e) / std::max(1e-9, dot(e, e)), 0., 1.) - V3{p.x, p.y, 0}; const double c = len(g); if (c < m) { m = c; if (pneu) { const int q_ = dir ? 1 : 2; *pneu = (pneus(k * ds_) & q_) && (pneus((k - 1) * ds_) & q_); } if (c > 1e-6) nw = g * (1 / c); } a = b; }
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
        if (!rampa_.empty() && rampa_[i] >> e & 1) { const double a = std::min(1., u / .86), b = std::min(1., (1 - u) / .14), fb = b * b * (3 - 2 * b), alto = hk + .4 * rib * std::sin(s * 2 * 3.14159265 / .45); p.z += alto * a * fb; zl += sg / wk * alto * ((u < .86 ? fb / .86 : 0) - (u > .86 ? a * 6 * b * (1 - b) / .14 : 0)); continue; }      // perfil em rampa: sobe para fora e cai atras
        const double a = std::min(1., u / .35), b = std::min(1., (1 - u) / .35), fa = a * a * (3 - 2 * a), fb = b * b * (3 - 2 * b);
        p.z += (hk + rib * std::sin(s * 2 * 3.14159265 / .45)) * fa * fb; zl += sg * hk / wk / .35 * (6 * a * (1 - a) * fb - 6 * b * (1 - b) * fa);
    } }
    for (const Salsicha &z : sals_) { const double L_ = length(), a = std::fmod(p.s - z.ini + L_, L_); if (a >= z.comp) continue; const double sg = z.lado > 0 ? 1 : -1, x = (sg * lat - (sg > 0 ? p.inner : -p.outer) - z.pos) / (z.larg * .5); if (std::fabs(x) >= 1) continue;
        const double e = std::min(1., std::min(a, z.comp - a) / .8), q = 1 - x * x, fe = e * e * (3 - 2 * e); p.z += z.alt * fe * q; zl += sg * z.alt * fe * -2 * x / (z.larg * .5); }      // topo arredondado, pontas em rampa
    double gx = 0, gy = 0; if (!placas_.empty()) { double o[4], d2[2], c2[2]; line(s, o, d2, c2); const double px = o[0] - lat * ty, py = o[1] + lat * tx;
        for (const Placa &q : placas_) { const double dx = px - q.x, dy = py - q.y; if (dx * dx + dy * dy > q.r2) continue; const double u = (dx * q.c + dy * q.s) / q.a, v = (-dx * q.s + dy * q.c) / q.b; if (std::fabs(u) >= 1 || std::fabs(v) >= 1) continue; const auto f = [](double w, double &g) { const double e = std::min(1., (1 - std::fabs(w)) / .45); g = e < 1 ? (w > 0 ? -1 : 1) * 6 * e * (1 - e) / .45 : 0; return e * e * (3 - 2 * e); }; double gu, gv; const double fu = f(u, gu), fv = f(v, gv); p.z += q.alt * fu * fv; const double hu = q.alt * gu * fv / q.a, hv = q.alt * fu * gv / q.b; gx += hu * q.c - hv * q.s; gy += hu * q.s + hv * q.c; } }
    p.dir = {tx, ty, 0};
    double gs = zs / (h * std::max(.3, 1 - k * lat));
    p.n = unit({-(gs * tx - zl * ty) - gx, -(gs * ty + zl * tx) - gy, 1});
    return p;
}
V3 Track::at(double s, double lat) const {
    double o[4], d[2], c[2], a, b; line(s, o, d, c); double h = std::hypot(d[0], d[1]);
    return {o[0] - lat * d[1] / h, o[1] + lat * d[0] / h, height(s, lat, a, b)};
}
