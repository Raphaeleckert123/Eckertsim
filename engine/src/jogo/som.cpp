#include "som.h"
#include <audioclient.h>
#include <chrono>
#include <mmdeviceapi.h>
void Som::toca() { CoInitializeEx(nullptr, COINIT_MULTITHREADED); while (vivo_) { try { saida(); } catch (const std::exception &) {} for (int i = 0; i < 20 && vivo_; i++) std::this_thread::sleep_for(std::chrono::milliseconds(50)); } CoUninitialize(); }      // saida trocada ou desligada: tenta de novo
void Som::saida() {
    Com<IMMDeviceEnumerator> e; Com<IMMDevice> d; Com<IAudioClient> c; Com<IAudioRenderClient> r; exige(CoCreateInstance(__uuidof(MMDeviceEnumerator), nullptr, CLSCTX_ALL, IID_PPV_ARGS(e.novo())), "som"); exige(e->GetDefaultAudioEndpoint(eRender, eConsole, d.novo()), "som"); exige(d->Activate(__uuidof(IAudioClient), CLSCTX_ALL, nullptr, (void **)c.novo()), "som");
    WAVEFORMATEX f{}; f.wFormatTag = 3; f.nChannels = 2; f.nSamplesPerSec = 48000; f.wBitsPerSample = 32; f.nBlockAlign = 8; f.nAvgBytesPerSec = 384000; exige(c->Initialize(AUDCLNT_SHAREMODE_SHARED, 0x88000000, 500000, 0, &f, nullptr), "som"); UINT32 tam; exige(c->GetBufferSize(&tam), "som"); exige(c->GetService(IID_PPV_ARGS(r.novo())), "som"); exige(c->Start(), "som");
    const UINT32 alvo = std::min<UINT32>(tam, 1920); float v = 0;
    while (vivo_) {
        UINT32 p; exige(c->GetCurrentPadding(&p), "som"); if (p < alvo) { const UINT32 n = alvo - p; BYTE *b; exige(r->GetBuffer(n, &b), "som"); auto *x = (float *)b; int m; F3 o, l, w; float q; { std::lock_guard<std::mutex> t(mx_); m = mic_; o = pos_; l = dir_; w = vel_; q = vol_; }
            if (q <= 0 && v < .001f) std::fill(x, x + 2 * n, 0.f); else { sim_.som(m, o, l, w, (int)n, x); ent_.mistura(x, (int)n, o, l, m == MIC_COCKPIT ? .45f : 1.f); for (UINT32 i = 0; i < n; i++) { v += (q - v) * .0012f; x[2 * i] = std::min(1.f, std::max(-1.f, x[2 * i] * v)); x[2 * i + 1] = std::min(1.f, std::max(-1.f, x[2 * i + 1] * v)); } } bipes.mistura(x, (int)n, vol_menu); r->ReleaseBuffer(n, 0); }
        std::this_thread::sleep_for(std::chrono::milliseconds(5));
    }
    c->Stop();
}
