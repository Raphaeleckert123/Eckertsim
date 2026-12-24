#define DIRECTINPUT_VERSION 0x0800
#include "wheel_input.h"
#include <windows.h>
#include <dinput.h>
#include <mmsystem.h>
#include <algorithm>
#include <chrono>
#include <cmath>
#include <cstdio>
#include <cstring>

namespace {
long long now_us() {
    using namespace std::chrono;
    return duration_cast<microseconds>(steady_clock::now().time_since_epoch()).count();
}
std::string utf8(const wchar_t *w) {
    char b[1024] = {};
    WideCharToMultiByte(CP_UTF8, 0, w, -1, b, sizeof b - 1, nullptr, nullptr);
    return b;
}
std::string hr_text(const char *what, HRESULT hr) {
    char b[160];
    std::snprintf(b, sizeof b, "%s (0x%08lx)", what, (unsigned long)hr);
    return b;
}
}  // namespace

struct WheelInput::Impl {
    struct Dev {
        IDirectInputDevice8W *dev = nullptr;
        DeviceInfo info;
        DeviceState st;
        unsigned mask = 0;
        DWORD x_actuator = DIJOFS_X;
        bool exclusive = false;
        long long retry_at = 0;
        bool voltou = false;           // readquirido depois de cair: o efeito de forca precisa ser iniciado de novo
    };
    IDirectInput8W *di = nullptr;
    HWND hwnd = nullptr;
    std::vector<Dev> devs;
    int ffb_dev = -1;
    IDirectInputEffect *fx = nullptr;

    static BOOL CALLBACK on_axis(const DIDEVICEOBJECTINSTANCEW *o, void *p) {
        auto *d = static_cast<Dev *>(p);
        const GUID *g[] = {&GUID_XAxis, &GUID_YAxis, &GUID_ZAxis, &GUID_RxAxis, &GUID_RyAxis, &GUID_RzAxis};
        for (int i = 0; i < 6; i++)
            if (IsEqualGUID(o->guidType, *g[i])) d->mask |= 1u << i;
        if (IsEqualGUID(o->guidType, GUID_Slider)) d->mask |= (d->mask & 64u) ? 128u : 64u;
        DIPROPRANGE r{};
        r.diph = {sizeof r, sizeof(DIPROPHEADER), o->dwType, DIPH_BYID};
        r.lMin = -32767; r.lMax = 32767;
        d->dev->SetProperty(DIPROP_RANGE, &r.diph);
        return DIENUM_CONTINUE;
    }
    static BOOL CALLBACK on_device(const DIDEVICEINSTANCEW *i, void *p) {
        auto *s = static_cast<Impl *>(p);
        Dev d;
        if (FAILED(s->di->CreateDevice(i->guidInstance, &d.dev, nullptr))) return DIENUM_CONTINUE;
        d.dev->SetDataFormat(&c_dfDIJoystick2);
        d.dev->SetCooperativeLevel(s->hwnd, DISCL_NONEXCLUSIVE | DISCL_BACKGROUND);
        d.dev->EnumObjects(on_axis, &d, DIDFT_AXIS);
        DIPROPDWORD dz{};
        dz.diph = {sizeof dz, sizeof(DIPROPHEADER), 0, DIPH_DEVICE};
        d.dev->SetProperty(DIPROP_DEADZONE, &dz.diph);
        DIDEVCAPS c{}; c.dwSize = sizeof c;
        d.dev->GetCapabilities(&c);
        char id[32];
        std::snprintf(id, sizeof id, "%04X:%04X", (unsigned)LOWORD(i->guidProduct.Data1), (unsigned)HIWORD(i->guidProduct.Data1));
        d.info = {utf8(i->tszProductName), id, (int)c.dwAxes, (int)c.dwButtons, (c.dwFlags & DIDC_FORCEFEEDBACK) != 0};
        s->devs.push_back(d);
        return DIENUM_CONTINUE;
    }

