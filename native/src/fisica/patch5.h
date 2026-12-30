// ===== patch5.h -- area de contato em 5 pontos e recuperacao da traseira =====
// O que simula: o patch do pneu como cruz de 5 pontos (centro, interno, externo,
// frente, tras), cada um com carga, pressao local, temperatura e superficie
// proprias, somando forca e momento vertical (Mz). Junto, a queda pos-pico mais
// suave da traseira e a recuperacao progressiva ao contraestercar/aliviar.
// Entradas: D = mu*fz total (N); fz (N); sx/sy normalizados pelo pico;
// d_sx/d_sy = variacao do escorregamento por metro de guinada; pr = pressao
// relativa; carga = fz/fz0; cambagem (rad); lado (+1 esquerda, -1 direita);
// tb[3] = setores interno/centro/externo (C); tbom/janela/queda do composto
// (C); sup[5] = superficie por ponto (1 asfalto, menos em tinta/zebra molhada);
// meia_largura/meio_comprimento (m), para o Mz.
// Saidas: fx/fy (N), mz (Nm), fz/pressao/temperatura/aderencia por ponto e
// fator = soma dos D_i sobre D (quanto a concentracao custou).
// Parametros/constantes (E): peso base 0,2 por ponto; cambagem e pressao movem
// o peso entre ombros e centro; tracao/freio carregam tras/frente do patch;
// sensibilidade a carga por ponto com expoente -0,06; pressao otima sobe com a
// carga igual ao contato_fator antigo.
// Nominal neutro: pressao 1, carga 1, cambagem 0, setores parelhos, superficie
// 1 e sem guinada => a soma reproduz exatamente o modelo de um ponto e Mz = 0.
// Onde mexer: concentracao/custos, nas constantes daqui; aderencia, picos e
// dimensoes do pneu, na ficha (c.mu, c.peak_*, c.larg_*/c.perfil_*).
// Teto/limite: peso por ponto minimo 0,03; fator de pressao travado em
// 0,88..1; fator de temperatura por ponto em 0,85..1,05; recuperacao da
// traseira multiplica fy no maximo por 1,10 e so enquanto a deriva cai.
// Patch de contato em 5 pontos (cruz: centro, interno, externo, frente,
// tras), conceito publico de contato multiponto reimplementado do zero.
// Cada ponto tem carga, pressao local, temperatura e superficie proprias e
// integra forca e momento (Mz). No nominal (pressao 1, carga 1, cambagem 0,
// setores parelhos, superficie 1, sem guinada) a soma reproduz EXATAMENTE o
// modelo de um ponto: fx/fy = D*pacejka_k*sx/sy e Mz = 0. Fora do nominal a
// concentracao de carga custa aderencia (sensibilidade a carga por ponto),
// setor cozido rende menos que a media, e zebra/tinta sob meio pneu so
// derruba os pontos que estao nela. Valores (E).
#pragma once
#include <algorithm>
#include <cmath>
#include "fisica/pacejka.h"

struct Patch5 {
    double fx = 0, fy = 0, mz = 0;          // forca total e momento vertical (Nm)
    double fz_ponto[5] = {}, pressao[5] = {}, temp[5] = {}, aderencia[5] = {};
    double fator = 1;                        // soma dos D_i / D (1 no nominal)
};

