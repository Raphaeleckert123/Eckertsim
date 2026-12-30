// Busca da meteorologia real: WinHTTP (HTTPS, timeout curto) + tiles do RainViewer decodificados pelo WIC, como o resto das imagens do jogo.
// So roda em thread de fundo pedida do menu/abertura da sessao; a corrida nunca espera nem consulta a rede (docs secao 7.5).
#include "meteo_real.h"
#include <windows.h>
#include <winhttp.h>
#include <cmath>
#include <ctime>
#include <fstream>
#include <map>
#include <thread>
#include <utility>
#include <vector>
#include "gpu.h"      // Imagem + le_imagem (WIC)
namespace {
struct Fecha { void operator()(HINTERNET h) const { if (h) WinHttpCloseHandle(h); } };
using Net = std::unique_ptr<void, Fecha>;
bool baixa(const std::string &url, std::vector<uint8_t> &out, int timeout_ms = 4000) {
    const size_t p = url.find("://"); if (p == std::string::npos || url.compare(0, p, "https")) return false;
    const size_t barra = url.find('/', p + 3); if (barra == std::string::npos) return false;
    const std::string host = url.substr(p + 3, barra - p - 3), caminho = url.substr(barra);
    auto larga = [](const std::string &s) { return std::wstring(s.begin(), s.end()); };
    Net ses(WinHttpOpen(L"EckertSim/0.6.1.2 (meteorologia real, semeadura de sessao)", WINHTTP_ACCESS_TYPE_AUTOMATIC_PROXY, WINHTTP_NO_PROXY_NAME, WINHTTP_NO_PROXY_BYPASS, 0));
    if (!ses) return false; WinHttpSetTimeouts(ses.get(), 2000, 2000, timeout_ms, timeout_ms);
    Net con(WinHttpConnect(ses.get(), larga(host).c_str(), INTERNET_DEFAULT_HTTPS_PORT, 0)); if (!con) return false;
    Net req(WinHttpOpenRequest(con.get(), L"GET", larga(caminho).c_str(), nullptr, WINHTTP_NO_REFERER, WINHTTP_DEFAULT_ACCEPT_TYPES, WINHTTP_FLAG_SECURE)); if (!req) return false;
    if (!WinHttpSendRequest(req.get(), WINHTTP_NO_ADDITIONAL_HEADERS, 0, WINHTTP_NO_REQUEST_DATA, 0, 0, 0)) return false;
    if (!WinHttpReceiveResponse(req.get(), nullptr)) return false;
    DWORD status = 0, tam = sizeof status; if (!WinHttpQueryHeaders(req.get(), WINHTTP_QUERY_STATUS_CODE | WINHTTP_QUERY_FLAG_NUMBER, WINHTTP_HEADER_NAME_BY_INDEX, &status, &tam, WINHTTP_NO_HEADER_INDEX) || status != 200) return false;
    out.clear(); uint8_t buf[16384]; DWORD lidos = 0;
    while (WinHttpReadData(req.get(), buf, sizeof buf, &lidos) && lidos) { out.insert(out.end(), buf, buf + lidos); if (out.size() > 4u << 20) return false; }
    return !out.empty();
}
bool baixa_texto(const std::string &url, std::string &out) { std::vector<uint8_t> b; if (!baixa(url, b)) return false; out.assign((const char *)b.data(), b.size()); return true; }
// Grade de mm/h centrada na pista a partir dos tiles zoom 7 de um quadro do radar (docs 7.3: ~1 km por amostra resolve celula e linha, nao curva)
bool grade_do_radar(const std::string &host, const std::string &caminho, const meteo::Local &loc, std::vector<float> &grade, int &n, double &passo) {
    const int z = 7; n = 161; passo = 1000;
    const double mundo = 256. * (1 << z), lat = loc.lat * .017453293;
    const double px = (loc.lon + 180) / 360 * mundo, py = (1 - std::asinh(std::tan(lat)) / 3.14159265) / 2 * mundo;
    const double mpp = 40075016.686 * std::cos(lat) / mundo;      // metros por pixel do tile nesta latitude
    const double meia = (n - 1) / 2. * passo / mpp;
    std::map<std::pair<int, int>, Imagem> tiles;
    for (int ty = (int)std::floor((py - meia) / 256); ty <= (int)std::floor((py + meia) / 256); ty++)
        for (int tx = (int)std::floor((px - meia) / 256); tx <= (int)std::floor((px + meia) / 256); tx++) {
            std::vector<uint8_t> png; if (!baixa(meteo::url_tile(host, caminho, z, tx, ty), png)) continue;
            try { tiles[{tx, ty}] = le_imagem(png.data(), png.size()); } catch (...) { /* tile ilegivel = sem dado ali, a fusao decide */ }
        }
    if (tiles.empty()) return false;
    grade.assign((size_t)n * n, 0);
    for (int gy = 0; gy < n; gy++) for (int gx = 0; gx < n; gx++) {
        const double wx = px + (gx - (n - 1) / 2.) * passo / mpp, wy = py + (gy - (n - 1) / 2.) * passo / mpp;      // linha 0 = norte
        const int tx = (int)std::floor(wx / 256), ty = (int)std::floor(wy / 256);
        auto it = tiles.find({tx, ty}); if (it == tiles.end()) continue; const Imagem &im = it->second;
        const int ix = std::clamp((int)(wx - tx * 256), 0, im.w - 1), iy = std::clamp((int)(wy - ty * 256), 0, im.h - 1);
        const uint8_t *p = &im.px[((size_t)iy * im.w + ix) * 4];
        grade[(size_t)gy * n + gx] = (float)meteo::mmh_do_pixel(p[0], p[1], p[2], p[3]);
    }
    return true;
}
meteo::Semente busca(const std::string &pista, const std::string &dir_cache) {
    const meteo::Local *loc = meteo::local(pista.c_str()); if (!loc) return {};
    const long long agora = (long long)std::time(nullptr);
    const std::string arq_cache = dir_cache + "/meteo_" + pista + ".txt";
    meteo::Semente do_cache; long long idade_cache = -1;
    { std::ifstream f(arq_cache); if (f) { const std::string txt((std::istreambuf_iterator<char>(f)), std::istreambuf_iterator<char>()); do_cache = meteo::le_cache(txt, pista.c_str(), agora, idade_cache); } }
    if (do_cache.ok && idade_cache >= 0 && idade_cache < 1800) return do_cache;      // cache fresco: nem chama a rede
    std::string json; meteo::Semente s;
    if (baixa_texto(meteo::url_open_meteo(loc->lat, loc->lon), json)) s = meteo::de_open_meteo(json, *loc, agora);
    if (!s.ok) return do_cache;      // sem API: cache velho rotulado se houver, senao procedural (ok=false)
    std::string manifesto; std::string host; std::vector<meteo::QuadroRadar> quadros;
    if (baixa_texto(meteo::url_rainviewer(), manifesto) && meteo::manifesto(manifesto, host, quadros)) {
        std::tm lt{}; const std::time_t t = (std::time_t)agora; localtime_s(&lt, &t);
        std::vector<float> grade; int n = 0; double passo = 1000;
        if (grade_do_radar(host, quadros.back().caminho, *loc, grade, n, passo)) {
            std::vector<meteo::Celula> agora_cel = meteo::celulas_da_grade(grade.data(), n, passo);
            const size_t i_antes = quadros.size() >= 4 ? quadros.size() - 4 : 0;      // ~30 min atras, para o vetor de deslocamento
            if (i_antes + 1 < quadros.size() && grade_do_radar(host, quadros[i_antes].caminho, *loc, grade, n, passo))
                meteo::vetor_movimento(meteo::celulas_da_grade(grade.data(), n, passo), agora_cel, (double)(quadros.back().tempo - quadros[i_antes].tempo));
            s = meteo::funde(s, agora_cel, lt.tm_mon + 1, lt.tm_hour + lt.tm_min / 60.);
        }
    }
    { std::ofstream f(arq_cache); if (f) f << meteo::grava_cache(s, pista.c_str()); }
    return s;
}
}      // namespace
MeteoReal::MeteoReal() : e_(std::make_shared<Estado>()) {}
void MeteoReal::pede(const std::string &pista, const std::string &dir_cache) {
    if (!meteo::local(pista.c_str())) return;
    { std::lock_guard<std::mutex> l(e_->m);
      if (e_->buscando && e_->pista == pista) return;
      if (e_->semente.ok && e_->pista == pista && (long long)std::time(nullptr) - e_->semente.quando < 1800) return;
      e_->buscando = true; e_->pista = pista; }
    auto e = e_;
    std::thread([e, pista, dir_cache] { CoInitializeEx(nullptr, COINIT_MULTITHREADED);
        meteo::Semente s; try { s = busca(pista, dir_cache); } catch (...) { s = {}; }
        { std::lock_guard<std::mutex> l(e->m); if (e->pista == pista) { e->semente = s; e->tentou = true; } e->buscando = false; }
        CoUninitialize(); }).detach();
}
bool MeteoReal::pronta(const std::string &pista, meteo::Semente &out) {
    std::lock_guard<std::mutex> l(e_->m);
    if (!e_->semente.ok || e_->pista != pista) return false;
    out = e_->semente; const long long idade = (long long)std::time(nullptr) - out.quando;
    if (idade < 0 || idade > 21600) return false;
    int n = 0; for (int i = 0; i < out.ncel; i++) { meteo::Celula c = out.cel[i]; c.dx += c.vx * idade; c.dy += c.vy * idade; c.chega = meteo::tempo_chegada(c); if (c.chega <= 5400) out.cel[n++] = c; }
    out.ncel = n; if (idade > 3600) out.fonte = 3;
    return true;
}
std::string MeteoReal::estado() {
    std::lock_guard<std::mutex> l(e_->m);
    if (e_->semente.ok) return e_->semente.rotulo;
    if (e_->buscando) return "buscando meteorologia real...";
    if (e_->tentou) return "sem rede: clima dinamico da regiao";
    return "";
}
