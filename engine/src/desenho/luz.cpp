#include "luz.h"
#include <algorithm>
#include <cmath>
static float sobe(float a, float b, float x) { x = std::clamp((x - a) / (b - a), 0.f, 1.f); return x * x * (3 - 2 * x); }
// Mundo do desenho: x leste, y cima, -z norte. Sol na estacao quente de cada lugar (declinacao de 10 graus).
Ceu Ceu::da_hora(double hora, double lat) {
    Ceu c; const double G = .017453293, H = (hora - 12) * 15 * G, de = (lat < 0 ? -10 : 10) * G, f = lat * G; const float e = (float)(std::sin(f) * std::sin(de) + std::cos(f) * std::cos(de) * std::cos(H));
    c.sol = unit(F3{(float)(-std::cos(de) * std::sin(H)), e, (float)-(std::cos(f) * std::sin(de) - std::sin(f) * std::cos(de) * std::cos(H))});
    const float m = 1 / (std::max(e, 0.f) + .10f * std::exp(-9 * std::max(e, 0.f))), dia = sobe(-.02f, .07f, e), k = sobe(0, .38f, e), b = sobe(-.20f, .20f, e); c.noite = 1 - sobe(-.12f, .06f, e);
    static const float TAU[3] = {.035f, .105f, .26f}, Zd[3] = {.125f, .294f, .70f}, Zt[3] = {.12f, .19f, .42f}, Zn[3] = {.0030f, .0046f, .0100f}, Hd[3] = {.775f, .925f, 1.10f}, Ht[3] = {1.05f, .66f, .42f}, Hn[3] = {.0080f, .0100f, .0150f};
    static const float Ad[3] = {.31f, .372f, .484f}, At[3] = {.25f, .25f, .33f}, An[3] = {.0050f, .0068f, .0115f}, Bd[3] = {.124f, .118f, .087f}, Lua[3] = {.020f, .026f, .040f};
    for (int i = 0; i < 3; i++) { c.cor[i] = (i == 2 ? 2.85f : 2.64f) * std::exp(-TAU[i] * m) * dia; c.zenite[i] = (Zt[i] + (Zd[i] - Zt[i]) * k) * b + Zn[i]; c.horizonte[i] = (Ht[i] + (Hd[i] - Ht[i]) * k) * b + Hn[i]; c.amb_c[i] = (At[i] + (Ad[i] - At[i]) * k) * b + An[i]; c.amb_b[i] = Bd[i] * b * (.7f + .3f * k) + An[i] * .5f; }
    { const float pico = sobe(.40f, .85f, e); for (int i = 0; i < 3; i++) { c.cor[i] *= 1 + .26f * pico; c.amb_c[i] *= 1 - (i == 2 ? .08f : .20f) * pico; c.zenite[i] *= 1 - .22f * pico; } }      // sol alto: mais forte contra a sombra, sombra azulada e ceu mais fundo no alto
    if (dia <= 0) { c.sol = unit(F3{.35f, .75f, -.5f}); const float l = sobe(-.02f, -.16f, e); for (int i = 0; i < 3; i++) c.cor[i] = Lua[i] * l; }      // depois do por do sol quem faz sombra e a lua
    return c;
}
void Ceu::fecha(float n, float ch) {
    const float s = 1 - .985f * sobe(.35f, .95f, n), k = sobe(.15f, .95f, n), e = 1 - .45f * std::min(1.f, ch / 25), lu = (horizonte[0] + horizonte[1] + horizonte[2]) / 3 * .62f; static const float C[3] = {.95f, 1.f, 1.06f};
    for (int i = 0; i < 3; i++) { cor[i] *= s; zenite[i] += (lu * C[i] * .80f * e - zenite[i]) * k; horizonte[i] += (lu * C[i] * e - horizonte[i]) * k; amb_c[i] += (lu * C[i] * .78f * e - amb_c[i]) * k; amb_b[i] += (lu * C[i] * .20f * e - amb_b[i]) * k; }
}
void Pos::cria(Alvo &a, int rtv, int w, int h) {
    a.w = std::max(1, w); a.h = std::max(1, h); a.rtv = rtv; if (a.v < 0) a.v = gpu_.vaga(); const float z[4] = {0, 0, 0, 0};
    a.r = gpu_.alvo(a.w, a.h, DXGI_FORMAT_R16G16B16A16_FLOAT, 1, 1, D3D12_RESOURCE_FLAG_ALLOW_RENDER_TARGET, D3D12_RESOURCE_STATE_PIXEL_SHADER_RESOURCE, z); gpu_.dev->CreateShaderResourceView(a.r, nullptr, gpu_.cpu(a.v)); gpu_.dev->CreateRenderTargetView(a.r, nullptr, gpu_.rtv_(rtv));
}
void Pos::refaz(int w, int h) { for (int i = 0; i < NB; i++) cria(brilho[i], 16 + i, w >> (i + 1), h >> (i + 1)); for (int i = 0; i < 2; i++) cria(oc[i], 22 + i, w / 2, h / 2); cria(expo, 24, 1, 1); cria(cena, 25, w / 2, h / 2); for (int i = 0; i < 2; i++) cria(hist[i], 26 + i, w, h); cria(fumo, 28, w / 2, h / 2); cria(fumoz, 29, w / 2, h / 2); for (int i = 0; i < 2; i++) cria(vol[i], 31 + i, w / 2, h / 2); cria(fundo, 33, w / 2, h / 2); nova = true; }
void Pos::em(ID3D12GraphicsCommandList *l, Alvo &a) const { const auto b = passa(a.r, D3D12_RESOURCE_STATE_PIXEL_SHADER_RESOURCE, D3D12_RESOURCE_STATE_RENDER_TARGET); l->ResourceBarrier(1, &b); auto r = gpu_.rtv_(a.rtv); l->OMSetRenderTargets(1, &r, FALSE, nullptr); const D3D12_VIEWPORT v{0, 0, (float)a.w, (float)a.h, 0, 1}; const D3D12_RECT q{0, 0, a.w, a.h}; l->RSSetViewports(1, &v); l->RSSetScissorRects(1, &q); }
void Pos::fora(ID3D12GraphicsCommandList *l, Alvo &a) const { const auto b = passa(a.r, D3D12_RESOURCE_STATE_RENDER_TARGET, D3D12_RESOURCE_STATE_PIXEL_SHADER_RESOURCE); l->ResourceBarrier(1, &b); }
