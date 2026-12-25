// PNG e JPG pelo leitor do proprio Windows (WIC).
#include "gpu.h"
#include <wincodec.h>
static IWICImagingFactory *fab() { static Com<IWICImagingFactory> f; if (!f) { CoInitializeEx(nullptr, COINIT_MULTITHREADED); exige(CoCreateInstance(CLSID_WICImagingFactory, nullptr, CLSCTX_INPROC_SERVER, IID_PPV_ARGS(f.novo())), "WIC"); } return f; }
static std::wstring larga(const std::string &s) { std::wstring w(MultiByteToWideChar(CP_UTF8, 0, s.c_str(), -1, nullptr, 0), 0); MultiByteToWideChar(CP_UTF8, 0, s.c_str(), -1, w.data(), (int)w.size()); return w; }
static Imagem abre(IWICBitmapDecoder *d) {
    Com<IWICBitmapFrameDecode> q; exige(d->GetFrame(0, q.novo()), "quadro da imagem"); Com<IWICFormatConverter> c; exige(fab()->CreateFormatConverter(c.novo()), "conversor");
    exige(c->Initialize(q, GUID_WICPixelFormat32bppRGBA, WICBitmapDitherTypeNone, nullptr, 0, WICBitmapPaletteTypeCustom), "formato"); UINT w, h; c->GetSize(&w, &h); Imagem i; i.w = w; i.h = h; i.px.resize((size_t)w * h * 4); exige(c->CopyPixels(nullptr, w * 4, (UINT)i.px.size(), i.px.data()), "pontos"); return i;
}
Imagem le_imagem(const std::string &a) { Com<IWICBitmapDecoder> d; exige(fab()->CreateDecoderFromFilename(larga(a).c_str(), nullptr, GENERIC_READ, WICDecodeMetadataCacheOnDemand, d.novo()), a.c_str()); return abre(d); }
Imagem le_imagem(const uint8_t *p, size_t n) { Com<IWICStream> s; exige(fab()->CreateStream(s.novo()), "fluxo"); exige(s->InitializeFromMemory((BYTE *)p, (DWORD)n), "fluxo"); Com<IWICBitmapDecoder> d; exige(fab()->CreateDecoderFromStream(s, nullptr, WICDecodeMetadataCacheOnDemand, d.novo()), "imagem no modelo"); return abre(d); }
void grava_png(const std::string &a, const Imagem &i) {
    Com<IWICStream> s; exige(fab()->CreateStream(s.novo()), "fluxo"); exige(s->InitializeFromFilename(larga(a).c_str(), GENERIC_WRITE), a.c_str()); Com<IWICBitmapEncoder> e; exige(fab()->CreateEncoder(GUID_ContainerFormatPng, nullptr, e.novo()), "png"); e->Initialize(s, WICBitmapEncoderNoCache);
    std::vector<uint8_t> b(i.px); for (size_t k = 0; k < b.size(); k += 4) { std::swap(b[k], b[k + 2]); b[k + 3] = 255; }
    Com<IWICBitmapFrameEncode> q; e->CreateNewFrame(q.novo(), nullptr); q->Initialize(nullptr); q->SetSize(i.w, i.h); WICPixelFormatGUID f = GUID_WICPixelFormat32bppBGRA; q->SetPixelFormat(&f); q->WritePixels(i.h, i.w * 4, (UINT)b.size(), b.data()); q->Commit(); exige(e->Commit(), "gravar png");
}