// D: mu*fz total ja com os fatores globais (sem contato_fator nem liso, que
// agora vivem por ponto). sx/sy normalizados pelo pico. d_sx/d_sy: variacao
// do escorregamento por metro de guinada (ponto fora do centro escorrega
// diferente). tb[3]: setores interno/centro/externo. sup[5]: superficie por
// ponto (1 = asfalto; <1 tinta/zebra molhada). lado: +1 esquerda, -1 direita.
// meia_largura/meio_comprimento em metros, para o Mz.
inline Patch5 patch5(double D, double fz, const Pacejka &pj, double sx, double sy,
                     double d_sx, double d_sy, double pr, double carga, double cambagem,
                     double lado, const double tb[3], double tb_media, double t_bom,
                     double janela, double queda, const double sup[5],
                     double meia_largura, double meio_comprimento) {
    // posicoes normalizadas (x ao longo, y na largura; +y = esquerda do carro)
    static const double PX[5] = {0, 0, 0, .8, -.8};
    static const double PY[5] = {0, -.8, .8, 0, 0};
    const double pr_otima = 1 + .08 * std::clamp(carga - 1, -1., 1.5);   // (E) igual ao contato_fator antigo
    auto f_temp = [&](double t) {
        const double fora = std::max(0., std::fabs(t - t_bom) - janela) / queda;
        return 1 - std::min(.30, .22 * fora * fora);
    };
    (void)tb_media;
    Patch5 r;
    double w[5], soma_w = 0;
    for (int i = 0; i < 5; i++) {
        const double interno = -lado * PY[i];                 // +0,8 no ombro interno
        double wi = .2;
        wi += -.055 * cambagem * interno / .8 * 10;           // cambagem negativa carrega o interno (E): -3 graus => +2,9 pp
        wi += .10 * (pr - 1) * (1 - PY[i] * PY[i] - .64);     // cheio abaula o centro, murcho apoia nos ombros (E)
        wi += (i == 4 ? 1 : i == 3 ? -1 : 0) * .012 * std::tanh(sx);  // tracao carrega a tras do patch, freio a frente (E)
        w[i] = std::max(.03, wi); soma_w += w[i];
    }
    const double ft_media = f_temp(tb[1]);
    double soma_D = 0;
    for (int i = 0; i < 5; i++) {
        w[i] /= soma_w;
        const double t = PY[i] == 0 ? tb[1] : (-lado * PY[i] > 0 ? tb[0] : tb[2]);
        const double p_local = pr * w[i] / .2;                // pressao local relativa
        const double f_pr = 1 - .55 * (pr - pr_otima) * (pr - pr_otima)   // global, como antes
                          - .10 * (p_local - pr) * (p_local - pr);        // concentracao local (E)
        const double f_carga = std::pow(w[i] / .2, -.06);     // sensibilidade a carga por ponto (E)
        const double f_t = std::clamp(f_temp(t) / ft_media, .85, 1.05);
        const double Di = D * w[i] * std::clamp(f_pr, .88, 1.) * f_carga * f_t * sup[i];
        const double syi = sy + d_sy * PX[i] * meio_comprimento;   // guinada: frente/tras do patch derivam diferente
        const double sxi = sx - d_sx * PY[i] * meia_largura;       // guinada: ombros rodam a velocidades diferentes
        const double k = Di * pacejka_k(pj, sxi, syi);
        const double fx = k * sxi, fy = k * syi;
        r.fx += fx; r.fy += fy;
        r.mz += PX[i] * meio_comprimento * fy - PY[i] * meia_largura * fx;
        r.fz_ponto[i] = fz * w[i]; r.pressao[i] = p_local; r.temp[i] = t;
        r.aderencia[i] = Di / std::max(D * w[i], 1e-9);
        soma_D += Di;
    }
    r.fator = D > 0 ? soma_D / D : 1;
    return r;
}

// Recuperacao de traseirada progressiva: alem do pico a curva lateral
// traseira cai mais devagar (pico intacto, limite nominal igual) e, ao
// contraestercar/aliviar (angulo de deriva caindo), a aderencia volta em
// rampa em vez de morder de uma vez -- menos "iRacing", sem virar arcade.
inline double traseira_sy_suave(double sy) {
    const double a = std::fabs(sy);
    return a <= 1 ? sy : std::copysign(1 + (a - 1) * .82, sy);   // (E) queda pos-pico 18% mais suave
}
struct RecuperaTraseira {
    double prev = 0, estado = 0;
    void reinicia() { prev = estado = 0; }
    // Devolve multiplicador de fy (>=1, teto 1,10) enquanto recupera.
    double passo(double tan_a, double rho, double dt) {
        const double a = std::fabs(tan_a), caindo = prev - a;
        if (rho > 1.05 && caindo > 0) estado = std::min(1., estado + dt * 2.2 * std::min(1., caindo / dt / .5));   // deriva caindo a 0,5/s ou mais = contraesterco firme
        else if (rho < .9) estado = std::max(0., estado - dt * 3);
        else estado = std::max(0., estado - dt * .8);
        prev = a;
        return 1 + .10 * estado * std::clamp((rho - .9) / .6, 0., 1.);   // (E)
    }
};
