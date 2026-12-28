// Onde mora cada arquivo do jogo: uma pasta por carro e uma por pista. O que serve a todas as pistas fica em pistas/comum.
#pragma once
#include <string>
#include <sys/stat.h>
namespace pastas {
inline std::string pista(const std::string &dir, const std::string &id) { return dir + "/pistas/" + id + "/"; }
inline std::string carro(const std::string &dir, const std::string &glb) {      // sem o .glb; versao do mesmo carro mora junto: mc40_2022 na pasta mc40
    struct stat s; std::string p = dir + "/carros/" + glb; if (stat(p.c_str(), &s)) p = dir + "/carros/" + glb.substr(0, glb.rfind('_')); return p + "/" + glb;
}
}
