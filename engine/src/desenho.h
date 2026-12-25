// Desenho: sombras em 4 faixas, cena em HDR com 4 amostras, vidro e passagem final.
#pragma once
#include "cena.h"
#include "janela.h"
#include "tela2d.h"
struct Camera { M4 m; float fov = 60; };               // m: olho no mundo; fov vertical em graus
struct Texturas { uint32_t asf, asf_n, pista, remendo, grama, grama_n, solo, terra; };
class Desenho {
public:
    Desenho(Gpu &g, Janela &j, const std::string &shaders); ~Desenho() { gpu_.espera_tudo(); }
    void quadro(const Cena &c, const Camera &cam, bool vsync, const Tela2D *ui = nullptr); void refaz(); Imagem foto();      // foto: a ultima imagem pronta
    Texturas tex{}; float solo[4] = {0, 0, 0, 3014}; double ms_gpu = 0, ms_sombra = 0; int chamadas = 0; uint64_t triangulos = 0;
private:
    struct Quadro { M4 vp, luz[4]; float olho[4], sol[4], corsol[4], solo[4], faixas[4], tela[4]; uint32_t tx[4], tx2[4]; };
    struct Lote { uint32_t inst, n; const Malha *p; }; static constexpr int MAPA = 2048, AMOSTRAS = 4, INST = 60000;
    Com<ID3D12PipelineState> cano(const char *vs, const char *ps, const std::string &arq, int tipo); void lotes(const Cena &c, const M4 &vp, bool sombra, float alcance, F3 olho, std::vector<Lote> (&r)[3]); void manda(const std::vector<Lote> &l, int faixa, int recorte);
    Gpu &gpu_; Janela &jan_; std::string dir_; Com<IDXGISwapChain3> troca_; Com<ID3D12Resource> tela_[Gpu::QUADROS], hdr_, prof_, sombra_; Com<ID3D12CommandAllocator> aloc_[Gpu::QUADROS]; Com<ID3D12GraphicsCommandList> l_; uint64_t marca_[Gpu::QUADROS] = {};
    Com<ID3D12RootSignature> raiz_; Com<ID3D12PipelineState> ui_; Buffer cui_[Gpu::QUADROS]; void alvos(); Com<ID3D12PipelineState> op_, rec_, vid_, sop_, srec_, ceu_, fim_; Buffer cb_[Gpu::QUADROS], inst_[Gpu::QUADROS], leit_; Com<ID3D12QueryHeap> rel_; M4 *ip_ = nullptr; uint32_t in_ = 0; int vs_ = 0, vh_ = 0, ult_ = 0; const Cena *cena_ = nullptr;
    std::vector<std::vector<M4>> mundos_;
};
