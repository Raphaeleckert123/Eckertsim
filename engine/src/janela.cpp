#include "janela.h"
LRESULT CALLBACK Janela::proc(HWND h, UINT m, WPARAM w, LPARAM l) {
    auto *j = (Janela *)GetWindowLongPtrW(h, GWLP_USERDATA); if (j) { if (m == WM_CLOSE) { j->fim_ = true; return 0; } if (m == WM_KEYDOWN && w < 256 && !(l & (1 << 30))) j->ap_[w] = true; } return DefWindowProcW(h, m, w, l);
}
Janela::Janela(int W, int H, const wchar_t *t) : w(W), h(H) {
    SetProcessDPIAware(); WNDCLASSW c{}; c.lpfnWndProc = proc; c.hInstance = GetModuleHandleW(nullptr); c.lpszClassName = L"Eckert"; c.hCursor = LoadCursorW(nullptr, (LPCWSTR)IDC_ARROW); RegisterClassW(&c);
    const DWORD e = WS_OVERLAPPED | WS_CAPTION | WS_SYSMENU | WS_MINIMIZEBOX; RECT r{0, 0, W, H}; AdjustWindowRect(&r, e, FALSE); h_ = CreateWindowW(c.lpszClassName, t, e, 60, 40, r.right - r.left, r.bottom - r.top, nullptr, nullptr, c.hInstance, nullptr);
    if (!h_) throw std::runtime_error("janela"); SetWindowLongPtrW(h_, GWLP_USERDATA, (LONG_PTR)this); ShowWindow(h_, SW_SHOW);
}
Janela::~Janela() { if (h_) DestroyWindow(h_); }
bool Janela::eventos() { MSG m; while (PeekMessageW(&m, nullptr, 0, 0, PM_REMOVE)) { TranslateMessage(&m); DispatchMessageW(&m); } return !fim_; }
bool Janela::tecla(int k) { return std::exchange(ap_[k & 255], false); }
void Janela::titulo(const std::string &t) { SetWindowTextA(h_, t.c_str()); }
