// Medidor: tempo de placa, pontos e vertices de cada passe. So liga em --mede; no jogo normal nao grava nada.
#pragma once
#include <string>
#include "gpu.h"
class Medidor {
public:
    struct Linha { std::string nome; double ms = 0; uint64_t pontos = 0, vertices = 0, primitivas = 0; int desenhos = 0, vezes = 0; };
    static constexpr int MAX = 32; bool ligado = false; std::vector<Linha> soma; int quadros = 0;
    void liga(Gpu &g) { if (ligado) return; ligado = true; D3D12_QUERY_HEAP_DESC q{D3D12_QUERY_HEAP_TYPE_TIMESTAMP, 2 * MAX * Gpu::QUADROS, 0}; exige(g.dev->CreateQueryHeap(&q, IID_PPV_ARGS(t_.novo())), "relogio do medidor"); q = {D3D12_QUERY_HEAP_TYPE_PIPELINE_STATISTICS, MAX * Gpu::QUADROS, 0}; exige(g.dev->CreateQueryHeap(&q, IID_PPV_ARGS(e_.novo())), "contas do medidor");
        for (int i = 0; i < 2; i++) { D3D12_HEAP_PROPERTIES hp{}; hp.Type = D3D12_HEAP_TYPE_READBACK; D3D12_RESOURCE_DESC d{}; d.Dimension = D3D12_RESOURCE_DIMENSION_BUFFER; d.Width = i ? MAX * Gpu::QUADROS * sizeof(D3D12_QUERY_DATA_PIPELINE_STATISTICS) : 16 * MAX * Gpu::QUADROS; d.Height = d.DepthOrArraySize = d.MipLevels = 1; d.SampleDesc.Count = 1; d.Layout = D3D12_TEXTURE_LAYOUT_ROW_MAJOR; exige(g.dev->CreateCommittedResource(&hp, D3D12_HEAP_FLAG_NONE, &d, D3D12_RESOURCE_STATE_COPY_DEST, nullptr, IID_PPV_ARGS(b_[i].novo())), "leitura do medidor"); b_[i]->Map(0, nullptr, &p_[i]); } g.fila->GetTimestampFrequency(&fr_); }
    void comeca(int f) { if (!ligado) return; f_ = f; if (!pend_[f].empty()) { const UINT64 *t = (const UINT64 *)p_[0] + 2 * MAX * f; const auto *e = (const D3D12_QUERY_DATA_PIPELINE_STATISTICS *)p_[1] + MAX * f; for (size_t i = 0; i < pend_[f].size(); i++) { Linha *l = nullptr; for (Linha &x : soma) if (x.nome == pend_[f][i].nome) l = &x; if (!l) { soma.push_back({pend_[f][i].nome}); l = &soma.back(); } l->ms += (t[2 * i + 1] - t[2 * i]) * 1e3 / fr_; l->pontos += e[i].PSInvocations; l->vertices += e[i].VSInvocations; l->primitivas += e[i].IAPrimitives; l->desenhos += pend_[f][i].desenhos; l->vezes++; } quadros++; } pend_[f].clear(); }
    void abre(ID3D12GraphicsCommandList *l, const std::string &nome, int ch) { if (!ligado || (int)pend_[f_].size() >= MAX) return; const UINT i = MAX * f_ + (UINT)pend_[f_].size(); l->EndQuery(t_, D3D12_QUERY_TYPE_TIMESTAMP, 2 * i); l->BeginQuery(e_, D3D12_QUERY_TYPE_PIPELINE_STATISTICS, i); pend_[f_].push_back({nome}); pend_[f_].back().desenhos = -ch; aberto_ = true; }
    void fecha(ID3D12GraphicsCommandList *l, int ch) { if (!ligado || !aberto_) return; aberto_ = false; const UINT i = MAX * f_ + (UINT)pend_[f_].size() - 1; l->EndQuery(e_, D3D12_QUERY_TYPE_PIPELINE_STATISTICS, i); l->EndQuery(t_, D3D12_QUERY_TYPE_TIMESTAMP, 2 * i + 1); pend_[f_].back().desenhos += ch; }
    void resolve(ID3D12GraphicsCommandList *l) { if (!ligado || pend_[f_].empty()) return; const UINT n = (UINT)pend_[f_].size(), i = MAX * f_; l->ResolveQueryData(t_, D3D12_QUERY_TYPE_TIMESTAMP, 2 * i, 2 * n, b_[0], 16 * i); l->ResolveQueryData(e_, D3D12_QUERY_TYPE_PIPELINE_STATISTICS, i, n, b_[1], i * sizeof(D3D12_QUERY_DATA_PIPELINE_STATISTICS)); }
    void zera() { soma.clear(); quadros = 0; }
private:
    Com<ID3D12QueryHeap> t_, e_; Com<ID3D12Resource> b_[2]; void *p_[2] = {}; UINT64 fr_ = 1; int f_ = 0; bool aberto_ = false; std::vector<Linha> pend_[Gpu::QUADROS];
};
