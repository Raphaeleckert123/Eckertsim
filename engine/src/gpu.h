// Placa de video: dispositivo Direct3D 12, fila, memoria e tabela unica de texturas (bindless).
#pragma once
#include <algorithm>
#include <d3d12.h>
#include <dxgi1_6.h>
#include <functional>
#include "base.h"
struct Imagem { int w = 0, h = 0; std::vector<uint8_t> px; };        // RGBA de 8 bits
Imagem le_imagem(const std::string &arquivo); Imagem le_imagem(const uint8_t *dados, size_t n); void grava_png(const std::string &arquivo, const Imagem &i);
struct Buffer { Com<ID3D12Resource> r; uint8_t *cpu = nullptr; D3D12_GPU_VIRTUAL_ADDRESS gpu = 0; size_t bytes = 0; };
class Gpu {
public:
    static constexpr int QUADROS = 2, TEXTURAS = 1024;
    Com<ID3D12Device> dev; Com<ID3D12CommandQueue> fila; Com<IDXGIFactory6> fabrica; Com<ID3D12DescriptorHeap> tabela, rtv, dsv; std::string nome;
    explicit Gpu(bool depura); ~Gpu();
    Buffer estatico(const void *d, size_t n); Buffer dinamico(size_t n);
    struct Nivel { int w, h, passo, linhas; std::vector<uint8_t> d; }; int sobe(const std::vector<Nivel> &n, DXGI_FORMAT f);
    int textura(const Imagem &i, bool cor);             // devolve o indice na tabela; gera os niveis menores
    int textura_grande(const std::string &arquivo, int tipo);      // 0 relevo, 1 cor, 2 folha com recorte, 3 dado em cores
    int lado(int t) const { return t >= 0 && t < (int)vivas_.size() && vivas_[t] ? (int)std::max<UINT64>(vivas_[t]->GetDesc().Width, vivas_[t]->GetDesc().Height) : 1; }      // maior lado da textura, em pontos
    uint64_t memoria() const;      // memoria de video em uso (bytes)
    Com<ID3D12Resource> alvo(int w, int h, DXGI_FORMAT f, int amostras, int camadas, D3D12_RESOURCE_FLAGS fl, D3D12_RESOURCE_STATES e, const float *limpa);
    int marco() const { return usadas_; } void solta(int m) { espera_tudo(); if ((int)vivas_.size() > m) vivas_.resize(m); usadas_ = m; }      // texturas criadas depois do marco
    int vaga() { if (usadas_ >= TEXTURAS) throw std::runtime_error("tabela de texturas cheia"); return usadas_++; }
    D3D12_CPU_DESCRIPTOR_HANDLE cpu(int i) const; D3D12_GPU_DESCRIPTOR_HANDLE gpu(int i) const;
    D3D12_CPU_DESCRIPTOR_HANDLE rtv_(int i) const; D3D12_CPU_DESCRIPTOR_HANDLE dsv_(int i) const;
    void ja(const std::function<void(ID3D12GraphicsCommandList *)> &f);      // executa e espera
    uint64_t marca(); void espera(uint64_t v); void espera_tudo() { espera(marca()); }
private:
    
    Com<ID3D12Resource> recurso(D3D12_HEAP_TYPE t, const D3D12_RESOURCE_DESC &d, D3D12_RESOURCE_STATES e, const D3D12_CLEAR_VALUE *c = nullptr);
    Com<ID3D12CommandAllocator> aloc_; Com<ID3D12GraphicsCommandList> lista_; Com<ID3D12Fence> cerca_; HANDLE evento_ = nullptr; uint64_t valor_ = 0; int usadas_ = 0; std::vector<Com<ID3D12Resource>> vivas_; UINT ps_ = 0, pr_ = 0, pd_ = 0;
};
inline D3D12_RESOURCE_BARRIER passa(ID3D12Resource *r, D3D12_RESOURCE_STATES a, D3D12_RESOURCE_STATES b) { D3D12_RESOURCE_BARRIER x{}; x.Transition = {r, D3D12_RESOURCE_BARRIER_ALL_SUBRESOURCES, a, b}; return x; }
