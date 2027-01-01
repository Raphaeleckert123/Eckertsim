// Corrida: ate 33 carros com a mesma fisica do jogador; vacuo e turbulencia, contato entre carros e pilotos que largam em filas de 3, seguem, passam e dividem curva.
// Direcao de prova pelo regulamento da IndyCar (edicao de 10/09/2026, regras 7.1.3.3, 7.6 e 7.7): amarela congela as posicoes, fila unica atras do pace car, quem ficou entre ele e o lider da a volta,
// luzes apagadas = relargada, o lider segura o ritmo ate a zona e acelera quando decide; se nao acelerar, a verde sai no fim da zona. Voltas em amarela contam.
// (E) = estimativa: a IndyCar nao publica quanto arrasto e carga se perde por distancia ao carro da frente.
// GUIA DE LEITURA (so contato, pitbox/tempo minimo/ghost, aquecimento e parametros fisicos da corrida;
//   a pilotagem dos outros carros nao e o assunto deste guia e nao deve ser reescrita a partir dele)
// Simula, nestes temas: contato carro-carro por silhueta com mola/amortecedor, vacuo e turbulencia da esteira,
//   pitbox compartilhado com tempo minimo de parada, ghost no pit (multiplayer) e voltas de aquecimento/formacao.
// Nao simula: deformacao continua da carroceria nem contato com forma exata (pontos da silhueta, plano do chao).
// Unidades: distancia m, velocidade m/s, tempo s, forca N e torque Nm (somados em car->push/car->twist), fracoes 0 a 1.
// Onde mexer: parametros na declaracao da classe (blocos comentados abaixo), contato em touch(), aquecimento em
//   aquece()/serpente(); a mecanica do box em si mora em box.inc. Teto: coeficientes de esteira/contato sao (E).
#pragma once
#include <array>
#include <memory>
#include "manha.h"
#include "cerebro.h"
#include "autopilot.h"
#include "ia.h"
#include "campeonato.h"
#include "pecas.h"
#include "pneus.h"
#include "../rede/netcode.h"

// Pace car, caminhonetes de resgate e ambulancias: andam sobre a pista por um roteiro, sem a fisica completa.
struct Official { int via = 0; int kind = 0; double desl = 0, alvo = 14, espera = 0, rumo = 0, sai = -1, s = 0, lat = 14, v = 0, home = 0, spin = 0, wait = 0, vl = 0; int mode = 0; bool lights = false, agulha = false; };      // kind: 0 pace car, 1 caminhonete, 2 ambulancia; mode: 0 parado, 1 em servico, 2 voltando, 3 de re para a vaga; sai: onde o muro da agulha termina (-1: vaga aberta)

// Andar contra o sentido da prova: quanto tempo, quantos metros, quantas vezes ja foi punido e se o aviso esta na tela
struct Contramao { double t = 0, m = 0; int n = 0; bool aviso = false; };
struct Driver { double qn = .9, qmin = 1; bool qv = false;      // pneu frio na saida do box: aderencia normal deste carro com o pneu em regime (aprendida nas voltas antes da primeira parada) e a menor da volta em curso
    Contramao contra; double excesso = 0; bool multado = false; double preso_box = 0; int vfim = 0; double sai_vaga = 0; double mao = 0;      // ritmo de curva deste piloto em relacao aos outros (-1 a 1)
    double re = 0;      // manobrando para sair do muro (s que restam)
    double liso = 0, sulco = 0, pocas = 0, sl_ = 0, ss_ = 0, sp_ = 0; int sn_ = 0;      // ultima volta: aderencia media que teria com pneu liso e com sulco, e a parte da volta com poca; o resto e a soma da volta em curso
    double aq = 0, meio = 0, grama_d = 0, grama_e = 0;      // quanto esta serpenteando para aquecer pneu (0 a 1)
       
    double react = .2, headway = .25, bias = 0, limit = .84;          // reacao na largada (s); distancia ao da frente (s); gosto de linha (m); escorregamento da frente em que alivia
    double lat0 = 0, sbox0 = 0; int row = 0, col = 0, crash = 0; bool out = false, volta = false, visto = false; double livra = -1, bate = 0, troca = 0, still = 0, fin = 0, pen = 0, cede = 0;      // cede: quanto o piloto tirou do ritmo porque a frente escorregou; crash: 1 batido, 2 quebrado, 3 vai quebrar, 4 vai bater (em s = bate); out: ja retirado; fin: hora da chegada; pen: punicao (s)
    int jfeitas = 0, jvoltas = 0, jk = -1; double jent = -1, jquer = 0;      // paradas obrigatorias: janelas ja resolvidas (um bit cada), voltas perdidas por descumprir, janela em que entrou no box e quando; jquer: em que parte da janela o piloto da IA prefere parar (0 a 1)
    int box = 0, paradas = 0, comp = 0; double tserv = 0, serv0 = 0, enche = 0, volta_l = 0, volta_g = 0, gasto0 = 0, lit0 = 0, hbox = 5;      // box: 0 correndo, 1 vai parar, 2 entrando, 3 na vaga, 4 saindo; volta_l: litros por volta; comp: pneu que pediu
    double livre = 3, quer = 0, decide = 0, solta = 240, atras = 0, vagueia = 0, balanca = 0, fase = 0, pe = 1;      // largada: onde desfaz a coluna (m); atraso no grid (m); amplitude da oscilacao (m); ritmo dela; tempo ate o pe no fundo (s)
    double lane = 0;                            // lugar no grid (coluna 0 = por dentro)
    double arrasta = 1e9;       // desde quando esta avariado e se arrastando
    double aseg = 99;      // aceleracao que o carro da frente permite (m/s2); 99: ninguem segura
    double off = 0, voff = 0, vlim = 200, ff = 0, amax = 99, acc = 0, v0 = 0, thr = 0, cool = 0, sl = 0; int pass = -1, turns = -1, passes = 0, no = 0, ni = 0; double tno = 0, tni = 0;      // no, ni: faixas ocupadas por fora e por dentro
    double sai = 0, cam = 0, vcam = 0, es = 0, el = 0, er = 0, melhor = 0, ultima = 0, tv = 0, preso = 0; int plano = 3, giros = 0, giros0 = 0; bool limpa = false;      // sessao: hora de sair da garagem; metros no caminho dela; melhor e ultima volta; hora em que abriu a volta; voltas
    double fome = .6; ia::Personalidade pers{.5, .7, .5, .4}; ia::Estilo estilo; int pensou = 0, def_k = -1; double def_l = 0, def_q = 0; bool leve = false;      /* pensou: conta as leituras; leve: na reta, chegar no da frente se resolve tirando o pe */ ia::Equipamento eq{0, 0, 0}; bool start = true, attack = false, reta = false, up = false, dn = false;
    int faixa = 0, faixa_q = 0; double mescla = 0, troca_f = -9, anota = 0; int modo_chuva = 0; double quanto_chuva = 0, sente_l = 0, freio_chuva = 1; int tec = 0; double tec0 = 0, tec_curva = -1, curva_s = -1, piso = -99, teto = 99, ousa = 0;      // disputa.inc: tecnica em uso, desde quando, curva em que ja tentou; espaco que os vizinhos deixam; quanto arrisca nesta curva
    double erra = 0; int linhas = 0; bool na_curva = false;      // ia.h na pista mista: deslize da curva, mudancas de linha nesta reta
    int azul = 0, azul_para = -1;   // bandeira azul: 0 nenhuma, 1 cede (sprint), 2 mantem linha (endurance); azul_para: quem vem
    double g[Preview::N + 2] = {}, s0 = 0; Autopilot ap; Controls u;
};

struct Inscricao { std::string id; CarSpec c; Medida m; int classe = -1, composto = 0; };      // composto: pneu seco da inscricao (3 = rua nos P4); define a classe do Spyder/Vettore      // um carro do grid; classe: posicao em Campeonato::classes (-1: sem classe ou convidado)
class Race {
public:
    static constexpr int MAX = 100, M = Preview::N + 2; static constexpr double LEN = 5.05, WID = 1.96, H = 8, LADO = 4.5, DENTRO = 1.4;      // a coluna de dentro anda junto a linha branca interna, a de fora longe do muro
    double sozinho = 0;      // limite fixo, so para teste
    std::vector<Car *> car; std::vector<Driver> drv; std::vector<int> place;      // place[i]: posicao do carro i (0 = lider)
    // Parametros fisicos/ritmo da corrida (preencher antes do setup quando for o caso; unidades no guia do topo):
    // pace/caution = velocidade do pace car em formacao/amarela (m/s); vcurva = velocidade de curva em ar limpo (m/s)
    // e perda = fracao dela tirada pelo vacuo; antes = antecipacao da linha (m); onda = comprimento da serpente (m);
    // SEP/sep_oval = separacao lateral alvo entre carros lado a lado (m, misto/oval); vacuo/agita = forca do vacuo e
    // da turbulencia no oval (E; no misto valem os numeros fixos do calculo da esteira); cola escala a distancia ao seguir.
    // Subir vacuo/agita = seguir de perto rende/treme mais; subir SEP = carros andam mais afastados de lado.
    bool sessao = false; double clock = 0, green = -1, pace = 53, caution = 48, gap_row = 31, soft = 22, vcurva = 96, perda = .05, antes = 10, onda = 500, garra = .85, SEP = 2.65, sep_oval = 3.2, calma = .85, dupla = .965, frio = .935, varia = .006, ousa = 2.6, poupa = .98, caca = 1.01, bote = 13, seed_mao = 0, vacuo = .165, agita = .3654, cola = .4;      // vacuo e agita: forca do vacuo e da turbulencia no oval (E); cola: escala da distancia ao seguir
        // onda: metros de uma serpente (E); vcurva: velocidade de curva com ar limpo (medida, m/s); perda: quanto dela se tira por vacuo; antes: metros de antecipacao da linha
    Destrocos dest; Barreira barr; std::vector<Car *> atv_; int touches = 0; double worst = 0; struct Hit { double t, s, f; int a, b; }; std::vector<Hit> hits;
    enum Phase { FORM, GREEN, YELLOW }; Phase phase = FORM; enum Why { INCIDENT, BREAKDOWN, DEBRIS };
    int laps = 0, step_y = 0, yellows = 0, rule = 1; double raiva = .5 /* agressividade geral, 0..1 */, nivel = 1;     // nivel: potencia e velocidade de curva dos outros pilotos
    std::vector<std::array<double, 2>> est_;
    bool full = false, over = false; double t_yellow = 0, inc_s = -1, inc_lat = 0, zone_a = 2760, zone_b = 3040, azar = 0;     // laps: 0 = sem fim; rule: 0 sem safety car, 1 por incidente; full: amarela completa (box abre antes); azar: 1 = frequencia real de incidentes; zona de aceleracao entre as curvas 3 e 4 (E)
    std::vector<int> queue; std::vector<Official> crew;       // queue: ordem congelada
    bool mans = false;                                        // largada Le Mans (vagas diagonais de Taruma medidas na foto, qualquer carro; pilotos ja nos carros, ninguem corre a pe); drv.sai_vaga: hora em que o carro anda
    static constexpr double MANS_S0 = 2867.35, MANS_PASSO = 6.05, MANS_LAT = -7.45, MANS_ANG = .507; static constexpr int MANS_N = 31;
    double sinal = 5;      // Le Mans: segundos ate a bandeira
    bool na_vaga(int i) const { return mans && clock < (i == 0 && pessoa_ ? sinal : drv[i].sai_vaga); } bool pessoa_ = false;      // quem joga sai quando quiser depois da bandeira
    // Carros diferentes na mesma prova: quem monta a corrida preenche antes de setup(), um por lugar do grid (o mesmo k de grid e nomes). Vazio: todos iguais ao de quem joga
    std::vector<Inscricao> inscritos; int seco = 0; /* prova de um carro so: pneu seco de quem joga (3: radial) */ int seco_de(int i) const { return inscritos.empty() ? (car[i]->c.pneu_rua == 1 || (car[i]->c.pneu_rua == 2 && seco == 3) ? 3 : 0) : ficha_[i].composto == 2 ? 0 : ficha_[i].composto; } int camp = 0; double tempo_prova = 0; int janelas = 0;      // camp: campeonato (0 nenhum); tempo_prova: duracao em segundos (0: por voltas); janelas: paradas obrigatorias
    // Pitbox e formacao (preencher antes do setup): carros_por_box = quantos carros do grid dividem a mesma vaga
    // (1 = individual; so corrida, limitado a 1..4 no uso); tempo_min_parada = piso do tempo de servico na vaga (s,
    // 0 desliga, limitado a 600 no uso); ghost_box = no multiplayer, carro remoto e local atravessam sem contato
    // enquanto os dois estao no pit lane (fora dele o contato volta); voltas_aquecimento = voltas de formacao antes
    // da verde, descontadas do progresso quando ela sai; troca_disco so no endurance. Mecanica em box.inc.
    int carros_por_box = 2; double tempo_min_parada = 0; bool ghost_box = false; int voltas_aquecimento = 0; bool troca_disco = false;   // troca de disco permitida (so endurance)      // pitbox compartilhado (carros por vaga, so corrida), parada minima estacionaria (s), ghost no pit (so multiplayer) e voltas de formacao antes da verde
    bool aqueceu_ = false;      // voltas de aquecimento ja descontadas do progresso na verde
    // Treino online: a vaga i passa a ser de outro carro (quem entrou escolheu, ou trocou na garagem)
    void troca_modelo(int i, const Inscricao &q) { if (i < 0 || i >= (int)car.size() || i >= (int)ficha_.size()) return; const int k = lugar(i); if (k < (int)inscritos.size()) inscritos[k] = q; ficha_[i] = q; Car &c = *car[i]; c.c = q.c; c.composto = drv[i].comp = q.composto; c.tanque = std::min(c.tanque, c.c.tanque); drv[i].ap = Autopilot(); drv[i].ap.tobs = .35; drv[i].ap.pv.soft = soft; }
    const Medida &medida(int i) const { return ficha_[i].m; } int classe(int i) const { return ficha_[i].classe; } bool multiclasse() const { for (auto &f : ficha_) if (f.classe >= 0 && ficha_[0].classe >= 0 && f.classe != ficha_[0].classe) return true; return false; } const std::string &modelo_de(int i) const { return ficha_[i].id; }
    int lugar_classe(int i) const { int k = 0; for (int j = 0; j < (int)car.size(); j++) k += j != i && ficha_[j].classe == ficha_[i].classe && place[j] < place[i]; return k; }
    bool misto = false;                                       // circuito com linha calculada (rua e autodromo): outra logica de pilotos
    bool on() const { return !car.empty(); }
    double toma = -1;        // entrou com a corrida andando: o piloto automatico segura ate esta hora
    bool manual() const { if (clock < toma) return false; return misto || phase != FORM || progress(0) > -(L_ - 2200); }      // na apresentacao o jogador assume no fim da reta oposta
    void stop() { papel = 0; tipo = CORRIDA; prazo = 0; grid.clear(); reserva.clear(); rem.clear(); car.clear(); drv.clear(); own_.clear(); place.clear(); }

