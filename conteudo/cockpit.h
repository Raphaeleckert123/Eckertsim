// Cockpit por carro (conteudo, nao engine): cada carro declara o seu painel em
// conteudo/carros/<id>/cockpit.h. A engine (engine/src/painel.cpp) so desenha:
// primitivas (caixa, bloco, led) e os layouts genericos que o descritor pede.
// Raphael, 2026-12-28: "Cockpit de cada carro nao pode ser na engine, tem que ser em cada carro".
#pragma once
struct Cockpit {
    const char *carro;      // id do carro (o mesmo do menu/registro)
    int tipo;               // 0 volante IndyCar, 1 FT (FuelTech), 2 digital simples, 3 analogico simples
    float cor[3];           // cor de destaque do painel do carro
    bool abs, tc, hibrido;  // campos que o carro tem de verdade (Sigma tem ABS/TC; MRX/Aldee/Spyder/MC40 nao)
    int leds;               // leds de troca de marcha
    float ffb_assist;       // assistencia de direcao do carro 0..1 (E), espelho da ficha
    int piloto;             // 0 boneco generico fixo (esconder no cockpit; falta modelo), 1 bracos animados (manga/ante/punho/luva), 2 sem boneco
};
