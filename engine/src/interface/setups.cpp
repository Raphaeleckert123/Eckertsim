// Mesa de som e acerto, um conjunto por carro, com salvar e carregar por nome (config/setups/<carro>/<som ou acerto>/<nome>.json)
// GUIA DE LEITURA -- Acerto e mesa de som (tela de setup, um conjunto por carro)
// O que e: sliders de acerto e de som por carro, com presets e salvar/carregar por nome em JSON
//   (config/setups/<carro>/acerto ou som/<nome>.json; acerto tambem por pista, com o antigo so-por-carro ainda lendo).
// Nao e: a fisica do acerto (quem aplica os valores no carro e a simulacao, via sim_.acerto_valores) nem o som em si.
// Unidades na tela: quase tudo e multiplicador do valor de fabrica, mostrado em % (100% = fabrica) -- asa, molas,
//   amortecedores, barras, pressao (psi_f/psi_t sao multiplicador, nao psi de verdade), diferencial, marchas
//   (maior = mais curtas) e mapa do motor. Excecoes: cambagem/convergencia guardadas em rad e mostradas em graus;
//   altura guardada em m e mostrada em mm (desvio da fabrica); freio e desvio da reparticao dianteira, em pontos %.
// Presets (Fabrica/Chuva/Classificacao/Endurance) sao ponto de partida: aplicam um conjunto de valores de uma vez,
//   limitado a faixa de cada slider, e o piloto ajusta depois. Fabrica volta todos os sliders ao padrao.
// Onde mexer: faixa/passo/padrao de cada slider na tabela ACERTO_ no topo; valor de cada preset em valor_preset
//   (fora deste arquivo); nome/pasta do arquivo em pasta()/salva_setup()/carrega_setup().
// Teto: slider fora da faixa e cortado ao carregar/aplicar; arquivo de outro tipo (som x acerto) e recusado.
#include "menu.h"
#include <algorithm>
#include <filesystem>
#include <sstream>
using namespace cores; namespace fs = std::filesystem;
struct Faixa { const char *k, *nome; double a, b, passo, padrao, escala = 100; const char *un = "%"; };
static const Faixa ACERTO_[] = {{"asa_f", "Asa dianteira", .85, 1.2, .01, 1}, {"asa_t", "Asa traseira", .85, 1.2, .01, 1},
    {"mola_f", "Molas dianteiras", .7, 1.4, .02, 1}, {"mola_t", "Molas traseiras", .7, 1.4, .02, 1}, {"amort", "Amortecedores", .6, 1.6, .05, 1},
    {"barra_f", "Barra dianteira", .5, 1.5, .05, 1}, {"barra_t", "Barra traseira", .5, 1.5, .05, 1},
    {"camb_f", "Cambagem dianteira", -.05, .02, .005, 0, 57.29578, "°"}, {"camb_t", "Cambagem traseira", -.05, .02, .005, 0, 57.29578, "°"},
    {"conv_f", "Convergência dianteira", -.012, .012, .002, 0, 57.29578, "°"}, {"conv_t", "Convergência traseira", -.012, .012, .002, 0, 57.29578, "°"},
    {"alt_f", "Altura dianteira", -.025, .025, .005, 0, 1000, " mm"}, {"alt_t", "Altura traseira", -.025, .025, .005, 0, 1000, " mm"},
    {"psi_f", "Pressão dianteira", .88, 1.12, .01, 1}, {"psi_t", "Pressão traseira", .88, 1.12, .01, 1},
    {"freio", "Freio na dianteira", -.05, .05, .005, 0}, {"dif", "Diferencial (trava)", .4, 1.8, .05, 1},
    {"marchas", "Marchas (maior = mais curtas)", .92, 1.08, .01, 1}, {"mapa", "Mapa do motor", .84, 1, .01, 1}};
