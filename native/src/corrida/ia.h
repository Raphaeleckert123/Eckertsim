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
// Estilo sorteado por piloto, neutro no tempo de volta: entrada (+ freia tarde e sai cedo do gas, - carrega velocidade no meio), linha (+ fecha a curva, - abre), pe (+ bruto, - suave), passeio (quanto varia o tracado)
struct Estilo { double entrada = 0, linha = 0, pe = 0, passeio = .5; };
struct Personalidade { double agressividade, consistencia, defesa, erro, talento = .5; };   // 0..1
inline Personalidade personalidade(uint64_t semente) {
    auto u = [&] { semente ^= semente << 13; semente ^= semente >> 7; semente ^= semente << 17; return (semente % 10000) / 10000.; };
    return {.25 + .65 * u(), .45 + .5 * u(), .3 + .6 * u(), .2 + .6 * u(), (u() + u() + u()) / 3};
}
// Erro humano: amplitude (fracao do ritmo) de um deslize raro; piloto consistente erra menos.
inline double deslize(const Personalidade &p, double sorteio) { return sorteio > .975 - .035 * p.erro ? .055 * (1.2 - p.consistencia) : 0; }
// O carro que cada um recebeu naquela corrida: motor cansado, asa torta, acerto que nao casou. Fracoes que faltam: nunca melhor que o carro de quem joga
struct Equipamento { double motor, arrasto, aderencia; };
inline Equipamento equipamento(uint64_t semente) {
    auto u = [&] { semente ^= semente << 13; semente ^= semente >> 7; semente ^= semente << 17; return (semente % 10000) / 10000.; };
    const double a = u(), b = u(), c = u(); return {.045 * a * a, .03 * b * b, .014 * c};      // a maioria perto de zero, um ou outro bem capenga
}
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
// Deteccao: azul quando carro mais rapido chega atras com volta de vantagem
// ou de classe mais rapida. Retorna 0 sem azul, 1 cede (sprint), 2 mantem (endurance).
inline int decide_azul(Formato formato, double gap_atras_m, double vantagem_ms, bool volta_vantagem, bool classe_mais_rapida) {
    if (gap_atras_m < 0 || gap_atras_m > 60 || vantagem_ms < 2) return 0;
    if (!volta_vantagem && !classe_mais_rapida) return 0;
    return bandeira_azul(Padrao::BrasilEuropa, formato) == Azul::CedeLinha ? 1 : 2;
}
inline const char *bandeira_branca(Padrao p) { return p == Padrao::EUA ? "ultima volta" : "carro lento a frente"; }
// Neutralizacao: FIA usa VSC/safety car; endurance europeu usa FCY/slow zone; EUA, full course yellow.
inline const char *neutralizacao(Padrao p, Formato f) {
    if (p == Padrao::EUA) return "full course yellow";
    return f == Formato::Endurance ? "FCY/slow zone" : "VSC/safety car";
}
}  // namespace ia
