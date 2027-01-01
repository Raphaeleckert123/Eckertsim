// Cena: modelos na placa e onde cada um esta. O desenho so conhece a Cena; o jogo so mexe nos nos.
#pragma once
#include <array>
#include <map>
#include "glb.h"
#include "placas.h"
struct Material { float cor[4]; float metal, aspero, verniz, corte; float brilho[3]; int tex; int tipo, normal; float sobra[2]; };      // igual ao Mat do shader
struct Malha { uint32_t ini, n; int32_t base; int mat; F3 mi, ma; };      // faixa de indices, material e caixa
struct Suporte { float y = 0, z = 0, passo = .25f, pe = 0, pex = 0, recuo = 0, ponta = 0, vao = 0; static constexpr float RAIO = .082f; bool ha() const { return y > 0; } float x(int k) const { return (k - 1.5f) * passo + (k < 2 ? -vao : vao); } };      // farois no bico, no eixo do modelo: altura e z das lentes, distancia entre elas, onde as hastes pousam (altura, x, recuo) meia largura da travessa (0: so ate os farois) e quanto cada par se afasta do meio; ficam abaixo da linha do capo para nao tapar a pista de dentro do carro
enum class Passe { OPACO, RECORTE, MISTURA };
class Modelo {
public:
    std::vector<NoGlb> nos; bool dianteiro = false, aberto = false; float curso[9] = {};      /* roda descoberta: os bracos do proprio modelo seguem o curso (ligado, 4 cursos, z e x dos cubos) */ std::vector<char> some; std::map<int, F3> pneu; std::map<int, float> disco; std::map<int, std::array<float, 16>> roda; std::map<int, float> meia;      /* tabela de desgaste e meia largura da banda, por no de roda */ bool radial = false;      /* mostra o pneu radial em vez do slick */ float dano[4] = {};      // dano: amassado visual por regiao (dano_visual.h); disco: temperatura/1000 por no de roda
    std::vector<std::vector<Malha>> malhas; M4 raiz; bool sombra = true, fora = false; bool chao = false, so_sombra = false; float alcance = 0; std::vector<std::vector<Malha>> leves[3], sombras[4];      // leves: tres niveis de detalhe; sombras: por nivel (0 e a malha inteira), os opacos de cada peca num desenho so; chao: entra no mapa da relva; so_sombra: de perto sempre inteiro
    uint32_t placa = 0; const LugarPlaca *onde = nullptr;      // numero do carro (numero.h) e onde ele vai; por cima de qualquer pintura
    float fantasma = 0;      // 0 opaco; senao o alfa do modelo inteiro (ghost no pit), por desenho e nao pelo material, que e compartilhado
    std::vector<int> lanterna[4]; int suporte[3] = {-1, -1, -1}; F3 freio{}, farol{}; std::vector<int> chuva[3]; F3 luzc{}; void acende(bool freia, bool noite, bool rack, bool farol, bool pisca = false);      // chuva: luz de chuva apagada, de dia, de noite; luzc: centro dela
         // lanterna: nos por estado (apagada, lanterna, freio de dia, freio de noite); suporte: ferragem, lentes apagadas, acesas; freio: centro da luz do lado direito
    std::vector<M4> mundo() const { std::vector<M4> r; mundo(r); return r; } void mundo(std::vector<M4> &r) const; int no(const std::string &n) const { for (size_t i = 0; i < nos.size(); i++) if (nos[i].nome == n) return (int)i; return -1; }
};
struct Planta { float troca[2] = {70, 260}, raio = 0, alto = 0, longe = 1e9f; std::vector<Malha> nivel[3]; std::vector<M4> lugar; };      // arvores: mesma malha em muitos lugares
struct Reducao { float erro, giro, pontos; };      // erro (m), desvio da normal (rad) e da pintura (pontos da imagem)
class Cena {
public:
    explicit Cena(Gpu &g) : gpu(g) {}
    std::function<void(Glb &)> ajusta_carro;      // muda a malha lida antes de ir para a placa: roda de 15" e capacete dos Turismos
    Modelo *modelo(const std::string &arquivo, bool pista, const std::map<std::string, int> &troca = {}, const std::map<std::string, int> &medidas = {}); void arvores(const std::string &modelos, const std::string &lugares, const std::string &texturas); int textura(const std::string &a, bool cor) { return gpu.textura(le_imagem(a), cor); }
    bool arvores_reais(const std::string &pasta, const std::string &lugares);      // falso se a pasta nao tem todas
    Modelo *copia(const Modelo &m, const std::map<std::string, std::function<void(Material &)>> &muda);      // mesma malha, pintura propria
    void junta(Modelo &m, const std::vector<std::string> &moveis);      // tudo que nao se mexe vira uma peca por material
    void leve(Modelo &m, std::initializer_list<float> casas, int nv = 0);      // junta pontos vizinhos, uma casa (m) por nivel; nv: primeiro nivel a fazer
    void enxuga(Modelo &m, const Reducao &r, const std::string &guarda);      // tira pontos que nao mudam forma, brilho nem pintura; logo depois de modelo() ou junta(), antes de copiar; guarda: onde fica a copia pronta
    void niveis(Modelo &m, std::initializer_list<Reducao> rs, const std::string &guarda);      // niveis de longe pelo erro da superficie, cada um a partir do anterior
    std::vector<std::vector<Malha>> menor(const std::string &g, const std::vector<std::vector<Malha>> &de, const Reducao &r, bool troca);
    void pneus(Modelo &m, bool com_radial);      // marca a borracha das rodas para o desgaste e, na Formula RS, junta o pneu radial, em todos os niveis; depois de reduzir a malha e antes de copiar
    void luzes(Modelo &m, const Suporte &s);      // depois de reduzir a malha e antes de copiar
    void fecha();                                       // manda tudo para a placa
    Gpu &gpu; int digitos = -1; std::vector<std::unique_ptr<Modelo>> modelos; std::vector<Planta> plantas; std::vector<Material> mats; std::vector<std::string> nomes; std::vector<Passe> passe; Buffer vert, ind, mat; uint32_t nv = 0, ni = 0;
    Malha poe(const Parte &p, int mat); void fatia(const Parte &p, int mat, float lado, std::vector<Malha> &saida);      // fatia: a mesma malha em pedacos de terreno, para so desenhar os que aparecem
private:
    std::vector<Parte> solta(const Modelo &m, const std::vector<int> &nos, const std::vector<M4> &w); std::vector<Vertice> v_; std::vector<uint32_t> i_; void sombras();
};
