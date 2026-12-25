// Motor Eckert: primeira prova. O MC40 da volta em Taruma com a fisica do jogo, desenhado pelo nosso proprio motor.
// Uso: motor <pasta game> [--mede segundos] [--foto pasta]   Teclas: C camera, Esc sai
#include <algorithm>
#include <chrono>
#include <cstring>
#include "../../native/src/autopilot.h"
#include "desenho.h"
static F3 g(V3 v) { return {(float)v.x, (float)v.z, (float)-v.y}; }      // mundo da fisica -> mundo do desenho
class Jogo {
public:
    Jogo(const std::string &dir, int w, int h, bool depura, bool so4k) : jan_(w, h, L"Motor Eckert"), gpu_(depura), cena_(gpu_), des_(gpu_, jan_, dir + "/../engine/shaders") {
        const std::string t = dir + "/textures/", m = dir + "/models/"; std::string e; if (!pista_.load(dir + "/data/taruma.trk", e)) throw std::runtime_error(e);
        carro_.c = mc40_spec(); piloto_.prepare(pista_, carro_.c); piloto_.race = true; piloto_.pace = 1; piloto_.target = 110; carro_.reset(pista_, pista_.length() - 60, 0, 45);
        cena_.modelo(m + "taruma.glb", true, {{"kerb", cena_.textura(t + "tar_zebra.png", true)}, {"white", cena_.textura(t + "tar_muro.png", true)}}); mc_ = cena_.modelo(m + "mc40.glb", false); cena_.arvores(m + "arvores_tar.glb", dir + "/data/mato_tar.bin", dir + "/textures");
        const char *n[4] = {"wheel_FL", "wheel_FR", "wheel_RL", "wheel_RR"}; for (int i = 0; i < 4; i++) { roda_[i] = mc_->no(n[i]); if (roda_[i] < 0) throw std::runtime_error("roda ausente no modelo"); base_[i] = mc_->nos[roda_[i]].local; } vol_ = mc_->no("steering_rim"); if (vol_ >= 0) bvol_ = mc_->nos[vol_].local;
        const bool C = true, D = false; const std::string g8 = dir + "/../build/tex8k/"; auto chao = [&](const char *n, bool c) { const bool ha = !so4k && GetFileAttributesA((g8 + n).c_str()) != INVALID_FILE_ATTRIBUTES; return gpu_.textura_grande((ha ? g8 : t) + n, c); };      // 8K se houver
        des_.tex = {(uint32_t)chao("real_asf.jpg", C), (uint32_t)chao("real_asf_n.jpg", D), (uint32_t)cena_.textura(t + "tar_pista.png", D), (uint32_t)cena_.textura(t + "tar_remendo.png", D), (uint32_t)chao("real_grama.jpg", C), (uint32_t)chao("real_grama_n.jpg", D), (uint32_t)cena_.textura(t + "solo_taruma.png", D), (uint32_t)chao("real_terra.jpg", C)};
        const auto o = le_arquivo(dir + "/data/taruma_org.json"); const Json j = Json::le((const char *)o.data(), (const char *)o.data() + o.size()); des_.solo[0] = -560 - (float)j[0].num(); des_.solo[1] = -(460 - (float)j[1].num()); des_.solo[3] = 3014; cena_.fecha();
    }
    void anda(double dt) { resto_ += std::min(dt, .1); while (resto_ >= .0005) { carro_.step(pista_, piloto_.drive(pista_, carro_), .0005); resto_ -= .0005; } poe(); }
    void quadro(bool vsync) { for (const char *n : {"helmet", "headpad", "piloto"}) if (const int k = mc_->no(n); k >= 0) mc_->some[k] = vista == 1; des_.quadro(cena_, camera(), vsync); }
    int joga() { auto a = relogio(); double s = 0; int n = 0; while (jan_.eventos() && !jan_.tecla(VK_ESCAPE)) { if (jan_.tecla('C')) vista = (vista + 1) % 4; const double b = relogio(), dt = b - a; a = b; anda(dt); quadro(true); s += dt; if (++n == 60) { char c[160]; std::snprintf(c, sizeof c, "Motor Eckert | %.0f quadros/s | placa %.2f ms | %.0f km/h", n / s, des_.ms_gpu, carro_.speed() * 3.6); jan_.titulo(c); s = 0; n = 0; } } return 0; }
    int mede(double seg, int so_vista) {                              // mesma volta, sem limite de quadros
        std::vector<double> q, p; double t = 0; const double ini = relogio(); for (int i = 0; i < 30; i++) { anda(1 / 60.); quadro(false); } uint64_t tri = 0, ch = 0;
        while (t < seg && jan_.eventos()) { vista = so_vista >= 0 ? so_vista : (int)(t / seg * 4) % 4; anda(1 / 60.); const double a = relogio(); quadro(false); const double b = relogio(); q.push_back((b - a) * 1e3); p.push_back(des_.ms_gpu); tri += des_.triangulos; ch += des_.chamadas; t = relogio() - ini; }
        if (q.empty()) return 1; auto pc = [](std::vector<double> v, double f) { std::sort(v.begin(), v.end()); return v[(size_t)(f * (v.size() - 1))]; }; double so = 0; for (double x : q) so += x;
        std::printf("%s, %dx%d: %zu quadros, media %.0f q/s, tipico %.2f ms, pior 1%% %.2f ms, pior %.2f ms | placa tipico %.2f ms, pior 1%% %.2f | %llu triangulos, %llu chamadas | memoria de video %.0f MB\n", gpu_.nome.c_str(), jan_.w, jan_.h, q.size(), q.size() / so * 1e3, pc(q, .5), pc(q, .99), pc(q, 1), pc(p, .5), pc(p, .99), (unsigned long long)(tri / q.size()), (unsigned long long)(ch / q.size()), gpu_.memoria() / 1048576.); return 0;
    }
    int fotos(const std::string &d) { const double onde[5] = {6, 13, 24, 40, 41}; double t = 0; for (int k = 0; k < 5; k++) { while (t < onde[k]) { anda(1 / 60.); t += 1 / 60.; } vista = k; for (int i = 0; i < 3; i++) quadro(false); grava_png(d + "/motor_" + std::to_string(k) + ".png", des_.foto()); std::printf("foto %d: s %.0f, %.0f km/h\n", k, carro_.s, carro_.speed() * 3.6); } return 0; }
    int vista = 0;
private:
    static double relogio() { return std::chrono::duration<double>(std::chrono::steady_clock::now().time_since_epoch()).count(); }
    void poe() {
        const M3 r = carro_.q.m(); corpo_ = M4::de(g(r.y * -1), g(r.z), g(r.x * -1), g(carro_.pos)); mc_->raiz = M4::move({0, (float)-carro_.c.cg, 0}) * corpo_; const float yaw = (float)(carro_.steer / carro_.c.steer_ratio);
        for (int i = 0; i < 4; i++) { M4 m = M4::gira({1, 0, 0}, (float)-std::fmod(carro_.wh[i].spin, 6.283185307)); if (i < 2) m = m * M4::gira({0, 1, 0}, yaw); F3 p = base_[i].linha(3); p.y += (float)carro_.wh[i].u; mc_->nos[roda_[i]].local = m * M4::move(p); }
        if (vol_ >= 0) mc_->nos[vol_].local = M4::gira({0, 0, 1}, (float)carro_.steer) * M4::gira({1, 0, 0}, -.314159f) * M4::move(bvol_.linha(3));
    }
    Camera camera() const {
        const F3 p = corpo_.linha(3); const float fr = (float)(carro_.c.wheelbase * (1 - carro_.c.front)), cg = (float)carro_.c.cg; auto w = [&](F3 q) { return corpo_.ponto(q); };
        if (vista == 0) return {M4::olha(w({0, 1.5f, 6.4f}), w({0, .35f, -4}), {0, 1, 0}), 52}; if (vista == 1) return {M4::move({0, .84f - cg, 1.33f - fr}) * corpo_, 58}; if (vista == 4) return {M4::olha(w({-1.9f, 0, -2.6f}), w({-1.0f, -.38f, -.9f}), {0, 1, 0}), 45}; if (vista == 2) return {M4::olha(w({-3.6f, .35f, -4.6f}), w({0, 0, .2f}), {0, 1, 0}), 40};
        const double s = std::floor(carro_.s / 160) * 160 + 110; double d, e; pista_.walls(s, d, e); (void)d; V3 q = pista_.at(s, 11); return {M4::olha(g(q) + F3{0, 2.6f, 0}, p), 34};
    }
    Janela jan_; Gpu gpu_; Cena cena_; Desenho des_; Track pista_; Car carro_; Autopilot piloto_; Modelo *mc_ = nullptr; int roda_[4], vol_ = -1; M4 base_[4], bvol_, corpo_; double resto_ = 0;
};
int main(int n, char **a) {
    try { std::string dir = "game", foto; double mede = 0; int so = -1, w = 1920, h = 1080; bool dep = false, k4 = false; for (int i = 1; i < n; i++) { const std::string x = a[i]; if (x == "--mede" && i + 1 < n) mede = atof(a[++i]); else if (x == "--foto" && i + 1 < n) foto = a[++i]; else if (x == "--vista" && i + 1 < n) so = atoi(a[++i]); else if (x == "--4k") k4 = true; else if (x == "--depura") dep = true; else if (x == "--tam" && i + 2 < n) { w = atoi(a[++i]); h = atoi(a[++i]); } else dir = x; }
        Jogo j(dir, w, h, dep, k4); j.anda(.001); return !foto.empty() ? j.fotos(foto) : mede > 0 ? j.mede(mede, so) : j.joga();
    } catch (const std::exception &e) { std::fprintf(stderr, "ERRO: %s\n", e.what()); return 1; }
}
