// Grava MP4 (H.264 e AAC) com o codificador do proprio Windows.
#pragma once
#include "gpu.h"
struct IMFSinkWriter;
class Video {
public:
    Video(const std::string &arq, int w, int h, int fps, int kbps); ~Video(); void quadro(const Imagem &i, const std::vector<float> &som); void fecha();      // som: estereo, 48 kHz, do tamanho do quadro
private:
    void manda(DWORD faixa, const void *d, size_t n, LONGLONG t, LONGLONG dur); IMFSinkWriter *w_ = nullptr; int l_, a_, fps_; LONGLONG n_ = 0, am_ = 0; DWORD v_ = 0, s_ = 0; std::vector<uint8_t> px_; std::vector<int16_t> pc_;
};
