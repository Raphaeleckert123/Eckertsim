// Roteiros filmados em Guaporé, incluidos dentro de Jogo::trailer(). Com --mans: as 24 Horas, do fim de tarde a bandeirada. Sem: o temporal visto do drone, com a corrida ao fundo.
using P3 = std::array<double, 3>;      // s ao longo da pista a partir do carro, lateral (m, positivo a esquerda), altura (m)
auto drone = [&](int i, P3 o0, P3 o1, P3 a0, P3 a1, float fov) -> Cam { return [=, this](double u) { const double q = u * u * (3 - 2 * u), s = t_.c[i].s; auto w = [&](const P3 &a, const P3 &b) { return em(s + a[0] + (b[0] - a[0]) * q, a[1] + (b[1] - a[1]) * q, a[2] + (b[2] - a[2]) * q); }; return Camera{M4::olha(w(o0, o1), w(a0, a1)), fov}; }; };      // voa com o carro i
auto voa = [&](double s, P3 o0, P3 o1, P3 a0, P3 a1, float fov) -> Cam { return [=](double u) { const double q = u * u * (3 - 2 * u); auto w = [&](const P3 &a, const P3 &b) { return em(s + a[0] + (b[0] - a[0]) * q, a[1] + (b[1] - a[1]) * q, a[2] + (b[2] - a[2]) * q); }; return Camera{M4::olha(w(o0, o1), w(a0, a1)), fov}; }; };      // voa sobre um ponto da pista
auto chuva = [&](double pico, double h0, double h1) { return [this, pico, h0, h1](double u) { op_.hora = h0 + (h1 - h0) * u; sim_.cena(-4500, 5000, pico, 0, false); }; }; auto espera = [&](double t) { pula([] { return false; }, t); };
double curva = 600; { double m = 0; for (double s = 520; s < 1500; s += 10) { const F3 a = unit(em(s + 25, 0, 0) - em(s, 0, 0)), b = unit(em(s + 60, 0, 0) - em(s + 35, 0, 0)); const double k = 1 - dot(a, b); if (k > m) { m = k; curva = s; } } } const double fora = dot(em(curva + 90, 0, 0) - em(curva, 0, 0), em(curva, 8, 0) - em(curva, 0, 0)) > 0 ? -1 : 1; std::printf("curva em s %.0f, fora %+.0f\n", curva, fora);
if (std::getenv("ECKERT_CHURRASCO")) {      // o churrasco no morro do Radiador, com a corrida passando embaixo
    auto chur = [&](P3 o0, P3 o1, P3 a0, P3 a1, float fov, double h) { op_.hora = h; sim_.arruma(8, 2010, 17); espera(.1); filma(3, MIC_TRACK, false, 1.5, voa(2105, o0, o1, a0, a1, fov), hora(h, h + .01)); };
chur({-.75, -18.95, 1.72}, {-.95, -18.75, 1.5}, {-.25, -17.5, 1.02}, {-.45, -17.1, 1.05}, 46, 17.3); chur({-2.6, -20.2, 1.9}, {-1.9, -19.4, 1.9}, {.6, -16, .7}, {.5, -14, .6}, 54, 17.4);
    v.fecha(); return 0; }
