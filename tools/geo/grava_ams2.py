#!/usr/bin/env python3
"""Grava o carro do jogador no Automobilista 2 pela memoria compartilhada oficial ($pcars2$), so leitura.

Uso: python tools/geo/grava_ams2.py centro|esquerda|direita|box   (--confere testa o layout)
No jogo: Options > System > Shared Memory = Project CARS 2. Ctrl+C encerra.
Saida: data/guapore/ams2_<nome>.csv (nunca sobrescreve).
"""
import csv
import ctypes as C
import sys
import time
from pathlib import Path

# Layout de Support/SharedMemory/AMS2_SharedMemoryExampleApp/SharedMemory.h (versao 14), alinhamento padrao
N, TXT = 64, 64
F, U, I, B = C.c_float, C.c_uint, C.c_int, C.c_bool
S, V, Q = C.c_char * TXT, F * 3, F * 4   # texto, vetor xyz, um valor por roda (FL FR RL RR)


class Participante(C.Structure):
    _fields_ = [("mIsActive", B), ("mName", S), ("mWorldPosition", V), ("mCurrentLapDistance", F),
                ("mRacePosition", U), ("mLapsCompleted", U), ("mCurrentLap", U), ("mCurrentSector", I)]


def campos(tipo, nomes):
    return [(n, tipo) for n in nomes.split()]


class Memoria(C.Structure):
    _fields_ = (
        campos(U, "mVersion mBuildVersionNumber mGameState mSessionState mRaceState")
        + campos(I, "mViewedParticipantIndex mNumParticipants")
        + [("mParticipantInfo", Participante * N)]
        + campos(F, "mUnfilteredThrottle mUnfilteredBrake mUnfilteredSteering mUnfilteredClutch")
        + campos(S, "mCarName mCarClassName") + [("mLapsInEvent", U)]
        + campos(S, "mTrackLocation mTrackVariation")
        + [("mTrackLength", F), ("mNumSectors", I), ("mLapInvalidated", B)]
        # tempos: de mBestLapTime ate mWorldFastestSector3Time
        + [("mTempos", F * 21)]
        + campos(U, "mHighestFlagColour mHighestFlagReason mPitMode mPitSchedule mCarFlags")
        + campos(F, "mOilTempCelsius mOilPressureKPa mWaterTempCelsius mWaterPressureKPa mFuelPressureKPa "
                    "mFuelLevel mFuelCapacity mSpeed mRpm mMaxRPM mBrake mThrottle mClutch mSteering")
        + campos(I, "mGear mNumGears") + [("mOdometerKM", F), ("mAntiLockActive", B),
          ("mLastOpponentCollisionIndex", I), ("mLastOpponentCollisionMagnitude", F),
          ("mBoostActive", B), ("mBoostAmount", F)]
        + campos(V, "mOrientation mLocalVelocity mWorldVelocity mAngularVelocity mLocalAcceleration "
                    "mWorldAcceleration mExtentsCentre")
        + campos(U * 4, "mTyreFlags mTerrain")
        + campos(Q, "mTyreY mTyreRPS mTyreSlipSpeed mTyreTemp mTyreGrip mTyreHeightAboveGround "
                    "mTyreLateralStiffness mTyreWear mBrakeDamage mSuspensionDamage mBrakeTempCelsius "
                    "mTyreTreadTemp mTyreLayerTemp mTyreCarcassTemp mTyreRimTemp mTyreInternalAirTemp")
        + [("mCrashState", U)]
        + campos(F, "mAeroDamage mEngineDamage mAmbientTemperature mTrackTemperature mRainDensity mWindSpeed "
                    "mWindDirectionX mWindDirectionY mCloudBrightness")
        + [("mSequenceNumber", U)]
        + campos(Q, "mWheelLocalPositionY mSuspensionTravel mSuspensionVelocity mAirPressure")
        + campos(F, "mEngineSpeed mEngineTorque") + [("mWings", F * 2), ("mHandBrake", F)]
        + campos(F * N, "mCurrentSector1Times mCurrentSector2Times mCurrentSector3Times mFastestSector1Times "
                        "mFastestSector2Times mFastestSector3Times mFastestLapTimes mLastLapTimes")
        + [("mLapsInvalidated", B * N), ("mRaceStates", U * N), ("mPitModes", U * N),
           ("mOrientations", V * N), ("mSpeeds", F * N), ("mCarNames", S * N), ("mCarClassNames", S * N),
           ("mEnforcedPitStopLap", I), ("mTranslatedTrackLocation", S), ("mTranslatedTrackVariation", S),
           ("mBrakeBias", F), ("mTurboBoostPressure", F), ("mTyreCompound", (C.c_char * 40) * 4)]
        + campos(U * N, "mPitSchedules mHighestFlagColours mHighestFlagReasons mNationalities")
        + [("mSnowDensity", F), ("mSessionDuration", F), ("mSessionAdditionalLaps", I)]
        + campos(Q, "mTyreTempLeft mTyreTempCenter mTyreTempRight")
        + [("mDrsState", U), ("mRideHeight", Q), ("mJoyPad0", U), ("mDPad", U), ("mAntiLockSetting", I),
           ("mTractionControlSetting", I), ("mErsDeploymentMode", I), ("mErsAutoModeEnabled", B),
           ("mClutchTemp", F), ("mClutchWear", F), ("mClutchOverheated", B), ("mClutchSlipping", B),
           ("mYellowFlagState", I), ("mSessionIsPrivate", B), ("mLaunchStage", I)]
    )