    void read(Dev &d) {
        DIJOYSTATE2 j{};
        HRESULT hr = d.dev->Poll();
        if (SUCCEEDED(hr)) hr = d.dev->GetDeviceState(sizeof j, &j);
        if (FAILED(hr)) {
            d.st = DeviceState{};                     // desconectado: nada de pedal preso
            if (now_us() >= d.retry_at) { if (SUCCEEDED(d.dev->Acquire())) d.voltou = true; d.retry_at = now_us() + 250000; }
            return;
        }
        const LONG v[8] = {j.lX, j.lY, j.lZ, j.lRx, j.lRy, j.lRz, j.rglSlider[0], j.rglSlider[1]};
        for (int i = 0; i < 8; i++) d.st.axes[i] = (d.mask >> i & 1) ? std::clamp(v[i] / 32767.f, -1.f, 1.f) : 0.f;
        d.st.axis_mask = d.mask;
        for (int i = 0; i < 128; i++) d.st.buttons[i] = j.rgbButtons[i] >> 7;
        d.st.pov = LOWORD(j.rgdwPOV[0]) == 0xFFFF ? -1 : (int)j.rgdwPOV[0];
        d.st.connected = true;
    }

    HRESULT send(float t) {
        DICONSTANTFORCE cf{(LONG)std::lround(std::clamp(t, -1.f, 1.f) * DI_FFNOMINALMAX)};
        DIEFFECT e{}; e.dwSize = sizeof e;
        e.cbTypeSpecificParams = sizeof cf; e.lpvTypeSpecificParams = &cf;
        return fx->SetParameters(&e, DIEP_TYPESPECIFICPARAMS);
    }
    void drop_fx() {
        if (fx) { send(0); fx->Stop(); fx->Unload(); fx->Release(); fx = nullptr; }
        if (ffb_dev >= 0) {
            auto &d = devs[ffb_dev];
            d.dev->SendForceFeedbackCommand(DISFFC_STOPALL);
            d.dev->Unacquire();
            d.dev->SetCooperativeLevel(hwnd, DISCL_NONEXCLUSIVE | DISCL_BACKGROUND);
            d.dev->Acquire(); d.exclusive = false; ffb_dev = -1;
        }
    }
};

WheelInput::WheelInput() : d_(new Impl) {}
WheelInput::~WheelInput() { close(); }

bool WheelInput::open(void *hwnd, std::string &error) {
    close();
    std::lock_guard<std::mutex> l(mx_);
    d_->hwnd = static_cast<HWND>(hwnd);
    HRESULT hr = DirectInput8Create(GetModuleHandleW(nullptr), DIRECTINPUT_VERSION, IID_IDirectInput8W, (void **)&d_->di, nullptr);
    if (FAILED(hr)) { error = hr_text("DirectInput indisponivel", hr); return false; }
    d_->di->EnumDevices(DI8DEVCLASS_GAMECTRL, Impl::on_device, d_.get(), DIEDFL_ATTACHEDONLY);
    for (auto &x : d_->devs) x.dev->Acquire();
    run_ = true;
    th_ = std::thread(&WheelInput::loop, this);
    return true;
}

void WheelInput::close() {
    stop_ffb();
    run_ = false;
    if (th_.joinable()) th_.join();
    std::lock_guard<std::mutex> l(mx_);
    for (auto &x : d_->devs) { x.dev->Unacquire(); x.dev->Release(); }
    d_->devs.clear(); { std::lock_guard<std::mutex> p(pm_); pub_.clear(); }
    if (d_->di) { d_->di->Release(); d_->di = nullptr; }
}

std::vector<DeviceInfo> WheelInput::devices() const {
    std::lock_guard<std::mutex> l(mx_);
    std::vector<DeviceInfo> r;
    for (auto &x : d_->devs) r.push_back(x.info);
    return r;
}
DeviceState WheelInput::state(int i) const {
    std::lock_guard<std::mutex> l(pm_);
    return i >= 0 && i < (int)pub_.size() ? pub_[i] : DeviceState{};
}

