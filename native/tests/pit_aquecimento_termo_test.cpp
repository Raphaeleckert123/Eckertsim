// Pitbox compartilhado + tempo minimo de parada + ghost no pit (multiplayer)
// + voltas de aquecimento + termico interno/carcaca do pneu (Raphael, 2026-12-29).
// Rodar: g++ -std=c++20 -I native/src -I native/src/corrida -I native/src/carro
//        -I native/src/rede -I native/src/pista -I native/src/base este arquivo
//        (da raiz do repo; le game/pistas/taruma/taruma.trk)
#include <cassert>
#include <cmath>
#include <cstdio>
#include "grade.h"
int main() {
    // ---- Termico: nominal neutro e camadas em cascata ----
    { TermoPneu t; t.inicia(95); const double rep[3] = {1. / 3, 1. / 3, 1. / 3};
      for (int k = 0; k < 1000; k++) t.passo(.01, 0, 0, 0, 0, 95, rep);
      assert(std::fabs(t.media_b() - 95) < 1e-9 && std::fabs(t.media_i() - 95) < 1e-9 && std::fabs(t.gas() - 95) < 1e-9); }
    { TermoPneu t; t.inicia(28); const double rep[3] = {.4, .35, .25};
      for (int k = 0; k < 6000; k++) t.passo(.01, 9000, 2500, 40, 14, 24, rep);      // 60 s de trabalho
      std::fprintf(stderr,"termo 60s: superficie %.1f interno %.1f carcaca %.1f gas %.1f\n", t.media_b(), t.media_i(), t.media_c(), t.gas());
      assert(t.media_b() > t.media_i() && t.media_i() > t.media_c());               // cascata superficie > interno > carcaca
      assert(t.gas() > t.media_c() && t.gas() < t.media_b());                       // pressao nao segue a superficie
      TermoPneu grande; grande.inicia(28);
      for (int k = 0; k < 6000; k++) grande.passo(.01, 9000, 2500, 40, 14, 24, rep, 1.6);
      assert(grande.media_i() < t.media_i()); }                                     // pneu maior: interno demora mais
    { Car quente; quente.cobertor = true; quente.pneus_novos(0, 80);
      Car frio; frio.cobertor = false; frio.ambiente = 24; frio.pneus_novos(0, 80);
      for (int i = 0; i < 4; i++) { assert(quente.ti[i] == 80 && quente.tc[i] == 80); assert(frio.ti[i] <= 28 && frio.tc[i] <= 28); } }
    // ---- Tempo minimo estacionario ----
    { Car c; c.tanque = 50; assert(Race::tempo_parada(c, 50, true, false) == 7);
      assert(Race::tempo_parada(c, 50, true, false, 45) == 45);
      assert(Race::tempo_parada(c, 50, false, false, 0) == 2); }
    Track tr; std::string e; if (!tr.load("game/pistas/taruma/taruma.trk", e)) { std::printf("%s\n", e.c_str()); return 1; }
    // ---- Pitbox compartilhado + ocupacao + ghost ----
    { Car me; me.c = mc40_spec(); Race R; R.laps = 10; R.rule = 0; R.carros_por_box = 2; R.setup(tr, &me, 8, 0, 5);
      assert(R.vaga_de(0) == R.vaga_de(1) && R.vaga_de(2) == R.vaga_de(3) && R.vaga_de(0) != R.vaga_de(2));
      R.carros_por_box = 1; assert(R.vaga_de(0) != R.vaga_de(1));
      R.carros_por_box = 2; R.drv[1].box = 3;                                        // outro em servico na mesma vaga
      assert(R.ocupante_box(0) == 1 && !R.vaga_livre(0)); R.drv[1].box = 0; assert(R.vaga_livre(0));
      me.na_vaga(tr, R.vaga_de(0)); R.car[1]->na_vaga(tr, R.vaga_de(1));
      R.ghost_box = true; assert(!R.fantasma_box(0, 1) && !R.fantasma_visual(1));    // local: sem ghost, solido na tela
      R.rede(1, 0); R.rem[1].on = true; assert(R.fantasma_box(0, 1));                // multiplayer no pit: ghost
      assert(R.fantasma_visual(1) && !R.fantasma_visual(0));                         // o outro translucido, o nosso solido
      R.ghost_box = false; assert(!R.fantasma_box(0, 1) && !R.fantasma_visual(1));
      R.ghost_box = true; R.car[1]->reset(tr, 1200, 0, 20); assert(!R.fantasma_box(0, 1) && !R.fantasma_visual(1)); }      // na pista: contato normal, solido
    // ---- Voltas de aquecimento (lancada): verde so depois da volta, sem contar no progresso ----
    { Car me; me.c = mc40_spec(); Race R; R.laps = 5; R.rule = 0; R.voltas_aquecimento = 1; R.setup(tr, &me, 4, 0, 5);
      for (Car *c : R.car) { c->cobertor = false; c->ambiente = 24; c->pneus_novos(0, 80); }      // pneu frio de verdade
      const double tb0 = me.tb[0]; assert(R.aquecimento_restam() == 1);
      long k = 0; while (R.phase == Race::FORM && k < 300000) { R.step(tr, nullptr); k++; }
      std::fprintf(stderr,"aquecimento: verde em %.1f s, progresso lider %.0f m, pneu %.0f -> %.0f C\n", R.clock, R.progress(0), tb0, me.tb[0]);
      assert(R.phase == Race::GREEN && R.clock > 60);                                // nao largou na formacao curta
      assert(R.progress(0) < tr.length() * .5);                                      // volta de aquecimento nao conta
      assert(me.tb[0] > tb0 + 4 && me.ti[0] >= tb0); }      // superficie sobe na volta; interno atras dela
    // ---- Le Mans com aquecimento: sai da vaga no sinal, verde so depois ----
    { Car me; me.c = mc40_spec(); Race R; R.laps = 5; R.rule = 0; R.mans = true; R.sinal = 1; R.voltas_aquecimento = 1; R.setup(tr, &me, 4, 0, 5);
      for (long k = 0; k < 4000; k++) R.step(tr, nullptr);
      assert(R.phase == Race::FORM);                                                 // 4 s: ja soltou, ainda formando
      R.drv[0].turns += 1; me.reset(tr, tr.length() - 30, 0, 30); R.drv[0].sl = me.s;
      for (long k = 0; k < 200 && R.phase == Race::FORM; k++) R.step(tr, nullptr);
      assert(R.phase == Race::GREEN && R.progress(0) < tr.length() * .5); }
    // ---- Roundtrip das regras no protocolo ----
    { rede::Largada l; l.pista = "taruma"; l.carro = "mc40"; l.n = 2; l.lugar = 0; l.nomes = {"a", "b"};
      l.r.carros_por_box = 3; l.r.tempo_min_parada = 45; l.r.ghost_box = true; l.r.troca_disco = true; l.r.voltas_aquecimento = 2;
      const rede::Bytes b = rede::escreve(l); rede::Leitor q(b.data() + 1, b.size() - 1); rede::Largada m;
      assert(rede::le(q, m) && m.r.carros_por_box == 3 && m.r.tempo_min_parada == 45 && m.r.ghost_box && m.r.troca_disco && m.r.voltas_aquecimento == 2); }
    // ---- Freio: desgaste, alerta excessivo e troca de disco de 10 min (endurance) ----
    { FreioTermico f; f.t = 500; for (long k = 0; k < 360000; k++) f.passo(1800, 90, 45, 24, 0, 0, true, .01);   // 1 h de freada forte (E)
      std::fprintf(stderr, "freio 1h: desgaste %.2f temp %.0f C\n", f.desgaste, f.t); assert(f.desgaste > .2 && f.desgaste <= 1);
      FreioTermico quente; quente.t = 800; quente.desgaste = .5; FreioTermico morno; morno.t = 500; morno.desgaste = .5;
      for (long k = 0; k < 10000; k++) { quente.passo(1800, 90, 45, 24, 0, 0, true, .01); morno.passo(1800, 90, 45, 24, 0, 0, true, .01); }
      assert(quente.desgaste > morno.desgaste);                       // disco cozinhando gasta mais rapido
      Car c; c.c = mc40_spec(); for (int i = 0; i < 4; i++) c.freio[i].desgaste = .8; assert(c.alerta_freio() && !c.freio_critico());
      c.freio[0].desgaste = .95; assert(c.freio_critico()); const double antes = c.freio[0].fator(); c.troca_discos();
      assert(c.desgaste_freio() == 0 && !c.alerta_freio()); assert(Race::tempo_parada(c, c.tanque, true, false, 0, true) == 600);   // 10 min de pit
      assert(Race::tempo_parada(c, c.tanque, true, false, 0, false) == 7); (void)antes;
      Race R; R.laps = 10; R.troca_disco = true; assert(!R.pode_trocar_disco());          // sprint: nao pode
      R.tempo_prova = 7200; assert(R.pode_trocar_disco()); R.troca_disco = false; assert(!R.pode_trocar_disco()); }   // opcional
    std::printf("PIT_AQUECIMENTO_TERMO_OK\n");
    return 0;
}