RODAS = ("fl", "fr", "rl", "rr")
POR_RODA = (("terreno", "mTerrain"), ("tyre_y", "mTyreY"), ("ride_h_cm", "mRideHeight"), ("susp_m", "mSuspensionTravel"))
COLUNAS = ["tempo_s", "volta", "dist_volta_m", "x", "y", "z", "ori_x", "ori_y", "ori_z", "vel_ms"] + [
    f"{nome}_{r}" for nome, _ in POR_RODA for r in RODAS]
JOGANDO, NA_GARAGEM, VEL_MIN = 2, 4, 1.0


def confere():
    fim = 0
    for classe in (Participante, Memoria):
        fim = 0
        for nome, tipo in classe._fields_:
            d = getattr(classe, nome)
            assert d.offset >= fim and d.offset % C.alignment(tipo) == 0 and d.size == C.sizeof(tipo), nome
            assert d.offset - fim < C.alignment(tipo), "buraco antes de " + nome
            fim = d.offset + d.size
        assert 0 <= C.sizeof(classe) - fim < C.alignment(classe)
    assert Participante.mWorldPosition.size == 12 and Memoria.mOrientation.size == 12
    assert Memoria.mTempos.size == 84   # 21 tempos float
    print(f"sizeof Participante={C.sizeof(Participante)} Memoria={C.sizeof(Memoria)}")
    for n in ("mWorldPosition", "mCurrentLapDistance", "mCurrentLap"):
        d = getattr(Participante, n)
        print(f"  Participante.{n}: {d.offset} ({d.size} B)")
    for n in ("mVersion", "mGameState", "mViewedParticipantIndex", "mParticipantInfo", "mCarName",
              "mTrackLocation", "mTrackVariation", "mTrackLength", "mPitMode", "mSpeed", "mOrientation",
              "mTerrain", "mTyreY", "mSequenceNumber", "mSuspensionTravel", "mRideHeight"):
        d = getattr(Memoria, n)
        print(f"  {n}: {d.offset} ({d.size} B)")
    print("OK")


def abre():
    """Abre o mapeamento existente (nunca cria). Devolve (handle, endereco) ou None."""
    k = C.WinDLL("kernel32", use_last_error=True)
    k.OpenFileMappingW.restype = k.MapViewOfFile.restype = C.c_void_p
    k.OpenFileMappingW.argtypes = [U, I, C.c_wchar_p]
    k.MapViewOfFile.argtypes = [C.c_void_p, U, U, U, C.c_size_t]
    k.UnmapViewOfFile.argtypes = k.CloseHandle.argtypes = [C.c_void_p]
    h = k.OpenFileMappingW(4, False, "$pcars2$")   # 4 = FILE_MAP_READ
    if not h:
        return None
    p = k.MapViewOfFile(h, 4, 0, 0, C.sizeof(Memoria))
    if not p:
        k.CloseHandle(h)
        return None

    def fecha():
        k.UnmapViewOfFile(p)
        k.CloseHandle(h)
    return p, fecha


