// Som de dentro do MC40 em giro parado, para comparar com data/som/mc50_taruma.json (tools/som/compara_dentro.py). dentro_dump <saida.f32> <rpm> <acelerador> <microfone 0-3> [nove ganhos da cama]
#include <cstdio>
#include <cstdlib>
#include "sound.h"
int main(int n, char **a) { RaceSound S; if (n > 14) S.solto = atof(a[14]); if (n > 15) S.folga = atof(a[15]); if (n > 16) S.grita = atof(a[16]); for (int k = 0; k < RaceSound::NC && n > 5 + k; k++) S.cama[k] = atof(a[5 + k]); FILE *f = fopen(a[1], "wb"); if (!f) return 9; const Mic m = (Mic)atoi(a[4]); for (int i = 0; i < 480; i++) { SoundCar c; c.pos = {0, 0, .4}; c.fwd = {1, 0, 0}; c.vel = {50, 0, 0}; c.rpm = atof(a[2]); c.thr = atof(a[3]); c.gear = 4; c.cyl = 4; c.rmax = 7900; std::vector<SoundCar> cs{c}; float b[1600]; S.render(cs, m, {-6, m == MIC_TRACK ? 8. : 0., 1.2}, {1, 0, 0}, {0, 0, 0}, 800, b); if (i >= 120) for (int j = 0; j < 800; j++) { const float x = b[2 * j]; fwrite(&x, 4, 1, f); } } fclose(f); return 0; }
