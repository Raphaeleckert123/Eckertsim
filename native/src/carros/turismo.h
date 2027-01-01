// GUIA DE LEITURA -- Turismo de tracao dianteira: Turismo 1.4, MBR2000 e Turismo Nacional BR, com as mesmas sete carrocerias (fichas fisicas)
// Simula: carro de rua preparado pelo regulamento de 2026 de cada categoria. Unidades: as de CarSpec.
// Publicado (regulamentos lidos em 31/12/2026, docs/turismo.md):
//   1.4: 930 kg com piloto, motor Chevrolet 1.4 8V (77,6 x 73,4 mm, taxa 13:1), cambio Chevrolet com 2a 47/22, 3a 41/29, 4a 37/33, 5a 33/37 e diferencial 69/16, 185/60-14, sem ABS, disco na frente e tambor atras, mola dianteira de 300 a 500 lb.
//   MBR2000: 1.010 kg com piloto, Toyota 3ZR-FE 2.0, cambio VW MQ200 com 3a 1,28, 4a 0,97, 5a 0,82 e diferencial 4,18, sem autoblocante e sem ABS, roda 15 x 6.
//   TNBR: 1.040 kg com piloto, 2.0 16V de 200 cv e 24,8 kgfm, Sadev de 6 marchas com borboleta, 195/50 R15.
// Medido no modelo: entre-eixos e bitolas. (E): potencia da 1.4 e da MBR, giro maximo, 1a e 2a da MBR, marchas da TNBR, CG, inercias, molas, arrasto e aderencia.
// Referencia: Taruma, 1.4 em 1:19,6 (pole de 04/2025) e TNBR em 1:17,96 (recorde de corrida de 2023, cambio antigo). O piloto automatico usa uns 88% do limite; tempos medidos em docs/turismo.md
#pragma once
#include <initializer_list>
#include <string>
#include <utility>
#include <vector>
struct Carroceria { double eixos, bf, br, frente, cg, cda; const char *sil = "turismo_polo"; };      // entre-eixos e bitolas (m), peso na frente, altura do CG (m), arrasto (m2)
inline CarSpec turismo_base(const Carroceria &k) {
    CarSpec c; c.sil = &silhueta(k.sil); c.fwd = true; c.wheelbase = k.eixos; c.track_f = k.bf; c.track_r = k.br; c.front = k.frente; c.cg = k.cg; c.cda = k.cda; c.stagger = 0; c.jack = 0; c.hybrid = 0;
    c.ixx = 290; c.iyy = 1180; c.izz = 1320; c.mu_f = 32; c.mu_r = 26; c.rf = c.rr = .289; c.iw_f = .85; c.iw_r = .75;
    c.kf = 62e3; c.kr = 46e3; c.cf = 4200; c.cr = 3600; c.arb_f = 22e3; c.arb_r = 2e3; c.kt = 205e3; c.ct = 450;      // varredura em Taruma (31/12/2026): com a traseira mais dura que isto o carro sai de traseira antes da frente
    c.cla = .02; c.aero_front = .5; c.q_ref = 1200; c.dobra = 0; c.sujo_f = c.sujo_r = .05; c.teme = .3;      // sem asa: quase nao perde nada no ar sujo, e o vacuo ajuda
    c.larg_f = c.larg_r = .185; c.perfil_f = c.perfil_r = .60; c.peak_a = .105; c.peak_k = .095; c.relax_y = .38; c.relax_x = .16; c.fz0 = 3000; c.load_sens = .11;
    c.spool = false; c.lsd_pre = 0; c.lsd_k = 0; c.abs = c.tc = 0; c.brake_front = .885; c.steer_ratio = 14.5; c.steer_lock = 7.8; c.raio_scrub = .012; c.caster = .07;
    c.cam_fab_f = -.0611; c.cam_fab_r = -.0349; c.cyl = 4; c.ie = .13; c.eff = .92; c.rpm_idle = 950; c.tanque = 45; c.margem = .85;
    c.uso = .88; c.freia = .80; c.traciona = .80; c.cautela = .95; c.t_bom = 78; c.janela = 20; c.queda = 42; c.esquenta = 1; c.gasta = .75; c.som = SOM_MINELLI;      // som emprestado: 4 cilindros 8V; proprio ainda por fazer
    c.cambio = 1; c.marchas = 5; c.emb_ponto = .45; c.emb_cap = 330; c.down_at = .94; return c;
}
inline void marchas_de(CarSpec &c, std::initializer_list<double> g, double dif) { int i = 0; double u = 1; for (double x : g) if (i < 6) c.gear[i++] = (u = x) * dif; while (i < 6) c.gear[i++] = u * dif; }
inline CarSpec turismo14(const Carroceria &k) {
    CarSpec c = turismo_base(k); c.mass = 930 + .79 * .5 * 30; c.tanque = 30; c.power = 90e3; c.torque_max = 148; c.rpm_max = 6700; marchas_de(c, {43. / 13, 47. / 22, 41. / 29, 37. / 33, 33. / 37}, 69. / 16);
    c.mu = 1.32; c.brake = 4300; return c;
}
inline CarSpec mbr2000(const Carroceria &k) {
    CarSpec c = turismo_base(k); c.mass = 1010 + .79 * .5 * 40; c.tanque = 40; c.power = 121e3; c.torque_max = 200; c.rpm_max = 6900; marchas_de(c, {3.45, 1.95, 1.28, .97, .82}, 4.18);
    c.mu = 1.32; c.larg_f = c.larg_r = .195; c.perfil_f = c.perfil_r = .50; c.rf = c.rr = .288; c.brake = 4800; c.kf = 68e3; c.kr = 50e3; c.emb_cap = 420; return c;
}
inline CarSpec tnbr(const Carroceria &k) {
    CarSpec c = turismo_base(k); c.mass = 1040 + .75 * .5 * 40; c.tanque = 40; c.power = 147e3; c.torque_max = 243; c.rpm_max = 7300; c.cambio = 0; c.marchas = 6; marchas_de(c, {2.92, 2.12, 1.65, 1.36, 1.16, 1.0}, 4.05);
    c.mu = 1.34; c.larg_f = c.larg_r = .195; c.perfil_f = c.perfil_r = .50; c.rf = c.rr = .288; c.brake = 5400; c.kf = 78e3; c.kr = 57e3; c.cf = 5000; c.cr = 4300; c.arb_f = 27e3; c.lsd_pre = 40; c.lsd_k = .22; c.emb_cap = 480; return c;      // autoblocante: o regulamento nao fala; (E)
}
inline Carroceria corpo_polo() { return {2.565, 1.515, 1.538, 0.63, 0.5, 0.7, "turismo_polo"}; }
inline CarSpec t14_polo_spec() { return turismo14(corpo_polo()); } inline CarSpec mbr_polo_spec() { return mbr2000(corpo_polo()); } inline CarSpec tnbr_polo_spec() { return tnbr(corpo_polo()); }
inline Carroceria corpo_ka() { return {2.491, 1.475, 1.482, 0.63, 0.51, 0.7, "turismo_ka"}; }
inline CarSpec t14_ka_spec() { return turismo14(corpo_ka()); } inline CarSpec mbr_ka_spec() { return mbr2000(corpo_ka()); } inline CarSpec tnbr_ka_spec() { return tnbr(corpo_ka()); }
inline Carroceria corpo_etios() { return {2.46, 1.462, 1.477, 0.63, 0.51, 0.71, "turismo_etios"}; }
inline CarSpec t14_etios_spec() { return turismo14(corpo_etios()); } inline CarSpec mbr_etios_spec() { return mbr2000(corpo_etios()); } inline CarSpec tnbr_etios_spec() { return tnbr(corpo_etios()); }
inline Carroceria corpo_onix() { return {2.551, 1.517, 1.517, 0.63, 0.5, 0.69, "turismo_onix"}; }
inline CarSpec t14_onix_spec() { return turismo14(corpo_onix()); } inline CarSpec mbr_onix_spec() { return mbr2000(corpo_onix()); } inline CarSpec tnbr_onix_spec() { return tnbr(corpo_onix()); }
inline Carroceria corpo_onix_sedan() { return {2.6, 1.512, 1.503, 0.62, 0.5, 0.67, "turismo_onix_sedan"}; }
inline CarSpec t14_onix_sedan_spec() { return turismo14(corpo_onix_sedan()); } inline CarSpec mbr_onix_sedan_spec() { return mbr2000(corpo_onix_sedan()); } inline CarSpec tnbr_onix_sedan_spec() { return tnbr(corpo_onix_sedan()); }
inline Carroceria corpo_celta() { return {2.443, 1.392, 1.401, 0.63, 0.49, 0.69, "turismo_celta"}; }
inline CarSpec t14_celta_spec() { return turismo14(corpo_celta()); } inline CarSpec mbr_celta_spec() { return mbr2000(corpo_celta()); } inline CarSpec tnbr_celta_spec() { return tnbr(corpo_celta()); }
inline Carroceria corpo_corsa() { return {2.443, 1.359, 1.397, 0.63, 0.48, 0.7, "turismo_corsa"}; }
inline CarSpec t14_corsa_spec() { return turismo14(corpo_corsa()); } inline CarSpec mbr_corsa_spec() { return mbr2000(corpo_corsa()); } inline CarSpec tnbr_corsa_spec() { return tnbr(corpo_corsa()); }
// Ordem usada pelo menu (spec 15 em diante) e pela rede
inline const std::vector<std::pair<const char *, CarSpec (*)()>> &turismos() { static const std::vector<std::pair<const char *, CarSpec (*)()>> V = {{"t14_polo", t14_polo_spec}, {"mbr_polo", mbr_polo_spec}, {"tnbr_polo", tnbr_polo_spec}, {"t14_ka", t14_ka_spec}, {"mbr_ka", mbr_ka_spec}, {"t14_etios", t14_etios_spec}, {"mbr_etios", mbr_etios_spec}, {"tnbr_etios", tnbr_etios_spec}, {"t14_onix", t14_onix_spec}, {"mbr_onix", mbr_onix_spec}, {"tnbr_onix", tnbr_onix_spec}, {"t14_onix_sedan", t14_onix_sedan_spec}, {"mbr_onix_sedan", mbr_onix_sedan_spec}, {"tnbr_onix_sedan", tnbr_onix_sedan_spec}, {"t14_celta", t14_celta_spec}, {"mbr_celta", mbr_celta_spec}, {"t14_corsa", t14_corsa_spec}, {"mbr_corsa", mbr_corsa_spec}}; return V; }