def le(p):
    """Copia consistente: sequencia impar ou alterada durante a copia = tenta de novo."""
    seq = U.from_address(p + Memoria.mSequenceNumber.offset)
    for _ in range(20):
        antes = seq.value
        if not antes & 1:
            m = Memoria.from_buffer_copy(C.string_at(p, C.sizeof(Memoria)))
            if seq.value == antes == m.mSequenceNumber:
                return m
        time.sleep(0.0005)
    return None


def arquivo_novo(nome):
    pasta = Path(__file__).resolve().parents[2] / "data" / "guapore"
    pasta.mkdir(parents=True, exist_ok=True)
    n = 1
    while True:
        alvo = pasta / (f"ams2_{nome}.csv" if n == 1 else f"ams2_{nome}_{n}.csv")
        try:
            return alvo, open(alvo, "x", newline="", encoding="utf-8")
        except FileExistsError:
            n += 1


def texto(b):
    return b.decode("utf-8", "replace")


def grava(nome):
    C.WinDLL("winmm").timeBeginPeriod(1)   # sleep com precisao de 1 ms
    mapa = arq = saida = chave = None
    volta, amostras, seq_ant, avisou = None, 0, None, False
    inicio = prox = time.perf_counter()
    try:
        while True:
            if mapa is None:
                mapa = abre()
                if mapa is None:
                    if not avisou:
                        print("Aguardando o AMS2: abra o jogo com Options > System > Shared Memory = Project CARS 2.")
                        avisou = True
                    time.sleep(1)
                    continue
                print("Conectado ao AMS2.")
                avisou, prox = False, time.perf_counter()
            prox = max(prox + 0.01, time.perf_counter())
            time.sleep(max(0.0, prox - time.perf_counter()))
            m = le(mapa[0])
            if m is None:
                continue
            if m.mGameState == 0:   # jogo fechado: solta o mapeamento e espera de novo
                mapa[1]()
                mapa = None
                time.sleep(1)
                continue
            i = m.mViewedParticipantIndex
            if (m.mGameState != JOGANDO or not 0 <= i < N or m.mPitMode == NA_GARAGEM
                    or m.mSpeed < VEL_MIN or m.mSequenceNumber == seq_ant):
                continue
            seq_ant = m.mSequenceNumber
            c = m.mParticipantInfo[i]
            atual = (texto(m.mTrackLocation), texto(m.mTrackVariation), texto(m.mCarName))
            if atual != chave:   # pista ou carro novo = arquivo novo
                if arq:
                    arq.close()
                chave, volta, amostras = atual, None, 0
                alvo, arq = arquivo_novo(nome)
                arq.write(f"# pista={atual[0]}\n# variacao={atual[1]}\n# mTrackLength={m.mTrackLength:.2f}\n"
                          f"# carro={atual[2]}\n# mVersion={m.mVersion}\n")
                saida = csv.writer(arq)
                saida.writerow(COLUNAS)
                print(f"Gravando {atual[0]} {atual[1]} ({atual[2]}) em {alvo}")
            if volta is not None and c.mCurrentLap != volta:
                print(f"Volta {volta} concluida: {amostras} amostras.")
                amostras = 0
                arq.flush()
            volta = c.mCurrentLap
            linha = [f"{time.perf_counter() - inicio:.4f}", volta, f"{c.mCurrentLapDistance:.3f}"]
            linha += [f"{v:.4f}" for v in c.mWorldPosition]
            linha += [f"{v:.5f}" for v in m.mOrientation]
            linha.append(f"{m.mSpeed:.3f}")
            for _, campo in POR_RODA:
                linha += [v if campo == "mTerrain" else f"{v:.5f}" for v in getattr(m, campo)]
            saida.writerow(linha)
            amostras += 1
    except KeyboardInterrupt:
        print("Encerrado.")
    finally:
        if arq:
            arq.close()
        if mapa:
            mapa[1]()
        C.WinDLL("winmm").timeEndPeriod(1)


if __name__ == "__main__":
    if sys.argv[1:] == ["--confere"]:
        confere()
    elif len(sys.argv) == 2 and sys.argv[1] in ("centro", "esquerda", "direita", "box"):
        grava(sys.argv[1])
    else:
        sys.exit("Uso: python tools/geo/grava_ams2.py centro|esquerda|direita|box|--confere")
