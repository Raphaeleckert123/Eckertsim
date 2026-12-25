#include "video.h"
#include <algorithm>
#include <cstring>
#include <mfapi.h>
#include <mfidl.h>
#include <mfreadwrite.h>
static Com<IMFMediaType> tipo(const GUID &maior, const GUID &sub) { Com<IMFMediaType> t; exige(MFCreateMediaType(t.novo()), "video"); t->SetGUID(MF_MT_MAJOR_TYPE, maior); t->SetGUID(MF_MT_SUBTYPE, sub); return t; }
Video::Video(const std::string &arq, int w, int h, int fps, int kbps) : l_(w & ~1), a_(h & ~1), fps_(fps) {
    exige(MFStartup(MF_VERSION), "Media Foundation"); Com<IMFAttributes> at; exige(MFCreateAttributes(at.novo(), 2), "video"); at->SetUINT32(MF_READWRITE_ENABLE_HARDWARE_TRANSFORMS, TRUE); at->SetUINT32(MF_SINK_WRITER_DISABLE_THROTTLING, TRUE); std::wstring n(arq.begin(), arq.end()); exige(MFCreateSinkWriterFromURL(n.c_str(), nullptr, at, &w_), "arquivo de video");
    auto quadro = [&](IMFMediaType *t) { MFSetAttributeSize(t, MF_MT_FRAME_SIZE, l_, a_); MFSetAttributeRatio(t, MF_MT_FRAME_RATE, fps, 1); MFSetAttributeRatio(t, MF_MT_PIXEL_ASPECT_RATIO, 1, 1); t->SetUINT32(MF_MT_INTERLACE_MODE, MFVideoInterlace_Progressive); };
    auto s = tipo(MFMediaType_Video, MFVideoFormat_H264); quadro(s); s->SetUINT32(MF_MT_AVG_BITRATE, kbps * 1000); s->SetUINT32(MF_MT_MPEG2_PROFILE, 100); exige(w_->AddStream(s, &v_), "faixa de video"); auto e = tipo(MFMediaType_Video, MFVideoFormat_RGB32); quadro(e); e->SetUINT32(MF_MT_DEFAULT_STRIDE, l_ * 4); exige(w_->SetInputMediaType(v_, e, nullptr), "entrada de video");
    auto som = [&](const GUID &g, int bloco, int taxa) { auto t = tipo(MFMediaType_Audio, g); t->SetUINT32(MF_MT_AUDIO_NUM_CHANNELS, 2); t->SetUINT32(MF_MT_AUDIO_SAMPLES_PER_SECOND, 48000); t->SetUINT32(MF_MT_AUDIO_BITS_PER_SAMPLE, 16); t->SetUINT32(MF_MT_AUDIO_AVG_BYTES_PER_SECOND, taxa); t->SetUINT32(MF_MT_AUDIO_BLOCK_ALIGNMENT, bloco); return t; };
    exige(w_->AddStream(som(MFAudioFormat_AAC, 1, 24000), &s_), "faixa de som"); exige(w_->SetInputMediaType(s_, som(MFAudioFormat_PCM, 4, 192000), nullptr), "entrada de som"); exige(w_->BeginWriting(), "gravacao");
}
void Video::manda(DWORD f, const void *d, size_t n, LONGLONG t, LONGLONG dur) { Com<IMFMediaBuffer> b; exige(MFCreateMemoryBuffer((DWORD)n, b.novo()), "video"); BYTE *p; exige(b->Lock(&p, nullptr, nullptr), "video"); std::memcpy(p, d, n); b->Unlock(); b->SetCurrentLength((DWORD)n); Com<IMFSample> s; exige(MFCreateSample(s.novo()), "video"); s->AddBuffer(b); s->SetSampleTime(t); s->SetSampleDuration(dur); exige(w_->WriteSample(f, s), "quadro de video"); }
void Video::quadro(const Imagem &i, const std::vector<float> &som) {
    if (i.w < l_ || i.h < a_) throw std::runtime_error("a janela mudou de tamanho na gravacao"); px_.resize((size_t)l_ * a_ * 4); for (int y = 0; y < a_; y++) { const uint8_t *o = &i.px[(size_t)y * i.w * 4]; uint8_t *d = &px_[(size_t)y * l_ * 4]; for (int x = 0; x < l_; x++, o += 4, d += 4) { d[0] = o[2]; d[1] = o[1]; d[2] = o[0]; d[3] = 255; } }
    const LONGLONG t = n_ * 10000000 / fps_; n_++; manda(v_, px_.data(), px_.size(), t, n_ * 10000000 / fps_ - t); pc_.resize(som.size()); for (size_t k = 0; k < som.size(); k++) pc_[k] = (int16_t)(std::clamp(som[k], -1.f, 1.f) * 32767); const LONGLONG a = am_ * 10000000 / 48000; am_ += som.size() / 2; manda(s_, pc_.data(), pc_.size() * 2, a, am_ * 10000000 / 48000 - a);
}
void Video::fecha() { if (!w_) return; const HRESULT h = w_->Finalize(); w_->Release(); w_ = nullptr; MFShutdown(); exige(h, "fim do video"); }
Video::~Video() { try { fecha(); } catch (const std::exception &) {} }
