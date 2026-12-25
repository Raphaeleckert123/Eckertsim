#include "config.h"
#include <cstdlib>
Config::Config(const std::string &a, const std::string &antigo) : arq_(a) {
    static const std::pair<const char *, double> P[] = {{"range", 540}, {"ffb", 0}, {"gain", .6}, {"limit", .3}, {"damp", .15}, {"detalhe", 1}, {"invert", 0}, {"tested", 0}, {"autogear", 1}, {"vibra", .7}, {"volume", .8}, {"fov", 58}, {"vsync", 1}, {"cheia", 0}, {"corrida.carros", 16}, {"corrida.posicao", 8}, {"corrida.voltas", 5}, {"corrida.nivel", 1}, {"corrida.regra", 1}, {"corrida.chance", 1}, {"corrida.danos", 1},
        {"acerto.asa_f", 1}, {"acerto.asa_t", 1}, {"acerto.mola_f", 1}, {"acerto.mola_t", 1}, {"acerto.amort", 1}, {"acerto.marchas", 1}, {"acerto.freio", 0}, {"eletronica.abs", .8}, {"eletronica.tc", .7}, {"ajuda_pad.abs", 1}, {"ajuda_pad.tc", 1}, {"ajuda_pad.est", .8}, {"ajuda_pad.freio", 1}, {"ajuda_pad.re", 1}, {"ajuda_pad.auto", 1}, {"ajuda_vol.abs", 0}, {"ajuda_vol.tc", 0}, {"ajuda_vol.est", 0}, {"ajuda_vol.freio", 0}, {"ajuda_vol.re", 0},
        {"mics.0", 1}, {"mics.1", 1}, {"mics.2", 1}, {"mics.3", 1}, {"mics.4", 1}, {"inicio.uso.litros", 100}, {"inicio.uso.composto", 0}, {"inicio.uso.consumo", 1}, {"inicio.uso.desgaste", 1}, {"inicio.uso.agua", 0}, {"inicio.box", 1}, {"limitador", 1}}; for (auto &x : P) n_[x.first] = x.second;
    t_["inicio.pista"] = "taruma"; t_["inicio.carro"] = "mc40"; t_["inicio.tipo"] = "treino";
    for (const std::string &f : {arq_, antigo}) { if (f.empty() || !std::ifstream(f)) continue; try { const auto d = le_arquivo(f); junta(Json::le((const char *)d.data(), (const char *)d.data() + d.size()), ""); break; } catch (const std::exception &e) { std::fprintf(stderr, "ajustes: %s\n", e.what()); } }
}
void Config::junta(const Json &j, const std::string &k) { const std::string p = k.empty() ? "" : k + "."; switch (j.tipo) { case Json::NUM: n_[k] = j.n; break; case Json::TEXTO: t_[k] = j.t; break; case Json::LISTA: for (size_t i = 0; i < j.l.size(); i++) junta(j.l[i], p + std::to_string(i)); break; case Json::OBJ: for (auto &x : j.o) junta(x.second, p + x.first); break; default: break; } }
void Config::apaga(const std::string &p) { for (auto i = n_.begin(); i != n_.end();) i = i->first.rfind(p, 0) == 0 ? n_.erase(i) : std::next(i); for (auto i = t_.begin(); i != t_.end();) i = i->first.rfind(p, 0) == 0 ? t_.erase(i) : std::next(i); }
void Config::grava() const {
    if (!guarda) return; const std::string t = arq_ + ".novo"; { std::ofstream f(t, std::ios::binary); if (!f) return; f.precision(12); auto s = [&](const std::string &x) { f << '"'; for (char c : x) if (c == '"' || c == '\\') f << '\\' << c; else if ((unsigned char)c >= 32) f << c; f << '"'; }; f << '{'; bool v = false; for (auto &x : n_) { if (v) f << ",\n"; v = true; s(x.first); f << ':' << x.second; } for (auto &x : t_) { if (v) f << ",\n"; v = true; s(x.first); f << ':'; s(x.second); } f << "}\n"; if (!f) return; }
    MoveFileExA(t.c_str(), arq_.c_str(), MOVEFILE_REPLACE_EXISTING);
}