bool WheelInput::start_ffb(int i, std::string &error) {
    stop_ffb();
    std::lock_guard<std::mutex> l(mx_);
    if (i < 0 || i >= (int)d_->devs.size()) { error = "dispositivo inexistente"; return false; }
    auto &d = d_->devs[i];
    if (!d.info.ffb) { error = "este dispositivo nao tem force feedback"; return false; }
    if (!d_->hwnd) { error = "FFB precisa de uma janela"; return false; }
    d.dev->Unacquire();
    HRESULT hr = d.dev->SetCooperativeLevel(d_->hwnd, DISCL_EXCLUSIVE | DISCL_BACKGROUND);
    if (FAILED(hr)) { d.dev->Acquire(); error = hr_text("sem acesso exclusivo ao volante", hr); return false; }
    d_->ffb_dev = i; d.exclusive = true;
    DIPROPDWORD ac{};
    ac.diph = {sizeof ac, sizeof(DIPROPHEADER), 0, DIPH_DEVICE};
    ac.dwData = DIPROPAUTOCENTER_OFF;
    d.dev->SetProperty(DIPROP_AUTOCENTER, &ac.diph);   // opcional: nem toda base aceita
    hr = d.dev->Acquire();
    if (FAILED(hr)) { d_->drop_fx(); error = hr_text("volante em uso por outro programa", hr); return false; }
    d.dev->SendForceFeedbackCommand(DISFFC_RESET); d.dev->SendForceFeedbackCommand(DISFFC_SETACTUATORSON); d.voltou = false;      // limpa efeito preso de antes
    DWORD axis = d.x_actuator; LONG dir = 1;           // sinal vai na magnitude
    DICONSTANTFORCE cf{0};
    DIEFFECT e{}; e.dwSize = sizeof e;
    e.dwFlags = DIEFF_CARTESIAN | DIEFF_OBJECTOFFSETS;
    e.dwDuration = INFINITE; e.dwGain = DI_FFNOMINALMAX; e.dwTriggerButton = DIEB_NOTRIGGER;
    e.cAxes = 1; e.rgdwAxes = &axis; e.rglDirection = &dir;
    e.cbTypeSpecificParams = sizeof cf; e.lpvTypeSpecificParams = &cf;
    hr = d.dev->CreateEffect(GUID_ConstantForce, &e, &d_->fx, nullptr);
    if (SUCCEEDED(hr)) hr = d_->fx->Start(1, 0);
    if (FAILED(hr)) { d_->drop_fx(); error = hr_text("nao criou o efeito de forca constante", hr); return false; }
    torque_ = 0; out_ = 0; fed_us_ = 0; ffb_on_ = true;
    return true;
}
void WheelInput::stop_ffb() {
    ffb_on_ = false;
    std::lock_guard<std::mutex> l(mx_);
    d_->drop_fx(); torque_ = 0; out_ = 0;
}
void WheelInput::set_torque(float t) {
    torque_ = std::isfinite(t) ? std::clamp(t, -1.f, 1.f) : 0.f;
    fed_us_ = now_us();
}
void WheelInput::set_limit(float l) { limit_ = std::isfinite(l) ? std::clamp(l, 0.f, 1.f) : 0.f; }

void WheelInput::loop() {
    timeBeginPeriod(1);
    float out = 0, fade = 0, sent = 9;
    int fails = 0;
    auto next = std::chrono::steady_clock::now();
    while (run_) {
        next += std::chrono::milliseconds(1);          // 1000 Hz, igual a fisica do volante; se a base demorar a responder, espera sem acumular atraso
        const auto t0 = std::chrono::steady_clock::now();
        if (next < t0) next = t0;
        {
            std::lock_guard<std::mutex> l(mx_);
            for (auto &x : d_->devs) d_->read(x);
            { std::lock_guard<std::mutex> p(pm_); pub_.resize(d_->devs.size()); for (size_t i = 0; i < pub_.size(); i++) pub_[i] = d_->devs[i].st; }
            if (ffb_on_ && d_->fx) {
                // Travas: sem dado novo da fisica por 100 ms a forca vai a zero; ao (re)ligar
                // sobe em 1,5 s; teto do usuario; e no maximo 1,0 -> 0 em ~17 ms por passo.
                if (auto &fd = d_->devs[d_->ffb_dev]; fd.voltou && fd.st.connected) { fd.voltou = false; d_->fx->Start(1, 0); fade = out = 0; sent = 9; }
                const bool alive = now_us() - fed_us_ < 100000;
                fade = alive ? std::min(1.f, fade + 0.001f / 1.5f) : 0.f;
                const float lim = limit_, goal = alive ? std::clamp(torque_ * fade, -lim, lim) : 0.f;
                out += std::clamp(goal - out, -0.06f, 0.06f);
                if (std::fabs(out - sent) > 1e-4f) {
                    if (SUCCEEDED(d_->send(out))) { sent = out; fails = 0; }
                    else if (++fails % 250 == 0) { d_->devs[d_->ffb_dev].dev->Acquire(); d_->fx->Start(1, 0); fade = 0; }
                }
                out_ = out;
            } else { out = fade = 0; sent = 9; }
        }
        std::this_thread::sleep_until(next);
    }
    timeEndPeriod(1);
}