if (std::getenv("ECKERT_VEL")) {      // so velocidade: o jogador lidera, com pista limpa na frente
    auto poe = [&](double s, double t) { sim_.arruma(0, s, 13); espera(t); }; auto passa = [&](double ds, double lat, double h, float fov) { const double s = t_.c[0].s + ds; filma(1.5, MIC_TRACK, false, .05, fixa(em(s, lat, h), em(s, lat, h), em(s - 40, 1, .6), em(s - 22, 1, .6), fov), hora(16.6, 16.61)); };
    op_.hora = 16.6; poe(2650, 7); filma(2.5, MIC_COCKPIT, true, .05, nullptr); filma(2, MIC_REAR, true, .05, carro(0, {-.9f, .75f, -5.2f}, {0, .5f, 6}, 72, {.5f, -.1f, .5f}));
    poe(2650, 7); passa(95, 6.1, .35, 46); filma(1.5, MIC_TRACK, false, .1, beira(0, 1.5 * B, .6, -7, .8, 6)); filma(2, MIC_REAR, true, .05, carro(0, {1.55f, .05f, .1f}, {1.2f, .15f, 5}, 74));
    poe(2650, 8); filma(2, MIC_TRACK, true, .05, drone(0, {-13, 5, 3.2}, {6, 4, 1.2}, {8, 0, .4}, {0, 0, .4}, 62)); filma(2, MIC_REAR, true, .05, carro(0, {.9f, .5f, 4.6f}, {0, .35f, -3}, 60, {-.9f, .05f, -.4f}));
    poe(curva - 420, 7); filma(2, MIC_TRACK, false, .05, beira(0, 2 * B, .7, 7, .6, 5)); filma(2, MIC_COCKPIT, true, .05, nullptr); poe(1500, 7); filma(2, MIC_TRACK, true, .05, drone(0, {-9, 0, 5}, {-7, 0, 2.4}, {10, 0, .3}, {12, 0, .3}, 70)); filma(2, MIC_REAR, true, .05, carro(0, {-1.55f, .05f, .1f}, {-1.2f, .15f, 5}, 74));
    op_.hora = 22; poe(2650, 7); filma(2, MIC_COCKPIT, true, .05, nullptr, hora(22, 22.01)); filma(2, MIC_TRACK, false, .05, beira(0, 2 * B, .6, 7, .7, 6), hora(22, 22.01)); poe(2650, 7); filma(2, MIC_REAR, true, .05, carro(0, {.9f, .7f, -5.2f}, {0, .5f, 6}, 70), hora(22, 22.01));
    op_.hora = 17.5; sim_.cena(-4500, 5000, 22, 420, true); poe(2650, 7); filma(2, MIC_TRACK, false, .05, beira(0, 2 * B, .65, 7, .7, 6), chuva(22, 17.5, 17.51)); filma(2, MIC_REAR, true, .05, carro(0, {-.9f, .6f, -5.6f}, {0, .5f, 6}, 66), chuva(22, 17.5, 17.51)); filma(2, MIC_COCKPIT, true, .3, nullptr, chuva(22, 17.5, 17.51));
    v.fecha(); return 0; }
