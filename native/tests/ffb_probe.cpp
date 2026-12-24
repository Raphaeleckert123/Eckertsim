// Lista controles e le os eixos. NAO aplica forca nenhuma no volante.
#include <windows.h>
#include <cstdio>
#include "wheel_input.h"
int main() {
    SetConsoleOutputCP(CP_UTF8);
    WheelInput w; std::string e;
    if (!w.open(GetConsoleWindow(), e)) { std::printf("erro: %s\n", e.c_str()); return 1; }
    Sleep(400);
    auto v = w.devices(); std::printf("%zu dispositivo(s)\n", v.size());
    for (size_t i = 0; i < v.size(); i++) {
        auto s = w.state((int)i);
        std::printf("[%zu] %s  %s  eixos=%d botoes=%d FFB=%s lendo=%s\n    ", i, v[i].name.c_str(), v[i].id.c_str(), v[i].axes, v[i].buttons, v[i].ffb ? "sim" : "nao", s.connected ? "sim" : "nao");
        for (int k = 0; k < 8; k++) if (s.axis_mask >> k & 1) std::printf("a%d=%+.3f ", k, s.axes[k]);
        std::printf("\n");
    }
}
