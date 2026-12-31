#pragma once
#include <windows.h>
#include "base.h"
class Janela {
public:
    Janela(int w, int h, const wchar_t *titulo); ~Janela(); bool eventos(); HWND id() const { return h_; } bool tecla(int k); bool segura(int k) const; void aperta(int k) { ap_[k & 255] = true; } void finge(int k, bool on) { falso_[k & 255] = on; } /* teste automatico */ void cheia(bool on); void tamanho(int w, int h); float mx = 0, my = 0; bool clique = false, preso = false, mudou = false, trocou = false; /* Alt+Enter: a escolha tem de ir para os ajustes */ bool em_cheia() const { return cheia_; } int roda = 0; std::string letras; std::string cola(); void copia(const std::string &t); void titulo(const std::string &t); int w, h;
private:
    static LRESULT CALLBACK proc(HWND, UINT, WPARAM, LPARAM); HWND h_ = nullptr; WINDOWPLACEMENT antes_{}; bool cheia_ = false; wchar_t alto_ = 0; bool fim_ = false, ap_[256] = {}, falso_[256] = {};
};
