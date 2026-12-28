// Mesa de som: um nivel por parametro (1 = como sai de fabrica). O jogador ajusta no menu, um conjunto por carro.
#pragma once
enum Canal { MS_MOTOR, MS_JATO, MS_ESTALO, MS_TURBO, MS_CAMBIO, MS_CARROCERIA, MS_ROLA, MS_DERRAPA, MS_ZEBRA, MS_FORA, MS_ASSOALHO, MS_MURO, MS_PANCADA, MS_VENTO, MS_CHUVA, MS_AGUA, MS_ECO, MS_OUTROS, MS_AMBIENTE, MS_N };
struct Mesa {
    struct Item { const char *chave, *nome; }; static constexpr Item I[MS_N] = {{"motor", "Motor"}, {"jato", "Ruído do escape (câmera externa)"}, {"estalo", "Estalos do escape"}, {"turbo", "Turbo"}, {"cambio", "Câmbio"}, {"carroceria", "Carroceria e asfalto"}, {"rola", "Pneu rolando"}, {"derrapa", "Pneu escorregando"}, {"zebra", "Zebra"}, {"fora", "Grama, terra e brita"}, {"assoalho", "Assoalho raspando no chão"}, {"muro", "Lateral raspando no muro"}, {"pancada", "Batidas"}, {"vento", "Vento"}, {"chuva", "Chuva no carro"}, {"agua", "Água nos pneus"}, {"eco", "Eco do lugar"}, {"outros", "Outros carros"}, {"ambiente", "Público e ambiente"}};
    double alvo[MS_N], v[MS_N]; Mesa() { for (int i = 0; i < MS_N; i++) alvo[i] = v[i] = 1; }
    void passo() { for (int i = 0; i < MS_N; i++) { const double d = alvo[i] - v[i]; v[i] = d < 1e-4 && d > -1e-4 ? alvo[i] : v[i] + d * .3; } }      // uma vez por bloco: anda macio, sem estalo
    double operator[](int i) const { return v[i]; }
};
