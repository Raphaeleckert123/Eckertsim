// Filma um roteiro em texto (ECKERT_ROTEIRO), em qualquer pista e campeonato. Uma ordem por linha:
//   hora H | poe LUGAR S VAO ESPERA | chuva MM_H | seco
//   plano COMPASSOS dentro | preso D  o o o  a a a  fov  v v v | drone D  o0 o1 a0 a1 fov | voa S  o0 o1 a0 a1 fov | beira D ONDE LAT ALTURA LARGURA      (D: carro a D metros do jogador; 0: o jogador)
using P3 = std::array<double, 3>; std::ifstream rt(std::getenv("ECKERT_ROTEIRO")); std::string linha; double chove = 0, h_ = 15;
auto qual = [&](double d) { return d == 0 ? 0 : frente(0, d); }; auto lerp = [](const P3 &a, const P3 &b, double q) { return P3{a[0] + (b[0] - a[0]) * q, a[1] + (b[1] - a[1]) * q, a[2] + (b[2] - a[2]) * q}; };
auto ceu = [&](double) { op_.hora = h_; if (chove > 0) sim_.cena(-4500, 5000, chove, 0, false); };
while (std::getline(rt, linha)) {
    std::istringstream q(linha); std::string o; if (!(q >> o) || o[0] == '#') continue; auto x = [&] { double v_ = 0; q >> v_; return v_; }; auto p3 = [&] { P3 p; for (double &z : p) z = x(); return p; }; auto f3 = [&] { const P3 p = p3(); return F3{(float)p[0], (float)p[1], (float)p[2]}; };
    if (o == "hora") { h_ = x(); op_.hora = h_; }
    else if (o == "chuva") { chove = x(); sim_.cena(-4500, 5000, chove, 420, true); }
    else if (o == "seco") { chove = 0; sim_.cena(9000, 5000, 1, 0, false); }
    else if (o == "poe") { const int k = (int)x(); const double s = x(), v_ = x(), e = x(); sim_.arruma(k, Autopilot::wrap(s, L), v_); livre_ = false; vista_ = 3; for (int i = 0; i < e * 60; i++) { ceu(0); anda(); if (i % 15 == 0) quadro(.25, false); else t_ = sim_.tela(0); } }
    else if (o == "plano") { const double c_ = x(); std::string t; q >> t;
        if (t == "dentro") filma(c_, MIC_COCKPIT, true, .1, nullptr, ceu);
        else if (t == "preso") { const int i = qual(x()); const F3 a = f3(), b = f3(); const float f = (float)x(); filma(c_, MIC_REAR, true, .1, carro(i, a, b, f, f3()), ceu); }
        else if (t == "beira") { const int i = qual(x()); const double on = x(), la = x(), al = x(); filma(c_, MIC_TRACK, false, .05, beira(i, c_ * B, on, la, al, (float)x()), ceu); }
        else { const bool solto = t == "voa"; const double d = x(); const int i = solto ? 0 : qual(d); const P3 a = p3(), b = p3(), c = p3(), e = p3(); const float f = (float)x(); filma(c_, MIC_TRACK, !solto, .1, [=, this](double u) { const double w = u * u * (3 - 2 * u), s = solto ? d : t_.c[i].s; const P3 m = lerp(a, b, w), n_ = lerp(c, e, w); return Camera{M4::olha(em(s + m[0], m[1], m[2]), em(s + n_[0], n_[1], n_[2])), f}; }, ceu); } }
}
v.fecha(); std::printf("trailer: %d quadros, %.1f s, feito em %.0f s\n", n, n / 60., relogio() - t0); return 0;
