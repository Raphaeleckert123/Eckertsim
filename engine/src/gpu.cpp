#include "gpu.h"
#include "comprime.h"
#include "glb.h"
#include <algorithm>
#include <cstring>
#include <cstdlib>
#include <map>
#include <d3d12sdklayers.h>
Gpu::Gpu(bool depura) {
    if (depura) { Com<ID3D12Debug> d; if (SUCCEEDED(D3D12GetDebugInterface(IID_PPV_ARGS(d.novo())))) d->EnableDebugLayer(); else std::puts("camada de depuracao do D3D12 ausente"); }
    exige(CreateDXGIFactory2(0, IID_PPV_ARGS(fabrica.novo())), "DXGI"); Com<IDXGIAdapter1> a;
    for (UINT i = 0; SUCCEEDED(fabrica->EnumAdapterByGpuPreference(i, DXGI_GPU_PREFERENCE_HIGH_PERFORMANCE, IID_PPV_ARGS(a.novo()))); i++) {
        DXGI_ADAPTER_DESC1 d; a->GetDesc1(&d); if ((d.Flags & DXGI_ADAPTER_FLAG_SOFTWARE) && !std::getenv("ECKERT_WARP")) continue;      // ECKERT_WARP: ensaio em Windows sem placa
       
        if (SUCCEEDED(D3D12CreateDevice(a, D3D_FEATURE_LEVEL_12_0, IID_PPV_ARGS(dev.novo())))) { for (const wchar_t *c = d.Description; *c; c++) nome += (char)*c; break; }
    }
    if (!dev) throw std::runtime_error("nenhuma placa com Direct3D 12");
    if (depura) { Com<ID3D12InfoQueue> q; if (SUCCEEDED(dev->QueryInterface(IID_PPV_ARGS(q.novo())))) { D3D12_MESSAGE_SEVERITY nao[] = {D3D12_MESSAGE_SEVERITY_INFO, D3D12_MESSAGE_SEVERITY_MESSAGE}; D3D12_INFO_QUEUE_FILTER f{}; f.DenyList.NumSeverities = 2; f.DenyList.pSeverityList = nao; q->PushStorageFilter(&f); std::puts("camada de depuracao do D3D12 ligada"); } }
    D3D12_COMMAND_QUEUE_DESC q{}; exige(dev->CreateCommandQueue(&q, IID_PPV_ARGS(fila.novo())), "fila");
    D3D12_DESCRIPTOR_HEAP_DESC h{D3D12_DESCRIPTOR_HEAP_TYPE_CBV_SRV_UAV, TEXTURAS, D3D12_DESCRIPTOR_HEAP_FLAG_SHADER_VISIBLE, 0}; exige(dev->CreateDescriptorHeap(&h, IID_PPV_ARGS(tabela.novo())), "tabela");
    h = {D3D12_DESCRIPTOR_HEAP_TYPE_RTV, 32, D3D12_DESCRIPTOR_HEAP_FLAG_NONE, 0}; exige(dev->CreateDescriptorHeap(&h, IID_PPV_ARGS(rtv.novo())), "rtv");
    h.Type = D3D12_DESCRIPTOR_HEAP_TYPE_DSV; exige(dev->CreateDescriptorHeap(&h, IID_PPV_ARGS(dsv.novo())), "dsv");
    ps_ = dev->GetDescriptorHandleIncrementSize(D3D12_DESCRIPTOR_HEAP_TYPE_CBV_SRV_UAV); pr_ = dev->GetDescriptorHandleIncrementSize(D3D12_DESCRIPTOR_HEAP_TYPE_RTV); pd_ = dev->GetDescriptorHandleIncrementSize(D3D12_DESCRIPTOR_HEAP_TYPE_DSV);
    exige(dev->CreateCommandAllocator(D3D12_COMMAND_LIST_TYPE_DIRECT, IID_PPV_ARGS(aloc_.novo())), "alocador");
    exige(dev->CreateCommandList(0, D3D12_COMMAND_LIST_TYPE_DIRECT, aloc_, nullptr, IID_PPV_ARGS(lista_.novo())), "lista"); lista_->Close();
    exige(dev->CreateFence(0, D3D12_FENCE_FLAG_NONE, IID_PPV_ARGS(cerca_.novo())), "cerca"); evento_ = CreateEventW(nullptr, FALSE, FALSE, nullptr);
}
// Com --depura: o que a camada do Direct3D reclamou, uma linha por tipo de aviso
static void relata(ID3D12Device *dev) {
    Com<ID3D12InfoQueue> q; if (!dev || FAILED(dev->QueryInterface(IID_PPV_ARGS(q.novo())))) return; std::map<int, std::pair<int, std::string>> r; const UINT64 n = q->GetNumStoredMessagesAllowedByRetrievalFilter(); std::vector<char> b;
    for (UINT64 i = 0; i < n; i++) { SIZE_T t = 0; if (FAILED(q->GetMessage(i, nullptr, &t)) || !t) continue; b.resize(t); auto *m = (D3D12_MESSAGE *)b.data(); if (FAILED(q->GetMessage(i, m, &t))) continue; auto &x = r[(int)m->ID]; if (!x.first++) x.second = (m->Severity == D3D12_MESSAGE_SEVERITY_WARNING ? "aviso: " : "ERRO D3D12: ") + std::string(m->pDescription).substr(0, 400); }
    std::printf("depuracao do D3D12: %d tipos de aviso\n", (int)r.size()); for (auto &x : r) std::printf("  %d x %s\n", x.second.first, x.second.second.c_str()); std::fflush(stdout);
}
Gpu::~Gpu() { if (cerca_) espera_tudo(); relata(dev); if (evento_) CloseHandle(evento_); }
D3D12_CPU_DESCRIPTOR_HANDLE Gpu::cpu(int i) const { auto h = tabela->GetCPUDescriptorHandleForHeapStart(); h.ptr += (SIZE_T)i * ps_; return h; }
D3D12_GPU_DESCRIPTOR_HANDLE Gpu::gpu(int i) const { auto h = tabela->GetGPUDescriptorHandleForHeapStart(); h.ptr += (UINT64)i * ps_; return h; }
D3D12_CPU_DESCRIPTOR_HANDLE Gpu::rtv_(int i) const { auto h = rtv->GetCPUDescriptorHandleForHeapStart(); h.ptr += (SIZE_T)i * pr_; return h; }
D3D12_CPU_DESCRIPTOR_HANDLE Gpu::dsv_(int i) const { auto h = dsv->GetCPUDescriptorHandleForHeapStart(); h.ptr += (SIZE_T)i * pd_; return h; }
uint64_t Gpu::marca() { exige(fila->Signal(cerca_, ++valor_), "sinal"); return valor_; }
void Gpu::espera(uint64_t v) { if (cerca_->GetCompletedValue() < v) { cerca_->SetEventOnCompletion(v, evento_); WaitForSingleObject(evento_, INFINITE); } }
void Gpu::ja(const std::function<void(ID3D12GraphicsCommandList *)> &f) {
    aloc_->Reset(); lista_->Reset(aloc_, nullptr); f(lista_); exige(lista_->Close(), "lista de copia"); ID3D12CommandList *l = lista_; fila->ExecuteCommandLists(1, &l); espera_tudo();
}
Com<ID3D12Resource> Gpu::recurso(D3D12_HEAP_TYPE t, const D3D12_RESOURCE_DESC &d, D3D12_RESOURCE_STATES e, const D3D12_CLEAR_VALUE *c) {
    D3D12_HEAP_PROPERTIES p{}; p.Type = t; Com<ID3D12Resource> r; exige(dev->CreateCommittedResource(&p, D3D12_HEAP_FLAG_NONE, &d, e, c, IID_PPV_ARGS(r.novo())), "memoria de video"); return r;
}
static D3D12_RESOURCE_DESC desc_buffer(size_t n) { D3D12_RESOURCE_DESC d{}; d.Dimension = D3D12_RESOURCE_DIMENSION_BUFFER; d.Width = n; d.Height = d.DepthOrArraySize = d.MipLevels = 1; d.SampleDesc.Count = 1; d.Layout = D3D12_TEXTURE_LAYOUT_ROW_MAJOR; return d; }
Buffer Gpu::dinamico(size_t n) { Buffer b; b.r = recurso(D3D12_HEAP_TYPE_UPLOAD, desc_buffer(n), D3D12_RESOURCE_STATE_GENERIC_READ); b.r->Map(0, nullptr, (void **)&b.cpu); b.gpu = b.r->GetGPUVirtualAddress(); b.bytes = n; return b; }
Buffer Gpu::estatico(const void *d, size_t n) {
    Buffer u = dinamico(n), b; std::memcpy(u.cpu, d, n); b.r = recurso(D3D12_HEAP_TYPE_DEFAULT, desc_buffer(n), D3D12_RESOURCE_STATE_COMMON); b.bytes = n;
    ja([&](ID3D12GraphicsCommandList *l) { l->CopyBufferRegion(b.r, 0, u.r, 0, n); }); b.gpu = b.r->GetGPUVirtualAddress(); return b;
}
Com<ID3D12Resource> Gpu::alvo(int w, int h, DXGI_FORMAT f, int am, int cam, D3D12_RESOURCE_FLAGS fl, D3D12_RESOURCE_STATES e, const float *limpa) {
    D3D12_RESOURCE_DESC d{}; d.Dimension = D3D12_RESOURCE_DIMENSION_TEXTURE2D; d.Width = w; d.Height = h; d.DepthOrArraySize = cam; d.MipLevels = 1; d.Format = f; d.SampleDesc.Count = am; d.Flags = fl;
    D3D12_CLEAR_VALUE c{}; c.Format = f; if (limpa) std::memcpy(c.Color, limpa, fl & D3D12_RESOURCE_FLAG_ALLOW_DEPTH_STENCIL ? 4 : 16); return recurso(D3D12_HEAP_TYPE_DEFAULT, d, e, limpa ? &c : nullptr);
}
static std::vector<Imagem> niveis(const Imagem &im, bool cor) {
    static float lin[256]; static uint8_t srgb[4096]; if (!srgb[4095]) { for (int i = 0; i < 256; i++) { float x = i / 255.f; lin[i] = x <= .04045f ? x / 12.92f : std::pow((x + .055f) / 1.055f, 2.4f); }
        for (int i = 0; i < 4096; i++) { float x = i / 4095.f; srgb[i] = (uint8_t)std::lround(255 * (x <= .0031308f ? x * 12.92f : 1.055f * std::pow(x, 1 / 2.4f) - .055f)); } }
    std::vector<Imagem> n{im}; while (n.back().w > 1 || n.back().h > 1) {
        const Imagem &a = n.back(); Imagem b; b.w = std::max(1, a.w / 2); b.h = std::max(1, a.h / 2); b.px.resize((size_t)b.w * b.h * 4);
        for (int y = 0; y < b.h; y++) for (int x = 0; x < b.w; x++) { const int x0 = std::min(2 * x, a.w - 1), x1 = std::min(2 * x + 1, a.w - 1), y0 = std::min(2 * y, a.h - 1), y1 = std::min(2 * y + 1, a.h - 1);
            const uint8_t *p[4] = {&a.px[4 * ((size_t)y0 * a.w + x0)], &a.px[4 * ((size_t)y0 * a.w + x1)], &a.px[4 * ((size_t)y1 * a.w + x0)], &a.px[4 * ((size_t)y1 * a.w + x1)]}; uint8_t *q = &b.px[4 * ((size_t)y * b.w + x)];
            for (int k = 0; k < 4; k++) q[k] = cor && k < 3 ? srgb[(int)((lin[p[0][k]] + lin[p[1][k]] + lin[p[2][k]] + lin[p[3][k]]) * .25f * 4095 + .5f)] : (uint8_t)((p[0][k] + p[1][k] + p[2][k] + p[3][k] + 2) / 4); }
        n.push_back(std::move(b));
    }
    return n;
}
int Gpu::sobe(const std::vector<Nivel> &n, DXGI_FORMAT f) {
    D3D12_RESOURCE_DESC d{}; d.Dimension = D3D12_RESOURCE_DIMENSION_TEXTURE2D; d.Width = n[0].w; d.Height = n[0].h; d.DepthOrArraySize = 1; d.MipLevels = (UINT16)n.size(); d.Format = f; d.SampleDesc.Count = 1;
    auto r = recurso(D3D12_HEAP_TYPE_DEFAULT, d, D3D12_RESOURCE_STATE_COPY_DEST); std::vector<D3D12_PLACED_SUBRESOURCE_FOOTPRINT> pe(n.size()); UINT64 total; dev->GetCopyableFootprints(&d, 0, (UINT)n.size(), 0, pe.data(), nullptr, nullptr, &total);
    Buffer u = dinamico(total); for (size_t i = 0; i < n.size(); i++) for (int y = 0; y < n[i].linhas; y++) std::memcpy(u.cpu + pe[i].Offset + (size_t)y * pe[i].Footprint.RowPitch, &n[i].d[(size_t)y * n[i].passo], n[i].passo);
    ja([&](ID3D12GraphicsCommandList *l) {
        for (UINT i = 0; i < n.size(); i++) { D3D12_TEXTURE_COPY_LOCATION a{}, b{}; a.pResource = r; a.Type = D3D12_TEXTURE_COPY_TYPE_SUBRESOURCE_INDEX; a.SubresourceIndex = i; b.pResource = u.r; b.Type = D3D12_TEXTURE_COPY_TYPE_PLACED_FOOTPRINT; b.PlacedFootprint = pe[i]; l->CopyTextureRegion(&a, 0, 0, 0, &b, nullptr); }
        auto t = passa(r, D3D12_RESOURCE_STATE_COPY_DEST, D3D12_RESOURCE_STATE_PIXEL_SHADER_RESOURCE); l->ResourceBarrier(1, &t); });
    const int v = vaga(); dev->CreateShaderResourceView(r, nullptr, cpu(v)); if ((int)vivas_.size() <= v) vivas_.resize(v + 1); vivas_[v] = r; return v;
}
int Gpu::textura(const Imagem &im, bool cor) {
    std::vector<Nivel> n; for (Imagem &i : niveis(im, cor)) n.push_back({i.w, i.h, i.w * 4, i.h, std::move(i.px)}); return sobe(n, cor ? DXGI_FORMAT_R8G8B8A8_UNORM_SRGB : DXGI_FORMAT_R8G8B8A8_UNORM);
}
// Imagem grande: comprime uma vez e guarda o resultado ao lado do arquivo.
// Folha: cada nivel menor guarda a mesma area coberta, senao a copa some de longe.
static void cobre(std::vector<Imagem> &n) {
    auto area = [](const Imagem &i, float k) { size_t c = 0; for (size_t p = 3; p < i.px.size(); p += 4) c += i.px[p] * k > 102; return (double)c / (i.px.size() / 4); }; const double alvo = area(n[0], 1);
    for (size_t l = 1; l < n.size(); l++) { float a = .25f, b = 4; for (int k = 0; k < 10; k++) { const float m = (a + b) / 2; (area(n[l], m) < alvo ? a : b) = m; } for (size_t p = 3; p < n[l].px.size(); p += 4) n[l].px[p] = (uint8_t)std::min(255.f, n[l].px[p] * b); }
}
int Gpu::textura_grande(const std::string &arq, int tipo) {
    static const char *fim[4] = {".bc5", ".bc1", ".bc3", ".bc1"}; static const Bloco bl[4] = {Bloco::RELEVO, Bloco::COR, Bloco::FOLHA, Bloco::COR}; static const DXGI_FORMAT fo[4] = {DXGI_FORMAT_BC5_UNORM, DXGI_FORMAT_BC1_UNORM_SRGB, DXGI_FORMAT_BC3_UNORM_SRGB, DXGI_FORMAT_BC1_UNORM};
    const std::string g = arq + fim[tipo]; const int tb = tipo % 2 ? 8 : 16; std::vector<Nivel> n; WIN32_FILE_ATTRIBUTE_DATA a{}, b{};
    const bool velho = !GetFileAttributesExA(arq.c_str(), GetFileExInfoStandard, &a) || !GetFileAttributesExA(g.c_str(), GetFileExInfoStandard, &b) || CompareFileTime(&a.ftLastWriteTime, &b.ftLastWriteTime) > 0;
    if (velho) { std::vector<Imagem> v = niveis(le_imagem(arq), tipo == 1 || tipo == 2); if (tipo == 2) cobre(v); for (const Imagem &i : v) n.push_back({i.w, i.h, (i.w + 3) / 4 * tb, (i.h + 3) / 4, comprime(i, bl[tipo])});
        const std::string t = g + ".novo"; FILE *f = std::fopen(t.c_str(), "wb"); if (f) { const int32_t c[3] = {n[0].w, n[0].h, (int)n.size()}; bool ok = std::fwrite(c, 12, 1, f) == 1; for (const Nivel &x : n) ok = ok && std::fwrite(x.d.data(), 1, x.d.size(), f) == x.d.size(); ok = !std::fclose(f) && ok; if (!ok || !MoveFileExA(t.c_str(), g.c_str(), MOVEFILE_REPLACE_EXISTING)) std::remove(t.c_str()); } }
    else { const auto d = le_arquivo(g); int32_t c[3]; if (d.size() < 12) throw std::runtime_error("textura guardada cortada: " + g); std::memcpy(c, d.data(), 12); size_t o = 12; if (c[0] < 1 || c[1] < 1 || c[0] > 16384 || c[1] > 16384 || c[2] < 1 || c[2] > 15) throw std::runtime_error("textura guardada invalida: " + g);
        for (int k = 0; k < c[2]; k++) { Nivel x{std::max(1, c[0] >> k), std::max(1, c[1] >> k), 0, 0, {}}; x.passo = (x.w + 3) / 4 * tb; x.linhas = (x.h + 3) / 4; const size_t t = (size_t)x.passo * x.linhas; if (o + t > d.size()) throw std::runtime_error("textura guardada cortada: " + g); x.d.assign(d.begin() + o, d.begin() + o + t); o += t; n.push_back(std::move(x)); } }
    return sobe(n, fo[tipo]);
}
uint64_t Gpu::memoria() const { Com<IDXGIAdapter3> a; DXGI_QUERY_VIDEO_MEMORY_INFO i{}; if (SUCCEEDED(fabrica->EnumAdapterByLuid(dev->GetAdapterLuid(), IID_PPV_ARGS(a.novo())))) a->QueryVideoMemoryInfo(0, DXGI_MEMORY_SEGMENT_GROUP_LOCAL, &i); return i.CurrentUsage; }