    // me: carro do jogador (indice 0); slot: lugar dele no grid
    void setup(const Track &t, Car *me, int n, int slot, unsigned seed) { Cerebro::rua = !t.has_line() || Autopilot::de_rua(t);
        n = std::clamp(n, 1, mans ? MANS_N : (int)MAX);      // Le Mans: grid nunca passa das vagas
slot = std::clamp(slot, 0, n - 1); sorte_ = seed; rng_ = seed * 2654435761u + 12345u; if (!rng_) rng_ = 1; clock = 0; green = -1; dest.limpa(); barr.monta(t); dest.batidas = 0; toques_res = 0; t_res_ = -9; pior_res = 0; tick_ = touches = 0; worst = 0; hits.clear();
        aqueceu_ = false; pista_ = &t; agua = t.agua; misto = t.has_line(); phase = FORM; step_y = 2; yellows = 0; over = false; inc_s = -1; cells_ = t.n(); L_ = t.length(); ds_ = L_ / cells_; for (auto *a : {&enc_, &base_, &lo_, &hi_, &k_, &turn_}) a->assign(cells_, 0);
        SEP = misto ? 2.65 : sep_oval; if (misto) t.margem = me->c.margem;
        for (int i = 0; i < cells_; i++) { const double s = i * ds_; const V3 p = t.at(s, 0); double h = s, a, b; const TrackPoint q = t.query(p.x, p.y, h); t.racing(s, a, b); base_[i] = (float)a; lo_[i] = (float)(misto ? std::min(q.outer + 1.2, a) : q.outer + 2.1); hi_[i] = (float)(misto ? std::max(q.inner - 1.2, a) : q.inner - 1.25); k_[i] = (float)q.curv; }
        if (!misto) { const auto h0 = hi_, l0 = lo_; const int f = (int)(25 / ds_); for (int i = 0; i < cells_; i++) for (int j = 1; j <= 2 * f; j++) { if (j <= f) hi_[i] = std::min(hi_[i], h0[(i + j) % cells_]); lo_[i] = std::max(lo_[i], l0[(i + j) % cells_]); } }      // onde a borda de dentro recua, sai dela antes
        if (!misto) {      // enc_: quanto da para encostar por dentro da faixa sem pisar na grama (m), olhando 90 m a frente
            std::vector<float> g(cells_); for (int i = 0; i < cells_; i++) { const double s = i * ds_; double l = 0; for (; l < 6.4; l += .2) { double h = s; const V3 p = t.at(s, hi_[i] + l); const TrackPoint q = t.query(p.x, p.y, h); if (t.grass(q.s, q.lat, q.outer, q.inner)) break; } g[i] = (float)std::clamp(l - 1.6, .4, 3.8); }
            const int f = (int)(90 / ds_); for (int i = 0; i < cells_; i++) { enc_[i] = g[i]; for (int j = 1; j <= f; j++) enc_[i] = std::min(enc_[i], g[(i + j) % cells_]); }
        }
        double d = 1e4; for (int i = 2 * cells_ - 1; i >= 0; i--) { double m = 0; for (int k = -15; k <= 15; k++) m += k_[(i + k + cells_) % cells_] / 31; d = m > 1 / 450. ? 0 : d + ds_; turn_[i % cells_] = (float)d; }
        double fila = 0; own_.clear(); ficha_.assign(n, Inscricao()); for (int i = 0; i < n; i++) { const int k = i == 0 ? slot : i - 1 < slot ? i - 1 : i; if (k < (int)inscritos.size()) ficha_[i] = inscritos[k]; } inicio_ = -1; std::fill(jan_mais_, jan_mais_ + JAN, 0.); car.assign(n, me); drv.assign(n, Driver()); place.assign(n, 0); last_.assign(n * n, -9.f);
        for (int i = 0; i < n; i++) {
            if (i) { own_.push_back(std::make_unique<Car>()); car[i] = own_.back().get(); car[i]->c = ficha_[i].id.empty() ? me->c : ficha_[i].c; car[i]->composto = seco_de(i); } drv[i].comp = seco_de(i);      // o mesmo pneu seco na largada e no box
            const int k = (int)grid.size() == n ? grid[i] : i == 0 ? slot : i - 1 < slot ? i - 1 : i; Driver &r = drv[i]; Car &c = *car[i]; r.row = k / 3; r.col = k % 3; r.lane = LADO * (1 - r.col) + DENTRO + .35 * rnd(); r.quer = r.lane; r.decide = 0; r.livre = (r.row ? 1.2 : 3.5) + 1.1 * rnd();
            r.pers = ia::personalidade(0x9e3779b97f4a7c15ull * (uint64_t)(i + 1) + (uint64_t)(seed_mao * 1000 + 7919. * sorte_)); r.pers.agressividade += (1 - r.pers.agressividade) * .85 * std::clamp(2 * raiva - 1, 0., 1.); r.pers.agressividade *= std::min(1., .4 + 1.2 * raiva); { auto u = [&](double k) { const double z = std::sin(12.9898 * (i + 1) + 37.719 * k + .917 * (sorte_ % 9973)) * 43758.5453; return 2 * (z - std::floor(z)) - 1; }; r.estilo = {u(1), u(2), u(3), .5 + .5 * u(4)}; } r.headway = .22 - .09 * r.pers.agressividade + .03 * rnd(); r.bias = .45 * (r.pers.defesa - .5) + .2 * rnd(); r.limit = .66 + .02 * rnd(); r.ap.tobs = .35; r.ap.pv.soft = soft; r.fome = i ? garra + .35 * r.pers.agressividade : 1; r.mao = std::sin(12.9898 * (i + 1) + 4.1 * seed_mao);
            if (i) { const ia::Equipamento q = ia::equipamento(0xd1342543de82ef95ull * (uint64_t)(i + 1) + (uint64_t)(seed_mao * 1000 + 7919. * sorte_) + 77); r.eq = q; { const double u = .5 + .5 * std::sin(78.233 * (i + 1) + 9.7 * seed_mao + 1.37 * (sorte_ % 100000)), z = u * 43758.5453, w = z - std::floor(z), y = w * 7.31; r.modo_chuva = w < .20 ? 0 : w < .50 ? 1 : w < .70 ? 2 : 3; r.quanto_chuva = .9 + 1.7 * (y - std::floor(y)); } c.c.power *= (1 - q.motor) * nivel; c.c.cda *= 1 + q.arrasto; c.c.mu *= 1 - q.aderencia; }
            r.atras = r.row ? 2.2 * r.col + 1.1 * r.row * (.5 + .5 * rnd()) + 2.5 * rnd() : 1.6 * r.col; r.vagueia = r.row ? 1.2 + .22 * r.row + .8 * rnd() : .5; r.balanca = .35 + .15 * rnd(); r.fase = 3.14 * rnd(); r.pe = .55 + .35 * rnd(); if (r.col == 0) fila = 45 * rnd(); r.solta = 240 - 13. * r.row + fila + 16 * r.col; c.reset(t, 1560 - gap_row * r.row - r.atras, r.lane, pace); r.sl = c.s; r.v0 = pace; std::fill(r.ap.pv.y, r.ap.pv.y + Preview::N + 1, r.lane); std::fill(r.g, r.g + M, r.lane);
            tl_[i].assign(cells_, (float)r.lane); tt_[i].assign(cells_, -1e9f); for (double x = 0; x < 260; x += ds_) tt_[i][cell(c.s - x)] = (float)(-x / pace);
        }
        reacoes(); if (misto) { setup_misto(t, slot); if (tipo) comeca_sessao(); return; }
        ref_ = 1560; pv_ = pace; go_s_ = zone_a + (zone_b - zone_a) * (.5 + .5 * rnd()) * .8; crew.clear(); lastp_.assign(n, 0); next_bad_ = 0; nlap_ = 0;
        auto add = [&](int k, double s, double lat) { Official o; o.kind = k; o.s = o.home = s; o.lat = o.vl = lat; crew.push_back(o); };
        add(0, 1605, 0); crew[0].home = 300; crew[0].v = pace; crew[0].mode = 1; crew[0].lights = true; add(1, 330, 21); add(2, 318, 21);
        // Equipes atras do muro de dentro, cada uma na agulha em que um muro termina e o seguinte comeca mais para dentro (pontas dos muros do OpenStreetMap, data/ims_muros.json)
        for (auto &g : {std::array<double, 4>{1001, 30.4, 1006, 0}, {1648, 29.6, 1664, 1}, {2262, 28.6, 2278, 1}, {2826, 26.6, 2844, 1}, {3250, 34.4, 3269, 1}}) { add(1, g[0], g[1]); crew.back().sai = g[2]; if (g[3] > 0) { add(2, g[0] - 10, g[1]); crew.back().sai = g[2]; } }
        queue.resize(n); for (int i = 0; i < n; i++) queue[i] = i; std::sort(queue.begin(), queue.end(), [&](int a, int b) { return drv[a].row * 3 + drv[a].col < drv[b].row * 3 + drv[b].col; });
        look(); for (int i = 0; i < n; i++) think(i);
    }
    // Reacao na verde: a primeira fila olha o lider; os outros aceleram no que vier antes, o aviso do spotter pelo radio ou o carro da frente indo embora.
    // Tempos de reacao humanos (E): 0,25 a 0,55 s para o que se ve, 0,45 a 1,1 s para ouvir, entender e pisar.
    void reacoes() {
        const int n = (int)drv.size(); std::vector<int> o(n); for (int i = 0; i < n; i++) o[i] = i; std::sort(o.begin(), o.end(), [&](int a, int b) { return drv[a].row * 3 + drv[a].col < drv[b].row * 3 + drv[b].col; });
        for (int k = 0; k < n; k++) { Driver &d = drv[o[k]]; const double ve = .40 + .15 * rnd(), radio = .78 + .33 * rnd(); d.react = d.row == 0 ? .30 + .12 * rnd() : std::min(radio, drv[o[k - 3]].react + ve); }
    }
    // Volta do jogador a corrida, no fim da fila (na amarela) ou pela saida dos boxes (na verde).
    void rejoin(const Track &t) {
        if (misto) { Car &c = *car[0]; const double x = c.s; c.reset(t, x, at(base_, x), 10); drv[0].sl = c.s; drv[0].off = 0; return; }
        if (phase == FORM) return; double s = 420, v = 45; Driver &d = drv[0]; const double p = progress(0);
        if (phase == YELLOW) { if (papel != 2) { queue.erase(std::remove(queue.begin(), queue.end(), 0), queue.end()); queue.push_back(0); } if (queue.size() > 1) { const Car &q = *car[queue[queue.size() - 2]]; s = Autopilot::wrap(q.s - 40, L_); v = std::max(20., q.speed()); } }
        const double lat = phase == YELLOW ? at(base_, s) : hi_[cell(s)], old = car[0]->s; car[0]->reset(t, s, lat, v); d.crash = 0; d.still = 0; if (s > old + 1 && d.turns >= 0) d.turns--; d.sl = car[0]->s; (void)p; d.off = d.voff = 0; d.pass = -1;     // nunca ganha metros ao voltar
    }
    // Todos em fila na pista, andando, com o carro 0 na posicao eu (para filmar e testar)
    void arruma(const Track &t, int eu, double s, double vao) {
        for (int p = 0, q = 1, n = (int)car.size(); p < n; p++) {
            const int i = p == eu ? 0 : q < n ? q++ : 0; const double x = s - vao * p, y = Autopilot::wrap(x, L_); Driver &d = drv[i]; Car &c = *car[i]; c.reset(t, y, at(base_, y), .82 * ref(i).planned(y));
            d.crash = d.box = 0; d.out = d.visto = d.volta = d.start = false; d.bate = d.still = d.fin = d.re = d.off = d.voff = d.cool = d.pen = d.troca = d.lit0 = 0; d.pass = -1; d.turns = x < 0 ? 2 : 3; d.sl = c.s; }
        queue.clear(); over = false;
    }
    void yellow(double s, double lat) {
        if (phase != GREEN || (misto && crew.empty())) return; phase = YELLOW; green = -1; step_y = 0; picked_ = false; sorted_ = false; inc_fixo_ = sent_ = false; t_fim_ = 0; t_yellow = clock; inc_s = s; inc_lat = lat; clear_ = false; work_ = 0; packed_ = -1; yellows++; const int lead = std::find(place.begin(), place.end(), 0) - place.begin(); const double pl = progress(lead); std::vector<std::pair<double, int>> o;
        for (int i = 0; i < (int)car.size(); i++) if (!drv[i].out && estado_box(i) < 2) { o.push_back({i == lead ? -1 : std::fmod(pl - progress(i) + 9 * L_, L_), i}); drv[i].pass = -1; drv[i].attack = false; drv[i].volta = i != lead && o.back().first > .6 * L_; } std::sort(o.begin(), o.end()); queue.clear(); for (auto &q : o) if (!drv[q.second].crash) queue.push_back(q.second);
    }
    // Batida: perde a traseira na curva pedida (1 a 4) e vai para o muro de fora.
    void crash(int i, int curva) { static const double S[5] = {0, 500, 1190, 2550, 3215}; if (misto) { if (i > 0 && i < (int)drv.size() && !drv[i].out && !drv[i].crash) { drv[i].crash = 4; drv[i].bate = std::fmod(car[i]->s + 150, L_); } return; } if (i > 0 && i < (int)drv.size() && !drv[i].out && !drv[i].crash) { drv[i].crash = 4; drv[i].bate = S[std::clamp(curva, 1, 4)] + 60 * (.5 + .5 * rnd()); } }
    void breakdown(int i) { if (i > 0 && i < (int)drv.size() && !drv[i].out) drv[i].crash = 3; }
    bool lead0() const { return !queue.empty() && queue[0] == 0; }
    int n() const { return (int)car.size(); }
    int leader() const { for (size_t i = 0; i < car.size(); i++) if (place[i] == 0) return (int)i; return 0; }
    bool cleared() const { return clear_; }
    bool inzone() const { if (misto) return phase == YELLOW && step_y == 2 && crew[0].mode != 1 && car[queue.empty() ? 0 : queue[0]]->s > zone_a; const double s = car[queue.empty() ? 0 : queue[0]]->s; return step_y == 2 && crew[0].mode != 1 && s > zone_a && s < L_ - 300; }
    int ahead() const {      // quantos o jogador passou sem poder
        if (phase == GREEN || misto) return 0; int k = 0; for (int q : queue) { if (q == 0) break; const double x = dist(car[q]->s, car[0]->s); if ((phase == YELLOW || drv[q].row < drv[0].row) && !drv[q].crash && x > 6 && x < 400) k++; } return k;
    }


