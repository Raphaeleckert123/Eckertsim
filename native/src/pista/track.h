// Superficie da pista: B-splines cubicas (C2), para altura e normal sem degraus no FFB.
// GUIA DE LEITURA -- Track (geometria consultavel da pista)
// Simula: a superficie como funcao: dado (x, y) ou (s, lat), devolve altura, normal, bordas, muros, pavimento e linha.
// Nao simula: desenho da pista, aderencia do pneu nem a decisao de pilotagem; agua/borracha vivem no Piso e no Clima.
// Entradas: arquivo .trk (+ .box e via de box) em load(); query(x, y, hint) em m do mundo, com hint = ultimo s conhecido;
//   at(s, lat) com s = distancia na volta (m) e lat = afastamento (m, + = interno).
// Saidas: TrackPoint (s/lat/z em m, curv em 1/m, outer/inner em m, n/dir unitarios); walls/racing em m e m/s;
//   classe 0 grama, 1 asfalto, 2 brita, 3 terra; confia() = fracao da aderencia seca com que contar aqui e a frente.
// Parametros: agua (0 seca a 1 encharcada, resumo), rug (textura do asfalto, m), margem (m que o carro ataca a zebra),
//   wall/grass/kerb0/rib/mid_t (m), kit=1 circuito misto. Onde mexer: formato e contas ficam em track.cpp.
// Teto: spline cubica suaviza o relevo fino; fora da faixa medida a altura e limitada, nao medida; hint errado busca local.
#pragma once
#include <map>
#include <memory>
#include <string>
#include <vector>
#include "piso.h"
#include "agua.h"
#include "vec.h"
struct TrackPoint {
    double s = 0, lat = 0, z = 0;  // distancia, afastamento (+ = interno), altura
    V3 n{0, 0, 1}, dir{1, 0, 0};   // normal e direcao (no plano)
    double curv = 0, outer = -8, inner = 8;
};
// Box: numeros lidos de <pista>.box. Com via, o box e outra superficie (rua); sem via, corre ao lado da pista (oval), e as posicoes sao medidas a partir de s0.
struct Box {
    std::map<std::string, double, std::less<>> v; double operator[](const char *k) const { auto i = v.find(k); return i == v.end() ? 0 : i->second; }
    std::vector<std::pair<double, double>> ent, sai; void le_entrada() { le_caminho("ent", ent); le_caminho("sai", sai); } void le_caminho(const std::string &n, std::vector<std::pair<double, double>> &w) { w.clear(); for (int k = 0; k < 24; k++) { const auto i = v.find(n + "_s" + std::to_string(k)), j = v.find(n + "_l" + std::to_string(k)); if (i == v.end() || j == v.end()) break; w.push_back({i->second, j->second}); } }      // caminho medido da entrada do box (chicane): s e lateral
    bool entrada(double s, double &y) const { return no_caminho(ent, s, y); } bool saida(double s, double &y) const { return no_caminho(sai, s, y); }      // saida: caminho medido da linha de fim do limite ate a pista
    static bool no_caminho(const std::vector<std::pair<double, double>> &w, double s, double &y) { if (w.size() < 2 || s < w.front().first || s > w.back().first) return false; size_t k = 1; while (k + 1 < w.size() && s > w[k].first) k++; const auto &a = w[k - 1], &c = w[k]; y = a.second + (c.second - a.second) * (s - a.first) / (c.first - a.first); return true; }
    bool ok() const { return !v.empty(); } double vaga(int k) const { return (*this)["vaga0"] + (*this)["passo"] * k; }
    static int garagem(int k, int n) { return n <= 20 ? 2 * k : k; }      // ate 20 carros, um por garagem; mais que isso, dois lado a lado
    double vaga_gar(int k) const { const double v = (*this)["gar_vao"]; return v * (k / 2) + v * (k % 2 ? .75 : .25); }      // metros desde o comeco do predio
};
class Track {
public:
    Box box; std::shared_ptr<Track> via; std::shared_ptr<Piso> piso; std::shared_ptr<Agua> enxurrada; std::shared_ptr<Clima> clima; void emborracha(double nivel, double ritmo); void faz_tempo(const Clima &c); void enche_relevo(); double nota_dreno(double s) const; bool na_faixa(double s, double a, double b) const; void liga_agua(int i); double seco_z(double s, double l, const TrackPoint &q) const; std::vector<float> caimento_; std::vector<uint8_t> rampa_;      /* zebras em rampa por fatia: bit 0 direita, bit 1 esquerda (.box, rampaN_) */
    void tempo(double dt); int liso(const TrackPoint &p) const;      // 1 linha pintada, 2 zebra: molhadas viram sabao
    double sente(double s, double lat, int composto) const;      // aderencia no molhado so aqui, debaixo do carro: o que o piloto sente para decidir o pneu
    double confia(double s, double lat, double v, int composto) const;      // confia: parte da aderencia seca com que um piloto conta aqui e logo a frente      // piso vivo (nulo: aderencia igual em toda a pista)
    double agua = 0;     // agua: 0 seca, 1 encharcada
    bool load(const std::string &path, std::string &err); std::string arquivo;      // arquivo: de onde veio (a escola dos pilotos fica na pasta ia ao lado)
    double length() const { return n_ * ds_; }
    double rug = 0; double rugosidade(double s, double lat) const;      // textura do asfalto (m), ondas de 0,3 a 10 m; rug = desvio padrao, em mm no arquivo .box
    // 'hint' guarda o ultimo s de cada consulta; negativo = busca global.
    TrackPoint query(double x, double y, double &hint) const;
    V3 at(double s, double lat) const;
    int n() const { return n_; }
    // Distancia da borda ate o muro e ate a grama, por lado; kit 1 = circuito misto.
    mutable double margem = 0;           // ver CarSpec::margem
    double wall_r = 0, wall_l = 1e9, grass_r = .5, grass_l = 12.7; int kit = 0; double kerb0 = 0, rib = 0, mid_t = .9;   // recuo da zebra a partir da borda; altura das ranhuras; espessura do muro entre pista e boxes
    bool has_line() const { return !line_.empty() && kit; }
    bool has_groove() const { return groove_ && !kit; }     // oval: linha de corrida medida na borracha do asfalto
    double mid(double s) const;      // muro entre pista e boxes (afastamento da face da pista; 0 = nao ha)
    double zebra_alta(double s, bool esq) const { return line_.empty() ? 0 : col(s, esq ? 7 : 6); }      // altura da zebra de cada lado (m), para o drone desenhar
    double soft(double s) const;     // 1 = barreira SAFER
    static constexpr double PNEU_FUNDO = .95; int pneus(double s) const;      // barreira de pneus: 1 = lado direito, 2 = esquerdo (so em circuito misto); fundo: da frente dos pneus ate o muro
    bool grass(double s, double lat, double outer, double inner) const; bool brita(double s, double lat) const { return classe(s, lat) == 2; } bool terra(double s, double lat) const { return classe(s, lat) == 3; } int classe(double s, double lat) const;      // mapa de pavimento: 0 grama, 1 asfalto, 2 brita, 3 terra
    void walls(double s, double &r, double &l) const;       // distancia da borda ate cada muro
    bool quina(double s) const;      // muro com degrau por perto (rua que segue reto depois da curva): o contato tem de ser medido no desenho do muro
    bool barranco() const { return !mask_.empty(); }      // atras dos pneus: barranco de terra (Taruma) ou concreto (rua)
    double no_muro(V3 p, double s, bool dir, V3 &nw, bool *pneu = nullptr) const;      // quanto o ponto passou do muro no plano do chao (0 = dentro da pista) e para que lado o muro empurra
    void racing(double s, double &lat, double &v) const;    // linha e velocidade de referencia
private:
    bool zebra_ = false; struct Salsicha { double ini, comp, lado, pos, larg, alt; }; std::vector<Salsicha> sals_; struct Placa { double x, y, c, s, a, b, alt, r2; }; std::vector<Placa> placas_;      // lombada estreita atras da zebra (.box: salsichas N, salK_ini/fim/lado/pos/larg/alt); pos = centro, da borda para fora (m)
    enum { COL = 12 };                   // linha, v, muro d/e, inicio da grama d/e, altura zebra d/e, largura zebra d/e
    double col(double s, int k) const; int volta_(long i) const { return i >= 0 && i < n_ ? (int)i : (int)((i % n_ + n_) % n_); }      // fatia dentro da volta; a divisao so quando passa da emenda
    std::vector<uint8_t> quina_; void marca_quinas();
    bool groove_ = false; int n_ = 0, m_ = 0; double ds_ = 2, o0_ = 0, do_ = 1;
    std::vector<char> mask_; std::vector<float> c_, z_, line_; std::vector<double> pl_, pz_; void prepara();     // c_: x, y, ext, int; pl_, pz_: polinomios prontos da linha e da altura
    void line(double s, double out[4], double d1[2], double d2[2]) const;
    double height(double s, double lat, double &dzs, double &dzl) const;
};
