// ===== telas.h -- multiplas telas (triple) e VR: matematica e config =====
// Triple screen: 3 telas com largura/altura fisicas, distancia do olho,
// angulo das laterais e moldura (bezel). Calcula FOV vertical/horizontal
// por tela e o FOV total; a renderizacao atual e uma vista larga unica com
// FOV corrigido pela geometria (sem esticar a lateral como FOV solto faz).
// Teto honesto: 3 viewports independentes (projecao por tela, sem distorcao
// nas bordas) exigem refatorar Desenho::quadro pra N vistas -- registrado
// pro Claude/validacao no Windows; a matematica por tela ja esta aqui.
// VR: par de olhos (IPD, FOV por olho, pose) e deteccao de runtime OpenXR/
// SteamVR pela presenca do loader; submissao de quadros ao compositor e a
// parte que so valida com headset no Windows -- nao afirmamos VR rodando
// sem headset. Config: telas.modo 0 unica, 1 triple, 2 VR.
#pragma once
#include <algorithm>
#include <cmath>
#include <cstdio>
#include <string>

struct TelaFisica { double largura_cm = 60, altura_cm = 34, moldura_cm = 1; };
struct Triple {
    TelaFisica tela; double distancia_cm = 70, angulo_graus = 45;  // lateral em relacao a central
    double fov_vertical() const { return 2 * std::atan(tela.altura_cm / 2 / distancia_cm) * 57.29577951308232; }
    double fov_horizontal_central() const { return 2 * std::atan(tela.largura_cm / 2 / distancia_cm) * 57.29577951308232; }
    // FOV horizontal total contando laterais anguladas e molduras.
    double fov_horizontal_total() const {
        const double meia = tela.largura_cm / 2 + tela.moldura_cm;
        const double a = angulo_graus / 57.29577951308232;
        // borda externa da lateral projetada no plano da central
        const double x = meia + (tela.largura_cm + tela.moldura_cm) * std::cos(a);
        const double z = distancia_cm - (tela.largura_cm + tela.moldura_cm) * std::sin(a);
        return 2 * std::atan2(x, std::max(10., z)) * 57.29577951308232;
    }
    // Vista larga unica: mantem o FOV vertical fisico (escala certa no
    // centro); o horizontal resultante fica aquem do triple de verdade --
    // e exatamente a distorcao que 3 viewports resolvem.
    double fov_para_vista_larga(double) const { return fov_vertical(); }
    double fov_horizontal_vista_larga(double aspecto_total) const {
        const double fv = fov_vertical() / 57.29577951308232;
        return 2 * std::atan(std::tan(fv / 2) * std::max(.5, aspecto_total)) * 57.29577951308232;
    }
    // Angulo de guinada da camera de cada tela (pra viewport por tela).
    double guinada_tela(int k) const { return (k - 1) * angulo_graus; }  // -1 esq, 0 centro, 1 dir
};
struct Vr {
    double ipd_mm = 63, fov_olho = 100; bool runtime_presente = false; std::string runtime;
    double olho_x(int olho) const { return (olho ? .5 : -.5) * ipd_mm / 1000.; }  // metros
    // Deteccao honesta: so afirma runtime se o loader existir no sistema.
    static Vr detecta() {
        Vr v;
#ifdef _WIN32
        for (const char *p : {"C:\\Windows\\System32\\openxr_loader.dll",
                              "C:\\Program Files (x86)\\Steam\\steamapps\\common\\SteamVR\\bin\\win64\\vrclient.dll"}) {
            FILE *f = std::fopen(p, "rb");
            if (f) { std::fclose(f); v.runtime_presente = true; v.runtime = p; break; }
        }
#endif
        return v;
    }
};
