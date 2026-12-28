// Geometria de suspensao: cambagem e convergencia dinamicas pelo curso da roda e
// pela rolagem do chassi. No curso zero devolve o acerto estatico (calibracao intacta).
// Coeficientes (E), por eixo; sinal: cambagem negativa = topo da roda pra dentro.
#pragma once
#include <algorithm>
struct GeometriaEixo {
    double k_camb_curso = -.55;   // rad de cambagem por metro de curso (compressao ganha cambagem negativa) (E)
    double k_camb_rol = .62;      // fracao da rolagem compensada pela geometria (E)
    double k_conv_curso = .06;    // bump steer: rad de convergencia por metro de curso (E)
};
struct Geometria { GeometriaEixo frente, tras; };
// u: curso da roda (m, + compressao); rol: rolagem do chassi (rad, + = inclinando p/ esquerda)
// lado: +1 esquerda, -1 direita. Devolve cambagem efetiva e delta de convergencia.
inline void geometria_roda(const GeometriaEixo &g, double u, double rol, double lado,
                           double cam_estatica, double &cam_efetiva, double &d_conv) {
    cam_efetiva = cam_estatica + g.k_camb_curso * u - lado * rol * (1 - g.k_camb_rol);
    d_conv = g.k_conv_curso * u * lado;
    cam_efetiva = std::clamp(cam_efetiva, -.12, .12);
}
