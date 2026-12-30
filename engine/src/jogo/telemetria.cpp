// Telemetria completa e continua, compativel com MoTeC i2 (.ld + .ldx).
// Grava sozinha ao entrar na pista (config telemetria.liga, padrao ligado;
// telemetria.hz 10/20/50/100, padrao 50), exporta ao sair pro menu ou na
// tecla T. Todos os parametros do carro: pedais do piloto separados da
// atuacao do ABS/TC, pneu por roda e camada, freio, motor, aero, clima.
#include "jogo.h"
#include <cmath>
#include <ctime>

static std::vector<CanalTele> canais_tele() {
    std::vector<CanalTele> c;
    auto a = [&](const std::string &n, const std::string &s, const std::string &u) { c.push_back({n, s, u, {}}); };
    a("Session Time", "Time", "s"); a("Lap Number", "Lap", ""); a("Lap Time", "LapT", "s");
    a("Last Lap Time", "LastLap", "s"); a("Best Lap Time", "BestLap", "s"); a("Lap Valid", "Valid", "");
    a("Lap Distance", "Dist", "m"); a("Lateral Position", "Lat", "m");
    a("GPS X", "X", "m"); a("GPS Y", "Y", "m"); a("GPS Altitude", "Z", "m");
    a("Ground Speed", "Speed", "km/h"); a("Engine RPM", "RPM", "rpm"); a("Gear", "Gear", "");
    a("Throttle Pedal", "ThrPed", "%"); a("Throttle Applied", "ThrApp", "%");
    a("Brake Pedal", "BrkPed", "%"); a("Brake Applied", "BrkApp", "%");
    a("Clutch Pedal", "Clutch", "%"); a("Steering Angle", "Steer", "deg");
    a("ABS Active", "ABS", ""); a("ABS Cut", "ABSCut", "%"); a("ABS Setting", "ABSSet", "%");
    a("TC Active", "TC", ""); a("TC Cut", "TCCut", "%"); a("TC Setting", "TCSet", "%");
    a("Brake Bias", "Bias", "%"); a("Pit Limiter", "Limiter", ""); a("In Pit Lane", "Pit", "");
    a("Fuel Level", "Fuel", "L"); a("Battery", "Batt", "%"); a("Boost", "Boost", "");
    a("Engine Water Temp", "WaterT", "C"); a("Intake Air Temp", "IntakeT", "C"); a("Turbo Pressure", "Turbo", "");
    a("Longitudinal G", "GLong", "G"); a("Lateral G", "GLat", "G"); a("Vertical G", "GVert", "G");
    a("Yaw Rate", "Yaw", "deg/s"); a("Roll Rate", "Roll", "deg/s"); a("Pitch Rate", "Pitch", "deg/s");
    a("FFB Torque", "FFB", "Nm"); a("Column Torque", "ColTq", "Nm");
    a("Air Temp", "AirT", "C"); a("Track Temp", "TrackT", "C"); a("Water Film", "Film", "mm");
    a("Rain Rate", "Rain", "mm/h"); a("Wind Speed", "Wind", "m/s"); a("Wind Direction", "WindDir", "deg");
    a("Humidity", "Humid", "%"); a("Air Pressure", "Press", "hPa");
    a("Damage Front", "DmgF", "%"); a("Damage Left", "DmgL", "%"); a("Damage Right", "DmgR", "%"); a("Damage Rear", "DmgRe", "%");
    a("Compound", "Comp", ""); a("Tyre Blankets", "Blanket", "");
    const char *roda[4] = {"FL", "FR", "RL", "RR"};
    for (int w = 0; w < 4; w++) {
        const std::string r = roda[w];
        a("Tyre Temp Surface " + r, "TS" + r, "C"); a("Tyre Temp Inner " + r, "TI" + r, "C");
        a("Tyre Temp Carcass " + r, "TC" + r, "C"); a("Tyre Pressure " + r, "TP" + r, "");
        a("Tyre Wear " + r, "Wear" + r, "%"); a("Tyre Dirt " + r, "Dirt" + r, "%");
        a("Brake Disc Temp " + r, "Disc" + r, "C"); a("Brake Disc Wear " + r, "DWear" + r, "%");
        a("Wheel Speed " + r, "WS" + r, "km/h"); a("Wheel Load " + r, "Fz" + r, "N");
        a("Longitudinal Force " + r, "Fx" + r, "N"); a("Lateral Force " + r, "Fy" + r, "N");
        a("Slip Ratio " + r, "Kappa" + r, ""); a("Slip Angle " + r, "Alpha" + r, "deg");
        a("Slip Combined " + r, "Slip" + r, ""); a("Damper Position " + r, "Damp" + r, "mm");
        a("Damper Velocity " + r, "DampV" + r, "mm/s"); a("Camber " + r, "Cam" + r, "deg");
        a("Toe " + r, "Toe" + r, "deg"); a("Tyre Air " + r, "Air" + r, "%");
    }
    return c;
}

