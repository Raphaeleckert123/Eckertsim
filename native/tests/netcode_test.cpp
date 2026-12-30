// Netcode: buffer de jitter, Hermite, extrapolacao curta, contato permissivo,
// interesse por distancia, banda de escala e equipe com troca de piloto.
#include <cstdio>
#include "../src/rede/netcode.h"
using namespace rede::net;
int main() {
    int ruim = 0; auto ve = [&](bool ok, const char *n) { if (!ok) { std::printf("FALHA %s\n", n); ruim++; } };
    // Atraso adapta: rede limpa fica curto, jitter sobe sem explodir
    AtrasoInterp limpo, sujo;
    for (int i = 0; i < 300; i++) limpo.pacote(i / 30.);
    for (int i = 0; i < 300; i++) sujo.pacote(i / 30. + (i % 2 ? .03 : -.01));
    ve(limpo.atraso < .09, "atraso limpo curto");
    ve(sujo.atraso > limpo.atraso && sujo.atraso <= .16, "atraso sujo maior com teto");
    // Hermite passa pelos dois snapshots com a velocidade certa nas pontas
    const V3 p0{0, 0, 0}, v0{30, 0, 0}, p1{1, .2, 0}, v1{29, 2, 0};
    ve(len(hermite(p0, v0, p1, v1, 0, 1. / 30, 0) - p0) < 1e-9, "hermite inicio");
    ve(len(hermite(p0, v0, p1, v1, 0, 1. / 30, 1. / 30) - p1) < 1e-9, "hermite fim");
    const V3 meio = hermite(p0, v0, p1, v1, 0, 1. / 30, 1. / 60);
    ve(meio.x > .4 && meio.x < .6 && meio.y > 0 && meio.y < .2, "hermite meio suave");
    // Extrapolacao: teto de 250 ms, nao atravessa o mundo
    const V3 ex = extrapola(p0, v0, V3{-12, 0, 0}, 2.0);
    ve(ex.x > 2 && ex.x < 8, "extrapolacao com teto e decaimento");
    // Contato permissivo: penetracao pequena nao gera forca; grande tem teto
    ve(forca_contato(.02, -1, true, true) == 0, "folga lateral sem forca");
    ve(forca_contato(.30, -6, true, true) <= 22000, "teto lateral remoto");
    ve(forca_contato(.30, -6, true, false) > forca_contato(.30, -6, true, true), "local mais duro que remoto");
    ve(forca_contato(.10, 2, true, true) == 0, "afastando nao puxa");
    // Interesse e banda: 100 carros, 100 pilotos (1/carro) + 400 co-pilotos/espectadores
    ve(faixa(50) == Faixa::Perto && faixa(300) == Faixa::Medio && faixa(1000) == Faixa::Longe, "faixas");
    const double b100 = banda_servidor_mbps(100, 100, 400);
    const double b40 = banda_servidor_mbps(40, 40, 0);
    std::printf("banda: 40 carros/40 pilotos %.1f Mbit/s | 100 carros/100 pilotos+400 esp %.1f Mbit/s\n", b40, b100);
    ve(b100 > 10 && b100 < 250, "banda de escala plausivel");
    // Equipe: 5 pilotos, troca so parado no box
    Equipe e; e.carro = 7;
    for (uint64_t i = 1; i <= 5; i++) ve(e.entra(i), "entra piloto");
    ve(!e.entra(6), "sexto nao entra");
    e.ao_volante = 0;
    ve(!e.troca(1, false), "troca em movimento nao");
    ve(e.troca(1, true) && e.pode_dirigir(2) && !e.pode_dirigir(1), "troca no box");
    std::printf(ruim ? "NETCODE_FALHA %d\n" : "NETCODE_OK\n", ruim);
    return ruim != 0;
}
