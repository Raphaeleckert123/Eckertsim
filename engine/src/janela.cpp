#include "janela.h"
LRESULT CALLBACK Janela::proc(HWND h, UINT m, WPARAM w, LPARAM l) {
    auto *j = (Janela *)GetWindowLongPtrW(h, GWLP_USERDATA); if (j) { if (m == WM_CLOSE) { j->fim_ = true; return 0; } if (m == WM_MOUSEMOVE) { j->mx = (float)(short)LOWORD(l); j->my = (float)(short)HIWORD(l); } if (m == WM_LBUTTONDOWN) { j->clique = j->preso = true; SetCapture(h); } if (m == WM_LBUTTONUP) { j->preso = false; ReleaseCapture(); } if (m == WM_MOUSEWHEEL) j->roda += (short)HIWORD(w) / 120; if (m == WM_SIZE && w != SIZE_MINIMIZED && LOWORD(l) && HIWORD(l) && (LOWORD(l) != j->w || HIWORD(l) != j->h)) { j->w = LOWORD(l); j->h = HIWORD(l); j->mudou = true; }
        if (m == WM_SYSKEYDOWN && w == VK_RETURN) { j->cheia(!j->cheia_); return 0; } if (m == WM_KEYDOWN && w < 256 && !(l & (1 << 30))) j->ap_[w] = true; } return DefWindowProcW(h, m, w, l);
}
Janela::Janela(int W, int H, const wchar_t *t) : w(W), h(H) {
    SetProcessDPIAware(); WNDCLASSW c{}; c.lpfnWndProc = proc; c.hInstance = GetModuleHandleW(nullptr); c.lpszClassName = L"Eckert"; c.hCursor = LoadCursorW(nullptr, (LPCWSTR)IDC_ARROW); RegisterClassW(&c);
    const DWORD e = WS_OVERLAPPED | WS_CAPTION | WS_SYSMENU | WS_MINIMIZEBOX | WS_MAXIMIZEBOX | WS_THICKFRAME; RECT r{0, 0, W, H}; AdjustWindowRect(&r, e, FALSE); h_ = CreateWindowW(c.lpszClassName, t, e, 60, 40, r.right - r.left, r.bottom - r.top, nullptr, nullptr, c.hInstance, nullptr);
    if (!h_) throw std::runtime_error("janela"); SetWindowLongPtrW(h_, GWLP_USERDATA, (LONG_PTR)this); ShowWindow(h_, SW_SHOW);
}
Janela::~Janela() { if (h_) DestroyWindow(h_); }
bool Janela::eventos() { clique = false; roda = 0; for (bool &a : ap_) a = false; MSG m; while (PeekMessageW(&m, nullptr, 0, 0, PM_REMOVE)) { TranslateMessage(&m); DispatchMessageW(&m); } return !fim_; }
bool Janela::tecla(int k) { return std::exchange(ap_[k & 255], false); }
void Janela::titulo(const std::string &t) { SetWindowTextA(h_, t.c_str()); }
bool Janela::segura(int k) const { return falso_[k & 255] || GetForegroundWindow() == h_ && (GetAsyncKeyState(k) & 0x8000); }
void Janela::cheia(bool on) {                            // sem borda, do tamanho do monitor
    if (on == cheia_) return; cheia_ = on; const LONG e = GetWindowLongW(h_, GWL_STYLE); if (on) { antes_.length = sizeof antes_; GetWindowPlacement(h_, &antes_); MONITORINFO m{}; m.cbSize = sizeof m; GetMonitorInfoW(MonitorFromWindow(h_, MONITOR_DEFAULTTONEAREST), &m); SetWindowLongW(h_, GWL_STYLE, e & ~WS_OVERLAPPEDWINDOW); SetWindowPos(h_, HWND_TOP, m.rcMonitor.left, m.rcMonitor.top, m.rcMonitor.right - m.rcMonitor.left, m.rcMonitor.bottom - m.rcMonitor.top, SWP_FRAMECHANGED); }
    else { SetWindowLongW(h_, GWL_STYLE, e | WS_OVERLAPPEDWINDOW); SetWindowPlacement(h_, &antes_); SetWindowPos(h_, nullptr, 0, 0, 0, 0, SWP_NOMOVE | SWP_NOSIZE | SWP_NOZORDER | SWP_FRAMECHANGED); }
}
