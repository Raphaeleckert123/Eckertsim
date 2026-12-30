// Replay estilo iRacing + analise ingame + compartilhamento opt-in.
// Teclas: Y replay liga/desliga, K play/pause, J/L -/+5 s, ,/. velocidade,
// U/O carro em foco, I incidente anterior/proximo (Shift), C camera no
// replay (TV/cockpit/perseguicao/livre), H salva replay, Shift+H carrega o
// ultimo salvo, A analise ingame, Shift+A compartilha com o piloto
// selecionado (config telemetria.piloto) via servidor ou arquivo.
#include "jogo.h"
#include <cmath>
#include <ctime>

void Jogo::replay_quadro(double dt) {
    for (auto &chegou : menu_.cli.pega_compartilha()) {  // telemetria compartilhada recebida
        static RecebeCompartilha rec; static std::string de_quem; static int quantas = 0; if (quantas >= 40) continue;      // teto por sessao: ninguem enche o disco dos outros
        if (de_quem != chegou.first) { rec = {}; de_quem = chegou.first; }
        if (rec.poe(chegou.second.data(), chegou.second.size()) && rec.completo()) {
            CreateDirectoryA("config", nullptr); CreateDirectoryA("config/telemetria", nullptr);
            const std::string arq = "config/telemetria/recebida_" + nome_de_arquivo(de_quem) + ".ecshare";
            FILE *f = std::fopen(arq.c_str(), "wb");
            if (f) { std::fwrite(rec.buf.data(), 1, rec.buf.size(), f); std::fclose(f); }
            hud_.aviso("Telemetria recebida de " + de_quem + " em " + arq);
            rec = {}; de_quem.clear(); quantas++;
        }
    }
    if (rep_.tocando) { rep_.avanca(dt); return; }
    if (!ao_vivo_ || estado_ != PISTA || t_.c.empty()) return;
    if (cfg_.ha("replay.liga") && cfg_["replay.liga"] == 0) return;
    if (!rep_.gravando) {
        std::vector<std::string> nomes;
        for (size_t i = 0; i < t_.c.size(); i++)
            nomes.push_back(i < gente_.size() ? gente_[i].num : std::to_string(i + 1));
        if (!nomes.empty()) nomes[0] = "Voce";
        rep_t_ = 0; rep_.comeca(0, pista_, nomes);
    }
    rep_t_ += dt;
    if (!rep_.hora(rep_t_)) return;
    std::vector<CarroReplay> carros;
    for (size_t i = 0; i < t_.c.size(); i++) {
        const CarroTela &c = t_.c[i]; CarroReplay r;
        const F3 p = c.m.linha(3); r.x = p.x; r.y = p.y; r.z = p.z;
        for (int e = 0; e < 3; e++) { const F3 a = c.m.linha(e); r.base[e * 3] = a.x; r.base[e * 3 + 1] = a.y; r.base[e * 3 + 2] = a.z; }
        const F3 f = c.m.linha(2) * -1; r.guinada = std::atan2(f.x, -f.z);
        r.v = (float)c.v; r.ester = c.ester; r.lugar = (int16_t)c.lugar;
        r.melhor = (float)c.melhor; r.andou = (float)c.andou;
        for (int q = 0; q < 4; q++) r.dano[q] = c.dano[q];
        if (c.box) r.flags |= 1; if (c.freia) r.flags |= 2;
        if (i == 0) {
            r.rpm = (float)t_.eu.rpm; r.marcha = (int16_t)t_.eu.gear; r.volta = (int16_t)t_.eu.laps;
            if (t_.eu.hit > .25) r.flags |= 4;
            bool fora = false; for (auto &w : t_.eu.wh) fora |= w.grass;
            if (fora) r.flags |= 8;
        }
        carros.push_back(r);
    }
    rep_.grava(rep_t_, std::move(carros));
}

