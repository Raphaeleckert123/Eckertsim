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
        {"endurance", "Gaúcho de Endurance", "ENDURANCE", 2022, {"P1", "P2", "P3", "GT1", "P4", "GT2", "GT"}, 120, 900, 240, 2, 15, 1, {100, 80, 65, 55, 50, 45, 40, 35, 30, 25}},
        {"formula_rs", "Fórmula RS (slick e radial)", "FÓRMULA RS", 2026, {"SLICK", "RADIAL"}, 25, 900, 240, 0, 6, 2, {100, 80, 65, 55, 50, 45, 40, 35, 30, 25}},
        {"turismo14", "Turismo 1.4", "TURISMO 1.4", 2026, {"1.4"}, 20, 900, 240, 0, 6, 2, {100, 80, 65, 55, 50, 45, 40, 35, 30, 25}},
        {"mbr", "Marcas Brasil Racing (MBR2000)", "MBR", 2026, {"MBR2000"}, 20, 900, 240, 0, 6, 2, {100, 80, 65, 55, 50, 45, 40, 35, 30, 25}},
        {"tnbr", "Turismo Nacional BR", "TNBR", 2026, {"TN"}, 20, 900, 240, 0, 6, 2, {100, 80, 65, 55, 50, 45, 40, 35, 30, 25}}};      // turismo: duracao e pontos (E). Duracao da janela de Endurance: o regulamento deixa para cada etapa, usamos os 15 min do CGST (E)
    return C;
}
inline const Campeonato *campeonato(int k) { const auto &c = campeonatos(); return k > 0 && k <= (int)c.size() ? &c[k - 1] : nullptr; }      // 0: corrida comum
// classe[k]: classe no campeonato k (nulo: o regulamento nao aceita); proposta: bit k ligado = classe sugerida por nos, sem caso real achado
struct CarroProva { const char *id, *classe[2]; int proposta; Medida m; double peso[8] = {}, folego[8] = {}; };      // peso: minimo do regulamento para este carro e motor, sem piloto e de tanque vazio (kg); 0: fica o do jogo. folego: parte da potencia que sobra com o ajuste de equilibrio (o regulamento de 2022 permite para qualquer carro; o valor e nosso) (E)
inline const std::vector<CarroProva> &carros_prova() {
    static const std::vector<CarroProva> C = {
        {"mc40", {"GT", "P2"}, 2, {2.68, 2.31, .975, false}},
        {"mc40_2022", {"GT", "P2"}, 2, {2.68, 2.31, .975, false}},
        {"mrx_p3", {"PROT", "P3"}, 1, {2.43, 2.16, .942, false}, {0, 0}, {1, .86}},      // aspirado multivalvulas: P3 do Endurance; no CGST e proposta nossa
        {"vettore_hayabusa", {nullptr, "P3"}, 0, {2.15, 1.88, .98, false}},      // motor de moto: P3 no Endurance; o regulamento do CGST lido nao fala dele
        {"mrx", {"PROT", "P2"}, 1, {2.43, 2.16, .942, false}, {685, 740}, {1, .76}},
        {"sigma", {nullptr, "P1"}, 0, {2.65, 2.37, 1.0, false}},
        {"sigma_v8", {nullptr, "P1"}, 0, {2.65, 2.85, 1.0, false}},      // correu na P1 em 2025 e em agosto de 2026 (resultados das etapas); a asa passa da rabeta
        {"aldee_spyder", {"PROT", "P4"}, 0, {2.30, 1.74, .957, false}, {650, 640}},
        {"vettore", {"PROT", "P4"}, 1, {2.15, 1.88, .98, false}, {650, 640}},
        {"aldee118", {"GT", "P4"}, 0, {2.30, 1.99, .98, false}, {730, 640}, {1, .97}},
        {"mcr", {nullptr, "P2"}, 0, {1.99, 2.02, .96, false}},      // P2 do Gaucho de Endurance, campeao em 2023 (curvados.com.br)
        {"dtr01", {nullptr, "P1"}, 0, {2.28, 1.84, .99, false}},      // no 110, P1 do Gaucho de Endurance (docs/dtr01.md)
        {"mr18", {nullptr, "P2"}, 2, {2.17, 1.95, .91, false}},      // correu o Gaucho de Endurance de 2013 a 2017, antes da divisao atual: P2 e proposta nossa
        {"ajr", {nullptr, "P1"}, 0, {2.64, 2.63, .99, false}, {0, 1000}},      // P1 2025, V8 GM: 1.000 kg e restritor de 44 mm
        {"gt40_p2", {nullptr, "P2"}, 2, {2.17, 1.95, .91, false}},      // P2 do Gaucho de Endurance de 2026 (no 5)
        {"gt40_p2_azul", {nullptr, "P2"}, 2, {2.17, 1.95, .91, false}},
        {"tubarao9", {nullptr, "P2"}, 2, {2.34, 2.10, .87, false}},      // venceu as 12 Horas de Taruma de 2018; P2 na divisao de hoje e proposta nossa
        {"minelli_m3", {nullptr, nullptr}, 0, {2.35, 1.69, .85, true}},
        {"minelli_m3_azul", {nullptr, nullptr}, 0, {2.35, 1.69, .85, true}},
        {"techspeed", {nullptr, nullptr}, 0, {2.35, 1.69, .85, true}},
        {"techspeed_33", {nullptr, nullptr}, 0, {2.35, 1.69, .85, true}},
        {"techspeed_08", {nullptr, nullptr}, 0, {2.35, 1.69, .85, true}},
        {"techspeed_05", {nullptr, nullptr}, 0, {2.35, 1.69, .85, true}},
        {"techspeed_21", {nullptr, nullptr}, 0, {2.35, 1.69, .85, true}},
        {"techspeed_12", {nullptr, nullptr}, 0, {2.35, 1.69, .85, true}},
        {"techspeed_44", {nullptr, nullptr}, 0, {2.35, 1.69, .85, true}},
        {"techspeed_77", {nullptr, nullptr}, 0, {2.35, 1.69, .85, true}},      // Formula 1.6: fora dos dois campeonatos; aqui so pelas medidas
        {"palio_fire", {nullptr, nullptr}, 0, {1.71, 2.07, .87, false}},      // carro de rua: fora dos campeonatos, aqui so pelas medidas
        {"t14_polo", {nullptr, nullptr}, 0, {1.74, 2.32, .87, false}},
        {"mbr_polo", {nullptr, nullptr}, 0, {1.74, 2.32, .87, false}},
        {"tnbr_polo", {nullptr, nullptr}, 0, {1.74, 2.32, .87, false}},
        {"t14_ka", {nullptr, nullptr}, 0, {1.71, 2.17, .87, false}},
        {"mbr_ka", {nullptr, nullptr}, 0, {1.71, 2.17, .87, false}},
        {"t14_etios", {nullptr, nullptr}, 0, {1.75, 2.13, .87, false}},
        {"mbr_etios", {nullptr, nullptr}, 0, {1.75, 2.13, .87, false}},
        {"tnbr_etios", {nullptr, nullptr}, 0, {1.75, 2.13, .87, false}},
        {"t14_onix", {nullptr, nullptr}, 0, {1.80, 2.36, .87, false}},
        {"mbr_onix", {nullptr, nullptr}, 0, {1.80, 2.36, .87, false}},
        {"tnbr_onix", {nullptr, nullptr}, 0, {1.80, 2.36, .87, false}},
        {"t14_onix_sedan", {nullptr, nullptr}, 0, {1.87, 2.61, .87, false}},
        {"mbr_onix_sedan", {nullptr, nullptr}, 0, {1.87, 2.61, .87, false}},
        {"tnbr_onix_sedan", {nullptr, nullptr}, 0, {1.87, 2.61, .87, false}},
        {"t14_celta", {nullptr, nullptr}, 0, {1.65, 2.09, .87, false}},
        {"mbr_celta", {nullptr, nullptr}, 0, {1.65, 2.09, .87, false}},
        {"t14_corsa", {nullptr, nullptr}, 0, {1.63, 2.12, .87, false}},
        {"mbr_corsa", {nullptr, nullptr}, 0, {1.63, 2.12, .87, false}}};      // turismo: medidas do modelo. Formula 1.6: fora dos dois campeonatos; aqui so pelas medidas
    return C;
}
inline int camp_livre() { return (int)campeonatos().size() + 1; }      // "customizado" vem depois do ultimo campeonato
inline constexpr int CAMP_FORMULA = 3, CAMP_T14 = 4, CAMP_MBR = 5, CAMP_TNBR = 6;
inline int camp_turismo(const std::string &id) { return id.rfind("t14_", 0) == 0 ? CAMP_T14 : id.rfind("mbr_", 0) == 0 ? CAMP_MBR : id.rfind("tnbr_", 0) == 0 ? CAMP_TNBR : 0; }      // 0: nao e turismo
inline bool formula_rs(const std::string &id) { return id.rfind("minelli_m3", 0) == 0 || id.rfind("techspeed", 0) == 0; }
inline const CarroProva *carro_prova(const std::string &id) { for (auto &c : carros_prova()) if (id == c.id) return &c; return nullptr; }
inline Medida medida_de(const std::string &id) { if (const CarroProva *c = carro_prova(id)) return c->m; Medida m; if (id.rfind("ir18", 0)) { m.aberto = false; m.frente = 2.3; m.tras = 2.1; } return m; }      // carro sem ficha: um prototipo de tamanho medio
// Peso minimo da classe: 80 kg de piloto (E) e meio tanque entram na conta, porque o peso de CarSpec ja os inclui. So engorda; ninguem fica mais leve que o carro do jogo
inline double peso_prova(int k, const std::string &id, double tanque) { const CarroProva *p = campeonato(k) ? carro_prova(id) : nullptr; return p && p->peso[k - 1] > 0 ? p->peso[k - 1] + 80 + .79 * .5 * tanque : 0; }
// Spyder e Vettore (Duratec): quem define a categoria e o pneu seco escolhido
// pelo usuario antes da corrida -- slick = P3, rua = P4 (Raphael, 2026-12-29).
// O pneu de chuva e pneu de tempo dentro da categoria, nao troca a classe.
inline bool pneu_define_classe(const std::string &id) { return id == "aldee_spyder" || id == "vettore"; }
// composto: -1 nao informado (vale a ficha, P4); 3 = rua; 0/1 = slick seco;
// 2 = chuva, que sozinho nao define: sem a escolha seca, fica a ficha.
inline int classe_de(int k, const std::string &id, int composto = -1) {
    const Campeonato *c = campeonato(k); if (!c) return -1;
    if (k == 2 && pneu_define_classe(id) && composto >= 0 && composto != 2) return c->classe(composto == 3 ? "P4" : "P3");
    if (k == CAMP_FORMULA) return formula_rs(id) ? c->classe(composto == 3 ? "RADIAL" : "SLICK") : -1;      // quem escolhe a categoria e o pneu de cada piloto
    if (k > CAMP_FORMULA) return camp_turismo(id) == k ? 0 : -1;
    const CarroProva *p = carro_prova(id); return p ? c->classe(p->classe[k - 1]) : -1;
}
// Trava da corrida: escolhida a categoria pelo pneu seco, na prova so troca
// dentro dela (chuva entra nas duas). categoria_rua: a escolha foi rua (P4).
// Gaucho de Endurance e CGST nao tem pneu macio (Raphael, 2026-12-29):
// so os compostos do regulamento -- duro, chuva e rua onde a ficha libera.
inline bool sem_macio(int camp) { return campeonato(camp) != nullptr; }
inline int composto_do_regulamento(int camp, int composto) { return sem_macio(camp) && composto == 1 ? 0 : composto; }
inline bool composto_liberado(const std::string &id, bool categoria_rua, int pedido, int camp = 0) {
    if (sem_macio(camp) && pedido == 1) return false;
    if (!pneu_define_classe(id) && !(camp == CAMP_FORMULA && formula_rs(id))) return pedido >= 0 && pedido <= 3;
    return categoria_rua ? pedido == 2 || pedido == 3 : pedido >= 0 && pedido <= 2;
}