    void step(const Track &t, const Controls *me) {                   // 1 ms; me = comandos do jogador (nulo = piloto automatico)
        const double dt = .001; const int n = (int)car.size(); clock += dt; tick_++; pessoa_ = me != nullptr;
        if (tick_ % 10 == 0) { vigia(); look(); relogio_prova(); if (tipo && papel != 2) passo_sessao(); } if (!rem.empty()) for (int i = 0; i < n; i++) if (fora(i)) anda_remoto(i, dt);
        if (misto) mede_freada();
        for (int i = 0; i < n; i++) if ((tick_ + i) % (misto ? 4 : 10) == 0 && !fora(i)) { if (guiado(i) || guiando_box(i)) continue; if (misto) pensa_misto(i); else think(i); }
        for (int i = 0; i < n; i++) if (fora(i)) continue; else if (guiado(i) && !drv[i].out) leva_garagem(i, dt); else if (drv[i].box >= 2 && !drv[i].out) guia_box(t, i, dt); else if (misto) guia_misto(t, i); else drive(i, dt);
        if (me && manual() && drv[0].box < 2) {
            const double v = car[0]->speed(); const bool solto = phase == GREEN || (lead0() && inzone()); drv[0].u = *me; const double lim = phase == FORM ? (misto ? VLARGA : pv_ + 2) : std::max(drv[0].vlim + 2, 25.); if (!solto) { drv[0].u.throttle *= std::clamp((lim - v) / 1.5, 0., 1.); drv[0].u.boost = false; } if (car[0]->via && car[0]->sp > t.box["lim0"] && car[0]->sp < t.box["lim1"]) drv[0].u.throttle *= std::clamp((t.box["vlim"] - v) / 1., 0., 1.);     // limitador: na apresentacao e na amarela basta guiar
        }
        if (mans) for (int i = 0; i < n; i++) if (!fora(i) && na_vaga(i)) { Driver &d = drv[i]; d.u = Controls(); d.u.brake = 1; d.u.clutch = 1; d.still = 0; } else if (clock < drv[i].sai_vaga + 6) drv[i].still = 0;
        touch(); { atv_.clear(); for (int i = 0; i < n; i++) if (!fora(i) && !drv[i].out) atv_.push_back(car[i]); barr.passo(t, atv_, dt); }
        for (int i = 0; i < n; i++) if (!fora(i)) { if (!drv[i].out && !guiado(i)) for (int k = 0; k < 2; k++) car[i]->step(t, drv[i].u, dt / 2); if (!std::isfinite(dot(car[i]->pos, car[i]->pos) + len(car[i]->vel) + len(car[i]->omg) + car[i]->rpm)) car[i]->reset(t, drv[i].sl, 0, 0); }
        if (tick_ % 2 == 0) { act_.clear(); for (int i = 0; i < n; i++) if (!drv[i].out) act_.push_back(car[i]); dest.passo(t, act_, .002); }
        if (tick_ % 10 == 0) fiscaliza(.01); if (tick_ % 10 == 0 && papel == 2) anda_cliente(.01); else if (tick_ % 10 == 0) { if (misto) controla_misto(t, me != nullptr); else control(t, me != nullptr); }
    }
    static bool rodando(const Car &c) { const V3 v = c.q.m().t(c.vel); return std::hypot(v.x, v.y) > 4 && std::fabs(std::atan2(v.y, v.x)) > .6; }      // atravessado: os dois pes no fundo
    double sub() const { return (tick_ % 10) * .001; }       // tempo desde a ultima decisao: os carros de servico andam lisos na tela
#include "rede.inc"
#include "sessao.inc"
#include "janela.inc"
public:
    double progress(int i) const { return drv[i].turns * L_ + car[i]->s; }        // metros desde a linha de chegada
    double rel(double s) const { return s > L_ / 2 ? s - L_ : s; }
    double dist(double a, double b) const { double d = b - a; if (std::fabs(d) >= L_) d = std::fmod(d, L_); return d > L_ / 2 ? d - L_ : d < -L_ / 2 ? d + L_ : d; }   // de a ate b, pelo lado mais curto
    double to_turn(double s) const { return turn_[cell(s)]; }

private:
    std::vector<Inscricao> ficha_; std::vector<Car *> act_; std::vector<std::unique_ptr<Car>> own_; std::vector<float> enc_, base_, lo_, hi_, k_, turn_, tl_[MAX], tt_[MAX], last_; std::vector<int> near_[MAX];   // tl, tt: rastro de cada carro (afastamento e hora) a cada 2 m
    std::vector<double> lastp_; double ref_ = 0, pv_ = 50, go_s_ = 2900, work_ = 0, packed_ = -1; int next_bad_ = 0, nlap_ = 0; bool clear_ = false;
    int cells_ = 1, tick_ = 0; double ds_ = 2, L_ = 1; unsigned rng_ = 1, sorte_ = 1;
    double rnd() { rng_ ^= rng_ << 13; rng_ ^= rng_ >> 17; rng_ ^= rng_ << 5; return rng_ * 4.656612873e-10 - 1; }
    int cell(double s) const { return (int)(Autopilot::wrap(s, L_) / ds_) % cells_; }
    double at(const std::vector<float> &a, double s) const { double f = Autopilot::wrap(s, L_) / ds_; int i = (int)f; f -= i; if (i >= cells_) i %= cells_; return a[i] * (1 - f) + a[i + 1 < cells_ ? i + 1 : 0] * f; }
    static double smooth(double u) { u = std::clamp(u, 0., 1.); return u * u * (3 - 2 * u); }
    // Afastamento do carro j no ponto s: o que ele ja fez (rastro) ou o que pretende fazer.
    double path(int j, double s) const {
        const double x = dist(car[j]->s, s) / H; if (x < 0) { const int k = cell(s); return clock - tt_[j][k] < 12 ? tl_[j][k] : car[j]->lat; }
        const double *y = drv[j].ap.pv.y; const double f = std::min(x, Preview::N - .001); const int i = (int)f; return y[i] * (1 - f + i) + y[i + 1] * (f - i);
    }

    // Rastro, ordem, vizinhos e ar em volta de cada carro (a cada 10 ms).
    void look() {
        const int n = (int)car.size(); std::vector<std::pair<double, int>> o;
        for (int i = 0; i < n; i++) {
            Car &c = *car[i]; Driver &d = drv[i]; if (tipo && papel != 2 && !d.out) cronometra(i, d.sl); const double v = c.speed(), go = dist(d.sl, c.s); d.acc += ((v - d.v0) * 100 - d.acc) * .15; d.v0 = v;
            if (d.sl > L_ * .75 && c.s < L_ * .25) { if (d.qv && !d.paradas) d.qn = std::min(.9, d.qmin); d.qmin = 1; d.qv = true; d.turns++; } if (d.sl < L_ * .25 && c.s > L_ * .75) d.turns--;
            if (go > 0 && go < 60) for (double x = 0; x <= go; x += ds_ * .5) { const int k = cell(d.sl + x); tl_[i][k] = (float)c.lat; tt_[i][k] = (float)clock; } const int k = cell(c.s); tl_[i][k] = (float)c.lat; tt_[i][k] = (float)clock; d.sl = c.s;
            if (tipo) { o.push_back({d.melhor > 0 ? d.melhor : 1e6 + i, i}); continue; } if (d.out) { o.push_back({1e9 - progress(i), i}); continue; } o.push_back({d.fin > 0 ? -1e8 - 1e6 * (d.vfim - d.jvoltas) + d.fin + d.pen : -progress(i), i});
        }
        std::sort(o.begin(), o.end()); for (int k = 0; k < n; k++) place[o[k].second] = k;
        if (phase == YELLOW) { int k = 0; for (int q : queue) place[q] = k++; for (auto &q : o) if (std::find(queue.begin(), queue.end(), q.second) == queue.end()) place[q.second] = k++; }
        // Esteira de quem vai na frente: o buraco no ar cresce com o arrasto dele, o turbilhao com a carga dele, e os dois com a velocidade em que ele anda (E). Referencia: prototipo a mais de 170 km/h
        if (misto) { est_.resize(n); for (int j = 0; j < n; j++) { const CarSpec &z = car[j]->c; if (z.sujo_f > .5) { est_[j] = {1, 1}; continue; }      /* por ora so a Formula RS tem esteira propria */ const double x = std::clamp((car[j]->speed() - 10) / 37, 0., 1.), v = .3 + .7 * x * x * (3 - 2 * x); est_[j] = {v * std::clamp(std::sqrt(z.cda / 1.3), .5, 1.3), v * std::clamp(std::sqrt(z.cla / 2.3), .4, 1.4)}; } }
        for (int i = 0; i < n; i++) {
            Car &c = *car[i]; double q = 0, w = 0; near_[i].clear(); if (drv[i].out) continue; const int k = cell(c.s);
            const double w_lat = pista_ && pista_->clima ? .7 * (-c.dir.y * pista_->clima->vx() + c.dir.x * pista_->clima->vy()) : 0;   // vento lateral perto do chao, no sinal do afastamento: a esteira deriva com ele
            for (int j = 0; j < n; j++) if (j != i && !drv[j].out) {
                const double x = dist(c.s, car[j]->s); if (x > -60 && x < 240) near_[i].push_back(j);
                if (x > 0 && x < 260 && clock - tt_[j][k] < 9) {      // passo por onde o carro j passou: vacuo em volta do rastro dele, derivado pelo vento (E)
                    const double e = std::max(0., x - LEN), centro = aero_esteira_centro(tl_[j][k], w_lat, clock - tt_[j][k]), y = (c.lat - centro) / (1 + .05 * e), f = (misto ? .145 * est_[j][0] : vacuo) / std::pow(1 + e / 25, .8) * std::exp(-.5 * y * y) * std::sqrt(1 - x / 260);
                    const double yt = (c.lat - centro) / (1 + .09 * e), ft = (misto ? .145 * est_[j][1] : vacuo) / std::pow(1 + e / 25, .8) * std::exp(-.5 * yt * yt) * std::sqrt(1 - x / 260), g = (misto ? .378 : agita) * ft / std::pow(1 + e / 25, .3);   // a turbulencia espalha mais que o deficit: sair do centro recupera carga, mas a borda da esteira ainda treme (E)
                    q += f * f; w += g * g;
                }
                if (std::fabs(x) < LEN) { const double y = std::fabs(c.lat - car[j]->lat), g = (misto ? .0108 : .0119) * std::exp(-std::max(0., y - 2)); w += g * g; }   // lado a lado: ar das rodas do vizinho
            }
            if (q > 1e-6) for (int m = 0; m < 3; m++) {                             // cada asa pega um pedaco do rastro
                double qm = 0; const double yo = m == 0 ? .7 : m == 1 ? -.7 : 0; for (int j = 0; j < n; j++) if (j != i && !drv[j].out) { const double x = dist(c.s, car[j]->s); if (x > 0 && x < 260 && clock - tt_[j][k] < 9) { const double e = std::max(0., x - LEN), y = (c.lat + yo - aero_esteira_centro(tl_[j][k], w_lat, clock - tt_[j][k])) / (1 + .05 * e), f = (misto ? .145 * est_[j][0] : vacuo) / std::pow(1 + e / 25, .8) * std::exp(-.5 * y * y) * std::sqrt(1 - x / 260); qm += f * f; } }
                c.air.df[m] += (std::clamp(std::sqrt(qm / q), .3, 1.6) - c.air.df[m]) * .2;
            } else for (double &x : c.air.df) x += (1 - x) * .2;
            c.air.def += (std::min(misto ? .25 : .27, std::sqrt(q)) - c.air.def) * .2; c.air.turb += (std::sqrt(w) - c.air.turb) * .2;
        }
    }

