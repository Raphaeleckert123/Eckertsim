// Desenho: sombras em 4 faixas, cena em HDR com 4 amostras, vidro e passagem final.
#pragma once
#include "cena.h"
#include "janela.h"
#include "luz.h"
#include "medida.h"
#include "tela2d.h"
struct Camera { M4 m; float fov = 60; };               // m: olho no mundo; fov vertical em graus
struct Texturas { uint32_t asf, asf_n, pista, remendo, grama, grama_n, solo, terra; };
struct Grafico { float escala = 1; int sombra = 2048; float grama = 1; int espelho = 2; int msaa = 4, aniso = 8; bool taa = false; double meta = 10.3, detalhe = 1; bool operator==(const Grafico &) const = default; };      // escala: lado da cena sobre o da janela; espelho: um quadro a cada tantos; meta: tempo de placa a manter (0: detalhe fixo)
class Desenho {
public:
    Desenho(Gpu &g, Janela &j, const std::string &shaders); ~Desenho() { gpu_.espera_tudo(); }
    void quadro(const Cena &c, const Camera &cam, bool vsync, const Tela2D *ui = nullptr, const Tela2D *painel = nullptr, const Camera *espelho = nullptr); void refaz(); void ajusta(const Grafico &g); int cena_w() const { return rw_; } Imagem foto();      // foto: a ultima imagem pronta
    Texturas tex{}; float solo[4] = {0, 0, 0, 3014}, relva[2] = {.06f, .7f};      // relva: altura da grama (m) e quanto e verde
    Ceu ceu = Ceu::da_hora(10, -30); std::vector<Lampada> lampadas; float adapta = 1;      // adapta: quanto a exposicao anda por quadro
    std::vector<M4> fumo; float nuvem = .2f, chuva = 0, molhado = 0, vchuva = 9, fase = 0; F3 dchuva{0, 1, 0}; float limpa = 0, frente[4] = {0, 0, 0, 0}, vidro[4] = {0, 0, 0, 0}, bafo[4] = {0, 0, 0, 0}, rastro[6][4] = {}, cabine[4][4] = {}; M4 vp0_; bool ha0_ = false;      // fumo: nuvens de spray e poeira; dchuva: de onde a gota vem para a camera, vchuva: a que velocidade; cabine: do mundo para o nosso carro e o tamanho do trecho que a traseira dele protege do farol de tras
    std::vector<uint8_t> piso; bool piso_novo = false; float volta = 3014;      // mapa do piso vivo (1024 x 64): borracha e bolinhas
    Medidor medidor; double ms_espera = 0; bool pre = true;      // ms_espera: processador parado ate a placa soltar o quadro; pre: grava antes so a profundidade do que esta perto
    double alvo_ms = 0, detalhe = 1, ms_gpu = 0,      // alvo_ms: tempo de placa a manter mexendo no detalhe (0: detalhe fixo)
    ms_sombra = 0, ms_cpu = 0; int chamadas = 0; uint64_t triangulos = 0;
private:
    struct Quadro { M4 vp, luz[4]; float olho[4], sol[4], corsol[4], solo[4], faixas[4], tela[4]; uint32_t tx[4], tx2[4], tx3[4]; float mapa[4], relva[4], ceu_z[4], ceu_h[4], amb_c[4], amb_b[4], nf[4], farois[20][12]; M4 vp0; uint32_t refl[4]; float frente[4], vidro[4], bafo[4], rastro[6][4]; uint32_t telha[144]; float cabine[4][4]; float taa[4]; };      // taa: tremida subponto em NDC (xy), indice do historico ja acumulado (z, -1 desligado) e se o historico anterior vale (w)      // vp0, refl: camera e imagens do quadro anterior
    struct Lote { uint32_t inst, n; const Malha *p; float d = 0; const M4 *w = nullptr; float alfa = 1; };      // alfa: so o ghost do pit usa menos de 1      // d: distancia do ponto mais perto; o que esta na frente e desenhado antes e esconde o resto
    int amostras_ = 4, aniso_ = 8; static constexpr int INST = 200000, LAMINAS = 16000, DENSA = 60000, ESP_W = 768, ESP_H = 224, NPA = 6, CHAO = 2048, CB = 4096; static constexpr float MEIO = 92, PRE = 60;
    Com<ID3D12PipelineState> cano(const char *vs, const char *ps, const std::string &arq, int tipo); void agrupa(std::vector<Lote> &l); struct Chave { uint64_t a, b; uint32_t i; }; std::vector<Chave> chaves_; void lotes(const Cena &c, const M4 &vp, bool sombra, float alcance, F3 olho, std::vector<Lote> (&r)[3], float zoom = 1); void manda(const std::vector<Lote> &l, int faixa, int recorte, const Cena *c = nullptr, int passe = 0); Com<ID3D12PipelineState> fam_[3][17];
    int rw_ = 0, rh_ = 0, mapa_n_ = 2048; Grafico gr_; void mapa_sombra(); void monta_canos(); void espelho_alvos(); Gpu &gpu_; Janela &jan_; std::string dir_; Com<IDXGISwapChain3> troca_; Com<ID3D12Resource> tela_[Gpu::QUADROS], hdr_, prof_, sombra_; Com<ID3D12CommandAllocator> aloc_[Gpu::QUADROS]; Com<ID3D12GraphicsCommandList> l_; uint64_t marca_[Gpu::QUADROS] = {};
    Com<ID3D12RootSignature> raiz_; Com<ID3D12PipelineState> ui_; Buffer cui_[Gpu::QUADROS]; void alvos(); Pos pos_; Com<ID3D12PipelineState> oc_, alisa_, junta_, desce_, sobe_, mede_; void acaba(int f); M4 luz3_; F3 o3_, d3_; const Cena *c3_ = nullptr; int conta_ = 0; bool ha_esp_ = false;      // faixa longe da sombra e retrovisor nao mudam a todo quadro
    Com<ID3D12PipelineState> op_, rec_, vid_, sop_, srec_, ceu_, fim_, fumo_, taa_, meio_fumo_, comp_fumo_; int hist_ = 0; bool hist_ok_ = false, fumo_pronto_ = false; F3 olho_ant_{}, dir_ant_{}; const Cena *cena_ant_ = nullptr;      /* hist_: qual historico este quadro escreve; fumo_pronto_: spray em meia resolucao esperando a composicao */ Buffer cb_[Gpu::QUADROS], inst_[Gpu::QUADROS], leit_; Com<ID3D12QueryHeap> rel_; M4 *ip_ = nullptr; uint32_t in_ = 0; int vs_ = 0, vh_ = 0, ult_ = 0; const Cena *cena_ = nullptr;
    std::vector<std::vector<M4>> mundos_; std::vector<int> lod_; const Cena *lod_cena_ = nullptr;      // nivel de detalhe de cada modelo, com histerese
    Com<ID3D12Resource> pa_, esp_, esp4_, espz_; int vpa_ = 0, vesp_ = 0, vchao_ = 0; Com<ID3D12Resource> chao_, chaoz_; Com<ID3D12PipelineState> relva_, mapa_, pre_; Buffer ilam_; D3D12_INDEX_BUFFER_VIEW ibv_{}; Com<ID3D12PipelineState> lad_; Com<ID3D12Resource> ladr_; Buffer cladr_[Gpu::QUADROS]; float lx_[Gpu::QUADROS] = {}, lz_[Gpu::QUADROS] = {}, tx_ = 0, tz_ = 0; bool lnovo_[Gpu::QUADROS] = {}, tem_ok_ = false; std::vector<uint8_t> tem_; int fq_ = 0; bool tem_grama(float x, float z, float t) const; static constexpr int LAD = 46;      // que ladrilhos de 4 m tem grama, lido da placa
    std::string onde_; std::vector<Lote> perto_, densas_, resto_, lotes_[3]; std::vector<std::vector<float>> bolas_; std::vector<uint8_t> ve_; void bolas(const Cena &c);      // bolas_: por planta, pe e bola que cobre cada uma, em sete colunas; feito uma vez por quadro e lido em cada passe
    float cx_ = 1e9f, cz_ = 0; const Cena *do_chao_ = nullptr; void chao(const Cena &c, F3 olho); void grama(const M4 &vp, F3 olho, float zoom); Buffer cpa_[Gpu::QUADROS], cpiso_[Gpu::QUADROS]; Com<ID3D12Resource> piso_; int vpiso_ = 0, vruido_ = 0; void telhas(Quadro &q, const M4 &cam, float tx, float ty) const; double t0_ = 0; void cenario(const Cena &c, const std::vector<Lote> (&r)[3], const Camera &cam, float tx, float ty, const M4 *grama = nullptr, bool principal = false);      // principal: a vista da tela (spray em meia resolucao); retrovisor desenha o spray direto
};
