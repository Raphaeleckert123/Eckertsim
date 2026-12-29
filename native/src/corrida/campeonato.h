// Regras e classes dos campeonatos gauchos, e a ficha de prova de cada carro do jogo. Tudo aqui e tabela: carro novo entra com uma linha em CARROS_PROVA, e so aparece no grid quando rede::modelo() conhece o id.
// Fontes lidas, e o que e estimado: docs/campeonatos.md
#pragma once
#include <cstring>
#include <string>
#include <vector>
struct Medida { double frente = 2.65, tras = 2.40, meia = .98; bool aberto = true; };      // do centro de massa ate o bico, a traseira e a lateral (m); aberto: silhueta de monoposto, com roda de fora
struct Campeonato {
    const char *id, *nome, *curto; int ano; std::vector<const char *> classes;      // ano: do regulamento lido; classes: da mais rapida para a mais lenta
    double minutos, jan_dur, jan_min; int jan_por_2h, pula, parcial, pontos[10];      // prova padrao (min); janela e parada minima (s, para a prova de 2 h); voltas perdidas por pular e por cumprir so parte; pontos por classe na 1a etapa
    int classe(const char *c) const { for (size_t i = 0; c && i < classes.size(); i++) if (!std::strcmp(c, classes[i])) return (int)i; return -1; }
};
inline const std::vector<Campeonato> &campeonatos() {
    static const std::vector<Campeonato> C = {
        {"cgst", "Super Turismo RS (CGST)", "CGST", 2021, {"GT", "PROT", "TS", "T1", "T2", "TR", "TL"}, 120, 900, 240, 2, 6, 2, {100, 80, 65, 55, 45, 40, 35, 30, 25, 20}},
        {"endurance", "Gaúcho de Endurance", "ENDURANCE", 2022, {"P1", "P2", "P3", "GT1", "P4", "GT2", "GT"}, 120, 900, 240, 2, 15, 1, {100, 80, 65, 55, 50, 45, 40, 35, 30, 25}}};      // duracao da janela de Endurance: o regulamento deixa para cada etapa, usamos os 15 min do CGST (E)
    return C;
}
inline const Campeonato *campeonato(int k) { const auto &c = campeonatos(); return k > 0 && k <= (int)c.size() ? &c[k - 1] : nullptr; }      // 0: corrida comum
// classe[k]: classe no campeonato k (nulo: o regulamento nao aceita); proposta: bit k ligado = classe sugerida por nos, sem caso real achado
struct CarroProva { const char *id, *classe[2]; int proposta; Medida m; double peso[2] = {0, 0}, folego[2] = {1, 1}; };      // peso: minimo do regulamento para este carro e motor, sem piloto e de tanque vazio (kg); 0: fica o do jogo. folego: parte da potencia que sobra com o ajuste de equilibrio (o regulamento de 2022 permite para qualquer carro; o valor e nosso) (E)
inline const std::vector<CarroProva> &carros_prova() {
    static const std::vector<CarroProva> C = {
        {"mc40", {"GT", "P2"}, 2, {2.68, 2.31, .975, false}},
        {"mc40_2022", {"GT", "P2"}, 2, {2.68, 2.31, .975, false}},
        {"mrx_p3", {"PROT", "P3"}, 1, {2.43, 2.16, .942, false}, {0, 0}, {1, .86}},      // aspirado multivalvulas: P3 do Endurance; no CGST e proposta nossa
        {"vettore_hayabusa", {nullptr, "P3"}, 0, {2.15, 1.88, .98, false}},      // motor de moto: P3 no Endurance; o regulamento do CGST lido nao fala dele
        {"mrx", {"PROT", "P2"}, 1, {2.43, 2.16, .942, false}, {685, 740}, {1, .76}},
        {"sigma", {nullptr, "P1"}, 0, {2.65, 2.37, 1.0, false}},
        {"aldee_spyder", {"PROT", "P4"}, 0, {2.30, 1.74, .957, false}, {650, 640}},
        {"vettore", {"PROT", "P4"}, 1, {2.15, 1.88, .98, false}, {650, 640}},
        {"aldee118", {"GT", "P4"}, 0, {2.30, 1.99, .98, false}, {730, 640}, {1, .97}}};
    return C;
}
inline const CarroProva *carro_prova(const std::string &id) { for (auto &c : carros_prova()) if (id == c.id) return &c; return nullptr; }
inline Medida medida_de(const std::string &id) { if (const CarroProva *c = carro_prova(id)) return c->m; Medida m; if (id.rfind("ir18", 0)) { m.aberto = false; m.frente = 2.3; m.tras = 2.1; } return m; }      // carro sem ficha: um prototipo de tamanho medio
// Peso minimo da classe: 80 kg de piloto (E) e meio tanque entram na conta, porque o peso de CarSpec ja os inclui. So engorda; ninguem fica mais leve que o carro do jogo
inline double peso_prova(int k, const std::string &id, double tanque) { const CarroProva *p = campeonato(k) ? carro_prova(id) : nullptr; return p && p->peso[k - 1] > 0 ? p->peso[k - 1] + 80 + .79 * .5 * tanque : 0; }
// Classe do carro no campeonato k (1 = CGST, 2 = Endurance); -1: convidado, corre sem pontos
inline int classe_de(int k, const std::string &id) { const Campeonato *c = campeonato(k); const CarroProva *p = carro_prova(id); return c && p ? c->classe(p->classe[k - 1]) : -1; }
