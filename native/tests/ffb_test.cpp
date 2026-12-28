// Teste do FFB novo (so o que mudou): Mz, geometria viva, textura, coluna, assistencia, perfis.
#include <cassert>
#include <cmath>
#include <cstdio>
#include "../src/fisica/ffb.h"
int main() {
    assert(ffb_mz_trail(.028, 0, 0) > .027); assert(ffb_mz_trail(.028, 1, 0) < .008); assert(ffb_mz_trail(.028, .5, .12) < ffb_mz_trail(.028, .5, 0));
    assert(ffb_scrub_vivo(.01, .05, 0) > .01); assert(ffb_caster_vivo(.12, .05) > .12); assert(ffb_trail_mech_vivo(.018, .05) > .018);
    assert(std::fabs(ffb_textura(0, 0, 30, 0, 1, 1)) < 1e-9); assert(std::fabs(ffb_textura(2, 0, 30, 0, 1, 1)) > .5);
    ColunaElastica col; double x = 0; for (int i = 0; i < 2000; i++) x = col.passo(10, .0005, 6000); assert(std::fabs(x - 10) < .5);
    assert(ffb_assistencia(0, 0) == 1); assert(ffb_assistencia(.35, 0) < .7); assert(ffb_assistencia(.35, 60) > .9);
    int n; const PerfilBase *p = perfis_base(n); assert(n == 5 && p[4].detalhe > p[1].detalhe);
    std::printf("ffb_test OK\n"); return 0;
}
