// Oficina: carro inteiro nao tem reparo, dano maior leva mais tempo, a soma nunca passa de 20 min e o conserto zera a lista
#include <cstdio>
#include "car.h"
int main() {
    int mau = 0; auto ve = [&](const char *n, bool b) { std::printf("%s %s\n", b ? "ok   " : "FALHA", n); mau += !b; };
    Car c; ve("carro inteiro: lista vazia", c.oficina().empty() && c.t_oficina() == 0); double ant = 0; bool cresce = true;
    for (double v : {4., 7., 11., 16.}) { Car k; k.danos = 1; k.bate(2, .5, v); const double t = k.t_oficina(); std::printf("batida de frente a %2.0f m/s: %4.0f s (%.1f min), %d itens\n", v, t, t / 60, (int)k.oficina().size()); cresce &= t > ant; ant = t; }
    ve("dano maior, tempo maior", cresce); Car d; d.danos = 1; for (double x : {2., -2., 0.}) for (double y : {.5, -.5}) d.bate(x, y, 30);
    ve("destruido: exatos 20 min", d.t_oficina() == Car::OFICINA_MAX); for (auto &q : d.oficina()) std::printf("   %-32s %4.0f s\n", q.peca, q.s); d.conserta(); ve("depois do conserto: lista vazia", d.oficina().empty()); return mau;
}
