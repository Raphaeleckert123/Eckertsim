#pragma once
#include <windows.h>
#include "base.h"
class Janela {
public:
    Janela(int w, int h, const wchar_t *titulo); ~Janela(); bool eventos(); HWND id() const { return h_; } bool tecla(int k); void titulo(const std::string &t); int w, h;
private:
    static LRESULT CALLBACK proc(HWND, UINT, WPARAM, LPARAM); HWND h_ = nullptr; bool fim_ = false, ap_[256] = {};
};