    // Caminho de quem tem k faixas ocupadas por fora de si, num grupo de n carros lado a lado: a linha de corrida, abrindo espaco para os outros.
    double lane(double s, int k, int n) const {
        const double b = std::max(at(base_, s), at(base_, s + antes)), lo = at(lo_, s), hi = at(hi_, s); double x = std::clamp(b, lo, std::max(lo, hi - SEP * (n - 1)));
        for (int q = 1; q <= k; q++) x = std::min(std::max(b, x + SEP), hi - SEP * (n - 1 - q)); return x;
    }
    // Decisao de cada piloto (a cada 10 ms): faixa, alvos laterais a frente e limite de velocidade.
    void think(int i) {
        Car &c = *car[i]; Driver &d = drv[i]; const double v = std::max(8., c.speed()), s = c.s, r0 = progress(i), T = .01, to = turn_[cell(s)]; const bool go = green >= 0 && clock > green + d.react; d.s0 = s; if (d.out) return;
        const bool reta = to > 60; if (reta && !d.reta) d.attack = !d.start && .5 + .5 * rnd() < d.fome; if (!reta) d.attack = false; d.reta = reta;      // na saida da curva decide se vai para cima ou se guarda o vacuo
        d.vlim = 200; d.ff = 0; d.amax = 99; int lead = -1, no = 0, ni = 0; double lg = 1e9; bool chased = false;
        if (!go && phase != YELLOW) { const double e = ref_ - gap_row * d.row - d.atras + (misto ? 0 : d.vagueia * (std::sin(clock * d.balanca + d.fase) + .5 * std::sin(clock * d.balanca * 2.3 + 2 * d.fase))) - (r0 + L_); d.vlim = d.start ? pv_ + std::clamp((misto ? .6 : .32) * e, -8., 6.) : v; }
        if (go && d.start && !misto && phase == GREEN) d.amax = std::min(d.amax, 11 * smooth((clock - green - d.react) / d.pe));      // o pe desce aos poucos, cada um no seu tempo
        aquece(i, T); if (phase == YELLOW) d.vlim = hold(i, v, d.ff);
        const double cedo = smooth((progress(i) - 1300) / 2400);      // nas primeiras curvas dividem a pista; a fila se forma aos poucos
        for (int j : near_[i]) {
            const Car &o = *car[j]; const double x = dist(s, o.s), vo = o.speed(), dv = v - vo; if (x > 150 || no_box(j)) continue;
            const double r = x > 0 ? c.lat - path(j, s) : path(i, o.s) - o.lat, perto = x * dv > 0 ? std::max(0., std::fabs(x) - std::fabs(dv)) : std::fabs(x); const bool over = std::fabs(x) < LEN + .6;   // r: quanto estou por dentro dele, no mesmo ponto da pista
            if (d.pass == j || (drv[j].pass != i && (over || (perto < 8.5 && std::fabs(r) > 1.3)) && r > 0)) no = std::max(no, 1 + drv[j].no); else if (drv[j].pass == i || over || (perto < 8.5 && std::fabs(r) > 1.3)) ni = std::max(ni, 1 + drv[j].ni);     // ao lado, agora ou daqui a 1 s; conta em cadeia quem esta ao lado dele
            if (x > 0 && !over) {                                     // carro a frente: segue ou chega para passar
                const double gap = x - LEN, rr = path(i, o.s) - o.lat, sep = r * rr < 0 ? 0 : std::min(std::fabs(r), std::fabs(rr)), w = std::clamp((2.25 - sep) / .4, 0., 1.);
                if (w > 0) {
                    const double lim = (d.pass == j ? vo + (gap > 2 ? std::sqrt(9 * (gap - 2)) : -2) : d.attack ? vo + (gap > 5 ? .8 + std::sqrt(5 * (gap - 5)) : -1) : vo + std::max(gap < 3 ? -2.5 : gap < 7 ? -2.5 + .45 * (gap - 3) : -.7, .5 * (gap - 3 - (misto ? 1 : r0 < L_ ? calma : cola) * d.headway * v))) + (1 - w) * 12;
                    if (dv > 0 && sep < 2.05) d.amax = std::min(d.amax, -dv * dv / (2 * std::max(.4, gap - 1)));      // freada minima para nao encostar
                    if (lim < d.vlim) { d.vlim = lim; d.ff = d.pass == j || d.attack ? 0 : drv[j].acc * w; }
                    if (gap < lg && sep < 2) { lead = j; lg = gap; }
                }
            }
            if (over && go && cedo > 0 && d.pass != j && to > 120) {  // lado a lado na reta: quem esta atras e sem embalo alivia (sem frear) e entra na fila; na curva cada um segura a sua faixa
                const bool cede = std::fabs(x) > .4 ? x > 0 && dv < .7 : i > j; const double l = std::max(vo - 1.6 * cedo, v - 2.4);
                if (cede && l < d.vlim) { d.vlim = l; d.ff = 0; }
            }
            chased |= x < 0 && x > -34 && std::fabs(r) < 1.5;
        }
        d.azul = 0; d.azul_para = -1;
        if (go && phase == GREEN && !d.box) for (int j : near_[i]) { const double x = dist(s, car[j]->s); if (x >= 0 || x < -60 || drv[j].out || no_box(j)) continue; const bool volta_vant = progress(j) - r0 > L_ - 80; const bool classe_rap = ficha_[j].classe >= 0 && ficha_[i].classe >= 0 && ficha_[j].classe < ficha_[i].classe; const int az = ia::decide_azul(tempo_prova >= 3600 || laps >= 80 || multiclasse() ? ia::Formato::Endurance : ia::Formato::Sprint, -x, car[j]->speed() - v, volta_vant, classe_rap); if (az) { d.azul = az; d.azul_para = j; break; } }
        if (d.azul == 1 && i) { d.pass = -1; d.attack = false; if (reta) d.vlim = std::min(d.vlim, std::max(12., v - 3)); }   // sprint: facilita, alivia na reta
        if (d.azul == 2 && i) { d.attack = false; }   // endurance: linha previsivel, sem defender nem atacar
        if (go) {                                         // ar sujo tira a frente: alivia antes de virar, para conseguir descer ate a linha branca
            double fr = 200, tr = 200; if (!misto && i && !d.start) for (int j : near_[i]) if (!drv[j].crash) { const double x = dist(s, car[j]->s); if (x > LEN) fr = std::min(fr, x); else if (x < -LEN) tr = std::min(tr, -x); }
            const double cabeca = misto || !i || d.start ? 1 : place[i] == 0 && tr > 25 ? poupa : fr > 22 && fr < 170 ? caca : 1;      // lider folgado poupa combustivel; quem perdeu o vacuo da frente aperta para voltar (E)
            const double vc = cabeca * vcurva * (1 - .16 * (c.asa[0] + c.asa[1])) * (i ? .5 + .5 * nivel : 1) * (misto ? 1 : 1 + varia * d.mao) * (1 - perda * std::max(0., c.air.def - .01)), lim = std::sqrt(vc * vc + 2 * 5. * std::max(0., to - 40)) * (d.start ? (misto ? .955 : .935) : misto ? 1 : (r0 < 1100 ? frio : 1) * (d.no + d.ni ? dupla : 1)); if (lim < d.vlim) { d.vlim = lim; d.ff = 0; }
            if (!misto && i && !d.start && d.ni >= 2 && to < 320 && to > 45) { d.vlim = std::min(d.vlim, v - 1.8); d.ff = 0; }      // trio chegando na curva: o de fora alivia e entra na fila
        }
        if (i && d.crash == 3 && c.avaria() > .45) d.vlim = std::min(d.vlim, 62.);          // avariado: devagar ate encostar
        // Inteiro mas preso atras do acidente: sai devagar pelo vao, um de cada vez (na vida real da re ou e empurrado; aqui passa sem encostar)
        if (phase == YELLOW && !d.crash && d.still > 5 + .06 * std::clamp(dist(s, inc_s < 0 ? s : inc_s), 0., 200.)) d.livra = clock + 9;
        if (d.livra > clock) { d.vlim = std::max(d.vlim, 13.); d.amax = 99; d.ff = 0; }
        no = std::min(no, 3); ni = std::min(ni, 3); while (no + ni > 3) (no > ni ? no : ni)--;
        const int no0 = d.no, ni0 = d.ni; if (no >= d.no) { d.no = no; d.tno = clock; } else if (clock - d.tno > .25) d.no = no; if (ni >= d.ni) { d.ni = ni; d.tni = clock; } else if (clock - d.tni > .25) d.ni = ni;
        const int k0 = d.no, n0 = d.no + d.ni + 1; auto want = [&](double q) { return lane(q, k0, n0) + (n0 == 1 ? d.bias : 0); };
        if (d.start && !misto && phase == GREEN && clock - green > d.react + d.livre) {      // depois da verde cada um procura o seu espaco: sai da coluna para o vao com mais pista livre na frente
            const double y0 = c.lat, a = at(lo_, s) + 1.2, b = at(hi_, s) - .3; double e = -1e9, f = 1e9; for (int j : near_[i]) { const double x = dist(s, car[j]->s), dv = car[j]->speed() - v, l = car[j]->lat; if (x > -LEN - 3 - 1.2 * std::max(0., dv) && x < LEN + 3 + 1.2 * std::max(0., -dv)) { const double w = drv[j].start ? drv[j].lane : l; if (l < y0) e = std::max(e, std::max(l, w) + 2.9); else f = std::min(f, std::min(l, w) - 2.9); } }
            if (clock > d.decide) {
                d.decide = clock + 1.1 + .7 * rnd(); double nota = -1e9; for (double y = a; y <= b; y += .5) {
                    if (y < e || y > f) continue; double frente = 70; for (int j : near_[i]) { const double x = dist(s, car[j]->s); if (x > LEN && std::fabs(car[j]->lat - y) < 1.9) frente = std::min(frente, x + 4 * (car[j]->speed() - v)); }
                    const double z = .035 * frente + (frente > 14 && frente < 40 ? .5 : 0) - .22 * std::fabs(y - y0) + .35 * rnd() + (r0 > -250 ? .12 * y : 0); if (z > nota) { nota = z; d.quer = y; }
                }
            }
            double y = d.quer; if (r0 > -60) y = at(hi_, s + 40) - .8 - SEP * d.ni; if (e < f) y = std::clamp(y, e, f); else y = .5 * (e + f); y = std::clamp(y, a, b); d.voff += std::clamp(std::clamp((y - d.lane) * .8, -1.5, 1.5) - d.voff, -2.5 * T, 2.5 * T); d.lane += d.voff * T;
        }
        if (d.start) { if (!misto && phase == GREEN && r0 > -650 && d.ni >= 2) { d.vlim = std::min(d.vlim, v - 1.8); d.ff = 0; }      // ninguem entra de trio na curva 1: o de fora alivia
            if (r0 > 380) { d.start = false; d.off = d.g[1] - want(s + 2 * H); d.voff = 0; } }
        else if (no0 != d.no || ni0 != d.ni) d.off += lane(s + 12, no0, no0 + ni0 + 1) + (no0 + ni0 ? 0 : d.bias) - want(s + 12);     // mudou de faixa: sai do alvo antigo aos poucos
        d.cool = std::max(0., d.cool - T); double goal = 0;
        if (!d.start && go) {
            if (d.pass >= 0) {
                const Car &o = *car[d.pass]; const double x = dist(s, o.s);
                if (x < -(LEN + 2.5)) { d.pass = -1; d.cool = .5; d.passes++; } else if (x > LEN + .5 && (to < 25 || v - o.speed() < -.5 || x > 45)) { d.pass = -1; d.cool = 1.2; }     // passou, ou nao deu e volta para a fila
            }
            if (d.pass < 0 && lead >= 0 && d.cool <= 0 && to > 120 && d.no + d.ni == 0) {
                const Car &o = *car[lead]; const double dv = v - o.speed(), p = lane(o.s, 1, 2), po = p - at(base_, o.s);     // passa por dentro
                if (!tipo && dv > .5 && lg < (misto ? 9 : bote) + 3.5 * dv && (lg + 4) / (dv + (misto ? 1.2 : ousa)) * v < to - 20 && p - o.lat > -1) {
                    bool free = true; for (int j : near_[i]) if (j != lead) { const double x = dist(s, car[j]->s); if (x > -14 && x < lg + 24 && std::fabs(car[j]->lat - at(base_, car[j]->s) - po) < 2.3) { free = false; break; } }
                    if (free) d.pass = lead;
                }
            }
            bool cobra = false;
            if (n0 == 1 && d.pass < 0) {
                if (to > 130 && lead >= 0 && lg < 45) { const double q = s + 14; const int k = cell(q); if (clock - tt_[lead][k] < 4) goal = std::clamp(tl_[lead][k] - at(base_, q) - d.bias, -4., 8.5); }     // fica no vacuo: segue o rastro
                else if (to > 150 && lead < 0 && chased) {           // puxa a fila com alguem no vacuo: serpenteia para quebrar o arrasto; quem vem atras copia o rastro e a fila inteira ondula
                    const double fim = smooth((to - 150) / 130); const double q = s + 14, vao_ = std::max(0., at(hi_, q) - .7 - at(base_, q) - d.bias); goal = fim * vao_ * std::min(1., .62 * (1 - std::cos(6.2832 * std::max(0., 1010 - to) / onda))); cobra = true;
                }
            }
            const double vm = cobra || (to > 150 && lead >= 0 && lg < 45) ? 7.5 : d.pass >= 0 || std::fabs(d.off) > 3.5 ? 2.8 : 1.8, r = std::clamp((goal - d.off) * (cobra ? 2.4 : 1.5), -vm, vm); d.voff += std::clamp(r - d.voff, -(cobra ? 9 : 6) * T, (cobra ? 9 : 6) * T); d.off += d.voff * T;
        }
        // Carros parados e pecas grandes a frente: procura o vao livre mais perto e passa por ele
        double vao = 0, perto_ = 1e9, longe = -1e9;
        if (!d.crash && phase != FORM) {
            std::vector<std::pair<double, double>> ob; for (int j : near_[i]) if (car[j]->speed() < 9 && (drv[j].crash || drv[j].still > .5)) { const double x = dist(s, car[j]->s); if (x > -7 && x < 170) ob.push_back({x, car[j]->lat}); }
            if (!misto) for (int j : near_[i]) if (drv[j].crash && car[j]->speed() >= 9 && car[j]->speed() < v - 12) { const double x = dist(s, car[j]->s); if (x > -7 && x < 170) ob.push_back({x, car[j]->lat}); }      // avariado andando devagar por dentro
            for (size_t k = 1; k < crew.size(); k++) if (crew[k].mode && crew[k].v < v - 1 && crew[k].lat < at(hi_, crew[k].s) + 2.5) { const double x = dist(s, crew[k].s); if (x > -7 && x < 170) ob.push_back({x, crew[k].lat}); }
            double lento = 1e9; for (auto &o : ob) lento = std::min(lento, o.first); if (const Official &p = crew[0]; phase == YELLOW && p.mode && !p.via && !queue.empty() && queue[0] != i && p.lat < at(hi_, p.s) + 2.5) { const double x = dist(s, p.s), xl = dist(car[queue[0]]->s, p.s); if (x > -12 && x < 170 && (xl < 0 || x < xl)) ob.push_back({x, p.lat}); }      // o safety car manda passar quem esta fora da fila
            for (auto &a : dest.p) if (a.tipo != LASCA && a.parada) { const double x = dist(s, a.s); if (x > -5 && x < 150 && a.lat < at(hi_, s) + 3) { ob.push_back({x, a.lat}); lento = std::min(lento, x); } }
            if (!ob.empty()) {
                for (auto &o : ob) { perto_ = std::min(perto_, o.first); } for (auto &o : ob) if (o.first < perto_ + 45) longe = std::max(longe, o.first);        // um grupo de cada vez
                const double a = at(lo_, s + perto_), b = at(hi_, s + perto_) + 2.5; double nota = -1e9; for (double y = a; y <= b; y += .3) { double f = 9; for (auto &o : ob) if (o.first <= longe) f = std::min(f, std::fabs(y - o.second)); const double z = std::min(f, 2.7) * 10 - .3 * std::fabs(y - c.lat); if (z > nota) { nota = z; vao = y; } }
                if (v > 45) { const double l = std::sqrt(35. * 35 + 2 * 9. * std::max(0., lento - 25)); if (phase == YELLOW && lento < 1e8) d.vlim = std::min(d.vlim, l); }
            }
        }
        for (int k = 0; k < M; k++) {
            const double q = s + (k + 1) * H, lo = at(lo_, q), hi = at(hi_, q); double y;
            if (d.start) { const double m = misto ? smooth((r0 + (k + 1) * H - d.solta) / 230) : 0; y = d.lane * (1 - m) + (hi - .8 - SEP * d.col) * m + (misto || phase == GREEN ? 0 : (1 - m) * std::min(.6, .25 * d.vagueia) * (std::sin(clock * d.balanca * 1.3 + 3 * d.fase) + .4 * std::sin(clock * d.balanca * 3.1 + d.fase))); } else y = want(q) + d.off;       // largada: cada coluna guarda a sua faixa ate o meio da curva 1
            if (d.meio > 0) y = std::clamp(y, lo + 4 * d.meio, hi - 4 * d.meio) + serpente(i, (k + 1) * H);      // abre espaco dos dois lados: ninguem serpenteia encostado no muro
            if (d.azul == 1 && i) y = .45 * y + .55 * (lo + 1.3);   // sprint: abre a linha pro mais rapido
            if (phase == YELLOW && !d.crash) { const double w = perto_resgate(q); y = (1 - w) * y + w * lado_livre(q); }     // passa pelo lado livre do acidente, atras do safety car
            const bool desvia = perto_ < 1e8; if (desvia) { const double x = (k + 1) * H, w = x < perto_ ? smooth(1 - (perto_ - 14 - x) / std::max(20., 1.1 * v)) : smooth(1 - (x - longe - 9) / 40); y = (1 - w) * y + w * vao; }
            if (d.crash == 2) y = hi + (misto ? 2.6 : at(enc_, q)) * smooth((k * H + 20) / 150);
            d.g[k] = std::clamp(y, lo, d.crash == 2 ? hi + 4.5 : desvia ? hi + 2.5 : hi);
        }
    }

