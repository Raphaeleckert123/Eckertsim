// GUIA DE LEITURA -- Vec (vetores, matriz de rotacao e quaternion)
// Simula: nada; e a matematica de base. Nao conhece unidades, fisica nem convencao de tela -- quem chama decide.
// Convencao: V3 e (x, y, z) em double; M3 guarda os eixos do carro no mundo como colunas (x frente, y esquerda, z cima).
//   M3 * v leva do referencial do carro para o mundo; M3.t(v) faz o caminho inverso. Quat e (w, x, y, z).
// Entradas/saidas: dot/cross/len/unit de vetores; spin(omega, dt) gira o quaternion com omega no referencial do
//   carro (rad/s) por dt (s) e renormaliza; from(M3) converte matriz de rotacao valida em quaternion.
// Parametros: unit() de vetor quase nulo devolve +z (fallback, nao erro). Onde mexer: aqui so com muito cuidado --
//   trocar eixo ou sinal muda o jogo inteiro. Teto: M3/Quat de entrada nao sao normalizados nem validados.
#pragma once
#include <algorithm>
#include <cmath>
struct V3 {
    double x = 0, y = 0, z = 0;
    V3 operator+(V3 b) const { return {x + b.x, y + b.y, z + b.z}; }
    V3 operator-(V3 b) const { return {x - b.x, y - b.y, z - b.z}; }
    V3 operator*(double s) const { return {x * s, y * s, z * s}; }
    V3 &operator+=(V3 b) { return *this = *this + b; }
};
inline double dot(V3 a, V3 b) { return a.x * b.x + a.y * b.y + a.z * b.z; }
inline V3 cross(V3 a, V3 b) { return {a.y * b.z - a.z * b.y, a.z * b.x - a.x * b.z, a.x * b.y - a.y * b.x}; }
inline double len(V3 a) { return std::sqrt(dot(a, a)); }
inline V3 unit(V3 a) { double l = len(a); return l > 1e-12 ? a * (1 / l) : V3{0, 0, 1}; }
struct M3 {                       // colunas = eixos do carro no mundo (x frente, y esquerda, z cima)
    V3 x{1, 0, 0}, y{0, 1, 0}, z{0, 0, 1};
    V3 operator*(V3 v) const { return x * v.x + y * v.y + z * v.z; }
    V3 t(V3 v) const { return {dot(x, v), dot(y, v), dot(z, v)}; }
};
struct Quat {
    double w = 1, x = 0, y = 0, z = 0;
    Quat operator*(const Quat &b) const { Quat r; r.w = w * b.w - x * b.x - y * b.y - z * b.z; r.x = w * b.x + x * b.w + y * b.z - z * b.y; r.y = w * b.y - x * b.z + y * b.w + z * b.x; r.z = w * b.z + x * b.y - y * b.x + z * b.w; return r; }
    M3 m() const {
        return {{1 - 2 * (y * y + z * z), 2 * (x * y + w * z), 2 * (x * z - w * y)},
                {2 * (x * y - w * z), 1 - 2 * (x * x + z * z), 2 * (y * z + w * x)},
                {2 * (x * z + w * y), 2 * (y * z - w * x), 1 - 2 * (x * x + y * y)}};
    }
    void spin(V3 o, double dt) {  // o no referencial do carro
        double a = dt / 2; Quat q = *this;
        w += a * (-q.x * o.x - q.y * o.y - q.z * o.z); x += a * (q.w * o.x + q.y * o.z - q.z * o.y);
        y += a * (q.w * o.y - q.x * o.z + q.z * o.x); z += a * (q.w * o.z + q.x * o.y - q.y * o.x);
        double n = 1 / std::sqrt(w * w + x * x + y * y + z * z); w *= n; x *= n; y *= n; z *= n;
    }
    static Quat from(M3 r) {
        double t = r.x.x + r.y.y + r.z.z; Quat q;
        if (t > 0) { double s = std::sqrt(t + 1) * 2; q = {s / 4, (r.y.z - r.z.y) / s, (r.z.x - r.x.z) / s, (r.x.y - r.y.x) / s}; }
        else { double s = std::sqrt(std::max(1e-12, 1 - r.x.x - r.y.y + r.z.z)) * 2; q = {(r.x.y - r.y.x) / s, (r.z.x + r.x.z) / s, (r.y.z + r.z.y) / s, s / 4}; }
        return q;
    }
};
