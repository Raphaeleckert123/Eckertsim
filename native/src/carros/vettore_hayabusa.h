// GUIA DE LEITURA -- Vettore Hayabusa (ficha fisica; base: vettore_spec, troca motor/cambio/marchas)
// Simula: o Vettore com motor de moto pela ficha; herda do Vettore o que nao esta aqui (aero, mu, freio, geometria).
//   Nao simula modelo 3D nem som (etiqueta SOM_VETTORE_HAYABUSA). Sequencial integrado, sem pedal de embreagem.
// Unidades da ficha (CarSpec): massa kg, potencia W, torque Nm, giro rpm, marchas da velocidade (km/h) no corte;
//   ie/eff sao inercia do motor e eficiencia da transmissao (fracoes). Onde mexer: um parametro por vez, recalibrar.
// Teto: motor publicado pela Suzuki; geracao do carro real, massa total, corte e relacoes sao (E).
#pragma once
// Vettore Hayabusa (copia do Vettore com motor de moto, versao que anda no Gaucho — Raphael,
// 2026-12-28). Categoria pelo regulamento Gaucho Endurance 2025 (Nivelando): motor de moto
// e P3, nao P4 (P4 e 2 valvulas/cilindro).
// Publicado (Suzuki): Hayabusa 1.340 cm3, 4 cilindros, 190 cv a 9.700 rpm, 150 Nm a 7.000 rpm, cambio sequencial de 6 marchas integrado.
// Publicado (lancamento do Vettore): 600 kg, biposto fechado, motor central-traseiro, P4.
// Geracao do motor do carro real nao confirmada em fonte publica; massa com piloto/combustivel, giro de corte, relacoes e o resto sao (E).
inline CarSpec vettore_hayabusa_spec() {
    CarSpec c = vettore_spec();
    c.mass = 690; c.front = .42;                              // (E) conjunto de moto bem mais leve que o Duratec
    c.cyl = 4; c.som = SOM_VETTORE_HAYABUSA; c.power = 140e3; c.hybrid = 0;                 // 190 cv publicados
    c.torque_max = 150; c.rpm_max = 10700; c.rpm_idle = 1300; // torque publicado; corte (E)
    c.ie = .03; c.eff = .92;                                  // (E) inercia de motor de moto, transmissao por corrente
    c.down_at = .92;                                          // sequencial: reduz mantendo o giro alto (E)
    c.cambio = 0; c.marchas = 6; c.pneu_rua = 0;                              // sequencial integrado da moto, sem pedal de embreagem de carro
    const double kmh[6] = {70, 95, 120, 150, 185, 225};       // (E) marchas curtas e proximas, topo de P4 em Taruma
    for (int i = 0; i < 6; i++) c.gear[i] = c.rpm_max * 2 * 3.14159265 / 60 * c.rr / (kmh[i] / 3.6);
    c.ffb_assist = 0.15;   // assistencia de direcao (E), ajustavel; sensacao fina no volante do Raphael
    return c;
}
