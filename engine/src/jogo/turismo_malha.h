// Ajustes de malha dos Turismos ao abrir o modelo: as tres categorias usam a mesma carroceria, feita com roda de 14".
// MBR2000 e TNBR correm com 195/50 R15 (regulamento, docs/turismo.md): aro maior, flanco mais baixo, pneu 1 cm mais largo. Capacete: centro na altura dos olhos da camera do cockpit.
#pragma once
#include <cmath>
#include <set>
#include <string>
#include "../base/glb.h"
#include "../interface/menu.h"
struct TurismoMalha {
    static bool eh(const CarroInfo &c) { return std::string(c.glb).rfind("turismo_", 0) == 0; }
    static bool roda15(const CarroInfo &c) { const std::string i = c.id; return i.rfind("mbr_", 0) == 0 || i.rfind("tnbr_", 0) == 0; }
    static std::string guarda(const CarroInfo &c) { return eh(c) && roda15(c) ? "_15" : ""; }      // copia reduzida propria: o arquivo do modelo e o mesmo da 1.4
    static void faz(Glb &g, const CarroInfo &c) {
        if (!eh(c)) return; std::set<int> feita;
        for (NoGlb &n : g.nos) {
            if (n.nome == "helmet") n.local.m[3][1] = c.olho.y - .01f;
            if (!roda15(c) || n.malha < 0 || n.nome.rfind("wheel_", 0) || n.nome.size() != 8 || !feita.insert(n.malha).second) continue;
            constexpr float R0 = .289f, R1 = .288f, A0 = .1778f, A1 = .1905f;      // raio do pneu e do assento do aro, 14" e 15"
            for (Parte &p : g.malhas[n.malha]) { const std::string &mt = g.mats[p.material].nome; if (mt.rfind("disc", 0) == 0) continue;      // disco de freio igual
                for (Vertice &v : p.v) { const float r = std::hypot(v.p.y, v.p.z); if (r < 1e-4f) continue; const float q = r <= A0 ? r * A1 / A0 : A1 + (r - A0) * (R1 - A1) / (R0 - A0); v.p.y *= q / r; v.p.z *= q / r; v.p.x *= mt.rfind("rubber", 0) == 0 ? .195f / .185f : 1.03f; } }
        }
    }
};