void Jogo::replay_teclas() {
    const bool shift = jan_.segura(VK_SHIFT);
    if (jan_.tecla('Y')) {
        if (rep_.tocando) { rep_.fecha(); sim_.parado(false); hud_.aviso("Replay fechado"); }
        else if (!rep_.q.empty()) {
            rep_.para_gravar(); rep_.abre(); rep_.vai(rep_.duracao());
            sim_.parado(true); hud_.aviso("Replay: K play, J/L pula, U/O foco, I incidente, C camera, Y fecha");
        } else hud_.aviso("Replay ainda sem gravacao");
        return;
    }
    if (jan_.tecla('A')) {
        if (shift) compartilha();
        else { analise_on_ = !analise_on_; if (analise_on_) hud_.aviso("Analise: setas trocam a volta, A fecha"); }
        return;
    }
    if (analise_on_) {
        if (jan_.tecla(VK_LEFT)) analise_volta_ = std::max(0, analise_volta_ - 1);
        if (jan_.tecla(VK_RIGHT)) analise_volta_++;
    }
    if (!rep_.tocando) return;
    if (jan_.tecla('K') || jan_.tecla(VK_SPACE)) rep_.tocando_play = !rep_.tocando_play;
    if (jan_.tecla('J')) rep_.pula(-5);
    if (jan_.tecla('L')) rep_.pula(5);
    if (jan_.tecla(VK_OEM_COMMA)) rep_.muda_velocidade(-1);
    if (jan_.tecla(VK_OEM_PERIOD)) rep_.muda_velocidade(1);
    const int n = rep_.q.empty() ? 1 : (int)rep_.q.back().carros.size();
    if (jan_.tecla('U')) rep_.foco = (rep_.foco + n - 1) % n;
    if (jan_.tecla('O')) rep_.foco = (rep_.foco + 1) % n;
    if (jan_.tecla('I')) { if (!rep_.proximo_incidente(shift ? -1 : 1)) hud_.aviso("Sem incidente nesse sentido"); }
    if (jan_.tecla('C')) { rep_.camera = (rep_.camera + 1) % 4; livre_ = rep_.camera == 3; }
    if (jan_.tecla('H')) {
        CreateDirectoryA("config", nullptr); CreateDirectoryA("config/replays", nullptr);
        if (shift) {
            if (rep_.carrega("config/replays/ultimo.ecrpl")) { rep_.abre(); hud_.aviso("Replay carregado"); }
            else hud_.aviso("Nenhum replay salvo em config/replays/ultimo.ecrpl");
        } else if (rep_.salva("config/replays/ultimo.ecrpl")) hud_.aviso("Replay salvo em config/replays/ultimo.ecrpl");
        else hud_.aviso("Nada pra salvar no replay");
    }
}

void Jogo::replay_poe() {
    auto carros = rep_.quadro();
    for (size_t i = 0; i < carros.size() && i < t_.c.size(); i++) {
        CarroTela c = t_.c[i]; const CarroReplay &r = carros[i];
        c.m = M4::de({r.base[0], r.base[1], r.base[2]}, {r.base[3], r.base[4], r.base[5]},
                     {r.base[6], r.base[7], r.base[8]}, {r.x, r.y, r.z});
        for (int q = 0; q < 4; q++) c.dano[q] = r.dano[q];
        c.ester = r.ester; c.fantasma = false;      // replay nao e ghost: quem atravessou no pit aparece solido na revisao
        if (i == 0) poe_carro(eu_, c, r.ester, t_.eu.c.cg);
        else if (i < corpo_.size() && corpo_[i] >= 0) {
            Corpo &b = riv_[corpo_[i]]; b.m->fora = false; poe_carro(b, c, 0, c.cg);
        }
    }
}

