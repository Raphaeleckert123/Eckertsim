// Monta o grid de um campeonato: que carro ocupa cada lugar da largada. Jogo e servidor usam a mesma conta.
#pragma once
#include <functional>
#include "sala.h"
namespace rede {
// Carro como ele corre neste campeonato: lastro ate o peso minimo da classe
inline CarSpec spec_prova(int camp, const std::string &id) { const ModeloRede *m = modelo(id); CarSpec c = m ? m->faz() : CarSpec(); if (const double p = peso_prova(camp, id, c.tanque); p > c.mass) { const double k = p / c.mass; c.mass = p; c.ixx *= k; c.iyy *= k; c.izz *= k; } if (const CarroProva *p = campeonato(camp) ? carro_prova(id) : nullptr) { c.power *= p->folego[camp - 1]; c.torque_max *= p->folego[camp - 1]; } return c; }
// Volta que o piloto automatico preve para este carro nesta pista (s): so para por o grid em ordem
inline double volta_prevista(const Track &t, const CarSpec &c) { const double m = t.margem; Autopilot a; a.prepare(t, c); t.margem = m; double s = 0; if (a.plan.empty()) return 1e3; for (double v : a.plan) s += a.step / std::max(8., v); return s; }
inline std::vector<std::string> aceitos(int camp) { std::vector<std::string> r; for (auto &c : carros_prova()) if (classe_de(camp, c.id) >= 0 && modelo(c.id)) r.push_back(c.id); return r; }
// gente: carros que tem de estar no grid (o de quem joga primeiro). As classes dividem o resto por igual, comecando pela de quem joga; dentro da classe, um carro de cada vez
inline std::vector<std::string> escala(int camp, int n, const std::vector<std::string> &gente) {
    std::vector<std::string> r(gente.begin(), gente.begin() + std::min((int)gente.size(), n)); std::vector<std::vector<std::string>> por; std::vector<int> cl;
    for (auto &id : aceitos(camp)) { const int k = classe_de(camp, id); size_t j = std::find(cl.begin(), cl.end(), k) - cl.begin(); if (j == cl.size()) { cl.push_back(k); por.emplace_back(); } por[j].push_back(id); }
    if (cl.empty()) { while ((int)r.size() < n) r.push_back(gente.empty() ? "mc40" : gente[0]); return r; }
    const int meu = gente.empty() ? -1 : classe_de(camp, gente[0]); if (const auto i = std::find(cl.begin(), cl.end(), meu); i != cl.end()) std::rotate(por.begin(), por.begin() + (i - cl.begin()), por.end());
    std::vector<size_t> vez(por.size()); for (size_t k = 0; (int)r.size() < n; k = (k + 1) % por.size()) r.push_back(por[k][vez[k]++ % por[k].size()]); return r;
}
// Lugar de cada carro na largada: mais rapido na frente. lugar >= 0: quem joga (gente[0]) fica neste lugar
inline std::vector<std::string> monta_grade(int camp, const Track &t, int n, const std::vector<std::string> &gente, int lugar = -1) {
    std::vector<std::string> r = escala(camp, n, gente); std::map<std::string, double> v; for (auto &id : r) if (!v.count(id)) { const ModeloRede *m = modelo(id); v[id] = m ? volta_prevista(t, spec_prova(camp, id)) : 1e3; }
    const auto antes = [&](const std::string &a, const std::string &b) { return v[a] < v[b] - .05; }; if (lugar < 0 || gente.empty()) { std::stable_sort(r.begin(), r.end(), antes); return r; }
    std::stable_sort(r.begin() + 1, r.end(), antes); const std::string eu = r[0]; r.erase(r.begin()); r.insert(r.begin() + std::min(lugar, n - 1), eu); return r;
}
inline std::vector<Inscricao> inscreve(int camp, const std::vector<std::string> &ids) { std::vector<Inscricao> r; for (auto &id : ids) { Inscricao q; q.id = id; if (modelo(id)) q.c = spec_prova(camp, id); q.m = medida_de(id); q.classe = classe_de(camp, id); r.push_back(q); } return r; }
}
