// ===== termo_pneu.h -- termodinamica do pneu por setor e camada =====
// O que simula: a temperatura do pneu em 3 setores (interno/centro/externo) e
// 3 camadas (superficie/interno/carcaca). O calor do escorregamento entra na
// superficie repartido pela cambagem e pela forca lateral; a flexao aquece o
// interno e a carcaca; o calor do aro/freio entra na carcaca; camadas e setores
// conduzem entre si. A pressao segue o gas interno, nao a superficie.
// Entradas do passo: dt (s); calor = W de escorregamento+flexao na superficie;
// calor_c = W de flexao+aro (55% no interno, 45% na carcaca); resfria/
// resfria_c = resfriamento para o ambiente (W/C); amb (C); reparticao[3] =
// fracao do calor por setor (soma 1); escala = dimensao do pneu (1 nominal).
// termo_reparticao recebe cambagem (rad), fy/fz (N) e lado (+1/-1).
// Estado/saidas: tb/ti/tc por setor (C); medias media_b/i/c (C); gas() =
// temperatura que manda na pressao (C); r[3] = reparticao normalizada.
// Parametros/constantes (E): capacidades por setor 5200/3, 7000/3 e 9000/3 J/C
// (superficie/interno/carcaca), escaladas pela dimensao; condutancia entre
// camadas 110/3 W/C por setor; conducao entre setores vizinhos 26 e 18 W/C;
// gas = 62% interno + 38% carcaca. Pneu maior guarda mais calor e demora mais.
// Nominal neutro: com as tres camadas na mesma temperatura, medias e pressao
// sao as de antes -- interno+carcaca somam a capacidade antiga da carcaca e a
// condutancia em serie reproduz a antiga superficie->carcaca.
// Onde mexer: capacidades/condutancias, nas constantes daqui; quanto calor o
// carro gera e a janela do composto, na ficha (c.esquenta, c.t_bom/c.janela).
// Teto/limite: temperaturas travadas em 0..260 C; pesos interno/externo da
// reparticao travados antes de normalizar (interno 0,35..2,2, externo
// 0,5..2,2), entao nenhum setor recebe tudo nem fica sem nada.
// Termodinamica do pneu por setor (interno/centro/externo) e camada
// (superficie/interno/carcaca). O calor do escorregamento entra na superficie,
// repartido pela cambagem e pela forca lateral; a flexao aquece o interno e a
// carcaca; o calor do aro/freio entra na carcaca. As camadas conduzem entre si
// e os setores conduzem entre si. A pressao segue o gas interno (interno +
// carcaca), nao a superficie: superficie quente com interno frio ainda nao
// subiu a pressao, e o cobertor quente ja sai com pressao.
// Nominal neutro: com as tres camadas na mesma temperatura, medias e pressao
// sao as de antes; a soma das capacidades interno+carcaca e a capacidade antiga
// da carcaca, e a condutancia em serie superficie->interno->carcaca reproduz a
// antiga superficie->carcaca (110 em serie com 110 = 55). Valores (E).
#pragma once
#include <algorithm>
#include <cmath>
struct TermoPneu {
    double tb[3], ti[3], tc[3];             // superficie, interno e carcaca por setor (C)
    void inicia(double t) { for (int i = 0; i < 3; i++) tb[i] = ti[i] = tc[i] = t; }
    double media_b() const { return (tb[0] + tb[1] + tb[2]) / 3; }
    double media_i() const { return (ti[0] + ti[1] + ti[2]) / 3; }
    double media_c() const { return (tc[0] + tc[1] + tc[2]) / 3; }
    double gas() const { return .62 * media_i() + .38 * media_c(); }      // temperatura do gas que manda na pressao (E)
    // calor: W de escorregamento+flexao na superficie; calor_c: W de flexao+aro
    // (entra 55% no interno, 45% na carcaca); resfria/resfria_c: W/C p/ ambiente
    // reparticao[3]: fracao do calor por setor (soma 1); escala: dimensao do pneu
    void passo(double dt, double calor, double calor_c, double resfria, double resfria_c, double amb, const double reparticao[3], double escala = 1) {
        // escala: area/massa termica do pneu pela dimensao (largura x diametro, nominal 1):
        // pneu maior guarda mais calor e demora mais para esquentar/esfriar
        const double cap_b = 5200. / 3 * escala, cap_i = 7000. / 3 * escala, cap_c = 9000. / 3 * escala;
        const double g_bi = 110. / 3 * std::sqrt(escala), g_ic = 110. / 3 * std::sqrt(escala);      // condutancia entre camadas (W/C por setor)
        double ntb[3], nti[3], ntc[3];
        for (int i = 0; i < 3; i++) {
            const double viz_b = (tb[(i + 2) % 3] + tb[(i + 1) % 3]) / 2, viz_i = (ti[(i + 2) % 3] + ti[(i + 1) % 3]) / 2;
            ntb[i] = tb[i] + dt / cap_b * (calor * reparticao[i] - resfria / 3 * (tb[i] - amb)
                                           - g_bi * (tb[i] - ti[i]) + 26. * std::sqrt(escala) * (viz_b - tb[i]));
            nti[i] = ti[i] + dt / cap_i * (g_bi * (tb[i] - ti[i]) - g_ic * (ti[i] - tc[i])
                                           + .55 * calor_c * reparticao[i] + 18. * std::sqrt(escala) * (viz_i - ti[i]));
            ntc[i] = tc[i] + dt / cap_c * (g_ic * (ti[i] - tc[i]) + .45 * calor_c * reparticao[i] - resfria_c / 3 * (tc[i] - amb));
        }
        for (int i = 0; i < 3; i++) { tb[i] = std::clamp(ntb[i], 0., 260.); ti[i] = std::clamp(nti[i], 0., 260.); tc[i] = std::clamp(ntc[i], 0., 260.); }
    }
};
// Reparticao do calor pelos setores: cambagem negativa carrega o interno; forca
// lateral carrega o externo da roda carregada. lado: +1 esquerda, -1 direita.
inline void termo_reparticao(double cambagem, double fy, double fz, double lado, double r[3]) {
    const double lat = std::clamp(std::fabs(fy) / std::max(fz, 1.), 0., 1.2);
    double interno = 1 - 14 * cambagem;                                 // cambagem negativa -> interno esquenta, dos dois lados
    double externo = 1 + (fy * lado < 0 ? .8 : 0) * lat;                // so a roda de fora apoia no ombro externo
    interno = std::clamp(interno, .35, 2.2); externo = std::clamp(externo, .5, 2.2);
    const double centro = 1.05, soma = interno + centro + externo;
    r[0] = interno / soma; r[1] = centro / soma; r[2] = externo / soma;
}
