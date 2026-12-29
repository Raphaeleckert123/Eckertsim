// No IndySim: fisica a 1 kHz (2 subpassos) em thread propria, entrada e FFB.
#include <chrono>
#include <godot_cpp/classes/display_server.hpp>
#include <godot_cpp/classes/engine.hpp>
#include <godot_cpp/classes/node.hpp>
#include <godot_cpp/classes/project_settings.hpp>
#include <godot_cpp/core/class_db.hpp>
#include <godot_cpp/godot.hpp>
#include <mutex>
#include <thread>
#include "autopilot.h"
#include "ajudas.h"
#include "fiscal.h"
#include "race.h"
#include "sound.h"
#include "wheel_input.h"
using namespace godot;

static Vector3 gv(V3 v) { return Vector3(v.x, v.z, -v.y); }          // mundo da pista -> Godot
static String us(const std::string &s) { return String::utf8(s.c_str()); }

class IndySim : public Node {
    GDCLASS(IndySim, Node)
    struct Axis { int dev = -1, ax = 0; double rest = -1, full = 1; };
    struct Btn { int dev = -1, b = 0; };
    WheelInput wheel_; Track track_; Car car_, snap_; Autopilot ap_; Controls kb_, used_; Race race_; RaceSound sound_; Ajudas aj_; bool pad_ = false; double padx_ = 0;
    Axis ax_[4]; Btn bt_[3];
    std::thread th_; std::mutex mx_; std::atomic<bool> run_{false}, paused_{true};
    bool loaded_ = false, auto_ = false, use_dev_ = false, autogear_ = false; double range_ = 540, lim_ = .3, ffb_x_ = 0, gain_ = .5, damp_ = .15, test_ = 0, over_ms_ = 0;
    bool invert_ = false, g_up_ = false, g_dn_ = false; int kick_up_ = 0, kick_dn_ = 0;

