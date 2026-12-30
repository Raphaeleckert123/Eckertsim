// Testes das camadas novas de fisica: equivalencia com a calibracao antiga nos
// pontos nominais e comportamento fora deles. Rodar: compilar com -I native/src.
#include <cassert>
#include <cmath>
#include <cstdio>
#include "fisica/pacejka.h"
#include "fisica/aero_mapa.h"
#include "fisica/suspensao.h"
#include "fisica/termo_pneu.h"
#include "fisica/drivetrain.h"
static bool perto(double a, double b, double tol = 1e-9) { return std::fabs(a - b) < tol; }
int main() {
    // Pacejka padrao = curva antiga, ponto a ponto
    Pacejka p;
    for (double rho : {0., .1, .5, 1., 1.5, 3., 8.}) {
        const double antiga = std::sin(1.5 * std::atan(1.7320508 * rho));
        assert(perto(pacejka_k(p, rho, 0) * rho, antiga, 1e-6));
        assert(perto(pacejka_k(p, 0, rho) * rho, antiga, 1e-6));
        const double d = rho / std::sqrt(2);
        assert(perto(pacejka_k(p, d, d) * rho, antiga, 1e-6));   // combinado diagonal idem
    }
    assert(perto(pacejka_curva(p.lon, 1), 1, 1e-6));             // pico em rho=1
    // Eixo diferente muda so o seu eixo
    Pacejka q; q.lat.B = 2.4;
    assert(pacejka_k(q, 0, .5) > pacejka_k(p, 0, .5));
    assert(perto(pacejka_k(q, .5, 0), pacejka_k(p, .5, 0), 1e-12));
    // Aero: nominal = 1; guinada aumenta arrasto e tira carga; carro baixo ganha carga
    AeroMapa am; AeroFatores f0 = aero_mapa(am, 0, 0, 0);
    assert(perto(f0.frente, 1) && perto(f0.tras, 1) && perto(f0.arrasto, 1));
    AeroFatores fg = aero_mapa(am, 0, 0, .2);
    assert(fg.arrasto > 1 && fg.frente < 1);
    assert(aero_mapa(am, .03, .03, 0).frente > 1);
    // Efeito solo nao linear: descendo o ganho satura, subindo a perda acelera
    const double ganho1 = aero_mapa(am, .03, .03, 0).frente - 1, ganho2 = aero_mapa(am, .06, .06, 0).frente - aero_mapa(am, .03, .03, 0).frente;
    assert(ganho2 > 0 && ganho2 < ganho1);
    assert(1 - aero_mapa(am, -.03, -.03, 0).frente > ganho1);
    // Rake demais tira carga da traseira; rake normal nao
    assert(aero_mapa(am, .04, -.03, 0).tras < aero_mapa(am, .04, -.01, 0).tras);
    // Guinada: perto do nominal vale o quadrado antigo, de lado satura sem inverter
    assert(perto(aero_mapa(am, 0, 0, .1).arrasto, 1 + 1.8 * .01, .001));
    const double arr_meio = aero_mapa(am, 0, 0, .5).arrasto, arr_lado = aero_mapa(am, 0, 0, 1.).arrasto;
    assert(arr_lado > arr_meio && arr_lado < 1 + 1.8 * .16 + .01);
    assert(aero_mapa(am, 0, 0, 1.).frente > .8);
    // Lateral: sem deriva nada; derivando p/ esquerda o ar empurra p/ direita,
    // rola p/ direita e gira o nariz p/ esquerda (centro de pressao atras do CG)
    AeroLateral l0 = aero_lateral(1.17, 50, 0);
    assert(perto(l0.fy, 0) && perto(l0.mx, 0) && perto(l0.mz, 0));
    AeroLateral ll = aero_lateral(1.17, 50, 3);
    assert(ll.fy < 0 && ll.mx > 0 && ll.mz > 0);
    AeroLateral lr = aero_lateral(1.17, 50, -3);
    assert(perto(lr.fy, -ll.fy) && perto(lr.mz, -ll.mz));
    // Rajada: sem vento zero; com vento, limitada, deterministica e varia no espaco
    double gx, gy, gx2, gy2;
    aero_rajada(100, 200, 0, 0, gx, gy);
    assert(perto(gx, 0) && perto(gy, 0));
    aero_rajada(100, 200, 0, 10, gx, gy);
    aero_rajada(100, 200, 0, 10, gx2, gy2);
    assert(perto(gx, gx2) && perto(gy, gy2));
    assert(std::hypot(gx, gy) < .35 * 10);
    double varia = 0;
    for (double x = 0; x < 400; x += 20) { double ax, ay; aero_rajada(x, 200, 0, 10, ax, ay); varia = std::max(varia, std::fabs(ax - gx)); }
    assert(varia > .2);
    // Esteira deriva com o vento lateral; sem vento fica no rastro
    assert(perto(aero_esteira_centro(3, 0, 2), 3));
    assert(aero_esteira_centro(3, 5, 1) > 3 && aero_esteira_centro(3, -5, 1) < 3);
    assert(aero_esteira_centro(3, 50, 9) <= 9);
    // Geometria: curso zero = estatico; compressao ganha cambagem negativa
    GeometriaEixo g; double cam, dc;
    geometria_roda(g, 0, 0, 1, -.03, cam, dc);
    assert(perto(cam, -.03) && perto(dc, 0));
    geometria_roda(g, .05, 0, 1, -.03, cam, dc);
    assert(cam < -.03 && dc > 0);
    // Termo: reparticao uniforme segue a media; setor carregado esquenta mais
    TermoPneu t; t.inicia(80); double rep[3] = {1. / 3, 1. / 3, 1. / 3};
    for (int i = 0; i < 2000; i++) t.passo(.0005, 9000, 900, 40, 14, 35, rep);
    assert(t.media_b() > 80 && perto(t.tb[0], t.tb[2], .5));
    TermoPneu t2; t2.inicia(80); double r2[3]; termo_reparticao(-.04, 6000, 4500, 1, r2);
    for (int i = 0; i < 2000; i++) t2.passo(.0005, 9000, 900, 40, 14, 35, r2);
    assert(t2.tb[0] != t2.tb[2]);
    // Drivetrain: regime entrega o pedido; embreagem quente perde capacidade
    Drivetrain d; double entregue = 0;
    for (int i = 0; i < 4000; i++) entregue = d.passo(800, .0005);
    assert(perto(entregue, 800, 1));
    for (int i = 0; i < 20000; i++) d.embreagem(500, 60, .0005);
    assert(d.capacidade() < 1);
    std::puts("FISICA_OK");
    return 0;
}
