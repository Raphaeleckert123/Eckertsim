// Volantes, pedais e FFB por DirectInput 8. Sem dependencia da Godot.
#pragma once
#include <array>
#include <atomic>
#include <memory>
#include <mutex>
#include <string>
#include <thread>
#include <vector>

struct DeviceState {
    std::array<float, 8> axes{};   // -1..1, ordem X Y Z Rx Ry Rz S0 S1
    unsigned axis_mask = 0;        // quais eixos existem
    std::array<unsigned char, 128> buttons{};
    int pov = -1;                  // centesimos de grau, -1 = solto
    bool connected = false;
};
struct DeviceInfo {
    std::string name, id;          // id = VID/PID do produto, estavel entre sessoes
    int axes = 0, buttons = 0;
    bool ffb = false;
};

class WheelInput {
public:
    WheelInput();
    ~WheelInput();
    // hwnd e obrigatorio para FFB (DirectInput exige acesso exclusivo com janela).
    bool open(void *hwnd, std::string &error);
    void close();
    std::vector<DeviceInfo> devices() const;
    DeviceState state(int device) const;

    // FFB: so liga quando pedido de forma explicita.
    bool start_ffb(int device, std::string &error);
    void stop_ffb();
    bool ffb_active() const { return ffb_on_; }
    void set_torque(float t);                       // -1..1 do torque maximo da base
    void set_limit(float l);                        // teto 0..1
    float output() const { return out_; }

private:
    struct Impl;
    std::unique_ptr<Impl> d_;
    mutable std::mutex mx_, pm_;                    // pm_: so a copia das leituras; a fisica nunca espera o driver do volante
    std::vector<DeviceState> pub_;
    std::thread th_;
    std::atomic<bool> run_{false}, ffb_on_{false};
    std::atomic<float> torque_{0}, limit_{0.3f}, out_{0};
    std::atomic<long long> fed_us_{0};
    void loop();
};