static const char *MICS[5] = {"Capacete", "Santantônio", "Escapamento", "Câmbio", "Asa"};
static std::vector<Faixa> faixas(bool som) { std::vector<Faixa> f; if (!som) { f.assign(std::begin(ACERTO_), std::end(ACERTO_)); return f; } for (auto &c : Mesa::I) f.push_back({c.chave, c.nome, 0, 3, .05, 1}); static const char *K[5] = {"mic0", "mic1", "mic2", "mic3", "mic4"}; for (int i = 0; i < 5; i++) f.push_back({K[i], MICS[i], 0, 2, .05, 1}); return f; }
std::string Menu::chave(bool som, const char *k) { return (som ? "mesa." : "acertos.") + cfg_.texto("inicio.carro") + "." + k; }
// Primeira vez de cada carro: herda o que valia para todos antes de existir um conjunto por carro
void Menu::garante() { for (bool som : {true, false}) for (auto &f : faixas(som)) { const std::string k = chave(som, f.k); if (cfg_.ha(k)) { cfg_[k] = std::clamp(cfg_[k], f.a, f.b); continue; } const std::string v = som ? std::string("mics.") + (std::strncmp(f.k, "mic", 3) ? "" : f.k + 3) : std::string("acerto.") + f.k; cfg_[k] = cfg_.ha(v) ? std::clamp(cfg_[v], f.a, f.b) : f.padrao; } }
void Menu::aplica_carro() { garante(); auto a = [&](const char *k) { return cfg_[chave(false, k)]; }; { double v[std::size(ACERTOS)]; for (size_t i = 0; i < std::size(ACERTOS); i++) v[i] = cfg_.ha(chave(false, ACERTOS[i].nome)) ? a(ACERTOS[i].nome) : ACERTOS[i].fabrica; sim_.acerto_valores(v, (int)std::size(ACERTOS)); } double m[5], n[MS_N]; for (int i = 0; i < 5; i++) m[i] = cfg_[chave(true, ("mic" + std::to_string(i)).c_str())]; for (int i = 0; i < MS_N; i++) n[i] = cfg_[chave(true, Mesa::I[i].chave)]; sim_.microfones(m); sim_.mesa(n); }
void Menu::fabrica(bool som) { for (auto &f : faixas(som)) cfg_[chave(som, f.k)] = f.padrao; mudou_ = true; estado = "De volta ao de fábrica."; }
bool Menu::botoes_setup(bool som) { const bool s = botao("Salvar setup"), c = botao("Carregar setup"); if (!s && !c) return false; abre_setups(som, s); return true; }
void Menu::pag_som(bool em_pista) {
    H = 40; garante(); titulo("Som", std::string(carro_info(cfg_.texto("inicio.carro")).nome) + (em_pista ? ": o som selecionado toca na hora" : ": pause na pista para ouvir enquanto ajusta")); regua("Volume geral", "volume", 0, 1, .05); regua("Sons do menu", "volume_menu", 0, 1, .05); y_ += 8; if (botoes_setup(true)) return;
    const bool q4 = carro_info(cfg_.texto("inicio.carro")).spec == 1; static const std::pair<int, const char *> SEP[] = {{MS_MOTOR, "CARRO"}, {MS_ROLA, "PNEUS E PISTA"}, {MS_ASSOALHO, "RASPADAS E BATIDAS"}, {MS_VENTO, "AR, ÁGUA E AMBIENTE"}};
    for (int i = 0; i < MS_N; i++) { for (auto &s : SEP) if (s.first == i) separa(s.second); if (!q4 && (i == MS_CARROCERIA || i == MS_ESTALO || i == MS_JATO)) continue; if (i_ == sel_) canal_ = i; regua(Mesa::I[i].nome, chave(true, Mesa::I[i].chave), 0, 3, .05); }
    separa("MICROFONES A BORDO"); for (int i = 0; i < 5; i++) { if (i_ == sel_) canal_ = MS_MOTOR; regua(MICS[i], chave(true, ("mic" + std::to_string(i)).c_str()), 0, 2, .05); } y_ += 14; if (botao("Voltar tudo a 100%")) fabrica(true);
}
void Menu::pag_acerto() { garante(); titulo("Acerto do carro", std::string(carro_info(cfg_.texto("inicio.carro")).nome) + " em " + pista_info(cfg_.texto("inicio.pista")).nome + ": 100% = fábrica");
    separa("PRESETS"); static const char *PR[4] = {"Fábrica", "Chuva", "Classificação", "Endurance"};
    for (int i = 0; i < 4; i++) if (botao(std::string("Preset: ") + PR[i])) { for (auto &f : ACERTO_) cfg_[chave(false, f.k)] = std::clamp(valor_preset(i, f.k), f.a, f.b); mudou_ = true; estado = std::string("Preset ") + PR[i] + " aplicado (ponto de partida)."; }
    separa("AERO"); for (auto &f : ACERTO_) if (!std::strncmp(f.k, "asa", 3)) regua(f.nome, chave(false, f.k), f.a, f.b, f.passo, f.escala, f.un);
    separa("SUSPENSÃO E GEOMETRIA"); for (auto &f : ACERTO_) if (std::strstr("mola amort barra camb conv alt", f.k) || !std::strncmp(f.k, "mola", 4) || !std::strncmp(f.k, "barra", 5) || !std::strncmp(f.k, "camb", 4) || !std::strncmp(f.k, "conv", 4) || !std::strncmp(f.k, "alt", 3) || !std::strcmp(f.k, "amort")) regua(f.nome, chave(false, f.k), f.a, f.b, f.passo, f.escala, f.un);
    separa("PNEU, FREIO, DIFERENCIAL E MOTOR"); for (auto &f : ACERTO_) if (!std::strncmp(f.k, "psi", 3) || !std::strcmp(f.k, "freio") || !std::strcmp(f.k, "dif") || !std::strcmp(f.k, "marchas") || !std::strcmp(f.k, "mapa")) regua(f.nome, chave(false, f.k), f.a, f.b, f.passo, f.escala, f.un);
    y_ += 8; if (botoes_setup(false)) return; if (botao("Voltar ao de fábrica")) fabrica(false); }

