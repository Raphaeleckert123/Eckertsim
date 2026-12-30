// Termodinamica do pneu por setor (interno/centro/externo) e camada (borracha/carcaca).
// O calor do escorregamento entra repartido pela cambagem e pela forca lateral; os
// setores conduzem entre si e para a carcaca. Com reparticao uniforme a media dos
// setores segue a equacao antiga de tb/tc (calibracao intacta). A aderencia usa so a media:
// os setores ainda nao mudam o carro, servem para mostrar como a cambagem distribui o calor.
#pragma once
#include <algorithm>
#include <cmath>
struct TermoPneu {
    double tb[3], tc[3];                    // borracha e carcaca por setor (C)
    void inicia(double t) { for (int i = 0; i < 3; i++) tb[i] = tc[i] = t; }
    double media_b() const { return (tb[0] + tb[1] + tb[2]) / 3; }
    double media_c() const { return (tc[0] + tc[1] + tc[2]) / 3; }
    // calor: W de escorregamento+flexao ja ponderados; resfria: W/C p/ ambiente; amb: C
    // reparticao[3]: fracao do calor por setor (soma 1)
    void passo(double dt, double calor, double calor_c, double resfria, double resfria_c, double amb, const double reparticao[3], double escala = 1) {
        // escala: area/massa termica do pneu pela dimensao (largura x diametro, nominal 1):
        // pneu maior guarda mais calor e demora mais para esquentar/esfriar
        const double cap_b = 5200. / 3 * escala, cap_c = 16000. / 3 * escala;             // mesmas capacidades da equacao antiga, /3
        double ntb[3], ntc[3];
        for (int i = 0; i < 3; i++) {
            const double viz = (tb[(i + 2) % 3] + tb[(i + 1) % 3]) / 2;
            ntb[i] = tb[i] + dt / cap_b * (calor * reparticao[i] - resfria / 3 * (tb[i] - amb)
                                           - 55. / 3 * (tb[i] - tc[i]) + 26. * std::sqrt(escala) * (viz - tb[i]));
            ntc[i] = tc[i] + dt / cap_c * (55. / 3 * (tb[i] - tc[i]) + calor_c * reparticao[i] - resfria_c / 3 * (tc[i] - amb));
        }
        for (int i = 0; i < 3; i++) { tb[i] = std::clamp(ntb[i], 0., 260.); tc[i] = std::clamp(ntc[i], 0., 260.); }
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