    static double read(const Axis &a, const DeviceState &s) {
        if (!s.connected || std::fabs(a.full - a.rest) < .05) return 0;
        return std::clamp((s.axes[a.ax] - a.rest) / (a.full - a.rest), 0., 1.);
    }
    double danos_ = 1; std::vector<Car *> eu_; double last_steer_ = 0, rate_ = 0; std::atomic<bool> manual_{false};
    void tick() {                         // 1 ms de simulacao; chamar com mx_ travado
                if (loaded_ && !paused_) {
                    Controls u = kb_;
                    car_.guina = 0; if (pad_) u.steer = aj_.volante(car_, padx_, .001); else if (use_dev_) {
                        DeviceState s[4]; for (int i = 0; i < 4; i++) s[i] = wheel_.state(ax_[i].dev);
                        if (s[0].connected) u.steer = -s[0].axes[ax_[0].ax] * range_ * .5 * 3.14159265 / 180;
                        if (ax_[1].dev >= 0) u.throttle = read(ax_[1], s[1]);
                        if (ax_[2].dev >= 0) u.brake = read(ax_[2], s[2]);
                        if (ax_[3].dev >= 0) u.clutch = read(ax_[3], s[3]);
                        bool b[3]; for (int i = 0; i < 3; i++) { auto d = wheel_.state(bt_[i].dev); b[i] = d.connected && d.buttons[bt_[i].b]; }
                        u.up |= b[0]; u.down |= b[1]; u.boost |= b[2];
                    }
                    if (race_.on() && (auto_ || !race_.manual())) {} else if (auto_) { bool bo = u.boost; u = ap_.drive(track_, car_, .001); u.boost = bo; }
                    else if (autogear_ && car_.gear > 0 && !(u.down && car_.gear == 1)) { u.up = g_up_ = !g_up_ && car_.rpm > car_.c.rpm_max * .98 && car_.gear < 6; u.down = g_dn_ = !g_dn_ && want_down(car_.c, car_.rpm, car_.gear); }
                    if (kick_up_ > 0) { u.up = kick_up_ > 4; kick_up_--; } if (kick_dn_ > 0) { u.down = kick_dn_ > 4; kick_dn_--; }
                    if (!auto_ && !(race_.on() && !race_.manual())) aj_.aplica(track_, car_, ap_, u, .001); else aj_.zera();
                    if (race_.on()) { const bool ia = auto_ || !race_.manual(); race_.step(track_, ia ? nullptr : &u); if (ia) u = race_.drv[0].u; } else { eu_.assign(1, &car_); car_.push = car_.twist = {}; race_.barr.passo(track_, eu_, .001); car_.step(track_, u, .0005); car_.step(track_, u, .0005); race_.dest.passo(track_, eu_, .001); } used_ = u;
                    rate_ += ((u.steer - last_steer_) * 1000 - rate_) * .06; last_steer_ = u.steer;
                    // Positivo = empurra para a esquerda. Amortecimento evita oscilar nas retas.
                    // Escala: 100% = o maior esforco normal deste carro usa a base inteira. Perto do teto a forca arredonda em vez de cortar, para o detalhe nao sumir.
                    { const double bruto = car_.col_torque / car_.c.ffb_ref; liso_ += (bruto - liso_) * .049; viva_ = bruto + (bruto - liso_) * detalhe_; }      // acima de 8 Hz: textura da pista, reforcada pelo ajuste Detalhe
                    ffb_x_ = viva_ * gain_ - damp_ * rate_ / 6; const double lm = std::max(lim_, .01), ax = std::fabs(ffb_x_) / lm, f = lm * (ax < .8 ? ax : .8 + .2 * std::tanh((ax - .8) / .2));
                    if (test_ != 0) wheel_.set_torque((float)test_); else if (!auto_) wheel_.set_torque((float)((invert_ ? 1 : -1) * std::copysign(f, ffb_x_))); else wheel_.set_torque(0);
                } else wheel_.set_torque((float)test_);
    }
    // O que vai para a tela: todos os carros no MESMO instante, interpolados entre dois passos da fisica, uns ms atras dela. Ler cada carro numa hora diferente fazia os outros tremerem.
    struct Pose { V3 p; Quat q; double u[4], spin[4]; }; std::vector<Pose> anel_[64]; long nq_ = 0; double rt_ = 0;
    static Pose pose_de(const Car &c) { Pose a; a.p = c.pos; a.q = c.q; for (int k = 0; k < 4; k++) { a.u[k] = c.wh[k].u; a.spin[k] = c.wh[k].spin; } return a; }
    void guarda() { auto &a = anel_[nq_++ % 64]; a.clear(); if (race_.on()) for (Car *c : race_.car) a.push_back(pose_de(*c)); else a.push_back(pose_de(car_)); }
    void esquece() { nq_ = 0; rt_ = 0; }
    Pose pose(size_t i, const Car &c) const {
        if (nq_ < 2) return pose_de(c); const long a = std::clamp((long)std::floor(rt_), std::max(0L, nq_ - 63), nq_ - 1), b = std::min(a + 1, nq_ - 1); const auto &x = anel_[a % 64], &y = anel_[b % 64]; if (i >= x.size() || i >= y.size()) return pose_de(c);
        const Pose &A = x[i], &B = y[i]; const double f = std::clamp(rt_ - a, 0., 1.); if (len(B.p - A.p) > 2) return B; Pose r; r.p = A.p + (B.p - A.p) * f; const double sg = A.q.w * B.q.w + A.q.x * B.q.x + A.q.y * B.q.y + A.q.z * B.q.z < 0 ? -1 : 1;
        r.q.w = A.q.w + (B.q.w * sg - A.q.w) * f; r.q.x = A.q.x + (B.q.x * sg - A.q.x) * f; r.q.y = A.q.y + (B.q.y * sg - A.q.y) * f; r.q.z = A.q.z + (B.q.z * sg - A.q.z) * f; const double n = 1 / std::sqrt(r.q.w * r.q.w + r.q.x * r.q.x + r.q.y * r.q.y + r.q.z * r.q.z); r.q.w *= n; r.q.x *= n; r.q.y *= n; r.q.z *= n;
        for (int k = 0; k < 4; k++) { r.u[k] = A.u[k] + (B.u[k] - A.u[k]) * f; r.spin[k] = A.spin[k] + std::remainder(B.spin[k] - A.spin[k], 6.283185307) * f; } return r;
    }
    void loop() {
        using clk = std::chrono::steady_clock; auto next = clk::now();
        while (run_) {
            next += std::chrono::milliseconds(1); auto t0 = clk::now();
            if (next < t0 - std::chrono::milliseconds(40)) next = t0;
            {
                std::lock_guard<std::mutex> l(mx_);
                if (!manual_) { tick(); guarda(); }
                snap_ = car_; over_ms_ = std::max(over_ms_ * .999, std::chrono::duration<double, std::milli>(clk::now() - t0).count());
            }
            std::this_thread::sleep_until(next);
        }
    }
protected:
    static void _bind_methods() {
#define B(m, ...) ClassDB::bind_method(D_METHOD(#m, ##__VA_ARGS__), &IndySim::m)
        B(load_track, "path"); B(set_car, "model"); B(open_input); B(devices); B(device_state, "device"); B(map_axis, "role", "device", "axis", "rest", "full"); B(map_button, "role", "device", "button");
        B(set_pad, "on", "x", "throttle", "brake", "boost"); B(set_ajudas, "abs", "tc", "est", "freio", "re"); B(engata, "g"); B(set_eletronica, "abs", "tc"); B(use_devices, "on"); B(start_ffb, "device"); B(stop_ffb); B(set_ffb, "gain", "limit", "damping", "invert"); B(test_torque, "value"); B(set_ffb_detail, "x"); B(ffb_output); B(ffb_active);
        B(set_range, "degrees"); B(set_keyboard, "steer", "throttle", "brake", "boost"); B(shift, "dir"); B(set_autopilot, "on", "speed", "lane"); B(set_auto_gear, "on"); B(set_race_line, "on"); B(set_pace, "pace");
        B(reset_car, "s", "lat", "speed"); B(set_paused, "on"); B(telemetry); B(track_point, "s", "lat"); B(track_line, "s"); B(track_length); B(box_quadros); B(box_estado); B(inner_wall, "s"); B(outer_wall, "s"); B(set_manual, "on"); B(advance, "ms"); B(quadro, "dt", "resto"); B(race_setup, "n", "slot", "seed"); B(set_agua, "x"); B(set_tune, "d"); B(tune_info); B(ficha_carro); B(ficha_regras); B(confere, "carro", "acerto"); B(vigia_carro, "k", "comeca"); B(race_level, "x"); B(race_stop); B(race_rules, "laps", "rule", "full", "chance"); B(race_rejoin); B(net_start, "role", "slot"); B(net_role); B(net_joined); B(net_human, "slot", "on"); B(net_state); B(net_recv_state, "slot", "data"); B(net_snap); B(net_recv_snap, "data", "delay"); B(net_info); B(net_recv_info, "data"); B(repair); B(set_consumables, "litros", "composto", "consumo", "desgaste"); B(box_service, "litros", "composto"); B(set_damage, "x"); B(damage); B(debris); B(tyre_stacks); B(tyre_moved); B(tyre_loose); B(race_yellow); B(race_breakdown, "car"); B(race_crash, "car", "turn"); B(race_officials); B(race_result); B(set_mics, "solo", "gains"); B(race_state); B(race_info); B(render_audio, "mic", "pos", "right", "vel", "frames");
#undef B
    }
public:
    ~IndySim() { halt(); }
    void halt() { run_ = false; if (th_.joinable()) th_.join(); wheel_.close(); }
    void _exit_tree() override { halt(); }
    int model_ = 0;                       // 0 = IR-18 Speedway, 1 = MC40, 2 = IR-18 Short, 3 = IR-18 Road; vale no proximo load_track
    void set_car(int m) { model_ = m; }
    String load_track(const String &p) {
        std::lock_guard<std::mutex> l(mx_); std::string e;
        race_.stop(); std::string f(ProjectSettings::get_singleton()->globalize_path(p).utf8().get_data());
        loaded_ = track_.load(f, e); if (!loaded_) return us(e);
        car_.c = model_ == 1 ? mc40_spec() : model_ == 2 ? short_spec() : model_ == 3 ? road_spec() : CarSpec(); ap_.prepare(track_, car_.c); base_ = car_.c; aj_.cabs = car_.c.abs; aj_.ctc = car_.c.tc; aj_.propria = car_.c.abs > 0 || car_.c.tc > 0; car_.reset(track_, 0, 0, 0); snap_ = car_;
        if (!run_) { run_ = true; th_ = std::thread(&IndySim::loop, this); }
        return "";
    }
    String open_input() {
        auto *ds = DisplayServer::get_singleton(); std::string e;
        void *h = ds->get_name() == String("headless") ? nullptr : (void *)ds->window_get_native_handle(DisplayServer::WINDOW_HANDLE);
        return wheel_.open(h, e) ? String() : us(e);
    }
    Array devices() {
        Array r; for (auto &d : wheel_.devices()) { Dictionary x; x["name"] = us(d.name); x["id"] = us(d.id); x["axes"] = d.axes; x["buttons"] = d.buttons; x["ffb"] = d.ffb; r.push_back(x); }
        return r;
    }
    Dictionary device_state(int i) {
        auto s = wheel_.state(i); Dictionary r; PackedFloat32Array a; PackedInt32Array b;
        for (float v : s.axes) a.push_back(v); for (int k = 0; k < 128; k++) if (s.buttons[k]) b.push_back(k);
        r["axes"] = a; r["mask"] = (int)s.axis_mask; r["pressed"] = b; r["pov"] = s.pov; r["connected"] = s.connected; return r;
    }
    void map_axis(int role, int dev, int axis, double rest, double full) { if (role < 0 || role > 3 || axis < 0 || axis > 7) return; std::lock_guard<std::mutex> l(mx_); ax_[role] = {dev, axis, rest, full}; }
    void map_button(int role, int dev, int b) { if (role < 0 || role > 2 || b < 0 || b > 127) return; std::lock_guard<std::mutex> l(mx_); bt_[role] = {dev, b}; }
    void use_devices(bool on) { std::lock_guard<std::mutex> l(mx_); use_dev_ = on; }
    String start_ffb(int d) { std::string e; return wheel_.start_ffb(d, e) ? String() : us(e); }
    void stop_ffb() { wheel_.stop_ffb(); }
    void set_ffb(double g, double lim, double damp, bool inv) { std::lock_guard<std::mutex> l(mx_); lim_ = std::clamp(lim, 0., 1.); gain_ = std::clamp(g, 0., 2.); damp_ = std::clamp(damp, 0., 2.); invert_ = inv; wheel_.set_limit((float)lim); }
    double liso_ = 0, viva_ = 0, detalhe_ = 1;
    void set_ffb_detail(double x) { std::lock_guard<std::mutex> l(mx_); detalhe_ = std::clamp(x, 0., 3.); }
    void test_torque(double v) { std::lock_guard<std::mutex> l(mx_); test_ = std::clamp(v, -.12, .12); }
    double ffb_output() const { return wheel_.output(); }
    bool ffb_active() const { return wheel_.ffb_active(); }
    void set_range(double d) { std::lock_guard<std::mutex> l(mx_); range_ = std::clamp(d, 90., 2520.); }
    void set_keyboard(double s, double t, double b, bool bo) { std::lock_guard<std::mutex> l(mx_); kb_.steer = s; kb_.throttle = t; kb_.brake = b; kb_.boost = bo; }
    void set_pad(bool on, double x, double t, double b, bool bo) { std::lock_guard<std::mutex> l(mx_); if (on != pad_) aj_.zera(); pad_ = on; if (on) { padx_ = std::clamp(x, -1., 1.); kb_.throttle = t; kb_.brake = b; kb_.boost = bo; } }
    void set_ajudas(double abs, double tc, double est, double freio, bool re) { std::lock_guard<std::mutex> l(mx_); aj_.abs = std::clamp(abs, 0., 1.); aj_.tc = std::clamp(tc, 0., 1.); aj_.est = std::clamp(est, 0., 1.); aj_.freio = std::clamp(freio, 0., 1.); aj_.re_auto = re; }
    void set_eletronica(double abs, double tc) { std::lock_guard<std::mutex> l(mx_); aj_.cabs = car_.c.abs > 0 ? std::clamp(abs, 0., 1.) : 0; aj_.ctc = car_.c.tc > 0 ? std::clamp(tc, 0., 1.) : 0; }      // so nos carros que tem
    bool engata(int g) { std::lock_guard<std::mutex> l(mx_); return car_.engata(g); }
    void shift(int d) { std::lock_guard<std::mutex> l(mx_); (d > 0 ? kick_up_ : kick_dn_) = 8; }
    void set_autopilot(bool on, double v, double lane) { std::lock_guard<std::mutex> l(mx_); auto_ = on; ap_.target = v; ap_.lane = lane; }
    void set_race_line(bool on) { std::lock_guard<std::mutex> l(mx_); ap_.race = on; }
    void set_pace(double p) { std::lock_guard<std::mutex> l(mx_); ap_.pace = std::clamp(p, .5, 1.1); }
    void set_auto_gear(bool on) { std::lock_guard<std::mutex> l(mx_); autogear_ = on; }
    void reset_car(double s, double lat, double v) { std::lock_guard<std::mutex> l(mx_); esquece(); if (loaded_) { race_.stop(); race_.dest.limpa(); if (race_.barr.p.empty()) race_.barr.monta(track_); else race_.barr.refaz(); car_.reset(track_, s, lat, v); abastece(); snap_ = car_; } }
    void set_paused(bool p) { paused_ = p; }
    void set_manual(bool on) { manual_ = on; }       // gravacao de video: o tempo so anda com advance()
    void advance(int ms) { std::lock_guard<std::mutex> l(mx_); for (int i = 0; i < ms; i++) { tick(); guarda(); } snap_ = car_; }
    // Uma vez por quadro, antes de ler os carros. resto: fracao de ms que sobrou (gravacao)
    void quadro(double dt, double resto) {
        std::lock_guard<std::mutex> l(mx_); const double u = nq_ - 1; if (manual_) rt_ = u - 1 + resto; else { rt_ += dt * 1000; const double e = u - 7 - rt_; if (std::fabs(e) > 30) rt_ = u - 7; else rt_ += e * std::min(1., dt * 4); } rt_ = std::clamp(rt_, std::max(0., u - 60), std::max(0., u));
    }
    double inner_wall(double s) const { if (!loaded_) return 20; double r, l, h = s; const V3 p = track_.at(s, 0); track_.walls(s, r, l); return track_.query(p.x, p.y, h).inner + std::min(l, 24.) + .3; }
    double outer_wall(double s) const { if (!loaded_) return -8; double h = s; const V3 p = track_.at(s, 0); return track_.query(p.x, p.y, h).outer - .36 - .71 * track_.soft(s); }
    double track_length() const { return track_.length(); }
    Vector2 track_line(double s) const { if (!loaded_ || !track_.has_line()) return Vector2(); double a, v; track_.racing(s, a, v); if (!ap_.plan.empty()) v = ap_.planned(s); return Vector2((real_t)a, (real_t)v); }      // linha ideal: afastamento e velocidade
    Vector3 track_point(double s, double lat) const { return loaded_ ? gv(track_.at(s, lat)) : Vector3(); }
    void race_setup(int n, int slot, int seed) { std::lock_guard<std::mutex> l(mx_); esquece(); if (!loaded_) return; race_.stop(); car_.reset(track_, 0, 0, 0); { const CarSpec meu = car_.c; car_.c = base_; race_.setup(track_, &car_, n, slot, (unsigned)seed); car_.c = meu; for (Car *c : race_.car) { c->danos = danos_; if (track_.agua > .35 && track_.has_line()) c->pneus_novos(2, 55); } } snap_ = car_; }
    void set_agua(double x) { std::lock_guard<std::mutex> l(mx_); track_.agua = std::clamp(x, 0., 1.); if (track_.agua > .35) car_.pneus_novos(2, 55); snap_ = car_; }      // chamar depois de load_track; molhada = pneu de chuva
    Array box_quadros() {                 // uma por vaga: chao no meio da vaga, -z no sentido da pista
        Array r; if (!loaded_ || !track_.box.ok()) return r; const Box &b = track_.box; const Track &t = b["via"] > 0 && track_.via ? *track_.via : track_; const bool via = &t != &track_; const double L = t.length();
        for (int k = 0; k < (int)b["vagas"]; k++) { double x = b.vaga(k), y = via ? x + 1 : std::fmod(x + 1, L); if (!via) x = std::fmod(x, L); const V3 p = t.at(x, b["lat_vaga"]); V3 d = t.at(y, b["lat_vaga"]) - p; d.z = 0; const double g = std::hypot(d.x, d.y); if (g < 1e-6) continue; d = d * (1 / g);
            Basis B_; B_.set_column(0, gv(V3{d.y, -d.x, 0})); B_.set_column(1, gv(V3{0, 0, 1})); B_.set_column(2, gv(d * -1)); r.push_back(Transform3D(B_, gv(p))); }
        return r;
    }
    PackedFloat32Array box_estado() {     // por carro: vaga, estado (0 correndo, 1 vai parar, 2 entrando, 3 na vaga, 4 saindo), parte do servico ja feita
        std::lock_guard<std::mutex> l(mx_); PackedFloat32Array r; if (!race_.on() || !track_.box.ok()) return r;
        for (int i = 0; i < (int)race_.car.size(); i++) { const Driver &d = race_.drv[i]; r.push_back(race_.vaga_de(i)); r.push_back(d.box); r.push_back(d.box == 3 ? std::clamp((race_.clock - d.serv0) / std::max(.1, d.tserv - d.serv0), 0., 1.) : 0); } return r;
    }
    void race_stop() { std::lock_guard<std::mutex> l(mx_); esquece(); race_.stop(); }
    // Acerto e ajustes a bordo do jogador. Multiplicadores sobre o carro de fabrica, fora freio (fracao na frente), jack e stagger (metros).
    CarSpec base_;
    void set_tune(Dictionary d) {
        std::lock_guard<std::mutex> l(mx_); acerta(car_.c, base_, [&](const char *k, double v) { return d.has(k) ? (double)d[k] : v; });
    }
    // Fiscal: o jogador manda os numeros do carro e as regras em uso; o servidor confere e tambem vigia o movimento. Devolvem o motivo, vazio se esta tudo certo
    PackedFloat64Array ficha_carro() { std::lock_guard<std::mutex> l(mx_); PackedFloat64Array r; for (double x : ficha(car_.c)) r.push_back(x); return r; }
    PackedFloat64Array ficha_regras() { std::lock_guard<std::mutex> l(mx_); PackedFloat64Array r; for (double x : {(double)car_.danos, (double)car_.consumo, (double)car_.desgaste, (double)track_.agua}) r.push_back(x); return r; }
    String confere(PackedFloat64Array carro, Dictionary d) { std::lock_guard<std::mutex> l(mx_); std::vector<double> v(carro.ptr(), carro.ptr() + carro.size()); return us(confere_carro(v, base_, [&](const char *k, double x) { return d.has(k) ? (double)d[k] : x; })); }
    std::vector<Movimento> mov_; std::vector<double> mov_s_;
    String vigia_carro(int k, bool comeca) {
        std::lock_guard<std::mutex> l(mx_); if (!race_.on() || k < 0 || k >= (int)race_.rem.size()) return ""; if (mov_.size() != race_.rem.size()) { mov_.resize(race_.rem.size()); mov_s_.resize(race_.rem.size()); comeca = true; } const auto &r = race_.rem[k]; if (!r.on || r.t < 0) return ""; double h = race_.car[k]->s; const double s = track_.query(r.p.x, r.p.y, h).s;
        if (comeca) { mov_[k].comeca(base_, !track_.has_line()); mov_s_[k] = s; return ""; } const double g = race_.dist(mov_s_[k], s); mov_s_[k] = s; return mov_[k].ve(r.t, r.v, g) ? us(mov_[k].motivo()) : String();
    }
    Dictionary tune_info() { std::lock_guard<std::mutex> l(mx_); Dictionary r; const double W = std::max(1., car_.wh[0].fz + car_.wh[1].fz + car_.wh[2].fz + car_.wh[3].fz); r["cross"] = (car_.wh[1].fz + car_.wh[2].fz) / W; r["front"] = (car_.wh[0].fz + car_.wh[1].fz) / W; return r; }
    void race_level(double x) { std::lock_guard<std::mutex> l(mx_); race_.nivel = std::clamp(x, .85, 1.05); }
    // laps: 0 = sem fim; rule: 0 sem safety car, 1 com; full: amarela completa; chance: de um carro quebrar por volta. Chamar depois de race_setup.
    void race_rules(int laps, int rule, bool full, double chance) { std::lock_guard<std::mutex> l(mx_); race_.laps = laps; race_.rule = rule; race_.full = full; race_.azar = chance; }
    // litros < 0 = tanque cheio; consumo e desgaste: 1 = real, 0 = desligado, 2 = dobro
    double uso_[4] = {-1, 0, 1, 1};
    void abastece() { car_.tanque = uso_[0] < 0 ? car_.c.tanque : std::clamp(uso_[0], 1., car_.c.tanque); car_.pneus_novos((int)uso_[1]); car_.consumo = uso_[2]; car_.desgaste = uso_[3]; }
    void set_consumables(double litros, int comp, double cons, double desg) { std::lock_guard<std::mutex> l(mx_); uso_[0] = litros; uso_[1] = comp; uso_[2] = cons; uso_[3] = desg; abastece(); for (Car *c : race_.car) if (c != &car_) { c->consumo = cons; c->desgaste = desg; } snap_ = car_; }
    void box_service(double litros, int comp) { std::lock_guard<std::mutex> l(mx_); car_.tanque = litros < 0 ? car_.c.tanque : std::min(car_.c.tanque, car_.tanque + litros); car_.pneus_novos(comp, 55); snap_ = car_; }
    void repair() { std::lock_guard<std::mutex> l(mx_); car_.conserta(); }
    void set_damage(double x) { std::lock_guard<std::mutex> l(mx_); danos_ = car_.danos = std::clamp(x, 0., 1.5); for (Car *c : race_.car) c->danos = danos_; }
    PackedFloat32Array damage() {         // por carro: asa dianteira esquerda, direita, traseira; ar nos quatro pneus
        std::lock_guard<std::mutex> l(mx_); PackedFloat32Array r; auto add = [&](const Car &c) { for (double x : c.asa) r.push_back(x); for (double x : c.pneu) r.push_back(x); }; if (race_.on()) for (Car *c : race_.car) add(*c); else add(car_); return r;
    }
    PackedFloat32Array tyre_stacks() {    // barreira de pneus: posicao de cada pilha
        std::lock_guard<std::mutex> l(mx_); PackedFloat32Array r; for (auto &a : race_.barr.p) { const Vector3 v = gv(a.casa); r.push_back(v.x); r.push_back(v.y); r.push_back(v.z); } return r;
    }
    PackedFloat32Array tyre_moved() {     // pilhas fora do lugar: numero, posicao, inteira
        std::lock_guard<std::mutex> l(mx_); PackedFloat32Array r; for (size_t i = 0; i < race_.barr.p.size(); i++) if (const auto &a = race_.barr.p[i]; a.mexida) { const Vector3 v = gv(a.pos); for (double x : {(double)i, (double)v.x, (double)v.y, (double)v.z, a.inteira ? 1. : 0.}) r.push_back(x); } return r;
    }
    PackedFloat32Array tyre_loose() {     // pneus soltos: posicao, eixo, giro
        std::lock_guard<std::mutex> l(mx_); PackedFloat32Array r; for (auto &a : race_.barr.solto) { const Vector3 v = gv(a.pos), e = gv(a.eixo); for (double x : {(double)v.x, (double)v.y, (double)v.z, (double)e.x, (double)e.y, (double)e.z, a.giro}) r.push_back(x); } return r;
    }
    PackedFloat32Array debris() {         // por pedaco: tipo, posicao, giro
        std::lock_guard<std::mutex> l(mx_); PackedFloat32Array r; for (auto &a : race_.dest.p) { const Vector3 v = gv(a.pos); for (double x : {(double)a.tipo, (double)v.x, (double)v.y, (double)v.z, a.ang[0], a.ang[1], a.ang[2]}) r.push_back(x); } return r;
    }
    // Rede: 1 = servidor, 2 = jogador. Os pacotes sao feitos em rede.inc
    static PackedByteArray pba(const Race::Bytes &b) { PackedByteArray r; r.resize(b.size()); if (!b.empty()) std::memcpy(r.ptrw(), b.data(), b.size()); return r; }
    void net_start(int papel, int lug) { std::lock_guard<std::mutex> l(mx_); if (race_.on()) race_.rede(papel, lug); }
    int net_role() { std::lock_guard<std::mutex> l(mx_); return race_.papel; }
    bool net_joined() { std::lock_guard<std::mutex> l(mx_); return race_.papel == 2 && race_.entrei; }
    void net_human(int k, bool on) { std::lock_guard<std::mutex> l(mx_); race_.humano(k, on); }
    PackedByteArray net_state() { std::lock_guard<std::mutex> l(mx_); return pba(race_.manda_estado()); }
    bool net_recv_state(int k, PackedByteArray b) { std::lock_guard<std::mutex> l(mx_); return race_.recebe_estado(k, b.ptr(), b.size()); }
    PackedByteArray net_snap() { std::lock_guard<std::mutex> l(mx_); return pba(race_.manda_todos()); }
    bool net_recv_snap(PackedByteArray b, double atraso) { std::lock_guard<std::mutex> l(mx_); return race_.recebe_todos(b.ptr(), b.size(), std::clamp(atraso, 0., .5)); }
    PackedByteArray net_info() { std::lock_guard<std::mutex> l(mx_); return pba(race_.manda_prova()); }
    bool net_recv_info(PackedByteArray b) { std::lock_guard<std::mutex> l(mx_); return race_.recebe_prova(b.ptr(), b.size()); }
    void race_rejoin() { std::lock_guard<std::mutex> l(mx_); if (race_.on()) race_.rejoin(track_); }
    void race_yellow() { std::lock_guard<std::mutex> l(mx_); if (race_.on()) race_.yellow(race_.car[0]->s, race_.car[0]->lat); }
    void race_breakdown(int i) { std::lock_guard<std::mutex> l(mx_); if (race_.on()) race_.breakdown(i); }
    void race_crash(int i, int c) { std::lock_guard<std::mutex> l(mx_); if (race_.on()) race_.crash(i, c); }
    Array race_officials() {              // pace car, resgate e ambulancias: tipo, posicao no mundo, giro da roda, luzes, velocidade, modo
        std::lock_guard<std::mutex> l(mx_); Array r; if (!race_.on()) return r;
        for (auto o : race_.crew) {
            { const double x = o.v * race_.sub(); o.s = Autopilot::wrap(o.s + x, track_.length()); o.spin += x / .36; }
            const V3 p = track_.at(o.s, o.lat), q = track_.at(Autopilot::wrap(o.s + 1.5, track_.length()), o.lat + 1.5 * std::tan(o.rumo)), e = track_.at(o.s, o.lat + .8), f = unit(q - p), n = unit(cross(f, e - p)), s = cross(f, n); Dictionary d; Basis b; b.set_column(0, gv(s)); b.set_column(1, gv(n)); b.set_column(2, gv(f * -1));
            d["kind"] = o.kind; d["xform"] = Transform3D(b, gv(p)); d["spin"] = o.spin; d["lights"] = o.lights; d["v"] = o.v; d["mode"] = o.mode; d["s"] = o.s; d["lat"] = o.lat; r.push_back(d);
        }
        return r;
    }
    Array race_result() {                 // por ordem: carro, hora da chegada (0 = nao chegou), punicao, retirado, voltas
        std::lock_guard<std::mutex> l(mx_); Array r; const int n = (int)race_.car.size(); for (int p = 0; p < n; p++) for (int i = 0; i < n; i++) if (race_.place[i] == p) { Dictionary d; d["car"] = i; d["time"] = race_.drv[i].fin; d["pen"] = race_.drv[i].pen; d["out"] = race_.drv[i].out; d["laps"] = (int)std::max(0., std::floor(race_.progress(i) / track_.length())); r.push_back(d); } return r;
    }
    void set_mics(int solo, PackedFloat32Array g) { sound_.solo = solo; for (int i = 0; i < CM_N && i < g.size(); i++) sound_.user[i] = g[i]; }
    PackedFloat32Array race_state() {     // 29 numeros por carro: posicao 3, eixos 9, rodas 8, esterco, giro, acelerador, marcha, velocidade, s, lat, posicao, metros desde a linha
        std::lock_guard<std::mutex> l(mx_); PackedFloat32Array r; auto p3 = [&](Vector3 v) { r.push_back(v.x); r.push_back(v.y); r.push_back(v.z); };
        for (int i = 0; i < (int)race_.car.size(); i++) {
            const Car &c = *race_.car[i]; const Pose o = pose(i, c); const M3 R = o.q.m(); p3(gv(o.p)); p3(gv(R.y * -1)); p3(gv(R.z)); p3(gv(R.x * -1)); for (int k = 0; k < 4; k++) { r.push_back(o.u[k]); r.push_back(std::fmod(o.spin[k], 6.283185307)); }
            for (double v : {c.steer / c.c.steer_ratio, c.rpm, race_.drv[i].u.throttle, (double)c.gear, c.speed(), c.s, c.lat, (double)race_.place[i], race_.progress(i)}) r.push_back(v);
        }
        return r;
    }
    Dictionary race_info() { std::lock_guard<std::mutex> l(mx_); Dictionary r; r["on"] = race_.on(); r["clock"] = race_.clock; r["green"] = race_.green; r["touches"] = race_.touches;
        r["phase"] = (int)race_.phase; r["step"] = race_.step_y; r["laps"] = race_.laps; r["over"] = race_.over; r["yellows"] = race_.yellows; r["inc_s"] = race_.inc_s; r["inc_lat"] = race_.inc_lat; r["ahead"] = race_.on() ? race_.ahead() : 0; r["manual"] = race_.on() && race_.manual(); r["takeover"] = std::max(0., race_.toma - race_.clock);
        if (race_.on()) { r["lead"] = race_.lead0(); r["zone"] = race_.inzone(); r["to_hand"] = std::max(0., -(race_.progress(0) + track_.length() - 2200)); r["fin"] = race_.drv[0].fin; r["pen"] = race_.drv[0].pen; int f = -1; for (size_t k = 1; k < race_.queue.size(); k++) if (race_.queue[k] == 0) f = race_.queue[k - 1]; r["follow"] = f; }
        return r; }
    // Som dos motores ouvido do ponto de captura mic (0 capacete, 1 santantonio, 2 atras do carro, 3 beira da pista)
    PackedVector2Array render_audio(int mic, Vector3 pos, Vector3 right, Vector3 vel, int n) {
        std::vector<SoundCar> cs; auto add = [&](const Car &c, double thr) { double sl = 0; for (auto &w : c.wh) sl = std::max(sl, (double)w.slip); SoundCar s; s.pos = c.pos; s.vel = c.vel; s.fwd = c.q.m() * V3{1, 0, 0}; s.rpm = c.rpm; s.thr = thr; s.gap = c.wall_gap; s.def = c.air.def; s.turb = c.air.turb; s.slip = sl; s.gear = c.gear; s.cyl = c.c.cyl; s.som = c.c.som; s.rmax = c.c.rpm_max * .97;
            if (cs.empty()) {      // ambiente em volta de quem escuta: corredor entre muros e arquibancadas (eco0 a eco1 no .box)
                double wr, wl, h = c.s; track_.walls(c.s, wr, wl); const V3 p = track_.at(c.s, 0); auto q = track_.query(p.x, p.y, h); const double dr = c.lat - q.outer + wr, md = track_.mid(c.s), dl = md > 0 ? md - c.lat : q.inner + wl - c.lat; s.lado = dl < dr ? 1 : -1; s.amb = std::clamp(1.35 - (dr + dl) / 21, 0., 1.);
                const Box &b = track_.box; for (int k = 0; k < 2; k++) if (b[k ? "eco3" : "eco1"] > 0) { const double a = b[k ? "eco2" : "eco0"], e = b[k ? "eco3" : "eco1"], L = track_.length(), x = std::fmod(c.s - a + 2 * L, L), w = std::fmod(e - a + L, L); if (x < w) s.arq = std::max(s.arq, std::clamp(std::min(x, w - x) / 60, 0., 1.)); }
            }
            cs.push_back(s); };
        { std::lock_guard<std::mutex> l(mx_); if (race_.on()) for (size_t i = 0; i < race_.car.size(); i++) add(*race_.car[i], race_.drv[i].u.throttle); else add(snap_, used_.throttle); }
        auto tv = [](Vector3 v) { return V3{v.x, -v.z, v.y}; }; PackedVector2Array out; if (n <= 0) return out; std::vector<float> b(n * 2); sound_.render(cs, std::clamp(mic, 0, 3), tv(pos), tv(right), tv(vel), n, b.data());
        out.resize(n); for (int i = 0; i < n; i++) out.set(i, Vector2(b[2 * i], b[2 * i + 1])); return out;
    }
    Dictionary telemetry() {
        Car c; Controls u; double ms; Pose o; { std::lock_guard<std::mutex> l(mx_); c = snap_; u = used_; ms = over_ms_; o = pose(0, c); }
        M3 R = o.q.m(); Dictionary r; Basis b; b.set_column(0, gv(R.y * -1)); b.set_column(1, gv(R.z)); b.set_column(2, gv(R.x * -1));
        r["xform"] = Transform3D(b, gv(o.p)); r["vel"] = gv(c.vel); r["speed"] = c.speed(); r["rpm"] = c.rpm; r["gear"] = c.gear; r["rpm_max"] = c.c.rpm_max; r["hybrid"] = c.c.hybrid > 0; r["steer"] = c.steer; r["wheel_angle"] = c.steer / c.c.steer_ratio;
        r["throttle"] = u.throttle; r["brake"] = u.brake; r["clutch"] = u.clutch; r["battery"] = c.battery; r["torque"] = c.col_torque; r["ffb"] = wheel_.output(); r["ffb_sat"] = std::fabs(ffb_x_) > lim_; r["def"] = c.air.def; r["turb"] = c.air.turb;
        r["s"] = c.s; r["lat"] = c.lat; r["hit"] = c.hit; r["lap"] = c.lap_time; r["last"] = c.last_lap; r["best"] = c.best_lap; r["laps"] = c.laps; r["valid"] = c.lap_valid; r["step_ms"] = ms;
        PackedFloat32Array w; for (int k = 0; k < 4; k++) { const Wheel &x = c.wh[k]; w.push_back(o.u[k]); w.push_back(o.spin[k]); w.push_back(x.fz); w.push_back(x.slip); w.push_back(x.grass ? 1 : 0); } r["wheels"] = w;
        r["fuel"] = c.tanque; r["fuel_max"] = c.c.tanque; r["compound"] = c.composto; PackedFloat32Array g; for (int i = 0; i < 4; i++) { g.push_back(c.gasto[i]); g.push_back(c.tb[i]); g.push_back(c.pr[i]); } r["tyres"] = g; r["tyre_good"] = c.c.t_bom;
        r["abs"] = aj_.luz_abs > .4; r["tc"] = aj_.luz_tc > .4; r["zebra"] = c.zebra;
        return r;
    }
};

static void init(ModuleInitializationLevel l) { if (l == MODULE_INITIALIZATION_LEVEL_SCENE) GDREGISTER_CLASS(IndySim); }
static void fini(ModuleInitializationLevel) {}
extern "C" GDExtensionBool __declspec(dllexport) indysim_init(GDExtensionInterfaceGetProcAddress g, GDExtensionClassLibraryPtr lib, GDExtensionInitialization *i) {
    GDExtensionBinding::InitObject o(g, lib, i); o.register_initializer(init); o.register_terminator(fini);
    o.set_minimum_library_initialization_level(MODULE_INITIALIZATION_LEVEL_SCENE); return o.init();
}