    // Trecho do acidente (0 longe, 1 em cima) e por onde a fila contorna carro batido, caminhonetes e socorristas.
    double perto_resgate(double q) const { return inc_s < 0 || clear_ ? 0 : smooth((230 - std::fabs(dist(q, inc_s))) / 130); }
    double lado_livre(double q) const { const double lo = at(lo_, inc_s), hi = at(hi_, inc_s); return inc_lat > .5 * (lo + hi) ? at(lo_, q) + .6 : at(hi_, q) - .4; }
    // Aquecimento de pneu: esquenta_pneu liga/desliga o serpenteio; vale na amarela e nas voltas de formacao
    // (voltas_aquecimento), so em reta livre, sem carro ao lado e longe do acidente/resgate. Amplitude/periodo (E).
    // Amarela: serpenteia na reta para aquecer pneu, cada um no seu tempo e em rajadas. Para no acidente, com carro ao lado, na curva e quando o safety car apaga as luzes (amplitude e periodo estimados).
    // REGRA DO USUARIO: ziguezague em corrida (fugir do vacuo) so existe no oval de Indianapolis. Aquecer pneu na formacao e na amarela vale em todas.
    bool esquenta_pneu = true;
    void aquece(int i, double T) {
        Driver &d = drv[i]; const Car &c = *car[i]; const double v = c.speed(); const bool form_aq = phase == FORM && voltas_aquecimento > 0; bool vai = esquenta_pneu && (phase == YELLOW || form_aq) && !d.crash && !d.out && !d.box && !d.volta && v > 14 && perto_resgate(c.s) < .01 && perto_resgate(c.s + 60) < .01 && !(phase == YELLOW && step_y == 2 && crew[0].mode != 1);      // amarela ou volta de aquecimento
        for (double x = 0; vai && x < (misto ? 12 + 1.2 * v : 3.6 * v); x += 6) if (std::fabs(at(k_, c.s + x)) > (misto ? (form_aq ? .0080 : .0050) : .0030)) vai = false;
        const int k = std::find(queue.begin(), queue.end(), i) - queue.begin(); if (vai && !(form_aq && k == 0)) { const double x = k == 0 ? dist(c.s, crew[0].s) : k < (int)queue.size() ? dist(c.s, car[queue[k - 1]]->s) : -1; vai = x > LEN + 3 && x < (k ? 70 : 130); }      // so quem ja esta na fila (lider do aquecimento serpenteia livre)
        if (vai) for (int j : near_[i]) if (!no_box(j) && std::fabs(dist(c.s, car[j]->s)) < LEN + 2.5) vai = false;
        d.meio += std::clamp((vai ? 1. : 0.) - d.meio, -.3 * T, .5 * T);      // antes de balancar vem para o meio da pista
        if (c.lat < at(lo_, c.s) + .8 || c.lat > at(hi_, c.s) - .8) vai = false;
        d.aq += std::clamp((vai ? 1. : 0.) - d.aq, -2.5 * T, .8 * T);
    }
    double serpente(int i, double x) const { const Driver &d = drv[i]; if (d.aq <= 0) return 0; const double q = clock + x / std::max(12., car[i]->speed()), raj = smooth(1.5 + 1.6 * std::sin(q * .31 + 3 * d.fase)); return d.aq * raj * (misto ? 1.9 : 2.6) * std::sin(q * (misto ? 2.7 : 2.3) * (1 + .1 * std::sin(5 * d.fase)) + d.fase); }
    // No oval o planejador de linha alisa a serpente; a curvatura dela vai direto para o volante.
    double curva_serpente(int i, double x) const { const Driver &d = drv[i]; if (d.aq <= 0) return 0; const double v = std::max(12., car[i]->speed()), e = 3.; return (serpente(i, x + e) - 2 * serpente(i, x) + serpente(i, x - e)) / (e * e) * std::min(1., v / 30) * smooth(std::min(car[i]->lat - at(lo_, car[i]->s), at(hi_, car[i]->s) - car[i]->lat) / 3.); }      // perto da beira para de balancar
    // Velocidade de cada um na amarela: segue o carro da frente na fila; quem esta longe chega mais rapido, sem frear forte.
    double hold(int i, double v, double &ff) {
        const int k = std::find(queue.begin(), queue.end(), i) - queue.begin(); if (k >= (int)queue.size()) return 0; double lim; const Car &c = *car[i];
        if (k == 0) { const Official &p = crew[0]; const double x = dist(c.s, p.s); lim = p.mode == 1 && p.v > 5 && x > -30 && x < 900 ? std::min(62., p.v + .16 * (x - 38)) : step_y == 2 ? pv_ : caution; if (p.mode == 1 && p.v > 5 && x < 12) lim = p.v - 4; }
        else { const Car &a = *car[queue[k - 1]]; double x = dist(c.s, a.s); if (drv[i].volta) { if (x > 0 && x < 300) drv[i].volta = false; else if (x < 0) x += L_; } if (x <= 0) { lim = std::max(18., a.speed() - 5); return std::max(lim, v - 5); } const double e = x - LEN - 5 - .20 * v; lim = std::min(62., a.speed() + (e > 0 ? std::min(.22 * e, std::sqrt(2 * 1.6 * e)) : .4 * e)); if (x < 70) { ff = std::clamp(drv[queue[k - 1]].acc, -7., 2.5) * (x > 0 ? 1 : 0); return std::max(lim, v - 5); } }
        if (inc_s >= 0 && !clear_) { const double x = dist(c.s, inc_s); if (x > -40 && x < 420) lim = std::min(lim, 28 + .06 * std::max(0., x - 60)); }
        if (!misto) for (size_t j = 1; j < crew.size(); j++) if (crew[j].espera > 5) { const double x = dist(c.s, crew[j].s); if (x > 8 && x < 400 && v * v / 12 < x - 10 && na_faixa(crew[j], c.lat, x, v)) lim = std::min(lim, std::sqrt(2 * 4. * std::max(0., x - 28))); }      // segura a fila para o resgate cruzar
        return std::max(lim, v - 2.6);
    }
    // Oficial atras de outro que anda na mesma faixa: segura a distancia
    double atras(const Official &o, double g) const { for (const Official &q : crew) { if (&q == &o || !q.mode || q.v < 2 || q.via != o.via || std::fabs(q.lat - o.lat) > 2.6) continue; const double x = dist(o.s, q.s); if (x > 0 && x < 45) g = std::min(g, q.v * (x < 9 ? .8 : 1) + std::sqrt(2 * 2. * std::max(0., x - 9))); } return g; }
    // Resgate, ambulancia e pace car nao atropelam: seguem quem anda na frente, desviam de quem parou e nao fecham quem esta ao lado
    void respeita(const Official &o, double &g, double &y) const {
        for (size_t i = 0; i < car.size(); i++) {
            const Car &c = *car[i]; if (drv[i].out || c.via != (o.via != 0)) continue; const double x = dist(o.s, c.s), dl = c.lat - o.lat, v = c.speed(); if (x < -9 || x > 60) continue;
            if (x < 7) { if (std::fabs(dl) < 4.5 && std::fabs(dl) > 1.2 && (y - o.lat) * dl > 0) y = o.lat; if (x < 0 || std::fabs(dl) > 2.3) continue; }
            if (v < 5) { const double d = 3.2, a = c.lat - d, b = c.lat + d; if (std::fabs(y - c.lat) < d || (y - c.lat) * -dl < 0) y = b > at(hi_, o.s) + 2 || (a > at(lo_, o.s) - 1 && std::fabs(o.lat - a) < std::fabs(o.lat - b)) ? a : b; }
            if (std::fabs(dl) < 2.5) g = std::min(g, std::max(v * (x < 12 ? .8 : 1), v < 5 && std::fabs(y - o.lat) > .3 && x > 7 ? 2.5 : 0.) + std::sqrt(2 * 2.5 * std::max(0., x - 11)));
        }
    }
    // Faixa de rolagem do box de Taruma: da entrada ate a saida colada na zebra da curva 1
    double faixa_box(double s) const { const Box &b = pista_->box; const double l0 = b["lat_via"], x0 = dist(b["lim1"], s), q = dist(s, b["s_ent"]); double e_; if (b.entrada(s, e_) || b.saida(s, e_)) return e_; if (b["sai_len"] > 0 && x0 > 0 && x0 < 400) return l0 + (at(hi_, s) - l0) * smooth((x0 - b["sai_ini"]) / b["sai_len"]); if (x0 > 0 && x0 < 400) { const double m = at(hi_, s) + 1.2 + b["sai_off"], y = l0 + (m - l0) * smooth((x0 + 5) / 55); return y + (at(hi_, s) - y) * smooth((x0 - 175) / 75); } return q > -10 && q < 400 ? at(hi_, s) + .3 + (l0 - at(hi_, s) - .3) * smooth((95 - q) / 85) : l0; }
    // Direcao de prova (a cada 10 ms): pace car, resgate, bandeiras, chegada.
    void control(const Track &t, bool human) {
        const double T = .01; const int n = (int)car.size(); Official &p = crew[0]; int lead = 0; for (int i = 0; i < n; i++) if (place[i] == 0) lead = i; Car &l = *car[lead]; const double lp = progress(lead);
        // Pace car: motorista de verdade, tira o pe na curva, acelera na saida e oscila um pouco
        const double to = turn_[cell(p.s)], nat = 1.6 * std::sin(clock * .23 + 1) + 1.0 * std::sin(clock * .61) + .5 * std::sin(clock * 1.37 + 2), base = step_y == 2 ? pace : caution; double vg = 0; const Box &bx = t.box; const bool via = misto && bx["via"] > 0;
        if (misto) base_vel_ = std::clamp(.55 * lento(p.s + 12), 13., 34.);
        if (p.mode == 1 && p.via) {
            vg = p.s > bx["p_bico1"] - 30 && phase == YELLOW ? 16 : 14; const double falta = bx["p_volta"] + 2 - p.s;
            if (misto && phase == YELLOW && falta > 0 && falta < 45) for (size_t i = 0; i < car.size(); i++) if (!drv[i].out && !car[i]->via && car[i]->speed() > 3) { const double x = dist(car[i]->s, bx["s_volta"] + 12); if (x > -14 && x < 25 + 3 * car[i]->speed()) { vg = std::min(vg, std::sqrt(2 * 3. * std::max(0., falta - 1))); break; } }      // so entra na pista com espaco: nunca atravessa a fila
        }
        else if (p.mode == 1) {
            const double x = dist(l.s, p.s); vg = (to < 60 ? base * .93 : to < 260 ? base * (.95 + .0003 * to) : base * 1.04) + nat; if (misto) vg = base_vel_ + .5 * nat;
            if (phase == YELLOW && !picked_) { const double vl = l.speed(); if (x > 0 && x < 40 + 5.4 * vl && (misto || x > (vl * vl - 700) / 7)) picked_ = true; else vg = 0; } else if (x > 400 || x < -20) vg = std::min(vg, base * .55); else if (x > 160) vg = std::min(vg, base * .8);     // espera o lider na saida dos boxes
            if (phase == YELLOW && inc_s >= 0 && !clear_) { const double d = dist(p.s, inc_s); if (d > -45 && d < 400) vg = std::min(vg, 24 + .06 * std::max(0., d - 70)); }      // devagar ao lado do resgate
            if (!misto && phase == YELLOW && batido_perto(p)) vg = std::min(vg, 24.);
            if (step_y == 2 && (misto ? dist(zp_, p.s) > 0 && dist(zp_, p.s) < 60 : p.s > 1960 && p.s < 2300 && (phase != FORM || voltas_aquecimento <= 0 || ref_ >= 1560 + voltas_aquecimento * L_ - 500))) { p.mode = 2; p.lights = false; }      // oval: pace car so sai depois das voltas de aquecimento
        } else if (p.mode == 2 && misto) {
            vg = 18; if (p.via) { const double x = p.home - p.s; vg = std::min(18., std::sqrt(2 * 3. * std::max(0., x - 1))); if (x < 2) { p.mode = 0; vg = p.v = 0; } } else if (bx["resg_s"] > 0) { const double x = Autopilot::wrap(p.home - p.s, L_); vg = std::min(dist(bx["s_ent"], p.s) > -60 ? 14. : 20., std::sqrt(2 * 3. * std::max(0., x - .8))); if (x < 1.2 || x > L_ - 20) { p.mode = 0; p.sai = 1; vg = p.v = 0; } } else if (!via) { vg = 22; if (dist(zp_, p.s) > 160) { p.mode = 0; p.s = p.home; p.lat = p.vl; vg = p.v = 0; } }
        } else if (p.mode == 2) {
            vg = to < 45 ? 57 : 74; if (p.s > 3420 || p.s < p.home) vg = 26; const double x = Autopilot::wrap(p.home - p.s, L_); if (x < 1500) vg = std::min(vg, std::sqrt(2 * 3. * std::max(0., x - 1))); if (x < 2) { p.mode = 0; vg = 0; p.v = 0; }
        }
        if (misto) vg = atras(p, vg);
        const double atr = dist(l.s, p.s); p.v += std::clamp(vg - p.v, (!misto && p.mode == 1 && phase == YELLOW && atr > 0 && atr < 90 ? -2. : -4.5) * T, (p.v < 25 ? 5. : 3.) * T); const double plat = p.mode == 1 ? (p.v < 6 ? p.lat : std::clamp(at(base_, p.s) * .3 + 1, -2., 3.)) : misto ? (via ? -4 : -8) : p.s > 120 && p.s < 1000 ? (p.s > 270 ? 21.5 : 19.3) : p.s > 3400 || p.s <= 120 ? 14 : 0;      /* guardado fora da faixa: a 14 m fechava a saida do box */ bool segura = false; if (!misto && p.mode == 1 && phase == YELLOW && !p.via && p.s < 1300 && p.lat > at(hi_, p.s) + 1.8) { p.alvo = plat; segura = vem_carro(p, queue.empty() ? -1 : queue[0]); }      // so entra na frente do lider com a faixa livre
        const bool pb = misto && bx["resg_s"] > 0; if (pb && p.mode == 1 && p.sai > 0) { const double x0 = dist(bx["lim1"], p.s); if (x0 > 250) p.sai = -1; else if (x0 < 120) p.v = std::min(p.v, 15.); }
        const double wr = phase == YELLOW && p.v > 6 ? perto_resgate(p.s + 12 + p.v * 1.2) : 0; if (p.via || (misto && p.mode == 0)) { p.s += p.v * T; p.spin += p.v * T / .36; p.lat += std::clamp((p.mode == 0 ? p.vl : 0) - p.lat, -1.2 * T, 1.2 * T) * (p.v > .5 ? 1 : 0); if (p.via && p.mode == 1 && p.s > bx["p_volta"] + 12) { p.via = 0; p.s = Autopilot::wrap(bx["s_volta"] + 12, L_); p.lat = at(lo_, p.s) + 1; } }
        else { double y = segura ? std::max(14., p.lat) : (1 - wr) * plat + wr * lado_livre(p.s); if (!misto && !segura) y = desvia_batido(p, y); if (pb && p.v > 0 && p.mode == 1 && p.sai > 0) y = faixa_box(p.s); if (pb && p.mode == 2) y = Autopilot::wrap(p.home - p.s, L_) < 40 ? p.vl : faixa_box(p.s); move(p, y, T); } if (via && p.mode == 2 && !p.via && dist(bx["s_in"], p.s) > 0) { p.via = 1; p.s = bx["p_in"] + dist(bx["s_in"], p.s); p.lat = 1; }
        // Ritmo da primeira fila: acompanha o pace car; depois dele, o lider mantem
        const double vr = p.mode == 1 ? p.v + .22 * (Autopilot::wrap(p.s, L_) - ref_ - 42) : pace + .7 * std::sin(clock * .5); pv_ += std::clamp((vr - pv_) * .8, -2.2, 1.8) * T; if (phase == FORM) ref_ += pv_ * T;
        // Verde: decisao do lider dentro da zona
        if (phase != GREEN && step_y == 2 && p.mode != 1) {
            const int q0 = queue[0]; const Car &q = *car[q0]; const bool dele = q0 == 0 && human; if (phase == YELLOW) pv_ = misto ? std::max(20., .55 * lento(q.s)) : std::max(pace - 3, pv_);
            if (q.s > zone_a && q.s < zone_b + 60 && (dele ? q.speed() > pv_ + 3.5 || q.s > zone_b : q.s > go_s_)) {
                if (human && ahead()) { drv[0].pen += 15; }
                green = clock; if (phase == YELLOW) for (size_t k = 0; k < queue.size(); k++) { Driver &d = drv[queue[k]]; d.react = .12 + .05 * std::min<size_t>(k, 12) * (1 + .3 * rnd()); d.off = car[queue[k]]->lat - (misto ? linha(queue[k], car[queue[k]]->s) : at(base_, car[queue[k]]->s)) - d.bias; d.voff = 0; d.cool = misto ? clock + 1.5 : 1.5; } else drv[q0].react = 0;
                if (phase == FORM) fecha_aquecimento(); for (auto &d : drv) if (d.still > 2) d.visto = true; phase = GREEN; inc_s = -1; go_s_ = zone_a + (zone_b - zone_a) * (.5 + .5 * rnd()) * .8;
            }
        }
        // Incidentes: rodou, parou ou quebrou
        for (int i = 0; i < n; i++) if (!drv[i].out) {
            Driver &d = drv[i]; const Car &c = *car[i]; const double v = c.speed(), al = v > 8 ? dot(c.q.m() * V3{1, 0, 0}, c.vel) / v : 1; if (d.crash == 4 && c.s > d.bate && c.s < d.bate + 40 && phase == GREEN) d.crash = 1; if (bot(i) && !d.crash && phase == GREEN && c.avaria() > (misto && pista_->box.ok() ? .95 : .45)) d.crash = 3;      /* pista com box: ate 95% de dano vai se arrastando consertar (estrategia), so depois abandona */ if (misto && d.crash == 3 && phase == GREEN && c.s > .43 * L_ && c.s < .60 * L_) d.crash = 2; if (d.crash == 3 && phase == GREEN && !misto && c.s > 1430 && c.s < 1950 && (d.ni == 0 && (d.no == 0 || c.avaria() > .45))) d.crash = 2; /* encosta na grama da reta oposta */ d.still = estado_box(i) >= 2 ? 0 : v < (misto ? 4 : 14) || al < .6 ? d.still + T : 0;
            if (d.visto && v > 15) d.visto = false;      // visto: ja estava parado quando a corrida voltou, ou ja causou a amarela; so conta de novo depois de andar
            if (phase == GREEN && rule && !d.visto && (d.still > (misto ? 2.5 : al < .6 ? .35 : 1.5) || (d.crash == 1 && c.wall_gap < .1) || (d.crash == 2 && v < (misto ? 5 : 72)))) { if (bot(i) && !d.crash) d.crash = 1; yellow(c.s, c.lat); inc_car_ = i; d.visto = true; }
            else if (phase == YELLOW && bot(i) && !d.crash && d.still > (al < .6 ? 3 : c.avaria() > .45 ? 9 : 60)) { d.crash = 1; queue.erase(std::remove(queue.begin(), queue.end(), i), queue.end()); if (clear_) { clear_ = sent_ = inc_fixo_ = false; t_fim_ = 0; t_yellow = clock; work_ = 0; inc_car_ = i; step_y = 0; packed_ = -1; } }     // outro carro parado durante a amarela: novo resgate
            else if (phase == YELLOW && !bot(i) && d.still > 8 && queue.back() != i) { queue.erase(std::remove(queue.begin(), queue.end(), i), queue.end()); queue.push_back(i); d.volta = true; }
            if (laps && !d.fin && phase != FORM && (over || i == lead) && lastp_[i] > 0 && std::floor(progress(i) / L_) > std::floor(lastp_[i] / L_) && (over || progress(i) >= laps * L_)) { d.fin = clock; d.vfim = (int)std::floor(progress(i) / L_); over = true; }
            if (lastp_[i] > 0 && std::floor(progress(i) / L_) > std::floor(lastp_[i] / L_)) { fecha_volta(i); estrategia(i); }
            lastp_[i] = progress(i);
        }
        if (phase == GREEN && rule) { const int k = dest.perigo(t); if (k >= 0) { yellow(dest.p[k].s, dest.p[k].lat); inc_car_ = -1; } else if (const int m = barr.perigo(); m >= 0) { yellow(barr.solto[m].s, barr.solto[m].lat); inc_car_ = -1; } }       // peca grande no asfalto: amarela
        // Sorteio por volta com a frequencia das 500 Milhas de 2019, 2020, 2021, 2023, 2024 e 2026 (1200 voltas): 27 amarelas por batida e 11 quebras; batidas por curva 9, 7, 4 e 4 (docs/incidentes_indy500.md)
        if (phase == GREEN && rule && azar > 0 && lp > 0 && (int)(lp / L_) > nlap_) {
            nlap_ = (int)(lp / L_); auto u = [&] { return .5 + .5 * rnd(); }; const double a = u(); const int k = 1 + (int)(u() * .999 * (n - 1));
            if (!laps || nlap_ < laps - 1) { if (a < azar * 27 / 1200) { const double w = u() * 24; crash(k, w < 9 ? 1 : w < 16 ? 2 : w < 20 ? 3 : 4); } else if (a < azar * 38 / 1200) breakdown(k); }
        }
        if (phase == YELLOW) {
            if (inc_car_ >= 0 && inc_car_ < n && !clear_ && !inc_fixo_) {      // o local acompanha o carro ate ele parar (ou 12 s); depois fica onde esta, senao o resgate nunca chega
                const Car &w = *car[inc_car_]; const bool anda = !bot(inc_car_) && clock > t_yellow + 3 && w.speed() > 8;
                if (anda) { inc_car_ = -1; inc_fixo_ = true; }                         // jogador voltou a andar: nao ha carro para tirar, so a pista para conferir
                else { if (!drv[inc_car_].out) { inc_s = w.s; inc_lat = w.lat; } if (w.speed() < 1 || clock > t_yellow + 12) inc_fixo_ = true; }
            }
            if (misto && p.mode == 2 && step_y == 0) { p.mode = p.via ? 0 : 1; p.lights = true; } if (step_y == 0 && (p.mode == 0 || (p.mode == 2 && dist(p.s, p.home) < 50))) { p.mode = 1; p.lights = true; }     /* no passo 2 ele ja entrou: quem decide agora e o lider */
            // A direcao de prova acerta a ordem de quem se cruzou no susto do acidente; o jogador que passou alguem tem 20 s para devolver
            if (!sorted_ && clock > t_yellow + 8 && !queue.empty()) {
                sorted_ = true; const int q0 = queue[0]; std::vector<std::pair<double, int>> o; for (int q : queue) o.push_back({q == q0 ? -1 : std::fmod(car[q0]->s - car[q]->s + 2 * L_, L_), q}); std::vector<int> antes_(queue); std::sort(o.begin(), o.end()); queue.clear(); double ant = 0;
                for (auto &q : o) { queue.push_back(q.second); drv[q.second].volta = q.second != q0 && (q.first - ant > .35 * L_ || (queue.size() > 2 && drv[queue[queue.size() - 2]].volta && q.first > .5 * L_)); ant = std::max(0., q.first); }
            }
            for (size_t k = 2; k < queue.size() && sorted_; k++) {
                const int a = queue[k - 1], b = queue[k]; const double x = dist(car[b]->s, car[a]->s); double &w = drv[b].troca; if (drv[b].volta || x > -4 || x < -150) { w = 0; continue; } w += T;
                if (w > (b == 0 && human ? 20 : 3)) { if (b == 0 && human) drv[0].pen += 15; std::swap(queue[k - 1], queue[k]); std::swap(drv[a].volta, drv[b].volta); w = drv[a].troca = 0; }
            }
            // Acidente grande embaralha a fila: com a pista limpa, a ordem passa a ser a de quem esta na frente de quem no asfalto, ate a fila fechar
            if (clear_ && packed_ < 0 && step_y == 0 && queue.size() > 2 && clock > t_ordem_ + 12) {
                t_ordem_ = clock; const int q0 = queue[0]; std::vector<std::pair<double, int>> o; for (int q : queue) o.push_back({q == q0 ? -1 : std::fmod(car[q0]->s - car[q]->s + 2 * L_, L_), q}); std::stable_sort(o.begin(), o.end()); queue.clear(); double ant = 0; for (auto &q : o) { queue.push_back(q.second); Driver &d = drv[q.second]; d.volta = q.second != q0 && (q.first - ant > .35 * L_ || (queue.size() > 2 && q.first > .5 * L_ && drv[queue[queue.size() - 2]].volta)); d.troca = 0; ant = std::max(0., q.first); }   // quem ficou na frente do lider da a volta
            }
            const bool field = clock > t_yellow + 5; int busy = 0, there = 0;
            if (field && !clear_ && !sent_) {      // manda as duas caminhonetes e a ambulancia mais perto (sempre no sentido da pista)
                std::vector<std::pair<double, int>> o; for (int k = 1; k < (int)crew.size(); k++) o.push_back({Autopilot::wrap(inc_s - crew[k].s - 25, L_), k}); std::sort(o.begin(), o.end()); int a = 0, b = 0; for (auto &q : o) { Official &c = crew[q.second]; if (c.kind == 1 ? a++ < 2 : b++ < 1) { c.mode = 1; c.lights = true; c.wait = 14 + 10 * (c.kind == 2 ? 2 : a - 1); c.desl = c.kind == 1 && a == 2 ? 0 : (inc_lat > .5 * (at(lo_, inc_s) + at(hi_, inc_s)) ? 2.7 : -2.7); } /* a segunda caminhonete para antes, na linha do acidente, como escudo; a outra e a ambulancia do lado protegido */ } sent_ = true;
            }
            for (size_t k = 1; k < crew.size(); k++) if (crew[k].mode == 1) { busy++; there += crew[k].v < .5 && std::fabs(dist(crew[k].s, inc_s)) < 60 && (misto || std::fabs(crew[k].lat - crew[k].alvo) < 1.6); }
            const double esp_ = clock - t_yellow; if (sent_ && !clear_ && busy && (there == busy || (misto && ((there && esp_ > 150) || esp_ > 210))) /* um deles preso atras de carro parado nao segura o resgate para sempre */ && (inc_car_ < 0 || car[inc_car_]->speed() < 1 || !bot(inc_car_))) work_ += T;
            int npn = 0; barr.perigo(&npn); if (work_ > (misto ? 14 + std::min(60, 2 * npn) : 60) && !clear_) { clear_ = true; barr.refaz(); t_limpo_ = clock; t_ordem_ = clock - 6; dest.limpa(); for (int q : queue) if ((q || !human) && car[q]->avaria() > .1) car[q]->conserta(); /* provisorio: conserto na amarela ate os outros pilotos pararem no box */ for (int i = 1; i < n; i++) if (drv[i].crash) { drv[i].out = true; car[i]->pos.z -= 60; } if (inc_car_ == 0 && car[0]->speed() < 14) rejoin(t); for (size_t k = 1; k < crew.size(); k++) if (crew[k].mode == 1) crew[k].mode = 2; }
            // Pista limpa ha mais de 75 s: quem nao acompanha a fila (avariado, perdido, parado) vai para o fim dela e nao segura a relargada
            const bool tarde = clear_ && clock > t_limpo_ + 75;
            if (tarde && step_y < 2 && clock > t_fim_ + 5) { t_fim_ = clock; int ult = queue.empty() ? -1 : queue[0]; for (size_t k = 1, m = queue.size(); k < m; m--) { while (k < m && !drv[queue[k]].volta) { const double x = dist(car[queue[k]]->s, car[ult]->s); if (x < -4 || x > 300) break; ult = queue[k++]; } if (k >= m) break; const int q = queue[k]; queue.erase(queue.begin() + k); queue.push_back(q); drv[q].volta = true; drv[q].troca = 0; } }
            bool pack = clear_ && p.mode == 1 && p.v > (misto ? 8 : 20) && dist(l.s, p.s) < 110 && dist(l.s, p.s) > 0; for (size_t k = 1; k < queue.size() && pack; k++) { const double x = dist(car[queue[k]]->s, car[queue[k - 1]]->s); if (tarde && drv[queue[k]].volta) continue; if (x < 0 || (x > 48 && !tarde)) pack = false; } for (size_t k = 1; k < crew.size(); k++) if (crew[k].mode && !misto && crew[k].lat < 11.5) pack = false; if (p.via) pack = false;
            // Pista mista: o resgate voltando para a base nao impede a fila de fechar. So segura a ordem de relargar se nao chega a base antes de o lider chegar na zona da verde
            bool livre = true; if (misto) for (size_t k = 1; k < crew.size(); k++) { const Official &o = crew[k]; if (o.mode && !(std::fabs(o.lat - o.vl) <= 1.5 || o.lat >= at(hi_, o.s) + 4.5) && (o.mode == 1 || Autopilot::wrap(o.home - o.s, L_) / 18 + 4 > Autopilot::wrap(zone_a - p.s, L_) / 22)) livre = false; }
            if (pack) t_pack_ = clock; else if (packed_ >= 0 && step_y == 0 && clock > t_pack_ + 15) packed_ = -1;      /* a fila desmanchou: volta a acertar a ordem */ if (pack && packed_ < 0) packed_ = lp; if (pack && step_y == 0 && full) step_y = 1; const double x = p.s; const bool volta = !full || (camp && clock > t_yellow + 200) || std::floor(lp / L_) > std::floor(packed_ / L_) + 0; if (pack && livre && step_y < 2 && volta && (misto ? x > .40 * L_ && x < .78 * L_ && dist(x, zp_) > 150 : x > 900 && x < 1900)) { step_y = 2; if (misto) { dest.limpa(); barr.refaz(); } }      /* peca que caiu depois da limpeza nao pode dar outra amarela no instante da verde */
        } else { sent_ = false; if (phase == GREEN && clock > green + 1) step_y = 0; }
        for (size_t k = 1; k < crew.size(); k++) {
            Official &c = crew[k]; double g = 0, y = c.vl; if (misto) {
                const double cor = std::min(30., .62 * lento(c.s + 8)); if (c.mode == 1) { const double x = Autopilot::wrap(inc_s - c.wait - c.s, L_), xs = x > L_ - 80 ? 0 : x; g = xs < .5 ? 0 : std::min(cor, std::sqrt(2 * 3.5 * std::max(0., xs - .3))); y = xs < 60 ? inc_lat : .7 * at(base_, c.s); if (c.sai > 0) { const double x0 = dist(bx["lim1"], c.s); if (x0 > 250) c.sai = -1; else { y = faixa_box(c.s); if (x0 < 120) g = std::min(g, 13.); } } }
                else if (c.mode == 3) { const double x = dist(c.home, c.s); y = c.vl; g = x > .4 ? -std::min(3.5, .6 + .5 * x) : 0; if (x <= .4) { c.mode = 0; c.lights = false; c.v = 0; } }      // de re para dentro da agulha
                else if (c.mode == 2 && c.agulha) { const double x = Autopilot::wrap(c.home + 48 - c.s, L_); y = x < 50 ? c.vl : x < 160 ? at(hi_, c.s) + .6 : .7 * at(base_, c.s); g = std::min(x < 60 ? 9. : cor, std::sqrt(2 * 3. * std::max(0., x - .5))); if (x < 1.5 || x > L_ - 5) { c.mode = 3; c.v = 0; } }
                else if (c.mode == 2 && bx["resg_s"] > 0) { const double x = Autopilot::wrap(c.home - c.s, L_), e = dist(bx["s_ent"], c.s); const bool box = e > -110 && x < 420; y = x < 40 ? c.vl : box ? faixa_box(c.s) : .7 * at(base_, c.s); g = std::min(box ? 14. : cor, std::sqrt(2 * 3. * std::max(0., x - .5))); if (x < 1.5 || x > L_ - 5) { c.mode = 0; c.sai = 1; c.lights = false; } }
                else if (c.mode == 2) { const double x = Autopilot::wrap(c.home - c.s, L_); y = x < 45 ? c.vl : .7 * at(base_, c.s); g = std::min(cor, std::sqrt(2 * 3. * std::max(0., x - .5))); if (x < 1.5 || x > L_ - 5) { c.mode = 0; c.lights = false; } }
            } else if (c.mode == 1) { const double x = Autopilot::wrap(inc_s - c.wait - c.s, L_), xs = x > L_ - 80 ? 0 : x; g = std::min(33., std::sqrt(2 * 3.5 * std::max(0., xs - .3))); if (xs < .5) g = 0; const double side = std::clamp(inc_lat + c.desl, at(lo_, c.s) - .3, at(hi_, c.s) + 4.); y = xs < 90 ? side : 14; if (xs < 90 && xs > .5 && y < 13) y = desvia_batido(c, y, xs + 4); c.alvo = y; if (xs < 90 && std::fabs(c.lat - y) < 1.5) c.espera = 0; else if (y < 13 && xs < 90 && c.lat > at(hi_, c.s) + 2.2 && vem_carro(c, -1)) { c.espera += T; y = std::max(14., c.lat - .1); g = std::min(g, std::sqrt(2 * 3.5 * std::max(0., xs - 38))); } if (c.sai >= 0) { const double z = dist(c.s, c.sai + 5); if (z > 0 && z < 45 && c.lat > 20) y = c.vl; } }       // so vira para a pista depois da ponta do muro
            else if (c.mode == 3) { const double x = dist(c.home, c.s); y = c.vl; g = x > .4 ? -std::min(3.5, .6 + .5 * x) : 0; if (x <= .4) { c.mode = 0; c.lights = false; c.v = 0; } }
            else if (c.mode == 2 && c.sai >= 0) { const double x = Autopilot::wrap(c.sai + 34 - c.s, L_); y = x < 45 ? c.vl : 14; g = c.lat < 11 ? 14 : std::min(24., std::sqrt(2 * 3. * std::max(0., x - .5))); if (x < 60) g = std::min(g, 9.); if (x < 1.5 && c.lat > 12) { c.mode = 3; c.v = 0; } }      // passa da abertura e entra de re
            else if (c.mode == 2) { const double x = Autopilot::wrap(c.home - c.s, L_); y = x < 60 ? c.vl : 14; g = c.lat < 11 ? 14 : std::min(24., std::sqrt(2 * 3. * std::max(0., x - .5))); if (x < 1.5 && c.lat > 12) { c.mode = 0; c.lights = false; } }
            if (!misto && c.mode == 2) { c.alvo = 14; if (c.lat > at(hi_, c.s) + 2.2) c.espera = 0; else if (c.v < 1 && vem_carro(c, -1)) { g = 0; c.espera += T; } }      // so sai do acidente com a pista livre atras
            if (misto && c.mode == 2 && c.v < 1 && g > 0 && clock < t_limpo_ + 60) for (size_t i = 0; i < car.size(); i++) if (!drv[i].out && !car[i]->via && car[i]->speed() > 3) { const double x = dist(car[i]->s, c.s); if (x > -14 && x < 70) { g = 0; break; } }      // terminou o servico: so arranca depois que a fila passou
            if (misto && g > 0) { g = atras(c, g); respeita(c, g, y); }
            c.v += std::clamp(g - c.v, -5 * T, 3.2 * T); if (std::fabs(c.v) < .3 && std::fabs(g) < .3) c.v = 0; move(c, y, T);
        }
    }
    // Ha carro chegando no ponto onde o veiculo vai cruzar a pista? (cada carro conta pelo tempo que falta para chegar)
    // So conta quem vai passar na faixa que o veiculo cruza. Depois de 5 s esperando, a direcao de prova segura a fila (veja hold): ai so conta quem ja nao consegue parar.
    bool na_faixa(const Official &o, double lat, double x, double v) const { const double w = x > 1.5 * v ? perto_resgate(o.s) : 0, y = (1 - w) * lat + w * lado_livre(o.s); return y > std::min(o.alvo, o.lat) - 2.4 && y < std::max(o.alvo, o.lat) + 2.4; }
    bool vem_carro(const Official &o, int menos) const {
        auto vem = [&](double s, double lat, double v) { const double x = dist(s, o.s); return v > 6 && x > -9 && x < 15 + (o.espera > 5 ? v * v / 12 : 4.2 * std::max(0., v - .6 * o.v)) && na_faixa(o, lat, x, v); };
        for (size_t i = 0; i < car.size(); i++) if ((int)i != menos && !drv[i].out && !drv[i].crash && !car[i]->via && vem(car[i]->s, car[i]->lat, car[i]->speed())) return true;
        const Official &p = crew[0]; return &o != &p && p.mode == 1 && !p.via && vem(p.s, p.lat, p.v);
    }
    // Safety car: passa ao lado de carro parado no caminho
    double desvia_batido(const Official &p, double y, double ate = 150) const {
        for (int volta = 0; volta < 3; volta++) for (size_t i = 0; i < car.size(); i++) if (!drv[i].out && car[i]->speed() < 6) {
            const double x = dist(p.s, car[i]->s), l = car[i]->lat; if (x < -9 || x > ate || std::fabs(l - y) > 3.3) continue;
            const double a = at(lo_, car[i]->s) - .5, b = at(hi_, car[i]->s) + 5, e = l + 3.5, d = l - 3.5; y = d < a ? e : e > b ? d : std::fabs(e - p.lat) < std::fabs(d - p.lat) ? e : d;
        }
        return y;
    }
    bool batido_perto(const Official &p) const { for (size_t i = 0; i < car.size(); i++) if (!drv[i].out && car[i]->speed() < 6) { const double x = dist(p.s, car[i]->s); if (x > -9 && x < 420) return true; } return false; }
    // Carro contra veiculo de resgate ou pace car: caixa que nao se move
    void bate_resgate() {
        for (const auto &o : crew) if (!o.via) for (size_t i = 0; i < car.size(); i++) if (!drv[i].out && !fora(i) && !car[i]->via) {
            Car &c = *car[i]; const double x = dist(o.s, c.s); if (std::fabs(x) > 6 || std::fabs(c.lat - o.lat) > 4) continue; const V3 p = pista_->at(o.s, o.lat), f = unit(pista_->at(Autopilot::wrap(o.s + 1.5, L_), o.lat) - p), n{-f.y, f.x, 0}; const M3 R = c.q.m(); const double hl = o.kind ? 2.9 : 2.3, hw = o.kind ? 1.02 : .92; double fm = 0;
            for (const V3 &r : c.c.sil->cantos) {
                const V3 m = c.pos + R * r - p; const double qx = dot(m, f), qy = dot(m, n), dx = hl - std::fabs(qx), dy = hw - std::fabs(qy); if (dx <= 0 || dy <= 0) continue;
                const V3 nw = dx < dy ? f * (qx > 0 ? 1. : -1.) : n * (qy > 0 ? 1. : -1.), vr = c.vel + R * cross(c.omg, r) - f * o.v; const double vn = dot(vr, nw), fn = std::clamp(2e5 * std::min(dx, dy) - 9e3 * vn, 0., 9e4); const V3 vt = vr - nw * vn, F = nw * fn - unit(vt) * (.3 * fn * std::min(1., len(vt))); c.push += F; c.twist += cross(r, R.t(F)); c.bate(r.x, r.y, -vn); fm = std::max(fm, fn); c.hit = std::max(c.hit, std::min(1., std::fabs(vn) / 6));
            }
            if (fm > 0) { if (clock - t_res_ > 1) { toques_res++; pior_res = std::max(pior_res, fm); if (toques_res < 9) hits.push_back({clock, c.s, fm, (int)i, 100 + (int)(&o - &crew[0])}); } t_res_ = clock; }
        }
    }
    double t_res_ = -9;
public:
    int toques_res = 0; double pior_res = 0;
private:
    void move(Official &o, double lat, double T) { const double m = std::min(3.2, (o.kind ? .42 : .16) * std::fabs(o.v)) * T, dl = std::clamp((lat - o.lat) * .9 * T, -m, m); o.lat += dl; if (std::fabs(o.v) > .5) o.rumo += (std::atan(dl / T / o.v) - o.rumo) * std::min(1., 3 * T); o.s = Autopilot::wrap(o.s + o.v * T / std::max(.8, 1 - k_[cell(o.s)] * o.lat), L_); o.spin += o.v * T / .36; }
#include "misto.inc"
#include "box.inc"
    double base_vel_ = 20, zp_ = 0; double t_limpo_ = 0, t_ordem_ = 0, t_pack_ = 0, t_fim_ = 0; int inc_car_ = -1; bool inc_fixo_ = false, sent_ = false, picked_ = false, sorted_ = false;

