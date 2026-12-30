// Testes headless da meteorologia real e do regime climatico: fixture/mock, sem rede real.
// Rodar: g++ -std=c++17 -I native/src -I native/src/pista native/tests/meteo_test.cpp -o /tmp/meteo_test && /tmp/meteo_test
#include <cassert>
#include <cmath>
#include <cstdio>
#include <cstring>
#include <type_traits>
#include <vector>
#include "meteo.h"
using namespace meteo;
static bool perto(double a, double b, double tol) { return std::fabs(a - b) <= tol; }
static const char *API_PANCADA = R"({"latitude":-30.05,"longitude":-51.01,"current":{"time":"2026-01-15T16:15","temperature_2m":32.1,"relative_humidity_2m":62,"precipitation":0.0,"weather_code":2,"cloud_cover":45,"wind_speed_10m":11.0,"wind_direction_10m":120,"wind_gusts_10m":24.0},"hourly":{"time":["2026-01-15T15:00","2026-01-15T16:00","2026-01-15T17:00","2026-01-15T18:00"],"precipitation":[0.0,0.2,4.5,1.0],"precipitation_probability":[30,60,85,70],"weather_code":[2,80,81,80],"wind_speed_80m":[18.0,20.0,22.0,20.0],"wind_direction_80m":[100,105,110,110]}})";
static const char *API_FRONTAL = R"({"current":{"time":"2026-07-10T09:30","temperature_2m":14.0,"relative_humidity_2m":91,"precipitation":3.2,"weather_code":63,"cloud_cover":100,"wind_speed_10m":22.0,"wind_direction_10m":320,"wind_gusts_10m":48.0},"hourly":{"time":["2026-07-10T09:00","2026-07-10T10:00","2026-07-10T11:00"],"precipitation":[3.0,4.0,2.0],"precipitation_probability":[95,95,90],"weather_code":[63,63,61],"wind_speed_80m":[35.0,36.0,34.0],"wind_direction_80m":[300,305,310]}})";
static const char *API_MINUANO = R"({"current":{"time":"2026-07-12T11:00","temperature_2m":13.5,"relative_humidity_2m":38,"precipitation":0.0,"weather_code":0,"cloud_cover":5,"wind_speed_10m":28.0,"wind_direction_10m":205,"wind_gusts_10m":52.0},"hourly":{"time":["2026-07-12T11:00","2026-07-12T12:00"],"precipitation":[0.0,0.0],"precipitation_probability":[0,0],"weather_code":[0,0],"wind_speed_80m":[40.0,40.0],"wind_direction_80m":[210,210]}})";
static const char *API_NEVOEIRO = R"({"current":{"time":"2026-06-20T06:45","temperature_2m":9.0,"relative_humidity_2m":97,"precipitation":0.2,"weather_code":45,"cloud_cover":100,"wind_speed_10m":4.0,"wind_direction_10m":90,"wind_gusts_10m":7.0},"hourly":{"time":["2026-06-20T06:00","2026-06-20T07:00"],"precipitation":[0.1,0.0],"precipitation_probability":[40,20],"weather_code":[45,45],"wind_speed_80m":[6.0,6.0],"wind_direction_80m":[90,90]}})";
static const char *API_TROVOADA_PRIM = R"({"current":{"time":"2026-10-05T17:00","temperature_2m":26.0,"relative_humidity_2m":78,"precipitation":9.0,"weather_code":95,"cloud_cover":100,"wind_speed_10m":30.0,"wind_direction_10m":330,"wind_gusts_10m":75.0},"hourly":{"time":["2026-10-05T17:00","2026-10-05T18:00"],"precipitation":[9.0,5.0],"precipitation_probability":[100,90],"weather_code":[95,63],"wind_speed_80m":[45.0,45.0],"wind_direction_80m":[310,310]}})";
static std::vector<float> grade_com_celula(int n, double passo, double dx, double dy, double r, double pico) {
    std::vector<float> g((size_t)n * n, 0);
    for (int y = 0; y < n; y++) for (int x = 0; x < n; x++) { const double px = (x - (n - 1) / 2.) * passo - dx, py = ((n - 1) / 2. - y) * passo - dy;
        const double d = std::hypot(px, py); if (d < r) g[(size_t)y * n + x] = (float)(pico * (1 - .6 * d / r)); }
    return g;
}
int main() {
    static_assert(std::is_trivially_copyable<Clima>::value, "clima viaja cru na rede (sala.h)");
    const Local *tar = local("taruma"); assert(tar && perto(tar->lat, -30.0504, 1e-9) && local("guapore")->desconto > 2 && !local("inexistente"));
    assert(url_open_meteo(tar->lat, tar->lon).find("api.open-meteo.com") != std::string::npos);
    // Open-Meteo: tarde de verao seca com pancada na proxima hora -> regime convectivo armado + celula sintetica a barlavento
    { Semente s = de_open_meteo(API_PANCADA, *tar, 100000); assert(s.ok && s.fonte == 1 && s.regime == Clima::REG_CONVECTIVO);
      assert(s.tipo == Clima::PARCIAL && s.ncel == 1 && s.cel[0].chega > 0 && s.cel[0].pico >= 10);
      assert(s.base > 31 && s.base < 36 && s.vbase > 2.5 && s.vbase < 3.5 && perto(s.umid, .62, .01));
      assert(std::hypot(s.ux, s.uy) > 8); }      // vento de cima mais forte que o de superficie
    // Frontal de inverno chovendo, vento N/NO -> CHUVA + regime frontal
    { Semente s = de_open_meteo(API_FRONTAL, *tar, 100000); assert(s.ok && s.tipo == Clima::CHUVA && s.regime == Clima::REG_FRONTAL && s.ncel == 0);
      assert(s.umid > .9 && s.nuvem > .9 && s.ux > 0); }      // deslocamento para leste (vem de oeste)
    // Minuano: seco, vento S/SO forte, umidade baixa
    { Semente s = de_open_meteo(API_MINUANO, *tar, 100000); assert(s.ok && s.tipo == Clima::LIMPO && s.regime == Clima::REG_MINUANO && s.vbase > 7); }
    // Nevoeiro de manha de inverno
    { Semente s = de_open_meteo(API_NEVOEIRO, *tar, 100000); assert(s.ok && s.regime == Clima::REG_NEVOEIRO && s.tipo == Clima::GAROA && s.vbase < 2); }
    // Trovoada de primavera
    { Semente s = de_open_meteo(API_TROVOADA_PRIM, *tar, 100000); assert(s.ok && s.tipo == Clima::TEMPORAL && s.regime == Clima::REG_TEMPORAL_PRIM); }
    // JSON quebrado / vazio -> sem semente (fallback procedural, sem erro visivel)
    assert(!de_open_meteo("", *tar, 0).ok && !de_open_meteo("{\"erro\":true}", *tar, 0).ok && !de_open_meteo("lixo", *tar, 0).ok);
    // RainViewer: manifesto e tile
    { std::string host; std::vector<QuadroRadar> q;
      assert(manifesto(R"({"host":"https://tilecache.rainviewer.com","radar":{"past":[{"time":1700000000,"path":"/v2/radar/1700000000"},{"time":1700000600,"path":"/v2/radar/1700000600"}],"nowcast":[]}})", host, q));
      assert(host == "https://tilecache.rainviewer.com" && q.size() == 2 && q[1].tempo - q[0].tempo == 600);
      assert(url_tile(host, q[1].caminho, 7, 44, 76) == "https://tilecache.rainviewer.com/v2/radar/1700000600/256/7/44/76/0/0_0.png");
      assert(!manifesto("{}", host, q)); }
    // Cor do tile -> mm/h: transparente 0, azul < verde < amarelo < vermelho
    { const double azul = mmh_do_pixel(40, 80, 220, 255), verde = mmh_do_pixel(30, 200, 60, 255), amarelo = mmh_do_pixel(240, 220, 40, 255), vermelho = mmh_do_pixel(230, 30, 30, 255);
      assert(mmh_do_pixel(0, 0, 0, 0) == 0 && azul > 0 && azul < verde && verde < amarelo && amarelo < vermelho && vermelho > 40); }
    // Grade -> celula presente e celula chegando com vetor de deslocamento
    { const int n = 161; const double passo = 1000;
      auto g0 = grade_com_celula(n, passo, -30000, 5000, 6000, 30);      // 30 km a oeste, um pouco ao norte
      auto g1 = grade_com_celula(n, passo, -21000, 5000, 6000, 32);      // 30 min depois: andou 9 km para leste (5 m/s)
      auto antes = celulas_da_grade(g0.data(), n, passo), agora = celulas_da_grade(g1.data(), n, passo);
      assert(antes.size() == 1 && agora.size() == 1);
      assert(perto(agora[0].dx, -21000, 2500) && perto(agora[0].dy, 5000, 2500) && agora[0].r > 3000 && agora[0].pico > 20);
      vetor_movimento(antes, agora, 1800); assert(perto(agora[0].vx, 5, 1.5) && perto(agora[0].vy, 0, 1.5));
      const double chega = tempo_chegada(agora[0]); assert(chega > 1800 && chega < 4200);      // borda a ~15 km, a 5 m/s: ~50 min, descontando o desvio norte
      // celula sobre a pista e celula passando ao lado
      auto gp = grade_com_celula(n, passo, 1000, -1000, 5000, 18); auto presente = celulas_da_grade(gp.data(), n, passo);
      assert(presente.size() == 1 && tempo_chegada(presente[0]) == 0);
      Celula lado; lado.dx = -30000; lado.dy = 40000; lado.r = 5000; lado.vx = 8; lado.vy = 0; assert(tempo_chegada(lado) > 1e8);
      Celula afasta; afasta.dx = 20000; afasta.dy = 0; afasta.r = 5000; afasta.vx = 8; assert(tempo_chegada(afasta) > 1e8);
      // linha alongada: larga grande
      std::vector<float> gl((size_t)n * n, 0); for (int y = 20; y < 141; y++) for (int x = 76; x < 85; x++) gl[(size_t)y * n + x] = 12;
      auto linha = celulas_da_grade(gl.data(), n, passo); assert(linha.size() == 1 && linha[0].larga > 3); }
    // Fusao: radar com celula chegando sobre API seca; radar vazio nao apaga chuva da API; presente manda no tipo
    { Semente api = de_open_meteo(API_MINUANO, *tar, 100000);
      Celula c; c.dx = -18000; c.dy = 0; c.r = 5000; c.pico = 25; c.larga = 1.4; c.vx = 6; c.vy = 0;
      Semente s = funde(api, {c}, 1, 16); assert(s.fonte == 2 && s.ncel == 1 && s.cel[0].chega > 1500 && s.cel[0].chega < 2700);
      assert(s.regime == Clima::REG_CONVECTIVO && std::strstr(s.rotulo, "chega em"));
      Semente chuva = de_open_meteo(API_FRONTAL, *tar, 100000); Semente s2 = funde(chuva, {}, 7, 9);
      assert(s2.tipo == Clima::CHUVA && s2.fonte == 2);      // radar vazio/sem cobertura nao apaga a API
      Celula p; p.dx = 500; p.dy = 0; p.r = 6000; p.pico = 35; p.larga = 1.3; p.vx = 5;
      Semente s3 = funde(api, {p}, 1, 16); assert(s3.tipo == Clima::TEMPORAL && s3.cel[0].chega == 0); }
    // Cache: ida e volta, idade anda a chegada, velho demais descarta, pista errada descarta
    { Semente s = de_open_meteo(API_PANCADA, *tar, 100000); const std::string txt = grava_cache(s, "taruma"); long long idade = -1;
      Semente l = le_cache(txt, "taruma", 100000 + 1800, idade); assert(l.ok && idade == 1800 && l.ncel == 1 && l.cel[0].chega < s.cel[0].chega);
      assert(!le_cache(txt, "taruma", 100000 + 30000, idade).ok && idade == -1);
      assert(!le_cache(txt, "guapore", 100000, idade).ok && !le_cache("lixo", "taruma", 100000, idade).ok);
      Semente velho = le_cache(txt, "taruma", 100000 + 7200, idade); assert(velho.ok && velho.fonte == 3); }      // >1 h: rotulado cache
    // Semeadura no Clima: celula chegando chove na chegada e vira o tipo; presente chove ja
    { Clima c; c.comeca(Clima::REAL, 24, 2, 16, -30.05, true, 42, -1, 1, 0);
      Semente s; s.ok = true; s.tipo = Clima::PARCIAL; s.regime = Clima::REG_CONVECTIVO; s.fonte = 2; s.base = 33; s.vbase = 3; s.vdir = Clima::de_graus(120);
      s.umid = .6; s.nuvem = .45; s.ux = 8; s.uy = 0; s.cel[0] = {-16000, 0, 5000, 28, 1.4, 1375, 8, 0}; s.ncel = 1;
      aplica(c, s); c.onde(0, 0, 600);
      assert(c.fonte == 2 && c.tipo == Clima::PARCIAL && c.chuva_em(0, 0) < .5);      // ainda nao chegou
      for (int i = 0; i < 2400; i++) c.passo(1);      // 40 min: a celula atravessou a pista
      assert(c.tipo == Clima::PANCADAS || c.destino == Clima::PANCADAS);
      bool choveu = c.chuva > .5; for (int i = 0; i < 1200 && !choveu; i++) { c.passo(1); choveu = c.chuva > .5; } assert(choveu); }
    { Clima c; c.comeca(Clima::REAL, 24, 2, 16, -30.05, true, 7, -1, 1, 0);
      Semente s; s.ok = true; s.tipo = Clima::PANCADAS; s.regime = Clima::REG_CONVECTIVO; s.fonte = 2; s.base = 32; s.vbase = 3; s.vdir = Clima::de_graus(120);
      s.umid = .75; s.nuvem = .9; s.ux = 7; s.uy = 1; s.cel[0] = {0, 0, 6000, 30, 1.3, 0, 7, 1}; s.ncel = 1;
      aplica(c, s); c.onde(0, 0, 600); assert(c.chuva > 1 && c.umid > .7); }
    // Regime por mes/hora (estatistica do sorteio, sementes fixas)
    { auto conta = [](int mes, double hora, int regime, int tipo) { int n = 0; for (unsigned s = 1; s <= 600; s++) { Clima c; c.comeca(Clima::ALEATORIO, 24, 2, hora, -30.05, true, s * 7919, -1, mes, 0);
          if ((regime < 0 || c.regime == regime) && (tipo < 0 || c.tipo == tipo)) n++; } return n; };
      assert(conta(1, 16, Clima::REG_CONVECTIVO, -1) > 150);      // tarde de janeiro: convectivo e o personagem
      assert(conta(1, 9, -1, Clima::PANCADAS) < 20);      // manha de verao: pancada quase nao nasce
      assert(conta(1, 16, -1, Clima::PANCADAS) > 60);
      assert(conta(7, 7, Clima::REG_NEVOEIRO, -1) > 80);      // manha de julho: nevoeiro
      assert(conta(7, 7, -1, Clima::TEMPORAL) < 40);
      assert(conta(7, 15, Clima::REG_FRONTAL, -1) + conta(7, 15, Clima::REG_MINUANO, -1) > 200);      // inverno: frente ou minuano
      int torr = 0; for (int mes = 1; mes <= 12; mes++) torr += conta(mes, 15, -1, Clima::TORRENCIAL);
      assert(torr < 40);      // torrencial e cauda de ciclone (<~0,5% das sessoes), nao 2% o ano todo
      // temperatura segue a normal: janeiro quente, julho frio
      double bj = 0, bz = 0; for (unsigned s = 1; s <= 300; s++) { Clima a, b; a.comeca(Clima::ALEATORIO, 24, 2, 15, -30.05, true, s, -1, 1, 0); b.comeca(Clima::ALEATORIO, 24, 2, 15, -30.05, true, s, -1, 7, 0); bj += a.base; bz += b.base; }
      assert(bj / 300 > bz / 300 + 6); }
    // Minuano nao chove na sessao; nevoeiro dissipa sem virar temporal; frontal completa a sequencia ate o minuano
    { int minuano_ok = 0, frontal_ok = 0, nevoeiro_ok = 0, nevoeiro_vistos = 0;
      for (unsigned s = 1; s <= 400 && (minuano_ok < 5 || frontal_ok < 5 || nevoeiro_ok < 5); s++) {
          Clima c; c.comeca(Clima::ALEATORIO, 24, 2, 8, -30.05, true, s * 104729, -1, 7, 0); c.onde(0, 0, 600);
          if (c.regime == Clima::REG_MINUANO && minuano_ok < 5) { bool seco = true; for (int i = 0; i < 10800; i++) { c.passo(1); seco &= c.tipo <= Clima::NUBLADO && c.chuva < .1; } assert(seco); minuano_ok++; }
          else if (c.regime == Clima::REG_NEVOEIRO && nevoeiro_ok < 5) { bool sem_temporal = true; for (int i = 0; i < 14400; i++) { c.passo(1); sem_temporal &= c.tipo != Clima::TEMPORAL && c.tipo != Clima::TORRENCIAL && c.tipo != Clima::PANCADAS; }
              assert(sem_temporal && c.hora > 11 && c.tipo <= Clima::NUBLADO); if (c.tipo <= Clima::PARCIAL) nevoeiro_ok++; nevoeiro_vistos++; } }
      for (unsigned s = 1; s <= 600 && frontal_ok < 5; s++) { Clima c; c.comeca(Clima::ALEATORIO, 24, 2, 10, -30.05, true, s * 31337, -1, 7, 0); c.onde(0, 0, 600);
          if (c.regime != Clima::REG_FRONTAL) continue; const double base0 = c.base; bool choveu = c.tipo >= Clima::GAROA;
          for (int i = 0; i < 21600; i++) { c.passo(1); choveu |= c.tipo >= Clima::GAROA && c.tipo <= Clima::TORRENCIAL; }
          if (choveu && c.regime == Clima::REG_MINUANO) { frontal_ok++; assert(c.base < base0 + 1);      // atras da frente esfria
              double graus = 90 - c.vdir / .017453293; while (graus < 0) graus += 360; while (graus >= 360) graus -= 360;
              assert(graus > 140 && graus < 270); } }      // vento virou para o quadrante sul
      assert(minuano_ok == 5 && nevoeiro_vistos >= 5 && nevoeiro_ok >= 3 && frontal_ok >= 3); }
    // Convectivo de manha: nenhuma pancada antes das 13h na evolucao
    { int vistos = 0; for (unsigned s = 1; s <= 400 && vistos < 5; s++) { Clima c; c.comeca(Clima::ALEATORIO, 24, 2, 9, -30.05, true, s * 6151, -1, 1, 0); c.onde(0, 0, 600);
          if (c.regime != Clima::REG_CONVECTIVO) continue; vistos++;
          for (int i = 0; i < 14400; i++) { c.passo(1); if (c.hora < 13) assert(c.tipo != Clima::PANCADAS && c.destino != Clima::PANCADAS); } }
      assert(vistos == 5); }
    std::printf("meteo ok\n");
}
