// Meteorologia real na abertura da sessao (docs/clima-regiao-e-meteorologia-real.md, secao 7.5): thread de fundo busca Open-Meteo + radar RainViewer
// (sem chave) enquanto o jogador esta no menu/carregando, semeia o Clima e some. Durante a corrida, zero rede: quem evolui o tempo e a engine.
// Sem rede, sem cache ou fonte fora do ar: nenhuma espera e nenhum erro visivel, a sessao cai no clima dinamico por regime da regiao.
#pragma once
#include <memory>
#include <mutex>
#include <string>
#include "meteo.h"
class MeteoReal {
public:
    MeteoReal();
    void pede(const std::string &pista, const std::string &dir_cache);      // chama no menu/abertura; repetido e barato (cache fresco ou busca em curso = nada)
    bool pronta(const std::string &pista, meteo::Semente &out);             // semente utilizavel agora (celulas ja andadas pela idade dela)
    std::string estado();                                                   // rotulo honesto para a tela de condicoes
private:
    struct Estado { std::mutex m; std::string pista; meteo::Semente semente; bool buscando = false, tentou = false; };
    std::shared_ptr<Estado> e_;
};
