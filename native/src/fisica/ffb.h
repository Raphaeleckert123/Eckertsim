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
// Devolve Nm na coluna, ja com o ganho do carro.
inline double ffb_textura(double zebra_vu, double superficie, double velocidade, double plat, double giro, double ganho) {
    const double v = std::clamp(velocidade / 30, 0., 1.5);
    const double sup = superficie * v * std::sin(giro * 7.3) * 1.6;          // (E) vibracao da superficie
    const double flat = plat * 900 * std::exp(-std::pow(std::remainder(giro, 6.283185307) / .24, 2)) * v;
    return ganho * (zebra_vu * .55 + sup + flat);
}
// Elasticidade da coluna: mola-amortecedor entre o torque do pneu e o volante.
// rigidez alta = comportamento antigo (quase identidade); baixar amacia o tranco.
struct ColunaElastica {
    double x = 0, v = 0;
    double passo(double alvo, double dt, double rigidez) {
        const double k = std::clamp(rigidez, 200., 20000.), c = 2 * std::sqrt(k) * .85;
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