    // Volante e pedais (a cada 1 ms).
    void drive(int i, double dt) {
        Car &c = *car[i]; Driver &d = drv[i]; Preview &p = d.ap.pv; const double v = std::max(5., c.speed()), f = std::clamp(dist(d.s0, c.s) / H, 0., 1.9); double g[Preview::N];
        for (int k = 0; k < Preview::N; k++) { const double x = k + f; const int j = (int)x; g[k] = d.g[j] * (1 - x + j) + d.g[std::min(j + 1, M - 1)] * (x - j); }
        const V3 left{-c.dir.y, c.dir.x, 0}; p.plan(c.lat, dot(c.vel, left) / std::max(5., dot(c.vel, c.dir)), g);
        const double ah = v * p.ahead, kt = at(k_, c.s + ah); Controls &u = d.u; u.steer = d.ap.steer_for(c, kt / std::max(.5, 1 - kt * c.lat) + p.at(ah) + .75 * curva_serpente(i, ah), dt);
        const V3 vb = c.q.m().t(c.vel); const double be = vb.y / std::max(10., vb.x), ex = be - std::clamp(be, -.035, .035); u.steer += ex * 1.3 * c.c.steer_ratio;       // traseira escapando: contra-esterco
        const double e = 1 - c.air.def, drag = .5 * c.c.rho * c.c.cda * v * v * e * e / c.c.mass + .5, push = std::min(11., .93 * c.c.power / std::max(v, 20.) / c.c.mass), a = std::min(1.5 * (d.vlim - v) + d.ff, d.amax < -3 ? d.amax * 1.15 : 99.);
        const double sf = std::max(c.wh[FL].slip, c.wh[FR].slip), sr = std::max(c.wh[RL].slip, c.wh[RR].slip);
        double thr = std::min(std::clamp((a + drag) / push, 0., 1.), std::clamp((d.limit + .14 - sf) / .14, 0., 1.)) * std::clamp(1.9 - sr, .12, 1.);       // frente fugindo: alivia antes de perder a linha
        if (turn_[cell(c.s)] < 30) thr *= std::clamp(2 - std::fabs(g[0] - c.lat) / 1.1, .15, 1.);     // na curva, saiu da linha: alivia ate voltar
        d.thr += std::clamp(thr - d.thr, -dt * 9, dt * 5); u.throttle = d.thr; u.brake = std::clamp((-a - drag - 1.5) / 26, 0., .9) * std::clamp(2.2 - 1.2 * std::max(sf, sr), .15, 1.); u.boost = false; u.clutch = 0;
        if (d.crash == 2 && c.lat < at(hi_, c.s) + (misto ? -.6 : 2.4)) u.throttle = v > 30 ? u.throttle * .7 : misto ? 0 : .3 * std::clamp((26 - v) / 4, 0., 1.); else if (d.crash == 1 || d.crash == 2) { u.throttle = 0; u.brake = d.crash == 1 ? .5 : v < 45 ? .25 : 0; if (d.crash == 1) u.steer = 0; }
        if (rodando(c)) { u.throttle = d.thr = 0; u.brake = 1; u.clutch = 1; }
        d.up = !d.up && c.rpm > c.c.rpm_max * (u.throttle > .8 ? .957 : .98) && c.gear < c.c.marchas && sr < 1.3; u.up = d.up; d.dn = !d.dn && c.gear > 1 && c.rpm * c.c.gear[c.gear - 2] / c.c.gear[c.gear - 1] < c.c.rpm_max * .938; u.down = d.dn;      // trocas de corrida: 4a na curva, 5a e 6a na reta conforme o vacuo
    }

