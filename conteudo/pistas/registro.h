// Registro de conteudo por pista (engine x conteudo). Ainda nao ligado ao menu:
// PISTAS segue em engine/src/menu.cpp; migrar quando o menu ler daqui (pendente no contexto).
#pragma once
struct PistaConteudo { const char *id, *glb, *trk, *box; int max_carros; };
inline const PistaConteudo *pistas_conteudo(int &n) {
    static const PistaConteudo P[] = {
        {"taruma", "taruma", "game/data/taruma.trk", "game/data/taruma.box", 40},
        {"stpete", "stpete", "game/data/stpete.trk", "game/data/stpete.box", 27},
        {"longbeach", "longbeach", "game/data/longbeach.trk", "game/data/longbeach.box", 27},
        {"ims", "ims", "game/data/ims.trk", "game/data/ims.box", 33},
    };
    n = (int)(sizeof(P) / sizeof(P[0])); return P;
}
