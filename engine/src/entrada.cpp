#include "entrada.h"
#include <algorithm>
#include <xinput.h>
Entrada::Entrada(Sim &s) : sim_(s) { if (HMODULE m = LoadLibraryW(L"xinput1_4.dll")) { ler_ = (void *)GetProcAddress(m, "XInputGetState"); vib_ = (void *)GetProcAddress(m, "XInputSetState"); } }
void Entrada::le() {
    const unsigned antes = b; ha = false; b = 0; x = y = ace = fre = 0; auto zm = [](float v) { return std::fabs(v) < .08f ? 0.f : v; };
    if (ler_ && (xi_ >= 0 || conta_-- <= 0)) { conta_ = 120; XINPUT_STATE s; const int a = xi_ < 0 ? 0 : xi_, f = xi_ < 0 ? 4 : xi_ + 1; xi_ = -1; for (int i = a; i < f; i++) { s = {}; if (((DWORD(WINAPI *)(DWORD, XINPUT_STATE *))ler_)(i, &s)) continue; xi_ = i; ha = true; const auto &p = s.Gamepad; x = zm(p.sThumbLX / 32767.f); y = zm(p.sThumbLY / 32767.f); ace = p.bRightTrigger / 255.f; fre = p.bLeftTrigger / 255.f;
            static const std::pair<int, int> M[] = {{XINPUT_GAMEPAD_A, B_A}, {XINPUT_GAMEPAD_B, B_B}, {XINPUT_GAMEPAD_X, B_X}, {XINPUT_GAMEPAD_Y, B_Y}, {XINPUT_GAMEPAD_LEFT_SHOULDER, B_LB}, {XINPUT_GAMEPAD_RIGHT_SHOULDER, B_RB}, {XINPUT_GAMEPAD_START, B_START}, {XINPUT_GAMEPAD_DPAD_UP, B_CIMA}, {XINPUT_GAMEPAD_DPAD_DOWN, B_BAIXO}, {XINPUT_GAMEPAD_DPAD_LEFT, B_ESQ}, {XINPUT_GAMEPAD_DPAD_RIGHT, B_DIR}}; for (auto &m : M) if (p.wButtons & m.first) b |= m.second; break; } }
    if (!ha) { const auto l = sim_.aparelhos(); for (size_t i = 0; i < l.size(); i++) { if (l[i].id.rfind("054C", 0) != 0) continue; const DeviceState s = sim_.aparelho((int)i); if (!s.connected) continue; ha = true; x = zm(s.axes[0]); y = zm(-s.axes[1]); fre = (s.axes[3] + 1) / 2; ace = (s.axes[4] + 1) / 2;      // Sony por DirectInput: Rx = L2, Ry = R2
            static const int M[10] = {B_X, B_A, B_B, B_Y, B_LB, B_RB, 0, 0, 0, B_START}; for (int k = 0; k < 10; k++) if (s.buttons[k]) b |= M[k]; if (s.pov >= 0) { const int d = (s.pov + 2250) / 4500 % 8; if (d == 7 || d <= 1) b |= B_CIMA; if (d >= 1 && d <= 3) b |= B_DIR; if (d >= 3 && d <= 5) b |= B_BAIXO; if (d >= 5 && d <= 7) b |= B_ESQ; } break; } }
    if (!ha) acordo_ = false; if (ha && !acordo_) { if (ace < .3f && fre < .3f) acordo_ = true; else ace = fre = 0; }      // alguns drivers entregam meio gatilho ate o primeiro toque
    novo = b & ~antes;
}
void Entrada::vibra(float g, float f) { if (xi_ < 0 || !vib_) return; XINPUT_VIBRATION v{(WORD)(std::clamp(g, 0.f, 1.f) * 65535), (WORD)(std::clamp(f, 0.f, 1.f) * 65535)}; ((DWORD(WINAPI *)(DWORD, XINPUT_VIBRATION *))vib_)(xi_, &v); }
