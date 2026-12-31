// Meteorologia real sem chave (docs/clima-regiao-e-meteorologia-real.md, secoes 7.2-7.5): Open-Meteo (estado + proximas horas) e RainViewer (radar das
// ultimas 2 h) semeiam a sessao na abertura -- chuva ja presente ou celula chegando com distancia, direcao e velocidade -- e a engine (clima.h) evolui
// sozinha pelos padroes da regiao. Este arquivo e puro: nao faz rede nem le disco (quem busca e engine/src/jogo/meteo_real.cpp, so no menu/abertura;
// durante a corrida, zero rede). Parse, decodificacao do tile, extracao de celulas, fusao das fontes e cache em texto moram aqui para testar headless
// com fixture, sem rede real. Uso nao comercial, sem chave; atribuicao: "Weather data by Open-Meteo.com" (CC BY 4.0) e RainViewer.
// GUIA DE LEITURA -- Meteo (traduz meteorologia real para a sessao)
// Simula: nada andando; so converte dados externos em uma Semente (estado inicial) para o Clima evoluir sozinho.
// Nao simula: rede nem disco (quem busca e a engine, na abertura), evolucao durante a corrida nem atualidade do dado.
// Entradas: JSON da Open-Meteo, manifesto/grade de radar RainViewer (mm/h por celula), cache em texto, Local (lat/lon, desconto C).
// Saidas: Semente com ok, tipo/regime/fonte, base (C), vbase (m/s), vdir (rad), umid/nuvem (0 a 1), ux/uy (m/s) e ate
//   3 celulas (dx/dy/r em m relativos a pista, pico em mm/h, chega em s ate a borda alcancar a pista).
// Parametros: limiar de celulas_da_grade decide o que vira celula; em funde, o radar manda no pico e a API no resto.
// Onde mexer: mapeamento de codigo/temperatura em de_open_meteo, fusao em funde, cache em grava_cache/le_cache.
// Teto: grade de modelo e tile de radar sao grosseiros; precipitacao horaria da API e media da hora, nao pico.
//   Falha de parse devolve ok=false e o chamador cai no procedural -- nao inventar dado aqui.
#pragma once
#include <algorithm>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <string>
#include <vector>
#include "clima.h"
namespace meteo {
inline const char *atribuicao() { return "Weather data by Open-Meteo.com (CC BY 4.0); radar RainViewer"; }
struct Local { const char *id; double lat, lon, desconto; };      // desconto: graus abaixo da normal de Porto Alegre (Guapore, serra)
// Coordenadas de listagem de lugar (docs secao 1), boas para grade de modelo e tile de radar; pistas dos EUA sao aproximadas (E), so para a API.
inline const Local *local(const char *id) { static const Local L[] = {{"taruma", -30.0504, -51.0149, 0}, {"velopark", -29.8222, -51.3200, 0}, {"santacruz", -29.8015, -52.4350, 0}, {"guapore", -28.8453, -51.8531, 2.5}, {"stpete", 27.8, -82.6, 0}, {"longbeach", 33.8, -118.2, 0}, {"ims", 39.8, -86.2, 0}};
    for (const Local &l : L) if (!std::strcmp(l.id, id)) return &l; return nullptr; }
struct Celula { double dx = 0, dy = 0, r = 0, pico = 0, larga = 1, chega = 1e9, vx = 0, vy = 0; };      // dx leste, dy norte (m, relativo a pista); pico mm/h; chega: s ate a borda alcancar a pista (0 = ja sobre ela); vx/vy: deslocamento (m/s)
struct Semente { bool ok = false; int tipo = Clima::PARCIAL, regime = Clima::REG_NENHUM, fonte = 0;      // fonte: 1 Open-Meteo, 2 + radar, 3 cache
    double base = 24, vbase = 2.5, vdir = -1, umid = .65, nuvem = .4, ux = 0, uy = 0, rajada = 0;      // base: C ao meio da tarde (convencao do Clima); vdir radianos no mapa; ux/uy vento de cima
    Celula cel[3]; int ncel = 0; long long quando = 0; char rotulo[96] = ""; };
inline std::string url_open_meteo(double lat, double lon) { char b[512]; std::snprintf(b, sizeof b,
    "https://api.open-meteo.com/v1/forecast?latitude=%.4f&longitude=%.4f"
    "&current=temperature_2m,relative_humidity_2m,precipitation,weather_code,cloud_cover,wind_speed_10m,wind_direction_10m,wind_gusts_10m"
    "&hourly=precipitation,precipitation_probability,weather_code,wind_speed_80m,wind_direction_80m"
    "&forecast_days=2&timezone=auto", lat, lon); return b; }
inline const char *url_rainviewer() { return "https://api.rainviewer.com/public/weather-maps.json"; }
// --- leitura minima de JSON (so o que as duas APIs mandam; qualquer falha devolve vazio e o chamador cai no procedural) ---
inline size_t acha_chave(const std::string &j, const char *chave, size_t de = 0) { const std::string q = std::string("\"") + chave + "\""; const size_t p = j.find(q, de); if (p == std::string::npos) return p; const size_t c = j.find(':', p + q.size()); return c == std::string::npos ? c : c + 1; }
inline bool numero(const std::string &j, const char *chave, double &v, size_t de = 0) { const size_t p = acha_chave(j, chave, de); if (p == std::string::npos) return false; const char *s = j.c_str() + p; char *fim = nullptr; v = std::strtod(s, &fim); return fim != s; }
inline bool texto(const std::string &j, const char *chave, std::string &v, size_t de = 0) { size_t p = acha_chave(j, chave, de); if (p == std::string::npos) return false; p = j.find('"', p); if (p == std::string::npos) return false; const size_t q = j.find('"', p + 1); if (q == std::string::npos) return false; v = j.substr(p + 1, q - p - 1); return true; }
inline std::vector<double> lista_numeros(const std::string &j, const char *chave, size_t de = 0) { std::vector<double> r; size_t p = acha_chave(j, chave, de); if (p == std::string::npos) return r; p = j.find('[', p); if (p == std::string::npos) return r; const size_t q = j.find(']', p); if (q == std::string::npos) return r;
    const char *s = j.c_str() + p + 1, *fim = j.c_str() + q; while (s < fim) { while (s < fim && (*s == ' ' || *s == ',' || *s == '\n')) s++; if (s >= fim) break; if (!std::strncmp(s, "null", 4)) { r.push_back(std::nan("")); s += 4; continue; } char *e = nullptr; const double v = std::strtod(s, &e); if (e == s) break; r.push_back(v); s = e; } return r; }
inline std::vector<std::string> lista_textos(const std::string &j, const char *chave, size_t de = 0) { std::vector<std::string> r; size_t p = acha_chave(j, chave, de); if (p == std::string::npos) return r; p = j.find('[', p); if (p == std::string::npos) return r; const size_t q = j.find(']', p); if (q == std::string::npos) return r;
    for (size_t i = p; i < q;) { i = j.find('"', i); if (i == std::string::npos || i >= q) break; const size_t e = j.find('"', i + 1); if (e == std::string::npos || e > q) break; r.push_back(j.substr(i + 1, e - i - 1)); i = e + 1; } return r; }
// --- Open-Meteo -> semente (docs 7.4: precipitation horaria e media da hora, nao pico; radar manda no pico da celula) ---
inline Semente de_open_meteo(const std::string &j, const Local &loc, long long agora) {
    Semente s; const size_t cur = j.find("\"current\""); if (cur == std::string::npos) return s;
    double temp, rh, precip, code, nuvem, vento, vdir_g, rajada;
    if (!numero(j, "temperature_2m", temp, cur) || !numero(j, "weather_code", code, cur)) return s;
    if (!numero(j, "relative_humidity_2m", rh, cur)) rh = 70; if (!numero(j, "precipitation", precip, cur)) precip = 0;
    if (!numero(j, "cloud_cover", nuvem, cur)) nuvem = 40; if (!numero(j, "wind_speed_10m", vento, cur)) vento = 9;
    if (!numero(j, "wind_direction_10m", vdir_g, cur)) vdir_g = 135; if (!numero(j, "wind_gusts_10m", rajada, cur)) rajada = vento;
    std::string quando_txt; texto(j, "time", quando_txt, cur);      // "2026-12-29T22:15" no fuso da pista
    int mes = 0; double hora = 12; if (quando_txt.size() >= 16) { mes = std::atoi(quando_txt.c_str() + 5); hora = std::atoi(quando_txt.c_str() + 11) + std::atoi(quando_txt.c_str() + 14) / 60.; }
    const size_t hor = j.find("\"hourly\""); std::vector<double> hprec, hprob, hcode, hv80, hd80; std::vector<std::string> htempo;
    if (hor != std::string::npos) { hprec = lista_numeros(j, "precipitation", hor); hprob = lista_numeros(j, "precipitation_probability", hor); hcode = lista_numeros(j, "weather_code", hor); hv80 = lista_numeros(j, "wind_speed_80m", hor); hd80 = lista_numeros(j, "wind_direction_80m", hor); htempo = lista_textos(j, "time", hor); }
    size_t i0 = 0; if (quando_txt.size() >= 13) for (size_t i = 0; i < htempo.size(); i++) if (htempo[i].compare(0, 13, quando_txt, 0, 13) == 0) { i0 = i; break; }
    auto em = [&](const std::vector<double> &v, size_t k, double d) { const size_t i = i0 + k; return i < v.size() && std::isfinite(v[i]) ? v[i] : d; };
    const double p1 = em(hprec, 1, 0), prob = std::max(em(hprob, 0, 0), em(hprob, 1, 0));
    const int wc = (int)code; const bool trovao = wc >= 95, pancada_cod = wc >= 80 && wc <= 82, garoa_cod = wc >= 51 && wc <= 57, chuva_cod = wc >= 61 && wc <= 67, nevoa_cod = wc == 45 || wc == 48;
    const bool verao = mes == 11 || mes == 12 || mes <= 3, primavera = mes >= 9 && mes <= 11, inverno = mes >= 5 && mes <= 7;
    const bool tarde = hora >= 13 && hora < 20, manha = hora >= 4.5 && hora < 10.5;
    const double v_ms = vento / 3.6; s.vbase = std::clamp(v_ms, 0., 16.); s.rajada = rajada / 3.6; s.vdir = Clima::de_graus(vdir_g);
    s.umid = std::clamp(rh / 100, .1, .99); s.nuvem = std::clamp(nuvem / 100, 0., 1.);
    // vento de cima: 80 m da API escalado para a camada que desloca a chuva (E); sem ele, superficie mais forte e rodada ~25 graus
    const double v80 = em(hv80, 0, -1), d80 = em(hd80, 0, -1);
    const double u_mag = v80 > 0 ? std::clamp(v80 / 3.6 * 1.7, 3., 28.) : std::clamp(5 + 1.6 * s.vbase, 3., 28.);
    const double u_de = Clima::de_graus(v80 > 0 && d80 >= 0 ? d80 : vdir_g - 25);
    s.ux = -std::cos(u_de) * u_mag; s.uy = -std::sin(u_de) * u_mag;
    // tipo inicial pela tabela da docs 7.4, com o codigo WMO desempatando garoa/chuva/pancada/trovoada
    if (trovao || precip >= 15) s.tipo = Clima::TEMPORAL;
    else if (pancada_cod && precip >= .3) s.tipo = Clima::PANCADAS;
    else if (precip >= 5) s.tipo = Clima::CHUVA;
    else if (precip >= 1) s.tipo = pancada_cod ? Clima::PANCADAS : Clima::CHUVA;
    else if (precip >= .1 || garoa_cod) s.tipo = Clima::GAROA;
    else if (chuva_cod) s.tipo = Clima::GAROA;
    else if (nevoa_cod) s.tipo = s.umid > .9 ? Clima::GAROA : Clima::NUBLADO;
    else s.tipo = s.nuvem < .25 ? Clima::LIMPO : s.nuvem < .65 ? Clima::PARCIAL : Clima::NUBLADO;
    if (s.tipo >= Clima::GAROA) s.nuvem = std::max(s.nuvem, .85);
    // regime: o personagem da sessao, inferido do codigo, do mes/hora e do vento (docs 6.1)
    const bool vento_sul = vdir_g >= 150 && vdir_g <= 250, vento_norte = vdir_g >= 300 || vdir_g <= 40;
    if (s.rajada > 25 && precip >= 10) s.regime = Clima::REG_CICLONE;
    else if (nevoa_cod && manha) s.regime = Clima::REG_NEVOEIRO;
    else if (trovao && primavera) s.regime = Clima::REG_TEMPORAL_PRIM;
    else if (pancada_cod || (trovao && verao && tarde)) s.regime = Clima::REG_CONVECTIVO;
    else if (s.tipo >= Clima::GAROA && s.tipo <= Clima::TORRENCIAL) s.regime = verao && tarde && s.tipo == Clima::PANCADAS ? Clima::REG_CONVECTIVO : Clima::REG_FRONTAL;
    else if (vento_sul && s.vbase >= 5.5 && s.umid < .55 && mes >= 4 && mes <= 9) s.regime = Clima::REG_MINUANO;
    else if (verao && tarde && prob >= 50) s.regime = Clima::REG_CONVECTIVO;      // armado: a celula nasce pelo padrao de horario, nao pelo radar
    else if ((p1 >= 2 || prob >= 70) && vento_norte) s.regime = Clima::REG_FRONTAL;      // frente a caminho, ainda seca
    else s.regime = Clima::REG_NENHUM;
    (void)inverno;
    // seco agora, chuva na proxima hora: celula sintetica a barlavento (o radar, se vier, substitui pela de verdade na fusao)
    if (s.tipo <= Clima::NUBLADO && (p1 >= 1.5 || (prob >= 70 && p1 >= .5))) {
        const double chega = p1 >= 5 ? 2700 : 4500, dist = u_mag * chega;
        Celula c; c.dx = -s.ux / u_mag * dist; c.dy = -s.uy / u_mag * dist; c.r = s.regime == Clima::REG_FRONTAL ? 6000 : 4000;
        c.pico = std::clamp(p1 * 3, 6., 45.); c.larga = s.regime == Clima::REG_FRONTAL ? 5 : 1.4; c.chega = chega; c.vx = s.ux; c.vy = s.uy;
        s.cel[0] = c; s.ncel = 1; if (s.tipo == Clima::LIMPO) s.tipo = Clima::PARCIAL;
    }
    // base do Clima e a temperatura ao meio da tarde: desfaz o ciclo diario do alvo_ar() a partir da temperatura de agora
    s.base = std::clamp(temp + 4.5 * (1 - std::cos((hora - 15) / 24 * 6.2832)) + 2 * (s.nuvem - .1), 2., 42.);
    s.ok = true; s.fonte = 1; s.quando = agora;
    std::snprintf(s.rotulo, sizeof s.rotulo, "tempo real de %s (Open-Meteo)", loc.id);
    return s;
}
// --- RainViewer: manifesto, tile e cor -> taxa de chuva ---
struct QuadroRadar { long long tempo = 0; std::string caminho; };
inline bool manifesto(const std::string &j, std::string &host, std::vector<QuadroRadar> &passado) {
    if (!texto(j, "host", host)) return false; const size_t p = j.find("\"past\""); if (p == std::string::npos) return false;
    const size_t fim = j.find("\"nowcast\"", p); const std::string trecho = j.substr(p, (fim == std::string::npos ? j.size() : fim) - p);
    for (size_t i = 0;;) { double t; if (!numero(trecho, "time", t, i)) break; std::string caminho; const size_t pt = trecho.find("\"time\"", i); if (!texto(trecho, "path", caminho, pt)) break;
        passado.push_back({(long long)t, caminho}); i = trecho.find(caminho, pt) + caminho.size(); }
    return !passado.empty();
}
inline std::string url_tile(const std::string &host, const std::string &caminho, int z, int x, int y) { char b[512]; std::snprintf(b, sizeof b, "%s%s/256/%d/%d/%d/0/0_0.png", host.c_str(), caminho.c_str(), z, x, y); return b; }      // esquema de cor 0 (classico azul->verde->amarelo->vermelho), sem suavizacao
// Pixel do tile -> mm/h: a paleta classica anda azul (fraca) -> ciano -> verde -> amarelo -> laranja -> vermelho -> magenta (violenta); o matiz vira
// refletividade aproximada e a taxa sai da relacao Z-R classica Z = 200 R^1,6 (E: erro facil de fator 2, basta para classificar; validar no PC com
// tile real). Transparente = sem chuva (ou sem cobertura: quem distingue e a fusao com o Open-Meteo, nunca o tile sozinho).
inline double mmh_do_pixel(int r, int g, int b, int a) {
    if (a < 16) return 0; const double mx = std::max({r, g, b}) / 255., mn = std::min({r, g, b}) / 255., d = mx - mn;
    if (d < .12) return mx > .85 ? 60 : 0;      // nucleo branco de granizo/violento; cinza e fundo
    double h; if (mx == r / 255.) h = 60 * std::fmod((g - b) / 255. / d, 6.); else if (mx == g / 255.) h = 60 * ((b - r) / 255. / d + 2); else h = 60 * ((r - g) / 255. / d + 4); if (h < 0) h += 360;
    double dbz; if (h >= 200 && h <= 260) dbz = 12 + (260 - h) / 60 * 13; else if (h >= 160) dbz = 25 + (200 - h) / 40 * 7; else if (h >= 90) dbz = 32 + (160 - h) / 70 * 10;
    else if (h >= 45) dbz = 42 + (90 - h) / 45 * 8; else if (h >= 15) dbz = 50 + (45 - h) / 30 * 7; else if (h <= 15 || h > 300) dbz = 58 + (h > 300 ? (h - 300) / 60 * 6 : 6);
    else dbz = 20;
    return std::min(90., std::pow(std::pow(10., dbz / 10) / 200, 1 / 1.6));
}
// Grade de mm/h centrada na pista (n x n, passo em metros; linha 0 = norte) -> manchas de chuva: centroide, raio, pico e alongamento de cada uma.
inline std::vector<Celula> celulas_da_grade(const float *mmh, int n, double passo, double limiar = 1.0) {
    std::vector<Celula> r; std::vector<char> visto((size_t)n * n, 0); std::vector<int> pilha;
    for (int i = 0; i < n * n; i++) { if (visto[i] || mmh[i] < limiar) continue;
        double area = 0, sx = 0, sy = 0, sw = 0, pico = 0; pilha.clear(); pilha.push_back(i); visto[i] = 1; std::vector<int> membros;
        while (!pilha.empty()) { const int k = pilha.back(); pilha.pop_back(); membros.push_back(k); const int x = k % n, y = k / n; const double w = std::sqrt((double)mmh[k]);
            area++; sx += x * w; sy += y * w; sw += w; pico = std::max(pico, (double)mmh[k]);
            const int viz[4] = {x > 0 ? k - 1 : -1, x + 1 < n ? k + 1 : -1, y > 0 ? k - n : -1, y + 1 < n ? k + n : -1};
            for (int v : viz) if (v >= 0 && !visto[v] && mmh[v] >= limiar) { visto[v] = 1; pilha.push_back(v); } }
        if (area < 3) continue;      // ruido de 1-2 amostras nao e celula
        const double mx = sx / sw, my = sy / sw; double cxx = 0, cyy = 0, cxy = 0;
        for (int k : membros) { const double dx = k % n - mx, dy = k / n - my, w = std::sqrt((double)mmh[k]); cxx += w * dx * dx; cyy += w * dy * dy; cxy += w * dx * dy; }
        cxx /= sw; cyy /= sw; cxy /= sw; const double tr = cxx + cyy, det = std::max(0., cxx * cyy - cxy * cxy), disc = std::sqrt(std::max(0., tr * tr / 4 - det));
        const double lmax = tr / 2 + disc, lmin = std::max(.25, tr / 2 - disc);
        Celula c; c.dx = (mx - (n - 1) / 2.) * passo; c.dy = ((n - 1) / 2. - my) * passo;
        c.r = std::clamp(std::sqrt(area / 3.14159265) * passo, 1200., 25000.); c.pico = std::clamp(pico, 1., 90.);
        c.larga = std::clamp(std::sqrt(lmax / lmin), 1., 8.); r.push_back(c); }
    return r;
}
// Deslocamento: casa cada celula nova com a antiga mais proxima (ate 40 km) e divide pelo tempo entre quadros; sem par, fica 0 e a fusao usa o vento de cima.
inline void vetor_movimento(const std::vector<Celula> &antes, std::vector<Celula> &agora, double dt) {
    if (dt < 60) return; for (Celula &c : agora) { double melhor = 4e4; const Celula *par = nullptr;
        for (const Celula &a : antes) { const double d = std::hypot(c.dx - a.dx, c.dy - a.dy); if (d < melhor) { melhor = d; par = &a; } }
        if (par) { c.vx = (c.dx - par->dx) / dt; c.vy = (c.dy - par->dy) / dt; if (std::hypot(c.vx, c.vy) > 35) c.vx = c.vy = 0; } }
}
// Tempo ate a borda da celula alcancar a pista (raio_pista em m): 0 se ja esta sobre ela, infinito se passa ao lado ou se afasta.
inline double tempo_chegada(const Celula &c, double raio_pista = 600) {
    const double dist = std::hypot(c.dx, c.dy), alvo = c.r + raio_pista; if (dist <= alvo) return 0;
    const double v2 = c.vx * c.vx + c.vy * c.vy; if (v2 < 1) return 1e9;
    const double b = (c.dx * c.vx + c.dy * c.vy) / v2; if (b >= 0) return 1e9;      // afastando
    const double miss2 = dist * dist - b * b * v2; if (miss2 > alvo * alvo) return 1e9;      // passa ao lado
    return -b - std::sqrt(std::max(0., alvo * alvo - miss2)) / std::sqrt(v2);
}
// Fusao (docs 7.3): radar manda na celula que existe (presente ou chegando, com vetor); Open-Meteo manda no estado medio. Radar vazio nunca apaga
// chuva que a API indica (pode ser falta de cobertura), e celula que passa ao lado nao semeia nada.
inline Semente funde(Semente s, std::vector<Celula> radar, int mes, double hora) {
    s.fonte = 2; std::vector<Celula> uteis;
    for (Celula &c : radar) { if (std::hypot(c.vx, c.vy) < 1) { c.vx = s.ux; c.vy = s.uy; } c.chega = tempo_chegada(c); if (c.chega <= 5400) uteis.push_back(c); }
    std::sort(uteis.begin(), uteis.end(), [](const Celula &a, const Celula &b) { return a.chega < b.chega; });
    if (uteis.empty()) return s;      // sem celula util: vale o Open-Meteo (inclusive a celula sintetica de frente a caminho)
    s.ncel = 0; double ux = 0, uy = 0, wsum = 0;
    for (const Celula &c : uteis) { if (s.ncel >= 3) break; s.cel[s.ncel++] = c; const double w = 1 / (1 + c.chega / 900); ux += c.vx * w; uy += c.vy * w; wsum += w; }
    if (wsum > 0 && std::hypot(ux, uy) / wsum >= 2) { s.ux = ux / wsum; s.uy = uy / wsum; }      // a celula que existe manda na direcao do deslocamento
    const Celula &c0 = s.cel[0]; const bool verao = mes == 11 || mes == 12 || mes <= 3, tarde = hora >= 13 && hora < 20;
    if (c0.chega <= 0) {      // chuva ja sobre a pista: a celula carrega a chuva (sem contar duas vezes com o tipo)
        if (s.tipo == Clima::CHUVA && c0.larga > 3 && c0.pico < 20) s.cel[0].pico *= .7;      // linha fraca sobre chuva continua
        else s.tipo = c0.larga > 3 || c0.pico >= 28 ? Clima::TEMPORAL : Clima::PANCADAS;
        s.nuvem = std::max(s.nuvem, .9);
        if (s.regime == Clima::REG_NENHUM || s.regime == Clima::REG_MINUANO || s.regime == Clima::REG_NEVOEIRO)
            s.regime = c0.larga > 3 ? (mes >= 9 && mes <= 11 ? Clima::REG_TEMPORAL_PRIM : Clima::REG_FRONTAL) : verao && tarde ? Clima::REG_CONVECTIVO : Clima::REG_FRONTAL;
    } else if (s.regime == Clima::REG_NENHUM || s.regime == Clima::REG_MINUANO) {
        s.regime = c0.larga > 3 ? Clima::REG_FRONTAL : verao && tarde ? Clima::REG_CONVECTIVO : Clima::REG_FRONTAL;
        if (s.tipo == Clima::LIMPO) s.tipo = Clima::PARCIAL;      // nuvem chegando no horizonte
    }
    const double dist_km = std::max(0., std::hypot(c0.dx, c0.dy) - c0.r) / 1000;
    static const char *ROSA[8] = {"N", "NE", "L", "SE", "S", "SO", "O", "NO"};
    const int rumo = (int)std::lround(std::atan2(c0.dx, c0.dy) / .7853981) & 7;      // de onde a celula vem
    if (c0.chega <= 0) std::snprintf(s.rotulo, sizeof s.rotulo, "chuva real sobre a pista (radar RainViewer + Open-Meteo)");
    else std::snprintf(s.rotulo, sizeof s.rotulo, "celula real a %.0f km de %s, chega em ~%.0f min (radar RainViewer + Open-Meteo)", dist_km, ROSA[rumo], c0.chega / 60);
    return s;
}
// Aplica a semente num Clima ja comecado (comeca(REAL,...) antes, para o fallback procedural existir se a semente nao vier).
inline void aplica(Clima &c, const Semente &s) { if (!s.ok) return; c.semeia(s.tipo, s.base, s.vbase, s.vdir, s.umid, s.nuvem, s.regime, s.ux, s.uy, s.fonte, s.rajada);
    for (int i = 0; i < s.ncel; i++) c.semeia_celula(s.cel[i].dx, s.cel[i].dy, s.cel[i].r, s.cel[i].pico, s.cel[i].larga, s.cel[i].chega); }
// --- cache em texto (docs 7.5): fresco ate 1 h, utilizavel rotulado ate 6 h, depois descarta; a chegada anda com a idade do cache ---
inline std::string grava_cache(const Semente &s, const char *pista) { char b[1024]; int n = std::snprintf(b, sizeof b,
    "meteo1 pista=%s quando=%lld tipo=%d regime=%d fonte=%d base=%.2f vbase=%.2f vdir=%.4f umid=%.3f nuvem=%.3f ux=%.2f uy=%.2f rajada=%.2f ncel=%d\n",
    pista, s.quando, s.tipo, s.regime, s.fonte, s.base, s.vbase, s.vdir, s.umid, s.nuvem, s.ux, s.uy, s.rajada, s.ncel);
    std::string r(b, n); for (int i = 0; i < s.ncel; i++) { n = std::snprintf(b, sizeof b, "cel %.0f %.0f %.0f %.1f %.2f %.0f %.2f %.2f\n", s.cel[i].dx, s.cel[i].dy, s.cel[i].r, s.cel[i].pico, s.cel[i].larga, s.cel[i].chega, s.cel[i].vx, s.cel[i].vy); r.append(b, n); } return r; }
inline Semente le_cache(const std::string &txt, const char *pista, long long agora, long long &idade) {
    Semente s; idade = -1; char p[64] = ""; long long quando = 0;
    if (std::sscanf(txt.c_str(), "meteo1 pista=%63s quando=%lld tipo=%d regime=%d fonte=%d base=%lf vbase=%lf vdir=%lf umid=%lf nuvem=%lf ux=%lf uy=%lf rajada=%lf ncel=%d",
            p, &quando, &s.tipo, &s.regime, &s.fonte, &s.base, &s.vbase, &s.vdir, &s.umid, &s.nuvem, &s.ux, &s.uy, &s.rajada, &s.ncel) < 14) return s;
    if (std::strcmp(p, pista) || s.tipo < 0 || s.tipo > Clima::PANCADAS || s.regime < 0 || s.regime > Clima::REG_CICLONE) return s;
    idade = agora - quando; if (idade < 0 || idade > 21600) { idade = -1; return Semente(); }
    s.ncel = std::clamp(s.ncel, 0, 3); int lidas = 0; size_t pos = txt.find('\n');
    while (lidas < s.ncel && pos != std::string::npos) { Celula c; if (std::sscanf(txt.c_str() + pos + 1, "cel %lf %lf %lf %lf %lf %lf %lf %lf", &c.dx, &c.dy, &c.r, &c.pico, &c.larga, &c.chega, &c.vx, &c.vy) == 8) {
            c.dx += c.vx * idade; c.dy += c.vy * idade; c.chega = tempo_chegada(c);      // a celula andou enquanto o cache dormia
            if (c.chega <= 5400) s.cel[lidas++] = c; }
        pos = txt.find('\n', pos + 1); }
    s.ncel = lidas; s.ok = true; s.quando = quando; if (idade > 3600) s.fonte = 3;
    std::snprintf(s.rotulo, sizeof s.rotulo, "tempo real de %s, cache de %lld min atras", pista, idade / 60);
    return s;
}
}      // namespace meteo
