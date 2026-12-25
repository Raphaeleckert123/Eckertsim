// Eckert Sim no motor proprio. Uso: motor [pasta game] [--foto pasta] [--telas pasta] [--mede seg] [--carros n] [--pista id] [--carro id] [--vista 0-4] [--tam w h] [--4k] [--depura]
#include "jogo.h"
int main(int n, char **a) {
    bool quieto = false;
    CoInitializeEx(nullptr, COINIT_MULTITHREADED); try {
        Jogo::Opcoes o; bool telas = false, prova = false; for (int i = 1; i < n; i++) { const std::string x = a[i]; if (x == "--foto" || x == "--telas" || x == "--mede" || x == "--prova" || x == "--video") quieto = true; } for (int i = 1; i < n; i++) { const std::string x = a[i]; const bool v = i + 1 < n; if (x == "--mede" && v) o.mede = atof(a[++i]); else if (x == "--hora" && v) o.hora = atof(a[++i]); else if (x == "--foto" && v) o.foto = a[++i]; else if (x == "--telas" && v) { o.foto = a[++i]; telas = true; } else if (x == "--vista" && v) o.vista = atoi(a[++i]); else if (x == "--carros" && v) o.carros = atoi(a[++i]); else if (x == "--pista" && v) o.pista = a[++i]; else if (x == "--carro" && v) o.carro = a[++i]; else if (x == "--pontos" && v) o.pontos = a[++i]; else if (x == "--arvores-velhas") o.velhas = true; else if (x == "--4k") o.so4k = true; else if (x == "--video" && v) { o.video = a[++i]; } else if (x == "--mudo") o.mudo = true; else if (x == "--prova") prova = o.mudo = true; else if (x == "--depura") o.depura = true; else if (x == "--tam" && i + 2 < n) { o.w = atoi(a[++i]); o.h = atoi(a[++i]); } else o.dir = x; }
        Jogo j(o); return !o.video.empty() ? j.grava() : prova ? j.prova() : telas ? j.telas() : !o.foto.empty() ? j.fotos() : o.mede > 0 ? j.mede() : j.joga();
    } catch (const std::exception &e) { std::fprintf(stderr, "ERRO: %s\n", e.what()); if (!quieto) MessageBoxA(nullptr, e.what(), "Eckert Sim", MB_ICONERROR); return 1; }
}
