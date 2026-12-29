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