    // Contato entre carros: pontos da silhueta de um contra a caixa do outro, no plano do chao; forca normal por
    // penetracao/velocidade de aproximacao (rede::net::forca_contato) mais atrito tangencial, somados em push/twist
    // dos dois e registrados em touches/hits/worst. Silhueta: contorno medido no modelo (carro/silhueta.h). Roda com roda (carro aberto) agarra e levanta a frente; contato
    // com carro remoto e permissivo (posicao estimada, sem catapulta); ghost_box e carro parado se livrando nao
    // geram contato. Teto: contorno em planta, sem altura nem deformacao continua.
    // Contato entre carros: silhueta com mola e amortecedor (E).
    void touch() {
        const int n = (int)car.size(); for (Car *c : car) c->push = c->twist = {}; bate_resgate(); if (car.size() < 2) return;
        for (int i = 0; i < n; i++) for (int j : near_[i]) if (j > i) {
            if (fora(i) && fora(j)) continue; if (fantasma_box(i, j)) continue;      // ghost no pit (multiplayer): atravessa sem contato, so dentro do pit
            if (std::fabs(dist(car[i]->s, car[j]->s)) > 6.5 || std::fabs(car[i]->lat - car[j]->lat) > 4.5) continue;
            if ((drv[i].livra > clock || drv[j].livra > clock) && std::min(car[i]->speed(), car[j]->speed()) < 5) continue;
            for (int w = 0; w < 2; w++) {
                Car &A = *car[w ? j : i], &B = *car[w ? i : j]; const Silhueta &sa = *A.c.sil, &sb = *B.c.sil; const M3 Ra = A.q.m(), Rb = B.q.m(); const bool rem = fora(i) || fora(j);      // remoto: posicao estimada, contato permissivo sem catapulta
                struct Toque { V3 r, q, n; double d; }; static thread_local std::vector<Toque> tq; tq.clear(); const V3 ab = A.pos - B.pos;
                for (size_t k = 0; k < sa.borda.size(); k++) {      // contorno de um dentro do contorno do outro, com um ponto no meio das faces compridas
                    const V3 &p0 = sa.borda[k], &p1 = sa.borda[(k + 1) % sa.borda.size()]; const int m = std::max(1, (int)std::ceil(len(p1 - p0) / .5));
                    for (int u = 0; u < m; u++) { const V3 r = p0 + (p1 - p0) * (u / (double)m); V3 q = Rb.t(ab + Ra * r), nb; const double d = sb.dentro(q.x, q.y, nb); if (d > 0) { q.z = 0; tq.push_back({r, q, nb, d}); } }
                }
                const double parte = std::min(1., 3. / std::max<size_t>(1, tq.size()));      // muitos pontos dividem a mesma mola: a dureza nao depende do detalhe do desenho
                for (const Toque &k : tq) {
                    const V3 nw = Rb * k.n, vr = A.vel + Ra * cross(A.omg, k.r) - B.vel - Rb * cross(B.omg, k.q); const double vn = dot(vr, nw); const bool lat = std::fabs(k.n.y) > .7;
                    const double fn = parte * rede::net::forca_contato(k.d, vn, lat, rem);
                    const bool rr = ficha_[i].m.aberto && ficha_[j].m.aberto && std::fabs(k.r.y) > .9 * sa.meia && std::fabs(k.q.y) > .75 * sb.meia; const V3 vt = vr - nw * vn; V3 F = nw * fn - unit(vt) * ((rr ? (rem ? .18 : .45) : (rem ? .10 : .15)) * fn * std::min(1., len(vt))); if (rr && fn > 0) F.z += (rem ? .14 : .55) * fn * std::clamp(std::fabs(dot(vr, Rb.x)) / 6 + .15, 0., 1.);       // roda com roda: borracha agarra e sobe; remoto sobe pouco
                    A.push += F; A.twist += cross(k.r, Ra.t(F)); B.push += F * -1; B.twist += cross(k.q, Rb.t(F)) * -1;
                    if (fn > 0) { A.bate(k.r.x, k.r.y, -vn); B.bate(k.q.x, k.q.y, -vn); float &l = last_[i * n + j]; if (clock - l > 1) { touches++; hits.push_back({clock, A.s, fn, w ? j : i, w ? i : j}); } l = (float)clock; worst = std::max(worst, fn); const double h = std::min(1., std::fabs(vn) / 6); A.hit = std::max(A.hit, h); B.hit = std::max(B.hit, h); }
                }
            }
        }
    }
};
