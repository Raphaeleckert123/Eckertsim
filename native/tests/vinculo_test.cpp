// Vinculo agua do terreno x piso vivo: carro passando seca a poca do trilho antes do lado, sol seca antes do nublado, e o volume fecha. Uso: vinculo_test pista.trk
#include <cstdio>
#include "pista/track.h"
int main(int a, char **v) {
    Track t; std::string e; if (a < 2 || !t.load(v[1], e)) { printf("%s\n", e.c_str()); return 1; } double pista[3], asf[3], temp[3]; bool ok = true;
    for (int k = 0; k < 3; k++) {      // 0: sol, sem carros; 1: sol, com carros; 2: nublado, sem carros
        Clima c; c.comeca(Clima::CHUVA, 24, 3, 13, -30, true, 7); t.enxurrada.reset(); t.faz_tempo(c); Agua &w = *t.enxurrada; Clima &u = *t.clima; { Clima d; d.comeca(k == 2 ? Clima::NUBLADO : Clima::LIMPO, 26, 3, 12, -30, false, 7); d.onde(u.cx, u.cy, u.raio); u = d; } u.ritmo = 20;
        w.caiu = w.parado(); w.bebeu = w.drenou = w.saiu = w.secou = w.varreu = 0; Piso &p = *t.piso; const int passos = 6 * 60 * 1000 / 20; double prox = 0;
        for (int q = 0; q < passos; q++) { t.tempo(.001); prox -= .02; if (k == 1 && prox <= 0) { prox = 5; for (int i = 0; i < Piso::N; i++) for (double l : {-.8, .8}) p.corta((i + .5) * p.ds, l, p.ds * 2, 1500 * p.ds); } }      // um carro a cada 5 s
        double s = 0, o = 0, T = 0; for (int i = 0; i < Piso::N; i++) { for (int j = 30; j < 34; j++) { s += p.a[i * Piso::M + j]; T += p.T[i * Piso::M + j]; } for (int j = 40; j < 44; j++) o += p.a[i * Piso::M + j]; } pista[k] = s / Piso::N / 4; temp[k] = T / Piso::N / 4; asf[k] = o / Piso::N / 4;
        const double erro = w.caiu - w.parado() - w.bebeu - w.drenou - w.saiu - w.secou - w.varreu; printf("%s: trilho %.3f mm a %.1f C; 5 m ao lado %.3f mm; pneus tiraram %.1f m3, secou %.1f, erro %.2f%%\n", k == 0 ? "sol sem carros" : k == 1 ? "sol com carros" : "nublado sem carros", pista[k], temp[k], asf[k], w.varreu, w.secou, 100 * erro / w.caiu); ok = ok && std::fabs(erro) < .03 * w.caiu; }
    ok = ok && pista[1] < pista[0] * .8 && pista[0] < pista[2] && temp[0] > temp[2]; puts(ok ? "VINCULO_OK" : "VINCULO_FALHOU"); return !ok;
}
