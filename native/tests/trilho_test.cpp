// Secagem depois da chuva: quanto tempo o trilho e o resto da pista levam, por numero de carros e clima. Uso: trilho_test
#include <cstdio>
#include <thread>
#include <vector>
#include "piso.h"
int main() {
    struct Caso { const char *nome; int tipo; double temp, hora; }; const Caso C[] = {{"sol, 28 C, 13 h", Clima::LIMPO, 28, 13}, {"nublado, 20 C, 13 h", Clima::NUBLADO, 20, 13}, {"noite, 22 C, 22 h", Clima::PARCIAL, 22, 22}, {"noite fria, 12 C", Clima::LIMPO, 12, 23}}; const int K[] = {0, 4, 20}; double tr[4][3], fo[4][3], fim[4][3], ar[4], um[4]; std::vector<std::thread> f;
    for (int q = 0; q < 4; q++) for (int k = 0; k < 3; k++) f.emplace_back([&, q, k] {
        Clima c; c.comeca(C[q].tipo, C[q].temp, 2, C[q].hora, -29, true, 7); c.dinamico = false; for (int i = 0; i < 1200; i++) c.passo(1); Piso p(3000); for (int i = 0; i < Piso::N; i++) { p.px[i] = i * 3; for (int j = 0; j < Piso::M; j++) p.z[i * Piso::M + j] = (float)(j * 7.5); } p.comeca(c); for (float &x : p.a) x = .6f; unsigned r = 5; auto acaso = [&] { r = r * 1664525u + 1013904223u; return (r >> 8) / 16777216.; };
        tr[q][k] = fo[q][k] = -1; const int n = K[k]; for (int s = 0; s < 5400; s++) { c.passo(1); for (int i = 0; i < Piso::N; i++) p.tempo(c); for (int v = 0; v < n; v++) { const double y = (acaso() - .5) * .7, x0 = std::fmod(v * 3000. / n + s * 40., 3000.); for (double x = x0; x < x0 + 40; x += p.ds) for (double l : {-.75, .75}) for (int e = 0; e < 2; e++) p.corta(std::fmod(x, 3000.), y + l, p.ds, 110); }
            if (s % 10 == 9) { double a = 0, b = 0; for (int i = 20; i < Piso::N; i += 40) { a += (p.le(p.a, i * p.ds, -.75) + p.le(p.a, i * p.ds, .75)) / 2; b += (p.le(p.a, i * p.ds, 5) + p.le(p.a, i * p.ds, -5)) / 2; } a /= 26; b /= 26; if (tr[q][k] < 0 && a < .03) tr[q][k] = (s + 1) / 60.; if (fo[q][k] < 0 && b < .03) fo[q][k] = (s + 1) / 60.; fim[q][k] = b; } } ar[q] = c.ar; um[q] = c.umid; });
    for (auto &x : f) x.join(); int ruim = 0; auto t = [](double x) { static char z[8][16]; static int i; char *s = z[i++ % 8]; if (x < 0) std::snprintf(s, 16, "nao seca"); else std::snprintf(s, 16, "%.0f min", x); return s; };
    for (int q = 0; q < 4; q++) for (int k = 0; k < 3; k++) std::printf("%-22s %2d carros: trilho %-9s fora %-9s (resta %.2f mm; ar %.0f C, umidade %.0f%%)\n", C[q].nome, K[k], t(tr[q][k]), t(fo[q][k]), fim[q][k], ar[q], um[q] * 100);
    auto ve = [&](const char *n, bool ok) { std::printf("%s %s\n", ok ? "ok  " : "RUIM", n); ruim += !ok; }; ve("sem carro nao ha trilho", std::fabs(tr[1][0] - fo[1][0]) < 2); ve("mais carros, trilho antes", tr[1][2] > 0 && (tr[1][1] < 0 || tr[1][2] < tr[1][1])); ve("sol seca antes do nublado", fo[0][0] > 0 && (fo[1][0] < 0 || fo[0][0] < fo[1][0])); ve("noite fria: fora do trilho nao seca", fo[3][2] < 0); ve("noite fria: 20 carros abrem o trilho", tr[3][2] > 0); return ruim;
}
