// Monta o grid de um campeonato: que carro ocupa cada lugar da largada. Jogo e servidor usam a mesma conta.
#pragma once
#include <functional>
#include "sala.h"
namespace rede {
// Carro como ele corre neste campeonato: lastro ate o peso minimo da classe
inline CarSpec spec_prova(int camp, const std::string &id) { const ModeloRede *m = modelo(id); CarSpec c = m ? m->faz() : CarSpec(); if (const double p = peso_prova(camp, id, c.tanque); p > c.mass) { const double k = p / c.mass; c.mass = p; c.ixx *= k; c.iyy *= k; c.izz *= k; } if (const CarroProva *p = campeonato(camp) ? carro_prova(id) : nullptr; p && p->folego[camp - 1] > 0) { c.power *= p->folego[camp - 1]; c.torque_max *= p->folego[camp - 1]; } return c; }
// Volta que o piloto automatico preve para este carro nesta pista (s): so para por o grid em ordem
inline double volta_prevista(const Track &t, const CarSpec &c) { const double m = t.margem; Autopilot a; a.prepare(t, c); t.margem = m; double s = 0; if (a.plan.empty()) return 1e3; for (double v : a.plan) s += a.step / std::max(8., v); return s; }
inline std::vector<std::string> aceitos(int camp) { std::vector<std::string> r; for (auto &c : carros_prova()) if (classe_de(camp, c.id) >= 0 && modelo(c.id)) r.push_back(c.id); return r; }
// gente: carros que tem de estar no grid (o de quem joga primeiro). As classes dividem o resto por igual, comecando pela de quem joga; dentro da classe, um carro de cada vez
inline std::vector<std::string> escala(int camp, int n, const std::vector<std::string> &gente) {
    std::vector<std::string> r(gente.begin(), gente.begin() + std::min((int)gente.size(), n)); std::vector<std::vector<std::string>> por; std::vector<int> cl;
    const std::vector<std::string> pool = camp == CAMP_FORMULA ? std::vector<std::string>{"techspeed", "minelli_m3", "techspeed", "minelli_m3_azul"} : aceitos(camp);      // as outras pinturas do Techspeed entram pelo desenho
    for (auto &id : pool) { const int k = classe_de(camp, id); size_t j = std::find(cl.begin(), cl.end(), k) - cl.begin(); if (j == cl.size()) { cl.push_back(k); por.emplace_back(); } por[j].push_back(id); }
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
// Pneu seco de quem nao escolheu. Formula RS: metade da frente de slick, metade de tras de radial, duas corridas na mesma pista
inline int seco_padrao(int camp, const CarSpec &c, int i, int n) { return camp == CAMP_FORMULA ? (c.pneu_rua == 2 && i >= (n + 1) / 2 ? 3 : 0) : c.pneu_rua == 1 ? 3 : 0; }
// Formula RS com a ordem por ritmo: poe quem joga na metade da categoria dele
inline void poe_na_categoria(int camp, std::vector<std::string> &g, const std::string &eu, bool radial) { if (camp != CAMP_FORMULA || g.size() < 2 || !formula_rs(eu)) return; const size_t m = (g.size() + 1) / 2, a = radial ? m : 0, b = radial ? g.size() : m; if (std::find(g.begin() + a, g.begin() + b, eu) == g.begin() + b) std::iter_swap(std::find(g.begin(), g.end(), eu), g.begin() + (radial ? m : m - 1)); }
// meu_composto/meu_lugar: pneu seco escolhido por quem joga e o lugar dele na
// grade -- e ele que define P3 (slick) ou P4 (rua) do Spyder/Vettore dele.
// Os robos de Spyder/Vettore/Aldee 118 correm de rua, na P4 da ficha.
inline std::vector<Inscricao> inscreve(int camp, const std::vector<std::string> &ids, int meu_composto = -1, int meu_lugar = -1) { std::vector<Inscricao> r; for (size_t i = 0; i < ids.size(); i++) { const std::string &id = ids[i]; Inscricao q; q.id = id; if (modelo(id)) q.c = spec_prova(camp, id); q.m = medida_de(id); q.composto = composto_do_regulamento(camp, (int)i == meu_lugar ? meu_composto : seco_padrao(camp, q.c, (int)i, (int)ids.size())); q.classe = classe_de(camp, id, q.composto); r.push_back(q); } return r; }
// Como inscreve, mas com o composto seco de cada lugar (-1 = padrao da
// ficha): e o caminho do online, onde cada pessoa escolhe o pneu que
// define a categoria do Spyder/Vettore dela.
inline std::vector<Inscricao> inscreve_compostos(int camp, const std::vector<std::string> &ids, const std::vector<int> &compostos) { std::vector<Inscricao> r; for (size_t i = 0; i < ids.size(); i++) { const std::string &id = ids[i]; Inscricao q; q.id = id; if (modelo(id)) q.c = spec_prova(camp, id); q.m = medida_de(id); const int pedido = i < compostos.size() ? compostos[i] : -1; q.composto = composto_do_regulamento(camp, pedido >= 0 ? pedido : seco_padrao(camp, q.c, (int)i, (int)ids.size())); q.classe = classe_de(camp, id, q.composto); r.push_back(q); } return r; }
// Oponentes customizados (Raphael, 2026-12-29): o usuario diz quantos de
// cada modelo entram; o grid mistura em rodizio (sem bloco de um modelo so),
// corta o que passa e completa com o carro dele se faltar. eu entra no lugar.
inline const std::vector<const char *> &oponentes_customizados() { static const std::vector<const char *> M = {"mc40", "mrx", "sigma", "sigma_v8", "aldee_spyder", "vettore", "aldee118", "mrx_p3", "vettore_hayabusa", "mr18", "mcr", "dtr01", "ajr", "gt40_p2", "tubarao9", "minelli_m3", "techspeed", "t14_onix", "mbr_onix", "tnbr_onix", "ir18_road"}; return M; }
inline std::vector<std::string> grade_customizada(int n, const std::string &eu, int lugar, const std::vector<std::pair<std::string, int>> &quantos) {
    std::vector<std::string> op; std::vector<int> resta; for (auto &q : quantos) resta.push_back(std::max(0, q.second));
    for (bool foi = true; foi && (int)op.size() < n - 1;) { foi = false; for (size_t i = 0; i < quantos.size() && (int)op.size() < n - 1; i++) if (resta[i] > 0) { op.push_back(quantos[i].first); resta[i]--; foi = true; } }
    while ((int)op.size() < n - 1) op.push_back(eu);
    op.insert(op.begin() + std::clamp(lugar, 0, std::max(0, n - 1)), eu); return op;
}
inline std::vector<Inscricao> inscreve_customizado(const std::vector<std::string> &ids, int meu_composto = -1, int meu_lugar = -1) { std::vector<Inscricao> r; for (size_t i = 0; i < ids.size(); i++) { const std::string &id = ids[i]; Inscricao q; q.id = id; if (const ModeloRede *m = modelo(id)) q.c = m->faz(); q.m = medida_de(id); q.composto = (int)i == meu_lugar ? meu_composto : q.c.pneu_rua == 1 ? 3 : 0; q.classe = -1; r.push_back(q); } return r; }
}
