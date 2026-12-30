// Replay estilo iRacing + analise ingame + compartilhamento + triple/VR:
// grava, toca (play/seek/velocidade/incidente), salva/carrega, tabela,
// analise por volta com delta, pacote opt-in remontado fora de ordem e
// matematica de triple screen/VR.
#include "../../engine/src/jogo/replay.h"
#include "../../engine/src/jogo/analise.h"
#include "../../engine/src/jogo/telas.h"
#include <cassert>
#include <cmath>
#include <cstdio>
int main() {
    Replay r; r.hz = 20; r.comeca(100, "taruma", {"Voce", "#12"});
    for (int i = 0; i <= 400; i++) {
        CarroReplay a, b;
        a.x = i * 1.5f; a.v = 30; a.lugar = 1; a.volta = i / 200; a.andou = i * 1.5f; a.melhor = 67.1f;
        b.x = i * 1.4f; b.z = 4; b.v = 28; b.lugar = 2; b.volta = i / 200; b.andou = i * 1.4f;
        if (i == 200) { a.flags = 4; a.v = 18; a.guinada = .8f; }  // contato+rodada
        r.grava(100 + i / 20., {a, b});
    }
    r.para_gravar();
    assert(r.q.size() == 401 && std::fabs(r.duracao() - 20) < .01);
    assert(!r.incidentes.empty() && r.incidentes[0].carro == 0);
    r.abre(); r.tocando_play = true; r.velocidade = 2; r.avanca(1);
    assert(std::fabs(r.cursor - 2) < .01);
    r.pula(-5); assert(r.cursor == 0);
    r.muda_velocidade(1); assert(r.velocidade == 4);
    r.muda_velocidade(-8); assert(r.velocidade < 0);  // reverso
    r.velocidade = 1; r.vai(0); assert(r.proximo_incidente(1));
    assert(std::fabs(r.cursor - 8) < .1 && r.foco == 0);  // 2 s antes do incidente (t=10)
    auto quadro = r.quadro(); assert(quadro.size() == 2);
    auto tab = r.tabela(); assert(tab[0] == 0 && tab[1] == 1);
    assert(r.salva("/tmp/replay_teste.ecrpl"));
    Replay r2; assert(r2.carrega("/tmp/replay_teste.ecrpl"));
    assert(r2.q.size() == r.q.size() && r2.pista == "taruma" && r2.nomes.size() == 2);
    assert(r2.incidentes.size() == r.incidentes.size());

    Telemetria t; t.pista = "Taruma"; t.carro = "MC40";
    t.define({{"Lap Distance", "Dist", "m", {}}, {"Ground Speed", "Speed", "km/h", {}},
              {"Throttle Pedal", "ThrPed", "%", {}}, {"Brake Pedal", "BrkPed", "%", {}},
              {"ABS Active", "ABS", "", {}}, {"TC Active", "TC", "", {}}}, 50);
    t.comeca(0);
    for (int i = 0; i < 5000; i++) {  // 2 voltas: 60 s e 50 s, 3000 m
        const double tt = i / 50., volta = tt < 60 ? tt / 60 : (tt - 60) / 50;
        float v[6] = {(float)(volta * 3000), 180, 100, tt > 30 && tt < 32 ? 100.f : 0.f,
                      tt > 30 && tt < 31 ? 1.f : 0.f, 0};
        t.amostra(tt, v, 6);
    }
    t.beacons = {60.0};
    Analise an; an.monta(t);
    assert(an.voltas.size() == 2 && an.melhor_volta() == 0);  // so a completa conta
    assert(std::fabs(an.voltas[0].tempo - 60) < .1);
    const auto st = an.stats(an.canal("Speed"), an.voltas[0]);
    assert(std::fabs(st.max - 180) < .1 && std::fabs(st.media - 180) < .1);
    assert(an.serie(an.canal("Speed"), an.voltas[0]).size() > 100);
    const double d = an.delta(an.voltas[1], an.voltas[0], 1500);
    assert(d < -4 && d > -6);  // volta 2 ~5 s mais rapida no meio
    assert(an.fracao_atuando("ABS", an.voltas[0]) > .01);

    PacoteCompartilha p;
    assert(!p.monta(t, "Raphael", "", {"Speed"}));  // sem destinatario, nao sai
    assert(p.monta(t, "Raphael", "Piloto Selecionado", {"Dist", "Speed", "ThrPed", "BrkPed", "ABS", "TC"}));
    RecebeCompartilha rec;
    for (size_t i = p.pedacos(); i-- > 0;) { auto pc = p.pedaco(i); assert(rec.poe(pc.data(), pc.size())); }
    assert(rec.completo() && rec.buf == p.dados);

    Triple tr;  // 60x34 cm a 70 cm, laterais a 45 graus
    assert(tr.fov_vertical() > 25 && tr.fov_vertical() < 30);
    assert(tr.fov_horizontal_total() > 130 && tr.fov_horizontal_total() < 180);
    assert(tr.guinada_tela(0) == -45 && tr.guinada_tela(2) == 45);
    const double fv = tr.fov_para_vista_larga(5760. / 1080);
    assert(std::fabs(fv - tr.fov_vertical()) < .01);
    assert(tr.fov_horizontal_vista_larga(5760. / 1080) < tr.fov_horizontal_total());  // teto da vista unica
    Vr vr; assert(std::fabs(vr.olho_x(1) - .0315) < 1e-9);
    std::printf("REPLAY_ANALISE_OK quadros=%zu incidentes=%zu voltas=%zu fov_triple=%.0f\n",
                r.q.size(), r.incidentes.size(), an.voltas.size(), tr.fov_horizontal_total());
    return 0;
}
