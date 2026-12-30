// ===== suspensao.h -- geometria viva da suspensao (cambagem e convergencia) =====
// O que simula: como a cambagem e a convergencia de cada roda mudam com o curso
// da suspensao e com a rolagem do chassi, por eixo. Na curva a roda de fora
// comprime: na frente ela abre e atras ela fecha, e os dois fazem o carro virar
// um pouco menos do que o volante pede.
// Entradas: u = curso da roda (m, + compressao); rol = rolagem do chassi em
// relacao ao chao (rad, + = inclinado para a direita, como numa curva para a
// esquerda; a inclinacao da pista nao conta); lado (+1 esquerda, -1 direita);
// cam_estatica = acerto da ficha (rad). Saidas por referencia: cam_efetiva
// (rad, negativa = topo da roda para dentro) e d_conv (rad, ja como angulo da
// roda no carro, + = vira para a esquerda, pronto para somar ao estercamento).
// Parametros (GeometriaEixo, na ficha c.geo): k_camb_curso = rad de cambagem
// por metro de curso (compressao ganha cambagem negativa); k_camb_rol = fracao
// da rolagem que a geometria compensa; k_conv_curso = bump steer, rad de
// convergencia por metro de curso (frente negativa abre, tras positiva fecha).
// Nominal neutro: curso zero e rolagem zero devolvem o acerto estatico e
// d_conv zero -- calibracao intacta.
// Onde mexer: por eixo e por carro, c.geo.frente/c.geo.tras na ficha; acerto
// estatico, c.cam_f/c.cam_r e c.conv_f/c.conv_r.
// Teto/limite: cam_efetiva travada em +-0,12 rad (uns 6,9 graus); d_conv nao
// tem clamp proprio e cresce linear com o curso (que o car.cpp trava).
// Geometria de suspensao: cambagem e convergencia dinamicas pelo curso da roda e
// pela rolagem do chassi. No curso zero devolve o acerto estatico (calibracao intacta).
// Coeficientes (E), por eixo; sinal: cambagem negativa = topo da roda pra dentro, a mesma
// do menu de acerto, do termo_pneu.h e da aderencia em car.cpp. Convergencia: d_conv ja sai
// como angulo da roda no carro (+ = vira para a esquerda), pronto para somar ao estercamento.
#pragma once
#include <algorithm>
struct GeometriaEixo {
    double k_camb_curso = -.55;   // rad de cambagem por metro de curso (compressao ganha cambagem negativa) (E)
    double k_camb_rol = .62;      // fracao da rolagem compensada pela geometria (E)
    double k_conv_curso = -.06;   // bump steer: rad de convergencia por metro de curso; negativo = abre na compressao (E)
};
// Na curva a roda de fora comprime: na frente ela abre e atras ela fecha. Os dois fazem o carro
// virar um pouco menos do que o volante pede; com a traseira abrindo ele roda sozinho no oval.
struct Geometria { GeometriaEixo frente, tras{-.55, .62, .06}; };
// u: curso da roda (m, + compressao); rol: rolagem do chassi em relacao ao CHAO
// (rad, + = inclinado p/ direita, como numa curva p/ esquerda; a inclinacao da pista nao conta)
// lado: +1 esquerda, -1 direita. Devolve cambagem efetiva e delta de convergencia.
inline void geometria_roda(const GeometriaEixo &g, double u, double rol, double lado,
                           double cam_estatica, double &cam_efetiva, double &d_conv) {
    cam_efetiva = cam_estatica + g.k_camb_curso * u - lado * rol * (1 - g.k_camb_rol);
    d_conv = -g.k_conv_curso * u * lado;
    cam_efetiva = std::clamp(cam_efetiva, -.12, .12);
}
