#include "comprime.h"
#include <algorithm>
#include <cstring>
#include <thread>
static void bc1(const uint8_t *p, uint8_t *o) {             // eixo principal do bloco e ajuste das pontas por minimos quadrados
    float m[3] = {}, c[6] = {}; for (int i = 0; i < 16; i++) for (int k = 0; k < 3; k++) m[k] += p[4 * i + k] / 16.f;
    for (int i = 0; i < 16; i++) { const float r = p[4 * i] - m[0], g = p[4 * i + 1] - m[1], b = p[4 * i + 2] - m[2]; c[0] += r * r; c[1] += r * g; c[2] += r * b; c[3] += g * g; c[4] += g * b; c[5] += b * b; }
    float e[3] = {1, 1, 1}; for (int k = 0; k < 5; k++) { const float x = c[0] * e[0] + c[1] * e[1] + c[2] * e[2], y = c[1] * e[0] + c[3] * e[1] + c[4] * e[2], z = c[2] * e[0] + c[4] * e[1] + c[5] * e[2], l = std::max({std::fabs(x), std::fabs(y), std::fabs(z), 1e-6f}); e[0] = x / l; e[1] = y / l; e[2] = z / l; }
    const float l2 = e[0] * e[0] + e[1] * e[1] + e[2] * e[2] + 1e-9f; float t[16], a = 1e9f, b = -1e9f; for (int i = 0; i < 16; i++) { t[i] = 0; for (int k = 0; k < 3; k++) t[i] += (p[4 * i + k] - m[k]) * e[k]; t[i] /= l2; a = std::min(a, t[i]); b = std::max(b, t[i]); }
    float A[3], B[3]; const float s = (b - a) / 32; for (int k = 0; k < 3; k++) { A[k] = m[k] + e[k] * (b - s); B[k] = m[k] + e[k] * (a + s); }
    auto q = [](const float *v) { auto f = [](float x, int n) { return (int)std::clamp(x * n / 255 + .5f, 0.f, (float)n); }; return (uint16_t)(f(v[0], 31) << 11 | f(v[1], 63) << 5 | f(v[2], 31)); };
    uint32_t id = 0; uint16_t x = 0, y = 0;
    for (int volta = 0; volta < 2; volta++) {
        x = q(A); y = q(B); if (x < y) std::swap(x, y); int pal[4][3]; auto d = [](uint16_t v, int *r) { r[0] = (v >> 11) * 255 / 31; r[1] = ((v >> 5) & 63) * 255 / 63; r[2] = (v & 31) * 255 / 31; }; d(x, pal[0]); d(y, pal[1]); for (int k = 0; k < 3; k++) { pal[2][k] = (2 * pal[0][k] + pal[1][k]) / 3; pal[3][k] = (pal[0][k] + 2 * pal[1][k]) / 3; }
        id = 0; if (x == y) break; static const float w[4] = {1, 0, 2 / 3.f, 1 / 3.f}; float aa = 0, bb = 0, ab = 0, ax[3] = {}, bx[3] = {};
        for (int i = 0; i < 16; i++) { int me = 1 << 30, j = 0; for (int n = 0; n < 4; n++) { int s2 = 0; for (int k = 0; k < 3; k++) { const int u = p[4 * i + k] - pal[n][k]; s2 += u * u; } if (s2 < me) { me = s2; j = n; } } id |= (uint32_t)j << (2 * i); const float g = w[j], h = 1 - g; aa += g * g; bb += h * h; ab += g * h; for (int k = 0; k < 3; k++) { ax[k] += g * p[4 * i + k]; bx[k] += h * p[4 * i + k]; } }
        const float de = aa * bb - ab * ab; if (volta || std::fabs(de) < 1e-4f) break; for (int k = 0; k < 3; k++) { A[k] = std::clamp((ax[k] * bb - bx[k] * ab) / de, 0.f, 255.f); B[k] = std::clamp((bx[k] * aa - ax[k] * ab) / de, 0.f, 255.f); }
    }
    std::memcpy(o, &x, 2); std::memcpy(o + 2, &y, 2); std::memcpy(o + 4, &id, 4);
}
static void bc4(const uint8_t *p, uint8_t *o) {
    int a = 0, b = 255; for (int i = 0; i < 16; i++) { a = std::max(a, (int)p[4 * i]); b = std::min(b, (int)p[4 * i]); } uint64_t id = 0; if (a > b) for (int i = 0; i < 16; i++) { const int t = ((a - p[4 * i]) * 14 + (a - b)) / (2 * (a - b)); id |= (uint64_t)(t == 0 ? 0 : t == 7 ? 1 : t + 1) << (3 * i); }
    o[0] = (uint8_t)a; o[1] = (uint8_t)b; std::memcpy(o + 2, &id, 6);
}
std::vector<uint8_t> comprime(const Imagem &i, Bloco tipo) {
    const int bw = (i.w + 3) / 4, bh = (i.h + 3) / 4, tb = tipo == Bloco::COR ? 8 : 16; std::vector<uint8_t> r((size_t)bw * bh * tb); const int nt = std::max(1u, std::min(8u, std::thread::hardware_concurrency() / 2)); std::vector<std::thread> ts;
    for (int n = 0; n < nt; n++) ts.emplace_back([&, n] { for (int y = n; y < bh; y += nt) for (int x = 0; x < bw; x++) { uint8_t b[64]; for (int k = 0; k < 16; k++) std::memcpy(b + 4 * k, &i.px[4 * ((size_t)std::min(4 * y + k / 4, i.h - 1) * i.w + std::min(4 * x + k % 4, i.w - 1))], 4); uint8_t *o = &r[((size_t)y * bw + x) * tb]; if (tipo == Bloco::COR) bc1(b, o); else if (tipo == Bloco::FOLHA) { bc4(b + 3, o); bc1(b, o + 8); } else { bc4(b, o); bc4(b + 1, o + 8); } } });
    for (auto &t : ts) t.join(); return r;
}
