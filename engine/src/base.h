// Matematica do desenho (float, vetor linha: p * M) e ponteiro COM.
#pragma once
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <memory>
#include <stdexcept>
#include <string>
#include <utility>
#include <vector>
struct F3 {
    float x = 0, y = 0, z = 0;
    F3 operator+(F3 b) const { return {x + b.x, y + b.y, z + b.z}; }
    F3 operator-(F3 b) const { return {x - b.x, y - b.y, z - b.z}; }
    F3 operator*(float s) const { return {x * s, y * s, z * s}; }
};
inline float dot(F3 a, F3 b) { return a.x * b.x + a.y * b.y + a.z * b.z; }
inline F3 cross(F3 a, F3 b) { return {a.y * b.z - a.z * b.y, a.z * b.x - a.x * b.z, a.x * b.y - a.y * b.x}; }
inline F3 unit(F3 a) { float l = std::sqrt(dot(a, a)); return l > 1e-9f ? a * (1 / l) : F3{0, 1, 0}; }
struct M4 {                                             // linhas: eixos x, y, z e a posicao
    float m[4][4] = {{1, 0, 0, 0}, {0, 1, 0, 0}, {0, 0, 1, 0}, {0, 0, 0, 1}};
    static M4 de(F3 x, F3 y, F3 z, F3 p) { M4 r; F3 l[4] = {x, y, z, p}; for (int i = 0; i < 4; i++) { r.m[i][0] = l[i].x; r.m[i][1] = l[i].y; r.m[i][2] = l[i].z; r.m[i][3] = i == 3; } return r; }
    static M4 move(F3 p) { return de({1, 0, 0}, {0, 1, 0}, {0, 0, 1}, p); }
    static M4 gira(F3 e, float a) {                     // em volta do eixo unitario e
        const float c = std::cos(a), s = std::sin(a); auto g = [&](F3 v) { return v * c + cross(e, v) * s + e * (dot(e, v) * (1 - c)); };
        return de(g({1, 0, 0}), g({0, 1, 0}), g({0, 0, 1}), {});
    }
    M4 operator*(const M4 &b) const { M4 r; for (int i = 0; i < 4; i++) for (int j = 0; j < 4; j++) { r.m[i][j] = 0; for (int k = 0; k < 4; k++) r.m[i][j] += m[i][k] * b.m[k][j]; } return r; }
    F3 linha(int i) const { return {m[i][0], m[i][1], m[i][2]}; }
    F3 ponto(F3 p) const { return linha(0) * p.x + linha(1) * p.y + linha(2) * p.z + linha(3); }
    static M4 olha(F3 olho, F3 alvo, F3 cima = {0, 1, 0}) {      // camera: x direita, y cima, -z a frente
        F3 b = unit(olho - alvo), r = unit(cross(cima, b)), u = cross(b, r); return de(r, u, b, olho);
    }
    M4 rigida_inv() const { M4 r; for (int i = 0; i < 3; i++) for (int j = 0; j < 3; j++) r.m[i][j] = m[j][i]; F3 p = linha(3); for (int j = 0; j < 3; j++) r.m[3][j] = -dot(p, linha(j)); return r; }
};
template <class T> class Com {                          // dono de um objeto COM
public:
    Com() = default; Com(const Com &o) : p_(o.p_) { if (p_) p_->AddRef(); } Com(Com &&o) noexcept : p_(std::exchange(o.p_, nullptr)) {}
    Com &operator=(Com o) noexcept { std::swap(p_, o.p_); return *this; } ~Com() { if (p_) p_->Release(); }
    T *operator->() const { return p_; } operator T *() const { return p_; } T **novo() { if (p_) { p_->Release(); p_ = nullptr; } return &p_; }
private:
    T *p_ = nullptr;
};
inline void exige(long hr, const char *o_que) { if (hr < 0) { char b[200]; std::snprintf(b, sizeof b, "%s (0x%08lx)", o_que, (unsigned long)hr); throw std::runtime_error(b); } }
