// Saida de som do Windows (WASAPI): uma linha propria pede amostras a simulacao, do ponto onde esta a camera.
#pragma once
#include "entorno.h"
class Som {
public:
    Som(Sim &s, Entorno &e) : sim_(s), ent_(e), fio_(&Som::toca, this) {} ~Som() { vivo_ = false; fio_.join(); }
    void ouvido(int mic, F3 pos, F3 dir, F3 vel, float volume) { std::lock_guard<std::mutex> l(mx_); mic_ = mic; pos_ = pos; dir_ = dir; vel_ = vel; vol_ = volume; }
private:
    void toca(); void saida(); Sim &sim_; Entorno &ent_; std::mutex mx_; int mic_ = 0; F3 pos_, dir_{1, 0, 0}, vel_; float vol_ = 0; std::atomic<bool> vivo_{true}; std::thread fio_;
};
