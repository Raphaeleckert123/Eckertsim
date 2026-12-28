#include "tela2d.h"
#include <algorithm>
// UTF-8 -> Latin-1, com quatro sinais extras guardados em posicoes livres
static std::vector<uint8_t> letras(const std::string &s) { std::vector<uint8_t> r; for (size_t i = 0; i < s.size();) { const uint8_t c = s[i]; unsigned u = c; int n = c < 128 ? 1 : c < 224 ? 2 : c < 240 ? 3 : 4; if (n > 1) { u = c & (0xff >> (n + 1)); for (int k = 1; k < n && i + k < s.size(); k++) u = u << 6 | (s[i + k] & 63); } i += n; r.push_back(u < 256 ? (uint8_t)u : u == 0x2039 ? 128 : u == 0x203a ? 129 : u == 0x2013 ? 130 : '?'); } return r; }
Tela2D::Tela2D(Gpu &g) {
    const int W = 4096, H = 2048; Imagem im; im.w = W; im.h = H; im.px.assign((size_t)W * H * 4, 255); for (size_t i = 3; i < im.px.size(); i += 4) im.px[i] = 0; int cx = 2, cy = 2, ch = 0;
    HDC dc = CreateCompatibleDC(nullptr); BITMAPINFO bi{}; bi.bmiHeader = {sizeof(BITMAPINFOHEADER), 256, -128, 1, 32, BI_RGB, 0, 0, 0, 0, 0}; uint32_t *px; HBITMAP bm = CreateDIBSection(dc, &bi, DIB_RGB_COLORS, (void **)&px, nullptr, 0); HGDIOBJ vb = SelectObject(dc, bm); SetBkMode(dc, TRANSPARENT); SetTextColor(dc, 0xffffff);
    static const int T[] = {13, 16, 20, 25, 32, 42, 58, 78}; for (int q = 0; q < 2; q++) for (int t : T) {
        HFONT f = CreateFontW(-t, 0, 0, 0, q ? 700 : 400, 0, 0, 0, DEFAULT_CHARSET, 0, 0, ANTIALIASED_QUALITY, 0, q ? L"Bahnschrift SemiCondensed" : L"Segoe UI"); HGDIOBJ vf = SelectObject(dc, f); TEXTMETRICW m; GetTextMetricsW(dc, &m); Corpo c{}; c.px = t; c.sobe = (float)m.tmAscent;
        for (int k = 32; k < 256; k++) { if (k > 130 && k < 160) continue; const wchar_t w = k == 128 ? 0x2039 : k == 129 ? 0x203a : k == 130 ? 0x2013 : (wchar_t)k; SIZE s; GetTextExtentPoint32W(dc, &w, 1, &s); const int lw = std::min(250, (int)s.cx + 6), lh = std::min(126, (int)m.tmHeight); PatBlt(dc, 0, 0, 256, 128, BLACKNESS); TextOutW(dc, 3, 0, &w, 1); GdiFlush();
            if (cx + lw + 2 > W) { cx = 2; cy += ch + 2; ch = 0; } if (cy + lh > H) throw std::runtime_error("letras demais na textura"); for (int y = 0; y < lh; y++) for (int x = 0; x < lw; x++) im.px[4 * ((size_t)(cy + y) * W + cx + x) + 3] = px[y * 256 + x] >> 8 & 255;
            c.l[k] = {(float)cx / W, (float)cy / H, (float)(cx + lw) / W, (float)(cy + lh) / H, (float)lw, (float)lh, -3, (float)s.cx}; cx += lw + 2; ch = std::max(ch, lh); }
        f_[q].push_back(c); SelectObject(dc, vf); DeleteObject(f); }
    SelectObject(dc, vb); DeleteObject(bm); DeleteDC(dc); tex_ = g.textura(im, false);
}
void Tela2D::comeca(int w, int h) { v.clear(); k_ = h / 1080.f; larg = w / k_; alt = 1080; }
const Tela2D::Corpo &Tela2D::corpo(float t, bool f) const { for (const Corpo &c : f_[f]) if (c.px >= t * k_ - .5f) return c; return f_[f].back(); }
float Tela2D::mede(const std::string &s, float t, bool f) const { const Corpo &c = corpo(t, f); float w = 0; for (uint8_t k : letras(s)) w += c.l[k].anda; return w * t / c.px; }
float Tela2D::texto(float x, float y, const std::string &s, float t, Cor c, bool f, Lado l) {
    const Corpo &o = corpo(t, f); const float e = t * k_ / o.px, w = l == Lado::ESQ ? 0 : mede(s, t, f); float px = std::round((x - (l == Lado::MEIO ? w / 2 : w)) * k_), py = std::round(y * k_ - o.sobe * e);
    for (uint8_t k : letras(s)) { const Letra &a = o.l[k]; const float x0 = px + a.dx * e, x1 = x0 + a.w * e, y1 = py + a.h * e; const V2D q[4] = {{x0, py, a.u0, a.v0, c, tex_, {}}, {x1, py, a.u1, a.v0, c, tex_, {}}, {x1, y1, a.u1, a.v1, c, tex_, {}}, {x0, y1, a.u0, a.v1, c, tex_, {}}}; if (k != 32) for (int i : {0, 1, 2, 0, 2, 3}) v.push_back(q[i]); px += a.anda * e; } return w;
}
void Tela2D::tri(float ax, float ay, float bx, float by, float cx, float cy, Cor c) { for (auto p : {std::pair{ax, ay}, std::pair{bx, by}, std::pair{cx, cy}}) v.push_back({p.first * k_, p.second * k_, 0, 0, c, -1, {}}); }
void Tela2D::ret(float x, float y, float w, float h, Cor c) { placa(x, y, w, h, c, 0); }
void Tela2D::placa(float x, float y, float w, float h, Cor c, float i) { tri(x + i, y, x + w + i, y, x + w, y + h, c); tri(x + i, y, x + w, y + h, x, y + h, c); }
void Tela2D::barra(float x, float y, float w, float h, double f, Cor c) { ret(x, y, w, h, {1, 1, 1, .13f}); ret(x, y, w * (float)std::clamp(f, 0., 1.), h, c); }
void Tela2D::linha(float ax, float ay, float bx, float by, float g, Cor c) { float dx = bx - ax, dy = by - ay; const float l = std::sqrt(dx * dx + dy * dy); if (l < 1e-4f) return; dx *= g / l / 2; dy *= g / l / 2; tri(ax - dy, ay + dx, bx - dy, by + dx, bx + dy, by - dx, c); tri(ax - dy, ay + dx, bx + dy, by - dx, ax + dy, ay - dx, c); }
void Tela2D::imagem(float x, float y, float w, float h, int tex, Cor c) { const float a = x * k_, b = y * k_, d = (x + w) * k_, e = (y + h) * k_; const V2D q[4] = {{a, b, 0, 0, c, tex, {1, 0, 0}}, {d, b, 1, 0, c, tex, {1, 0, 0}}, {d, e, 1, 1, c, tex, {1, 0, 0}}, {a, e, 0, 1, c, tex, {1, 0, 0}}}; for (int i : {0, 1, 2, 0, 2, 3}) v.push_back(q[i]); }
void Tela2D::escurece(float x, float y, float w, float h, Cor c0, Cor c1, bool deitado) { const float a = x * k_, b = y * k_, d = (x + w) * k_, e = (y + h) * k_; const V2D q[4] = {{a, b, 0, 0, c0, -1, {}}, {d, b, 0, 0, deitado ? c1 : c0, -1, {}}, {d, e, 0, 0, c1, -1, {}}, {a, e, 0, 0, deitado ? c0 : c1, -1, {}}}; for (int i : {0, 1, 2, 0, 2, 3}) v.push_back(q[i]); }
