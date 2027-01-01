"""Build do modulo nativo (sem SCons/CMake). Uso: python build.py [godot|test|probe|all]
Incremental: recompila so o que mudou, usando os .d do clang."""
import hashlib, json, os, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

R = Path(__file__).resolve().parent
CXX = R/"toolchain/llvm/bin/x86_64-w64-mingw32-clang++.exe"
AR = R/"toolchain/llvm/bin/llvm-ar.exe"
GC, OUT, SRC = R/"third_party/godot-cpp", R/"build", R/"native/src"
JOBS = max(2, (os.cpu_count() or 4) - 4)      # deixa folga para o PC continuar usavel
CORE = ["-std=c++17", "-O2", "-fstack-protector-strong", "-g0", "-DNOMINMAX", "-DWIN32_LEAN_AND_MEAN", "-DUNICODE", "-D_UNICODE", "-iquote", SRC, *[x for r in (SRC, R/"engine/src") for d in sorted(r.iterdir()) if d.is_dir() for x in ("-iquote", d)]]
GD = CORE + ["-fno-exceptions", "-DGDEXTENSION", "-DWINDOWS_ENABLED", "-DTHREADS_ENABLED", "-DNDEBUG",
             f"-I{GC/'include'}", f"-I{OUT/'gen/include'}"]
LIBS = ["-lws2_32", "-liphlpapi", "-ldinput8", "-ldxguid", "-lole32", "-loleaut32", "-luser32", "-lwinmm", "-lwinhttp"]      # winhttp: meteorologia real (Open-Meteo/RainViewer) na abertura da sessao


def run(cmd):
    p = subprocess.run([str(c) for c in cmd], capture_output=True, text=True, errors="replace")
    if p.returncode:
        raise SystemExit(f"FALHOU: {cmd[-1]}\n{(p.stderr or p.stdout)[-6000:]}")
    if p.stderr.strip():
        print(p.stderr[-3000:])


def stale(obj, dep, stamp):
    if not obj.exists() or not dep.exists() or stamp.stat().st_mtime > obj.stat().st_mtime:
        return True
    t = obj.stat().st_mtime
    body = dep.read_text(errors="replace").replace("\\\n", " ").split(": ", 1)[-1].replace("\\ ", "\0")
    return any(not os.path.exists(f) or os.path.getmtime(f) > t for f in (x.replace("\0", " ") for x in body.split()))


def compile_all(srcs, flags, tag):
    d = OUT/"obj"/tag; d.mkdir(parents=True, exist_ok=True)
    stamp = d/"flags.txt"; txt = json.dumps([str(f) for f in flags])
    if not stamp.exists() or stamp.read_text() != txt:
        stamp.write_text(txt)
    objs, todo = [], []
    for s in map(Path, srcs):
        o = d/f"{s.stem}_{hashlib.md5(str(s).encode()).hexdigest()[:6]}.o"; objs.append(o)
        if stale(o, o.with_suffix(".d"), stamp):
            todo.append([CXX, *flags, "-MMD", "-MF", o.with_suffix(".d"), "-c", "-o", o, s])
    with ThreadPoolExecutor(JOBS) as ex:
        list(ex.map(run, todo))
    print(f"[{tag}] {len(todo)}/{len(objs)} compilados")
    return objs, bool(todo)


def rsp(name, items):
    p = OUT/name
    p.write_text("\n".join('"' + str(i).replace("\\", "/") + '"' for i in items))
    return f"@{p}"


def godot_cpp():
    api, prof = OUT/"api/extension_api.json", R/"legado/godot/nativo/build_profile.json"
    key = hashlib.md5(api.read_bytes() + prof.read_bytes()).hexdigest(); mark = OUT/"gen.key"
    if not mark.exists() or mark.read_text() != key:
        sys.path.insert(0, str(GC)); cwd = os.getcwd(); os.chdir(GC)
        from binding_generator import _generate_bindings
        from build_profile import generate_trimmed_api
        _generate_bindings(generate_trimmed_api(str(api), str(prof)), str(api),
                           str(GC/"gdextension/gdextension_interface.json"), True, "64", "single", str(OUT))
        os.chdir(cwd); mark.write_text(key)
    objs, new = compile_all([*(GC/"src").rglob("*.cpp"), *(OUT/"gen/src").rglob("*.cpp")], GD, "godotcpp")
    lib = OUT/"libgodotcpp.a"
    if new or not lib.exists():
        lib.unlink(missing_ok=True); run([AR, "rcs", lib, rsp("ar.rsp", objs)])
    return lib


