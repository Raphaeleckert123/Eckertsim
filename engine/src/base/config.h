// Ajustes do jogador: lista plana de nome e valor. Os nomes sao os do jogo antigo, para aproveitar o volante ja calibrado.
#pragma once
#include <fstream>
#include "glb.h"
class Config {
public:
    Config(const std::string &arquivo, const std::string &antigo); double &operator[](const std::string &k) { return n_[k]; } double operator[](const std::string &k) const { const auto i = n_.find(k); return i == n_.end() ? 0 : i->second; } bool ha(const std::string &k) const { return n_.count(k) > 0; } std::string &texto(const std::string &k) { return t_[k]; } void apaga(const std::string &inicio); void grava() const; bool guarda = true;
private:
    void junta(const Json &j, const std::string &nome); std::string arq_; std::map<std::string, double> n_; std::map<std::string, std::string> t_;
};
