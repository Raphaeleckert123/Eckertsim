// ===== ffb.h -- canais do force feedback (o que o volante sente) =====
// O que simula: as pecas do torque na coluna de direcao -- momento
// auto-alinhante do pneu (trail pneumatico que some no limite), geometria de
// direcao viva com o curso, textura (zebra, superficie, flat spot), zebra
// ranhurada, teto macio anti-clipping, elasticidade da coluna, assistencia por
// velocidade e perfis por base de volante. Nao e fisica do carro: e sensacao.
// Entradas: trail/scrub (m), caster/cam (rad), u = curso (m), rho/kappa =
// escorregamentos normalizados/fracao, velocidades (m/s), giro da roda (rad),
// rib = altura da ranhura da zebra (m), distancia percorrida (m), lado (+-1),
// ganho (adimensional), rigidez da coluna (Nm/rad), assist (0..1), dt (s).
// Saidas: trail/scrub vivos (m), caster vivo (rad), textura/zebra (Nm na
// coluna), fator de assistencia (fracao) e perfis (ganho/teto/amortecimento/
// detalhe adimensionais; -1 = personalizado, nao mexe).
// Parametros/constantes (E): trail some com rho^1,5 e com kappa; geometria anda
// centimetros por metro de curso; zebra com passo de ranhura de ~0,45 m; coluna
// com inercia de 0,02 kg.m2 (6000 Nm/rad da ~87 Hz, quase identidade).
// Nominal neutro: rho e kappa zero => trail cheio da ficha; u e cam zero =>
// geometria da ficha; assist 0 => fator 1; sem zebra/superficie/flat => textura
// so do canal de curso que o car.cpp soma.
// Onde mexer: por carro, ffb_assist/ffb_textura/ffb_coluna/ffb_mz e
// trail_*/raio_scrub/caster na ficha; carater dos canais e perfis, aqui.
// Teto/limite: trail nao passa de -12% do trail_pneu; rigidez da coluna travada
// em 200..20000 Nm/rad; amplitude da zebra travada; teto macio e tanh (nunca
// corta seco); quem aplica o teto final (7 Nm de textura) e o car.cpp.
// FFB: o que faltava na avaliacao, em funcoes puras e ganhos ajustaveis (E).
// Sensacao fina o Raphael valida no volante; aqui ficam os canais, nao o gosto.
#pragma once
#include <algorithm>
#include <cmath>
// Mz do Pacejka: momento auto-alinhante. O trail pneumatico nasce do pico da curva
// lateral e some com o escorregamento combinado (rho) e com kappa (freio/acelerador
// comendo a area de contato): o volante alivia antes do limite, como no pneu real.
inline double ffb_mz_trail(double trail_pneu, double rho, double kappa) {
    const double r = std::clamp(rho, 0., 1.6), k = std::clamp(std::fabs(kappa) / .12, 0., 1.);
    return trail_pneu * std::max(-.12, 1 - .88 * std::pow(r, 1.5)) * (1 - .45 * k);
}
// Geometria de direcao viva: scrub e caster andam com o curso da suspensao (u) e a
// cambagem dinamica (cam). Parado na ficha era o comportamento antigo.
inline double ffb_scrub_vivo(double scrub, double u, double cam) { return scrub + .020 * u + .010 * cam; }
inline double ffb_caster_vivo(double caster, double u) { return caster + .30 * u; }
inline double ffb_trail_mech_vivo(double trail, double u) { return trail * (1 + 1.5 * u); }
// Canal de textura completo: zebra (diferenca de velocidade vertical dianteira),
// grama/brita/terra vibrando com a velocidade e flat spot batendo uma vez por giro.
// giro: angulo da roda; giro_plat: o mesmo angulo contado a partir do ponto gasto.
// Devolve Nm na coluna, ja com o ganho do carro.
inline double ffb_textura(double zebra_vu, double superficie, double velocidade, double plat, double giro, double giro_plat, double ganho) {
    const double v = std::clamp(velocidade / 30, 0., 1.5);
    const double sup = superficie * v * std::sin(giro * 7) * 1.6;            // (E) vibracao da superficie; ciclos inteiros por volta da roda, senao da um tranco a cada giro
    const double flat = plat * 900 * std::exp(-std::pow(std::remainder(giro_plat, 6.283185307) / .24, 2)) * v;
    return ganho * (zebra_vu * .55 + sup + flat);
}
// Zebra viva: ranhura da zebra batendo na roda dianteira que esta nela --
// impacto por altura da ranhura (rib) e velocidade, fase pela distancia
// percorrida (passo da ranhura ~0,45 m, E), sinal pelo lado. Suavizado por
// fora (filtro no carro) e com teto macio: sem clipping nem serrilha.
inline double ffb_zebra(double rib, double velocidade, double distancia, double lado) {
    if (rib <= 0 || velocidade < 3) return 0;
    const double amp = std::clamp(rib / .006, .25, 1.6) * std::clamp(velocidade / 28, 0., 1.25);
    const double fase = distancia / .45 * 6.283185307;
    return lado * amp * (std::sin(fase) + .35 * std::sin(2 * fase + .7)) * 1.9;   // Nm na coluna (E)
}
inline double ffb_teto_macio(double x, double teto) { return teto * std::tanh(x / teto); }
// Elasticidade da coluna: mola-amortecedor entre o torque do pneu e o volante.
// rigidez em Nm/rad, sobre a inercia do volante com a base (.02 kg.m2, E): 6000 da 87 Hz e
// 3 ms de atraso, quase identidade; baixar amacia o tranco.
struct ColunaElastica {
    double x = 0, v = 0;
    double passo(double alvo, double dt, double rigidez) {
        const double k = std::clamp(rigidez, 200., 20000.) / .02, c = 2 * std::sqrt(k) * .85;
        v += ((alvo - x) * k - c * v) * dt; x += v * dt; return x;
    }
};
// Assistencia por carro: alivia com a velocidade (manobra leve, reta firme).
inline double ffb_assistencia(double assist, double velocidade) {
    return 1 - std::clamp(assist, 0., 1.) * std::clamp(1 - velocidade / 45, .25, 1.);
}
// Perfil por base: ganho, teto, amortecimento e detalhe de partida (E), ajustavel depois.
struct PerfilBase { const char *nome; double ganho, teto, amort, detalhe; };
inline const PerfilBase *perfis_base(int &n) {
    static const PerfilBase P[] = {
        {"Personalizado", -1, -1, -1, -1},
        {"Logitech (engrenagem)", .85, .55, .25, .7},
        {"Thrustmaster (correia)", .75, .70, .18, .9},
        {"Fanatec (direct drive)", .55, .85, .10, 1.1},
        {"Moza/Simagic (direct drive)", .50, .90, .08, 1.2},
    };
    n = 5; return P;
}
