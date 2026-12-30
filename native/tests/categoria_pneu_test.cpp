// Categoria pelo pneu (Raphael, 2026-12-29): Spyder/Vettore de slick = P3,
// de rua = P4, travado na corrida. E todo carro aceito sem trava de pista.
#include <cassert>
#include <cstdio>
#include "grade.h"
int main() {
    const int P3 = campeonato(2)->classe("P3"), P4 = campeonato(2)->classe("P4");
    for (const char *id : {"aldee_spyder", "vettore"}) {
        assert(pneu_define_classe(id));
        assert(classe_de(2, id, 0) == P3 && classe_de(2, id, 1) == P3);      // slick
        assert(classe_de(2, id, 3) == P4);                                    // rua
        assert(classe_de(2, id, 2) == P4);                                    // chuva sozinho nao redefine: ficha
        assert(classe_de(2, id) == P4);
        // Trava: categoria rua so troca rua/chuva; slick so duro/macio/chuva
        assert(composto_liberado(id, true, 3) && composto_liberado(id, true, 2));
        assert(!composto_liberado(id, true, 0) && !composto_liberado(id, true, 1));
        assert(composto_liberado(id, false, 0) && composto_liberado(id, false, 1) && composto_liberado(id, false, 2));
        assert(!composto_liberado(id, false, 3));
    }
    // Quem nao e Spyder/Vettore nao muda de classe pelo pneu
    assert(!pneu_define_classe("vettore_hayabusa") && !pneu_define_classe("aldee118"));
    assert(classe_de(2, "vettore_hayabusa", 3) == P3);
    assert(classe_de(2, "aldee118", 0) == P4);
    assert(classe_de(2, "ir18", 0) == -1);                                    // sem ficha: convidado, nao barrado
    // Inscricao: o pneu de quem joga define a classe dele; robo de rua fica P4
    const auto slick = rede::inscreve(2, {"vettore", "aldee_spyder"}, 0, 0);
    assert(slick[0].classe == P3 && slick[0].composto == 0);
    assert(slick[1].classe == P4 && slick[1].composto == 3);
    const auto rua = rede::inscreve(2, {"aldee_spyder", "vettore"}, 3, 0);
    assert(rua[0].classe == P4 && rua[0].composto == 3);
    assert(rua[1].classe == P4 && rua[1].composto == 3);
    // Gaucho de Endurance e CGST sem pneu macio; corrida comum mantem
    for (int camp : {1, 2}) {
        assert(sem_macio(camp) && composto_do_regulamento(camp, 1) == 0);
        assert(!composto_liberado("mc40", false, 1, camp));
        assert(!composto_liberado("vettore", false, 1, camp));                 // slick P3 tambem sem macio
        assert(composto_liberado("vettore", false, 0, camp) && composto_liberado("vettore", false, 2, camp));
        assert(composto_liberado("vettore", true, 3, camp) && composto_liberado("vettore", true, 2, camp));
        const auto insc = rede::inscreve(camp, {"vettore", "mc40"}, 1, 0);    // macio pedido vira duro
        assert(insc[0].composto == 0);
    }
    assert(!sem_macio(0) && composto_liberado("mc40", false, 1, 0));
    // Oponentes customizados: contagem por modelo, rodizio, corta e completa
    const auto g = rede::grade_customizada(6, "sigma", 2, {{"mc40", 2}, {"vettore", 2}, {"aldee_spyder", 9}});
    assert(g.size() == 6 && g[2] == "sigma");
    assert(g[0] == "mc40" && g[1] == "vettore" && g[3] == "aldee_spyder");    // rodizio, sem bloco
    const auto curto = rede::grade_customizada(5, "sigma", 0, {{"mc40", 1}});
    assert(curto.size() == 5 && curto[0] == "sigma" && curto[1] == "mc40" && curto[2] == "sigma");
    const auto insc = rede::inscreve_customizado(g, 3, 2);
    assert(insc[2].id == "sigma" && insc[2].classe == -1 && insc[2].composto == 3);
    // Online: composto por lugar define a categoria de cada pessoa
    const auto on = rede::inscreve_compostos(2, {"vettore", "aldee_spyder", "mc40"}, {3, 0, 1});
    assert(on[0].classe == P4 && on[0].composto == 3);                        // pessoa de rua: P4
    assert(on[1].classe == P3 && on[1].composto == 0);                        // pessoa de slick: P3
    assert(on[2].composto == 0);                                              // macio pedido no Gaucho vira duro
    // Largada online carrega os compostos (roundtrip do protocolo)
    ::rede::Largada l; l.pista = "taruma"; l.carro = "vettore"; l.n = 3; l.lugar = 0; l.r.camp = 2;
    l.nomes = {"a", "b", "c"}; l.carros = {"vettore", "aldee_spyder", "mc40"}; l.compostos = {3, 0, 0};
    const ::rede::Bytes b = ::rede::escreve(l); ::rede::Leitor q(b.data() + 1, b.size() - 1); ::rede::Largada l2;
    assert(::rede::le(q, l2) && l2.compostos == l.compostos && l2.carros == l.carros);
    std::puts("CATEGORIA_PNEU_OK");
    return 0;
}