Camera Jogo::replay_camera() {
    auto carros = rep_.quadro();
    if (carros.empty()) return {M4(), 55};
    const CarroReplay &r = carros[std::clamp(rep_.foco, 0, (int)carros.size() - 1)];
    const M4 m = M4::de({r.base[0], r.base[1], r.base[2]}, {r.base[3], r.base[4], r.base[5]},
                        {r.base[6], r.base[7], r.base[8]}, {r.x, r.y, r.z});
    const F3 p = m.linha(3), f = m.linha(2) * -1;
    if (rep_.camera == 1)  // cockpit do carro em foco
        return {M4::move({0, .55f, .2f}) * m, (float)cfg_["fov"]};
    if (rep_.camera == 2)  // perseguicao
        return {M4::olha(p - f * 7 + F3{0, 2.2f, 0}, p + f * 6), 55};
    // TV: camera de pista fixa por trecho, olhando o carro em foco
    const F3 olho = p + F3{std::sin(r.guinada + 2.2f) * 26, 7, std::cos(r.guinada + 2.2f) * 26};
    return {M4::olha(olho, p), 38};
}

static std::string relogio_txt(double s) {
    char b[32]; std::snprintf(b, sizeof b, "%d:%05.2f", (int)s / 60, std::fmod(s, 60)); return b;
}
void Jogo::replay_desenha() {
    using namespace cores;
    const float W = ui_.larg;
    ui_.ret(0, 1018, W, 62, FUNDO);
    const double f = rep_.duracao() > 0 ? rep_.cursor / rep_.duracao() : 0;
    ui_.ret(60, 1052, W - 120, 6, {1, 1, 1, .2f});
    ui_.ret(60, 1052, (W - 120) * (float)f, 6, MARCA);
    for (const auto &x : rep_.incidentes)  // marcadores de incidente na linha do tempo
        ui_.ret(60 + (W - 120) * (float)(rep_.duracao() > 0 ? x.t / rep_.duracao() : 0), 1046, 3, 18, VERMELHO);
    char b[220];
    const char *cam[] = {"TV", "cockpit", "perseguicao", "livre"};
    std::snprintf(b, sizeof b, "REPLAY %s  %s / %s  %.2gx  foco #%d  camera %s  incidentes %zu",
                  rep_.tocando_play ? ">" : "||", relogio_txt(rep_.cursor).c_str(),
                  relogio_txt(rep_.duracao()).c_str(), rep_.velocidade, rep_.foco + 1,
                  cam[rep_.camera], rep_.incidentes.size());
    ui_.texto(60, 1042, b, 20, CLARO, true);
    // tabela de tempos
    auto carros = rep_.quadro(); auto tab = rep_.tabela();
    ui_.ret(36, 90, 430, 44 + 26 * std::min<size_t>(tab.size(), 20), FUNDO);
    ui_.texto(56, 122, "TEMPOS", 20, MARCA, true);
    const float lider = tab.empty() ? 0 : carros[tab[0]].andou;
    for (size_t k = 0; k < tab.size() && k < 20; k++) {
        const int i = tab[k]; const CarroReplay &r = carros[i];
        char l[160];
        std::snprintf(l, sizeof l, "%2zu  %-10s volta %d  %s  %s", k + 1,
                      i < (int)rep_.nomes.size() ? rep_.nomes[i].c_str() : "?",
                      r.volta + 1, r.melhor > 0 ? tempo(r.melhor).c_str() : "--:--.---",
                      k ? ("-" + std::to_string((int)(lider - r.andou)) + " m").c_str() : "lider");
        ui_.texto(56, 150 + 26 * (float)k, l, 17, i == rep_.foco ? MARCA : CLARO, i == rep_.foco);
    }
}

