// Grid com carros diferentes: quantos corpos de cada modelo a cena precisa, quem e quem na pista e a cor de cada um.
#include "jogo.h"
std::vector<std::string> pinturas_do_carro(const std::string &id) { if (id.rfind("techspeed", 0)) return {id}; std::vector<std::string> v{id}; for (const char *x : {"techspeed_08", "techspeed_33", "techspeed_05", "techspeed_21", "techspeed_12", "techspeed_44", "techspeed_77", "techspeed"}) if (id != x) v.push_back(x); return v; }      // pinturas prontas do mesmo carro, para o grid nao repetir numero
int Jogo::campeonato_do_jogo() { return menu_.campeonato_ativo(); }
// Corpos que a prova mais cheia desta pista pode pedir. gente: grid ja escolhido (online), que pode ter mais carros de um tipo
std::map<std::string, int> Jogo::corpos_do_grid(int camp, int n, const std::vector<std::string> &gente) const {
    std::map<std::string, int> q; if (!camp && (int)cfg_["corrida.camp"] == camp_livre() && gente.empty()) { for (const char *id : rede::oponentes_customizados()) if (cfg_[std::string("corrida.op.") + id] > 0) q[id] = std::min(n, (int)cfg_[std::string("corrida.op.") + id]); q[ci_.id] = std::max(q[ci_.id], 1); return q; } if (!camp) return q; for (auto &id : rede::escala(camp, n, {ci_.id})) q[id]++; std::map<std::string, int> g; for (auto &id : gente) g[id]++; for (auto &x : g) q[x.first] = std::max(q[x.first], x.second); if (!gente.empty()) for (auto &id : rede::aceitos(camp)) q[id] = std::max(q[id], 2);      /* online: quem entra no meio do treino pode vir com qualquer carro do campeonato */ return q;
}
void Jogo::rivais_mistos() {
    const auto d = le_arquivo(dir_ + "/carros/ir18/pinturas/cores.json"); const Json j = Json::le((const char *)d.data(), (const char *)d.data() + d.size()); auto srgb = [](double x) { return (float)(x <= .0031308 ? x * 12.92 : 1.055 * std::pow(x, 1 / 2.4) - .055); }; int k = 0;
    for (auto &q : corpos_) {
        std::vector<Modelo *> ms; for (const std::string &id : pinturas_do_carro(q.first)) { if ((int)ms.size() >= std::max(1, q.second)) break; cena_->ajusta_carro = [&id](Glb &g) { TurismoMalha::faz(g, carro_info(id)); }; Modelo *mo = cena_->modelo(pastas::carro(dir_, carro_info(id).glb) + ".glb", false); cena_->ajusta_carro = nullptr; cena_->junta(*mo, {"wheel_FL", "wheel_FR", "wheel_RL", "wheel_RR"}); cena_->leve(*mo, {.012f, .03f, .09f}); cena_->pneus(*mo, formula_rs(id)); mo->alcance = 1; mo->fora = true; cena_->luzes(*mo, carro_info(id).luz.suporte); ms.push_back(mo); }
        for (int i = 0; i < q.second; i++, k++) {      // o primeiro de cada modelo corre com a pintura original; os outros, com uma cor da lista
            const int kp = (k * 7 + 3) % 32; const Json &b = j["base"][kp]; const float bf[3] = {(float)b[0].num(), (float)b[1].num(), (float)b[2].num()}; std::map<std::string, std::function<void(Material &)>> muda; const bool bruta = ms.size() > 1 ? i < (int)ms.size() : i % 5 == 0; Modelo *mo = ms[i % ms.size()]; F3 cor{bf[0], bf[1], bf[2]};
            if (!bruta) for (const char *x : {"paint", "paint.001", "livery"}) muda[x] = [=](Material &y) { const bool lisa = y.cor[0] < .9f || y.cor[1] < .9f || y.cor[2] < .9f; for (int c = 0; c < 3; c++) y.cor[c] = lisa ? bf[c] : bf[c] * .85f + .15f; };
            riv_.push_back(corpo(cena_->copia(*mo, muda))); tipo_riv_.push_back(q.first); tinta_.push_back({std::to_string(k < 32 ? (int)std::atoi(j["num"][k].t.c_str()) : 200 + k), {srgb(cor.x), srgb(cor.y), srgb(cor.z)}});
        }
    }
}
// Liga cada carro da pista a um corpo do seu modelo. ids: carro de cada lugar do grid; vazio: corrida de um carro so
void Jogo::escala_corpos(const std::vector<std::string> &ids, int lugar) {
    const int n = std::max((int)ids.size(), (int)riv_.size() + 1); if (tinta_.size() != riv_.size()) tinta_.assign(gente_.begin() + 1, gente_.end()); const Inscrito eu = gente_.empty() ? Inscrito{"26", {.9f, .35f, .05f}} : gente_[0]; corpo_.assign(n, -1); info_.assign(n, ci_); gente_.assign(n, Inscrito{"?", cores::FRACO}); gente_[0] = eu; std::vector<char> uso(riv_.size());
    if (ids.empty()) { for (int i = 1; i < n; i++) { corpo_[i] = i - 1; gente_[i] = tinta_[i - 1]; } return; }
    for (int volta = 0; volta < 2; volta++) for (int k = 0; k < (int)ids.size(); k++) { const int i = k == lugar ? 0 : k < lugar ? k + 1 : k; if (!i || corpo_[i] >= 0) continue; for (size_t c = 0; c < riv_.size(); c++) if (!uso[c] && (volta || tipo_riv_[c] == ids[k])) { uso[c] = 1; corpo_[i] = (int)c; info_[i] = carro_info(ids[k]); gente_[i] = tinta_[c]; break; } }      // segunda volta: se faltar corpo do modelo certo, usa outro para o carro nao ficar invisivel
}
