// A batida entre carros segue o desenho: folga que existe na tela nao encosta; roda na frente de roda empurra para tras, nao para o lado.
#include <cstdio>
#include <cstdlib>
#include "car.h"
static double entra(const Silhueta &a, const Silhueta &b, double dx, double dy, V3 &n) { double m = 0; for (int w = 0; w < 2; w++) { const Silhueta &p = w ? b : a, &q = w ? a : b; for (const V3 &k : p.borda) { V3 nn; const double d = q.dentro(k.x + (w ? -dx : dx), k.y + (w ? -dy : dy), nn); if (d > m) { m = d; n = w ? nn * -1 : nn; } } } return m; }
int main() { int ruim = 0; auto ve = [&](bool ok, const char *o) { std::printf("%s %s\n", ok ? "ok  " : "RUIM", o); ruim += !ok; }; V3 n;
    for (const SilhuetaDados &d : SILHUETAS) { const Silhueta &s = silhueta(d.id); double a = 0; for (size_t i = 0, j = s.borda.size() - 1; i < s.borda.size(); j = i++) a += .5 * (s.borda[j].x * s.borda[i].y - s.borda[i].x * s.borda[j].y); V3 k; const bool ok = a > 3 && s.dentro(0, 0, k) > .2 && s.dentro(0, s.meia + .01, k) == 0 && s.dentro(.3, .3, k) > 0 && k.y > 0; if (!ok || !std::strcmp(d.id, "techspeed")) std::printf("%s area %.1f m2, %zu pontos, %.2f x %.2f m\n", d.id, a, s.borda.size(), s.frente + s.tras, 2 * s.meia); ruim += !ok; }
    const Silhueta &f = silhueta("techspeed"); ve(entra(f, f, 0, 1.72, n) == 0, "lado a lado com 4 cm de folga: nao encosta"); ve(entra(f, f, 0, 1.64, n) > .008 && std::fabs(n.y) > .9, "lado a lado, 4 cm dentro: empurra de lado");
    ve(entra(f, f, f.frente + f.tras + .05, 0, n) == 0, "atras com 5 cm de folga: nao encosta"); ve(entra(f, f, f.frente + f.tras - .05, 0, n) > .01 && std::fabs(n.x) > .9, "5 cm dentro da traseira: empurra para tras");
    ve(entra(f, f, 1.2, 1.47, n) == 0, "roda no vao entre as rodas do outro: nao encosta"); return ruim; }