void Jogo::analise_desenha() {
    using namespace cores;
    Analise an; an.monta(tele_);
    const float W = ui_.larg;
    ui_.ret(120, 80, W - 240, 880, FUNDO);
    ui_.texto(160, 130, "ANALISE DE TELEMETRIA", 30, MARCA, true);
    if (an.voltas.empty()) { ui_.texto(160, 180, "Sem volta gravada ainda.", 20, CLARO); return; }
    analise_volta_ = std::clamp(analise_volta_, 0, (int)an.voltas.size() - 1);
    const VoltaAnalise &v = an.voltas[analise_volta_];
    const int mv = an.melhor_volta();
    char b[240];
    std::snprintf(b, sizeof b, "Volta %d de %zu   tempo %s   melhor %s   ABS %.0f%%   TC %.0f%%",
                  v.numero, an.voltas.size(), tempo(v.tempo).c_str(),
                  mv >= 0 ? tempo(an.voltas[mv].tempo).c_str() : "--:--.---",
                  an.fracao_atuando("ABS", v) * 100, an.fracao_atuando("TC", v) * 100);
    ui_.texto(160, 172, b, 20, CLARO);
    if (mv >= 0 && mv != analise_volta_) {
        std::snprintf(b, sizeof b, "Delta pra melhor volta no meio da pista: %+.2f s",
                      an.delta(v, an.voltas[mv], 1500));
        ui_.texto(160, 200, b, 18, FRACO);
    }
    // graficos por distancia: velocidade, acelerador/freio, ABS/TC
    struct Graf { const char *titulo; const char *a; const char *b; Cor ca, cb; float max; };
    const Graf gs[] = {{"Velocidade (km/h)", "Speed", nullptr, AZUL, AZUL, 320},
                       {"Acelerador / freio (%)", "ThrPed", "BrkPed", VERDE, VERMELHO, 100},
                       {"ABS / TC atuando", "ABS", "TC", AMARELO, MARCA, 1}};
    for (int g = 0; g < 3; g++) {
        const float y0 = 250 + g * 230, h = 170, x0 = 160, w = W - 320;
        ui_.texto(x0, y0 - 12, gs[g].titulo, 18, FRACO);
        ui_.ret(x0, y0, w, h, {1, 1, 1, .05f});
        auto traca = [&](const char *curto, Cor cor) {
            if (!curto) return;
            auto s = an.serie(an.canal(curto), v, 500);
            if (s.size() < 2) return;
            const float dmax = std::max(1.f, s.back().first);
            for (size_t i = 1; i < s.size(); i++)
                ui_.linha(x0 + w * s[i - 1].first / dmax, y0 + h - h * std::clamp(s[i - 1].second / gs[g].max, 0.f, 1.f),
                          x0 + w * s[i].first / dmax, y0 + h - h * std::clamp(s[i].second / gs[g].max, 0.f, 1.f), 2, cor);
        };
        traca(gs[g].a, gs[g].ca); traca(gs[g].b, gs[g].cb);
    }
    ui_.texto(160, 950, "Setas trocam a volta. Shift+A compartilha com o piloto selecionado. A fecha.", 16, FRACO);
}

void Jogo::compartilha() {
    const std::string para = cfg_.texto("telemetria.piloto");
    if (para.empty()) { hud_.aviso("Selecione o piloto em telemetria.piloto pra compartilhar"); return; }
    PacoteCompartilha p;
    if (!p.monta(tele_, cfg_.texto("rede.nome"), para,
                 {"Dist", "Speed", "ThrPed", "ThrApp", "BrkPed", "BrkApp", "ABS", "TC", "Gear", "RPM"})) {
        hud_.aviso("Sem telemetria gravada pra compartilhar"); return;
    }
    if (online_ && menu_.cli.compartilha(para, p.dados))
        hud_.aviso("Telemetria enviada via servidor pra " + para);
    else {  // fora do online: arquivo pronto pra mandar
        CreateDirectoryA("config", nullptr); CreateDirectoryA("config/telemetria", nullptr);
        const std::string arq = "config/telemetria/compartilha_" + nome_de_arquivo(para) + ".ecshare";
        FILE *f = std::fopen(arq.c_str(), "wb");
        if (f) { std::fwrite(p.dados.data(), 1, p.dados.size(), f); std::fclose(f); }
        hud_.aviso("Pacote de telemetria em " + arq);
    }
}