void Jogo::tele_exporta() {
    if (!tele_.gravando) return; tele_.gravando = false;
    if (tele_.amostras() < (size_t)tele_.hz) return;
    CreateDirectoryA("config", nullptr); CreateDirectoryA("config/telemetria", nullptr);
    const std::time_t agora = std::time(nullptr); char carimbo[32], data[16], hora[16];
    std::strftime(carimbo, sizeof carimbo, "%Y%m%d-%H%M%S", std::localtime(&agora));
    std::strftime(data, sizeof data, "%d/%m/%Y", std::localtime(&agora));
    std::strftime(hora, sizeof hora, "%H:%M:%S", std::localtime(&agora));
    const std::string base = "config/telemetria/" + std::string(carimbo) + "_" + pista_ + "_" + carro_id_;
    if (tele_.exporta(base, data, hora)) hud_.aviso("Telemetria MoTeC em " + base + ".ld");
}

void Jogo::tele_quadro(double dt) {
    if (!ao_vivo_) return;
    if (estado_ == MENU || estado_ == FIM) { tele_exporta(); return; }
    if (estado_ != PISTA) return;
    if (!tele_.gravando) {
        if (cfg_["telemetria.liga"] == 0 && cfg_.ha("telemetria.liga")) return;
        const int hz = (int)cfg_["telemetria.hz"];
        tele_.define(canais_tele(), hz == 10 || hz == 20 || hz == 100 ? hz : 50);
        tele_.pista = pista_info(pista_).nome; tele_.carro = ci_.nome;
        tele_.sessao = t_.p.on ? "Corrida" : "Treino";
        tele_t_ = 0; tele_voltas_ = t_.eu.laps; tele_.comeca(0);
    }
    tele_t_ += dt;
    if (t_.eu.laps != tele_voltas_) { tele_voltas_ = t_.eu.laps; tele_.beacons.push_back(tele_t_); }
    if (!tele_.hora(tele_t_)) return;
    const Car &e = t_.eu; const double rad = 57.29577951308232;
    const V3 vb = e.q.m().t(e.vel);
    std::vector<float> v; v.reserve(tele_.canais.size());
    auto p = [&](double x) { v.push_back((float)x); };
    p(tele_t_); p(e.laps + 1); p(e.lap_time); p(e.last_lap); p(e.best_lap); p(e.lap_valid ? 1 : 0);
    p(e.s); p(e.lat); p(e.pos.x); p(e.pos.y); p(e.pos.z);
    p(e.speed() * 3.6); p(e.rpm); p(e.gear);
    p(t_.pedido.throttle * 100); p(t_.u.throttle * 100);
    p(t_.pedido.brake * 100); p(t_.u.brake * 100);
    p(t_.pedido.clutch * 100); p(e.steer * rad);
    p(t_.abs_luz); p(t_.abs_corte * 100); p(e.elet_abs * 100);
    p(t_.tc_luz); p(t_.tc_corte * 100); p(e.elet_tc * 100);
    p(e.c.brake_front * 100); p(t_.limitador ? 1 : 0); p(t_.box ? 1 : 0);
    p(e.tanque); p(e.battery * 100); p(t_.u.boost ? 1 : 0);
    p(e.motor.t_agua); p(e.motor.t_adm); p(e.motor.pressao);
    p(e.omg.y * vb.x / 9.81); p(-e.omg.z * vb.x / 9.81); p(0);   // G long/lat pela guinada x velocidade (E)
    p(e.omg.z * rad); p(e.omg.x * rad); p(e.omg.y * rad);
    p(t_.ffb); p(e.col_torque);
    p(t_.clima.ar); p(t_.asfalto); p(t_.agua); p(t_.clima.chuva);
    p(t_.clima.vento); p(t_.clima.vdir * rad); p(t_.clima.umid * 100); p(t_.clima.press);
    for (int q = 0; q < 4; q++) p(e.amassado[q] * 100);
    p(e.composto); p(e.cobertor ? 1 : 0);
    for (int w = 0; w < 4; w++) {
        p(e.tb[w]); p(e.ti[w]); p(e.tc[w]); p(e.pr[w]); p(e.gasto[w] * 100); p(e.sujo[w] * 100);
        p(e.freio[w].t); p(e.freio[w].desgaste * 100);
        p(std::fabs(e.wh[w].w) * (w < 2 ? e.c.rf : e.c.rr) * 3.6);
        p(e.wh[w].fz); p(e.wh[w].fx); p(e.wh[w].fy);
        p(e.wh[w].kappa); p(std::atan(e.wh[w].tan_a) * rad); p(e.wh[w].slip);
        p(e.wh[w].u * 1000); p(e.wh[w].vu * 1000); p(e.wh[w].cam * rad); p(e.wh[w].toe * rad);
        p(e.pneu[w] * 100);
    }
    tele_.amostra(tele_t_, v.data(), v.size());
}
