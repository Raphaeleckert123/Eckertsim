// IA natural e disputada: personalidade por piloto e regras de bandeira.
// Principios (conceito publico, ver docs/ia-e-bandeiras.md): ritmo varia por piloto sem
// rubber banding; agressividade e consistencia sao eixos separados; erro humano e raro,
// pequeno e recuperavel; defesa e uma mudanca de linha com compromisso; quem ataca so
// mergulha com sobreposicao real. Bandeira azul: em Sprint/F1 o mais lento cede; em
// Endurance multiclasse ele mantem a linha previsivel e quem passa e o mais rapido.
// Padrao de bandeiras: Brasil/Europa (FIA/CBA) e o padrao do jogo; EUA e opcao.
#pragma once
#include <algorithm>
#include <cmath>
#include <cstdint>
namespace ia {
struct Personalidade { double agressividade, consistencia, defesa, erro; };   // 0..1
inline Personalidade personalidade(uint64_t semente) {
    auto u = [&] { semente ^= semente << 13; semente ^= semente >> 7; semente ^= semente << 17; return (semente % 10000) / 10000.; };
    return {.25 + .65 * u(), .45 + .5 * u(), .3 + .6 * u(), .2 + .6 * u()};
}
// Erro humano: amplitude (fracao do ritmo) de um deslize raro; piloto consistente erra menos.
inline double deslize(const Personalidade &p, double sorteio) { return sorteio > .997 - .002 * p.erro ? .012 * (1.2 - p.consistencia) : 0; }
// Ataque so com sobreposicao e vantagem: sem divebomb de longe.
inline bool compromete_ataque(const Personalidade &p, double sobreposicao_m, double vantagem_ms) {
    return sobreposicao_m > 1.2 - .7 * p.agressividade && vantagem_ms > 1.5 - 1.1 * p.agressividade;
}
// Defesa: uma mudanca de linha por reta; depois, linha previsivel.
inline bool pode_defender(const Personalidade &p, int mudancas_na_reta, double distancia_atras_m) {
    return mudancas_na_reta == 0 && distancia_atras_m < 18 + 22 * p.defesa;
}
enum class Padrao { BrasilEuropa, EUA };
enum class Formato { Sprint, Endurance };
enum class Azul { CedeLinha, MantemLinha };
// Azul: Sprint (FIA) cede; Endurance multiclasse mantem linha. EUA (Indy/IMSA): aviso, mantem linha.
inline Azul bandeira_azul(Padrao padrao, Formato formato) {
    if (padrao == Padrao::EUA) return Azul::MantemLinha;
    return formato == Formato::Sprint ? Azul::CedeLinha : Azul::MantemLinha;
}
// Branca: FIA/CBA = carro lento a frente; EUA = ultima volta.
inline const char *bandeira_branca(Padrao p) { return p == Padrao::EUA ? "ultima volta" : "carro lento a frente"; }
// Neutralizacao: FIA usa VSC/safety car; endurance europeu usa FCY/slow zone; EUA, full course yellow.
inline const char *neutralizacao(Padrao p, Formato f) {
    if (p == Padrao::EUA) return "full course yellow";
    return f == Formato::Endurance ? "FCY/slow zone" : "VSC/safety car";
}
}  // namespace ia