def core():
    return compile_all([p for p in SRC.rglob("*.cpp") if not p.name.startswith("gd_")], CORE, "core")[0]


def exe(name):
    o = compile_all([R/f"native/tests/{name}.cpp"], CORE, name)[0]
    run([CXX, "-static", "-o", OUT/f"{name}.exe", *o, *core(), *LIBS]); print("->", OUT/f"{name}.exe")


def assina():
    """Assinatura da fisica: qualquer linha mudada nela separa quem corre junto online."""
    nomes = ["car.cpp", "car.h", "silhueta.h", "silhueta_dados.h", "cambio_manual.h", "netcode.h", "track.cpp", "track.h", "vec.h", "race.h", "misto.inc", "manha.h", "cerebro.h", "cerebro_dados.h", "disputa.inc", "box.inc", "sessao.inc", "rede.inc", "autopilot.h", "pneus.h", "pecas.h", "piso.h", "clima.h", "meteo.h", "fiscal.h", "sala.h", "selo.h", "udp.h", "campeonato.h", "grade.h", "janela.inc", "carros/ir18.h", "carros/mc40.h", "carros/sigma.h", "carros/sigma_v8.h", "carros/vettore.h", "carros/vettore_hayabusa.h", "carros/spyder.h", "carros/aldee.h", "carros/mrx.h", "carros/minelli_m3.h", "carros/techspeed.h", "carros/mr18.h", "carros/mcr.h", "carros/dtr01.h", "carros/ajr.h", "carros/gt40_p2.h", "carros/tubarao9.h", "carros/turismo.h", "carros/palio_fire.h", "agua.h", "fisica/pacejka.h", "fisica/aero_mapa.h", "fisica/suspensao.h", "fisica/termo_pneu.h", "fisica/drivetrain.h", "fisica/cambio_manual.h", "fisica/pneu_rua.h", "fisica/eletronica.h", "fisica/ffb.h"]
    h = hashlib.sha256(b"".join(next(SRC.rglob(n)).read_bytes().replace(b"\r\n", b"\n") for n in nomes)).hexdigest()[:24]; d = OUT/"gen"/"assinatura.h"; d.parent.mkdir(parents=True, exist_ok=True); s = f'#define FISICA "{h}"\n'
    if not d.exists() or d.read_text() != s: d.write_text(s)


def servidor():
    """Servidor dedicado, sem janela e sem Godot."""
    assina(); o = compile_all([R/"native/servidor/main.cpp"], CORE + [f"-I{OUT/'gen'}"], "servidor")[0]
    run([CXX, "-static", "-o", OUT/"servidor.exe", *o, *[x for x in core() if "wheel" not in str(x)], "-lws2_32", "-liphlpapi", "-lwinmm", "-lcomctl32", "-lgdi32", "-luser32", "-lole32"]); print("->", OUT/"servidor.exe")


def motor():
    """Motor grafico proprio (Direct3D 12) com a mesma fisica do jogo."""
    assina(); o = compile_all((R/"engine/src").rglob("*.cpp"), CORE + [f"-I{OUT/'gen'}"], "motor")[0]
    run([CXX, "-static", "-o", OUT/"motor.exe", *o, *core(), *LIBS, "-ld3d12", "-ldxgi", "-ld3dcompiler_47", "-lwindowscodecs", "-lmfplat", "-lmfreadwrite", "-lmfuuid", "-lgdi32"]); print("->", OUT/"motor.exe")


def godot():
    lib = godot_cpp(); mine = compile_all((R/"legado/godot/nativo").glob("gd_*.cpp"), GD, "ext")[0]
    dll = R/"legado/godot/bin/indysim.dll"; dll.parent.mkdir(parents=True, exist_ok=True)
    run([CXX, "-shared", "-static", "-Wl,--gc-sections", "-o", dll, *mine, *core(), lib, *LIBS]); print("->", dll)


if __name__ == "__main__":
    t = time.time()
    if subprocess.run([sys.executable, str(R/"tools/engolido.py")]).returncode: raise SystemExit("comando engolido por comentario: veja acima")
    for a in sys.argv[1:] or ["all"]:
        if a in ("probe", "all"): exe("ffb_probe")
        if a in ("test", "all"): exe("sim_test")
        if a in ("road", "all"): exe("road_test")
        if a in ("race", "all"): exe("race_test")
        if a == "cpp": godot_cpp()
        if a in ("motor", "all"): motor()
        if a in ("servidor", "all"): servidor()
        if a in ("godot", "all"): godot()
    print(f"ok em {time.time()-t:.1f}s")