// --- Salvar e carregar ---
static fs::path pasta(const std::string &base, const std::string &carro, bool som, const std::string &pista = "") { return som || pista.empty() ? fs::u8path(base) / carro / (som ? "som" : "acerto") : fs::u8path(base) / carro / pista / "acerto"; }   // acerto salvo por carro+pista; som por carro
static std::string limpo(std::string s) { std::string r; for (char c : s) if ((unsigned char)c >= 32 && !std::strchr("<>:\"/\\|?*", c)) r += c; while (!r.empty() && (r.back() == ' ' || r.back() == '.')) r.pop_back(); while (!r.empty() && (r[0] == ' ' || r[0] == '.')) r.erase(0, 1); return r; }
void Menu::lista_setups() { lista_.clear(); std::error_code e;
    for (const fs::path &d : {pasta(setups, cfg_.texto("inicio.carro"), setup_som_, cfg_.texto("inicio.pista")), pasta(setups, cfg_.texto("inicio.carro"), setup_som_)})
        for (auto &x : fs::directory_iterator(d, e)) if (x.path().extension() == ".json" && std::find(lista_.begin(), lista_.end(), x.path().stem().u8string()) == lista_.end()) lista_.push_back(x.path().stem().u8string());
    std::sort(lista_.begin(), lista_.end()); }
void Menu::abre_setups(bool som, bool salvando) { setup_som_ = som; salvando_ = salvando; troca_.clear(); estado.clear(); lista_setups(); for (int i = 1;; i++) { nome_ = "Setup " + std::to_string(i); if (std::find(lista_.begin(), lista_.end(), nome_) == lista_.end()) break; } abre(SETUPS); }
bool Menu::salva_setup(const std::string &n) {
    std::error_code e; const std::string c = cfg_.texto("inicio.carro"); const fs::path d = pasta(setups, c, setup_som_, cfg_.texto("inicio.pista")), a = d / fs::u8path(n + ".json"), t = d / "gravando.tmp"; fs::create_directories(d, e); garante();
    { std::ofstream f(t, std::ios::binary); if (!f) return false; f << "{\"tipo\":\"" << (setup_som_ ? "som" : "acerto") << "\",\"carro\":\"" << c << "\",\"valores\":{"; bool v = false; for (auto &x : faixas(setup_som_)) { f << (v ? ",\n" : "\n") << '"' << x.k << "\":" << cfg_[chave(setup_som_, x.k)]; v = true; } f << "\n}}\n"; if (!f) return false; }
    fs::rename(t, a, e); return !e;
}
bool Menu::carrega_setup(const std::string &n) {
    try { std::ifstream f(pasta(setups, cfg_.texto("inicio.carro"), setup_som_, cfg_.texto("inicio.pista")) / fs::u8path(n + ".json"), std::ios::binary); if (!f) f.open(pasta(setups, cfg_.texto("inicio.carro"), setup_som_) / fs::u8path(n + ".json"), std::ios::binary);      // setup antigo (so por carro) ainda carrega
        std::stringstream s; s << f.rdbuf(); const std::string t = s.str(); if (!f || t.empty() || t.size() > 100000) return false; const Json j = Json::le(t.data(), t.data() + t.size()); const Json *v = nullptr; for (auto &x : j.o) { if (x.first == "valores") v = &x.second; if (x.first == "tipo" && x.second.t != (setup_som_ ? "som" : "acerto")) return false; } if (!v) return false;
        for (auto &q : faixas(setup_som_)) { double x = q.padrao; for (auto &y : v->o) if (y.first == q.k && y.second.tipo == Json::NUM && std::isfinite(y.second.n)) x = y.second.n; cfg_[chave(setup_som_, q.k)] = std::clamp(x, q.a, q.b); } mudou_ = true; return true; } catch (const std::exception &) { return false; }
}
void Menu::pag_setups() {
    const std::string que = setup_som_ ? "som" : "acerto"; titulo(salvando_ ? "Salvar setup" : "Carregar setup", que + " do " + carro_info(cfg_.texto("inicio.carro")).nome);
    if (salvando_) { const float y = y_; const bool eu = i_ == sel_; botao("Nome (digite)"); t_->texto(X_ + W_ - 24, y + H - 17, nome_ + (eu && GetTickCount64() / 500 % 2 ? "|" : ""), 21, CLARO, true, Lado::DIR); if (eu) digita(nome_, 28); if (botao("SALVAR", true)) { const std::string n = limpo(nome_); if (n.empty()) estado = "Escreva um nome."; else if (std::find(lista_.begin(), lista_.end(), n) != lista_.end() && troca_ != n) { troca_ = n; estado = "Já existe \"" + n + "\". Aperte SALVAR de novo para trocar."; } else { estado = salva_setup(n) ? "Salvo: " + n : "Não consegui gravar o arquivo."; troca_.clear(); lista_setups(); } } separa("JÁ SALVOS"); for (auto &n : lista_) { if (botao(n)) { nome_ = n; troca_.clear(); } } }
    else for (auto &n : lista_) if (botao(n)) estado = carrega_setup(n) ? "Carregado: " + n : "Este arquivo não serve para este carro."; 
    if (lista_.empty()) { t_->texto(X_ + 4, y_ + 24, "Nenhum setup salvo para este carro ainda.", 18, FRACO); y_ += 40; }
}