if (!op_.mans) {      // o temporal, do drone
    op_.hora = 15.5; sim_.cena(-4500, 5000, 30, 600, true); sim_.arruma(6, 2860, 18); espera(2.5); const auto ch = chuva(30, 15.5, 15.6);
    filma(3, MIC_TRACK, false, .5, voa(120, {-70, 34, 46}, {-20, 17, 2.2}, {60, 0, 0}, {60, 2, 1}, 58), ch);
    filma(2.5, MIC_TRACK, false, .3, drone(4, {-34, 13, 7}, {-14, 9, 2.4}, {10, 0, .6}, {12, 0, .6}, 56), ch);
    sim_.arruma(8, curva - 90, 16); espera(.6);
    filma(2.5, MIC_TRACK, false, .2, voa(curva, {30, fora * 26, 1.0}, {4, fora * 13, .7}, {-60, 0, .8}, {-22, 0, .8}, 50), ch);
    filma(2, MIC_TRACK, false, .2, drone(6, {-6, 0, 26}, {-24, 0, 17}, {8, 0, 0}, {14, 0, 0}, 52), ch);
    sim_.arruma(5, 1500, 26); espera(2);
    filma(2.5, MIC_TRACK, false, .2, drone(5, {24, -12, 1.6}, {30, -9, 5.5}, {0, 0, .6}, {-20, 0, .4}, 50), ch);
    filma(1.5, MIC_REAR, true, .4, carro(0, {.9f, .7f, -6.6f}, {0, .5f, 4}, 54, {-1.2f, .2f, .8f}), ch);
    sim_.arruma(7, 2400, 18); espera(.6);
    filma(3, MIC_TRACK, false, .2, voa(2480, {60, -20, .8}, {-10, -13, 1.4}, {-50, 0, 1.2}, {-70, 0, 1}, 54), chuva(32, 17.2, 17.3));
    filma(2, MIC_COCKPIT, true, .8, nullptr, chuva(35, 17.4, 17.45));
    op_.hora = 19; sim_.arruma(8, 2960, 18); espera(.6);
    filma(2.5, MIC_TRACK, false, .3, voa(120, {40, 8.5, .9}, {20, 10, 3.2}, {-50, 0, .8}, {-60, 0, .8}, 46), chuva(30, 19, 19.02));
    filma(2.5, MIC_TRACK, false, .3, drone(3, {-30, 6, 6}, {-16, 4, 3}, {14, 0, .5}, {16, 0, .5}, 54), chuva(30, 19.2, 19.22));
    filma(4, MIC_TRACK, false, .3, drone(6, {-20, 8, 5}, {-90, 40, 52}, {20, 0, 0}, {60, 0, 0}, 58), chuva(30, 19.3, 19.35));
} else {
    // Fim de tarde: o grid inteiro na reta
    op_.hora = 17.3; sim_.arruma(10, 2990, 12); espera(1.5);
    filma(3.5, MIC_TRACK, false, .2, voa(0, {190, 26, 30}, {90, 14, 9}, {-60, 0, 0}, {-120, 0, 0}, 58), hora(17.3, 17.35));
    filma(1.5, MIC_TRACK, false, .1, beira(frente(0, 20), 1.5 * B, .8, 8.6, .7, 5), hora(17.4, 17.42)); filma(1, MIC_REAR, true, .1, carro(0, {-1.9f, .5f, 3.4f}, {.1f, .35f, -2.6f}, 52, {.3f, .1f, .5f}));
    sim_.arruma(20, curva - 60, 13); espera(1); filma(3, MIC_TRACK, false, .1, voa(curva, {-30, fora * 42, 34}, {40, fora * 30, 20}, {10, 0, 0}, {-30, 0, 0}, 60), hora(17.6, 17.7)); filma(1.5, MIC_COCKPIT, true, .3, nullptr, hora(17.8, 17.82));
    // Anoitece e a chuva chega
    op_.hora = 18.6; sim_.cena(-4500, 5000, 40, 420, true); sim_.arruma(12, 2300, 16); espera(2.5);
    filma(2.5, MIC_TRACK, false, .3, voa(2480, {60, -20, 1}, {0, -13, 1.6}, {-50, 0, 1}, {-70, 0, 1}, 54), chuva(45, 18.6, 18.8)); filma(1.5, MIC_REAR, true, .3, carro(0, {.9f, .7f, -6.6f}, {0, .5f, 4}, 54, {-1.2f, .2f, .8f}), chuva(45, 19, 19.02));
    op_.hora = 23; sim_.arruma(12, 1900, 15); espera(1.5); filma(2.5, MIC_TRACK, false, .3, drone(6, {-26, 6, 5}, {-14, 4, 2.6}, {14, 0, .5}, {16, 0, .5}, 54), chuva(35, 23, 23.02)); filma(1.5, MIC_COCKPIT, true, .6, nullptr, chuva(45, 23.1, 23.12));
    // Acidente na madrugada, safety car e a fila de 50
    sim_.cena(9000, 5000, 1, 0, false); op_.hora = 3; sim_.arruma(9, curva - 60, 26); espera(1); { const int j = frente(0, 45); sim_.escapa(j, curva - 25, 0, 42, -fora * -16); t_ = sim_.tela(0); const F3 o = em(curva + 45, fora * 7, 1.8);
      filma(2.5, MIC_TRACK, false, 0, [this, j, o](double u) { const F3 p = t_.c[j].m.linha(3); return Camera{M4::olha(o, p), 60 - 12 * (float)u}; }, hora(3, 3.02)); std::printf("acidente: parou em s %.0f lat, %.0f km/h\n", t_.c[j].s, t_.c[j].v * 3.6); sim_.quebra(j, 2); const F3 c = t_.c[j].m.linha(3);
      filma(1.5, MIC_TRACK, false, .1, [c](double u) { const float a = .4f + .7f * (float)u; return Camera{M4::olha(c + F3{8 * std::cos(a), 1.7f + .8f * (float)u, 8 * std::sin(a)}, c + F3{0, .3f, 0}), 54}; }, hora(3.05, 3.06)); }
    saiu_sc(); filma(1.5, MIC_TRACK, false, .05, do_sc({1.6f, 1.6f, 7.5f}, {0, .7f, -.5f}, 50, {-.8f, .5f, 1.5f}), hora(3.2, 3.22)); fila_sc(420);
    filma(2, MIC_TRACK, false, .05, do_sc({-3.5f, 3.4f, 13}, {.5f, .6f, -14}, 46, {1.5f, 2.2f, 5}), hora(3.6, 3.62)); { int k = 0; double m = 1e18; for (int i = 0; i < (int)t_.c.size(); i++) { const F3 d = t_.c[i].m.linha(3) - sc(); if (dot(d, d) < m) { m = dot(d, d); k = i; } } filma(3, MIC_TRACK, false, .05, drone(k, {30, 10, 9}, {60, 34, 42}, {-30, 0, 0}, {-90, 0, 0}, 58), hora(3.7, 3.72)); } sim_.quebra(0, 6);
    // Amanhecer contra a luz
    double sa = 0; { const F3 sol = Ceu::da_hora(6.3, -28.8).sol; double m = -9; for (double s = 0; s < L; s += 10) { const F3 d = unit(em(s + 130, 0, 0) - em(s, 0, 0)), e = unit(em(s + 65, 0, 0) - em(s, 0, 0)); const double k = -dot(unit(F3{sol.x, 0, sol.z}), d) + 2 * dot(d, e); if (k > m) { m = k; sa = s; } } }
    op_.hora = 5.3; sim_.arruma(14, sa - 40, 15); espera(2.5); { const F3 sol = Ceu::da_hora(6.3, -28.8).sol, h_ = unit(F3{sol.x, 0, sol.z}), o = em(sa + 130, 7, 2.2); filma(4, MIC_TRACK, false, .3, fixa(o + F3{0, 1, 0}, o + F3{0, 8, 0}, o + h_ * 100 + F3{0, 14, 0}, o + h_ * 100 + F3{0, 17, 0}, 56), hora(5.35, 6.75)); }
    op_.hora = 10; sim_.arruma(8, 1500, 14); espera(2); filma(2, MIC_TRACK, false, .1, drone(6, {-30, 14, 9}, {18, 11, 2}, {8, 0, .5}, {-6, 0, .5}, 54), hora(10, 10.05)); filma(1.5, MIC_REAR, true, .1, carro(0, {2.4f, .6f, 5.4f}, {0, .5f, -2}, 52, {-.8f, .1f, .4f}));
    // Bandeirada no fim da tarde seguinte
    op_.hora = 17; sim_.arruma(3, 2760, 16); auto lider = [&] { int k = 0; for (int i = 0; i < (int)t_.c.size(); i++) if (t_.c[i].lugar == 0) k = i; return k; }; pula([&] { const double s = t_.c[lider()].s; return s > 2890 && s < 2930; }, 90); sim_.ultima_volta(); std::printf("lider %d em s %.0f\n", lider(), t_.c[lider()].s);
    filma(3, MIC_TRACK, false, 0, voa(0, {22, 7.5, 1.3}, {30, 8, 5}, {-40, 0, 1}, {-30, 0, .6}, 50), hora(17, 17.02)); filma(3.5, MIC_TRACK, false, .05, voa(0, {60, 14, 9}, {160, 40, 55}, {-40, 0, 0}, {-90, 0, 0}, 60), hora(17.1, 17.2));
}
