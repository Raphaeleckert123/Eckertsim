"""MC40 do jogo -> carro do Assetto Corsa. Uso: python tools/assetto/mc40_ac.py [pasta de saida]
Le game/carros/mc40/mc40*.glb e os numeros de mc40_spec() (native/src/carro/car.h). Eixos do AC: x esquerda, y cima, z frente; origem dos nos no chao, embaixo do CG.
O que nao vem do nosso carro esta marcado com (E), estimado."""
import io, json, math, os, re, struct, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kn5
SAI = sys.argv[1] if len(sys.argv) > 1 else os.path.join(R, "build/assetto")
G = np.diag([-1., 1., -1.])                                 # glTF (x direita, z tras) -> AC
def spec():                                                 # um numero so: o do C++
    t = open(os.path.join(R, "native/src/carro/car.h"), encoding="utf8").read(); t = t[t.index("inline CarSpec mc40_spec()"):]; t = t[:t.index("return c;")]
    s = {k: float(v) for k, v in re.findall(r"c\.(\w+) = (-?[\d.]+(?:e-?\d+)?);", t)}; s["kmh"] = [float(x) for x in re.search(r"kmh\[6\] = \{([^}]*)\}", t)[1].split(",")]; return s
def glb(f):
    d = open(f, "rb").read(); n = struct.unpack("<I", d[12:16])[0]; j = json.loads(d[20:20+n]); b = d[28+n:]; T = {5123: "<u2", 5125: "<u4", 5126: "<f4"}; C = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}
    def ac(k):
        a = j["accessors"][k]; v = j["bufferViews"][a["bufferView"]]; o = v.get("byteOffset", 0)+a.get("byteOffset", 0); assert "byteStride" not in v
        x = np.frombuffer(b, T[a["componentType"]], a["count"]*C[a["type"]], o); return x.reshape(-1, C[a["type"]]) if C[a["type"]] > 1 else x
    img = [b[(v := j["bufferViews"][i["bufferView"]]).get("byteOffset", 0):][:v["byteLength"]] for i in j["images"]]; pai = {}
    for k, x in enumerate(j["nodes"]):
        for c in x.get("children", []): pai[c] = k
    P = {}
    for k, x in enumerate(j["nodes"]):
        if "mesh" not in x: continue
        M = np.eye(4); q = k
        while q is not None:
            y = j["nodes"][q]; L = np.eye(4); assert "rotation" not in y and "matrix" not in y; L[:3, :3] = np.diag(y.get("scale", [1, 1, 1])); L[:3, 3] = y.get("translation", [0, 0, 0]); M = L@M; q = pai.get(q)
        for p in j["meshes"][x["mesh"]]["primitives"]:
            a = p["attributes"]; v = ac(a["POSITION"]) @ M[:3, :3].T + M[:3, 3]; n = ac(a["NORMAL"]) @ np.linalg.inv(M[:3, :3]); n = n/np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
            P.setdefault(x["name"], []).append((p["material"], v@G, n@G, ac(a["TEXCOORD_0"]) if "TEXCOORD_0" in a else np.zeros((len(v), 2)), ac(p["indices"]).astype(int)))
    return j, img, P
def malha(nome, partes, mat, M=None, **k):
    v = np.concatenate([p[1] for p in partes]); n = np.concatenate([p[2] for p in partes]); uv = np.concatenate([p[3] for p in partes]); o = np.cumsum([0]+[len(p[1]) for p in partes]); i = np.concatenate([p[4]+q for p, q in zip(partes, o)])
    if M is not None: I = np.linalg.inv(M); v = v@I[:3, :3]+I[3, :3]; n = n@I[:3, :3]
    a = np.zeros(len(v), kn5.VT); a["p"] = v; a["n"] = n; a["uv"] = uv; e = np.where(np.abs(n[:, :1]) < .9, [[1., 0, 0]], [[0, 1., 0]]); t = np.cross(n, e); a["t"] = t/np.maximum(np.linalg.norm(t, axis=1, keepdims=True), 1e-9)
    return dict(tipo=2, nome=nome, v=a, i=i, mat=mat, **k)
def no(nome, filhos, pos=(0, 0, 0), rot=np.eye(3)):
    M = np.eye(4); M[:3, :3] = rot; M[3, :3] = pos; return dict(tipo=1, nome=nome, M=M, filhos=filhos)
def png(im): f = io.BytesIO(); im.save(f, "PNG"); return f.getvalue()
srgb = lambda x: 12.92*x if x < .0031308 else 1.055*x**(1/2.4)-.055
def carro(ano):
    s = spec(); id_ = "eckert_mc40_%d" % ano; D = os.path.join(SAI, "content/cars", id_); arq = "mc40" if ano == 2026 else "mc40_2022"; j, img, P = glb(os.path.join(R, "game/carros/mc40/%s.glb" % arq))
    for d in ("data", "ui", "skins/mc_tubarao"): os.makedirs(os.path.join(D, d), exist_ok=True)
    L, cg, front = s["wheelbase"], s["cg"], s["front"]; tex, mats = [], []
    for m in j["materials"]:
        b = m["pbrMetallicRoughness"]; c = b.get("baseColorFactor", [1, 1, 1, 1]); r = b.get("roughnessFactor", 1); me = b.get("metallicFactor", 1); nome = m["name"]
        if "baseColorTexture" in b: k = j["textures"][b["baseColorTexture"]["index"]]["source"]; t = "mc40_pintura.png" if nome == "livery" else j["images"][k]["name"]+".png"; dado = img[k]
        else: t = "cor_%s.png" % nome; dado = png(Image.new("RGBA", (4, 4), tuple(int(round(255*srgb(x))) for x in c[:3])+(int(255*c[3]),)))
        if t not in [x[0] for x in tex]: tex.append((t, dado))
        if nome == "livery": open(os.path.join(D, "skins/mc_tubarao/mc40_pintura.png"), "wb").write(dado)
        brilho = nome in ("livery", "paint", "metal", "cromo", "visor", "glass", "fibra", "ouro", "aluminio", "red_light", "accent", "tampao", "rim"); teste = m.get("alphaMode") == "MASK"
        pr = dict(ksAmbient=.36, ksDiffuse=.34, ksSpecular=round(.9*(1-r)**2+.03, 3), ksSpecularEXP=round(max(4, min(400, 2/max(r, .08)**3)), 1), ksEmissive=(0, 0, 0), ksAlphaRef=.5 if teste else 0.)
        if brilho: pr.update(fresnelC=round(.04+.45*me, 3), fresnelEXP=4. if me < .5 else 2., isAdditive=0., fresnelMaxLevel=round(min(.8, (.35 if me < .5 else .75)*(1-r)+.05), 3))
        mats.append(dict(nome=nome, shader="ksPerPixelReflection" if brilho else "ksPerPixelAT" if teste else "ksPerPixel", blend=int(nome == "glass"), teste=int(teste), prof=0, prop=pr, tex=[("txDiffuse", 0, t)]))
    mi = lambda n: next(k for k, m in enumerate(mats) if m["nome"] == n)
    mats.append(dict(mats[mi("metal")], nome="espelho", shader="ksPerPixel")); esp = len(mats)-1
    mats.append(dict(mats[mi("red_light")], nome="luz_freio", shader="ksPerPixel", prop={k: v for k, v in mats[mi("red_light")]["prop"].items() if not k.startswith(("fresnel", "isAdd"))})); frei = len(mats)-1
    mats.append(dict(mats[mi("lampada")], nome="luz_farol", shader="ksPerPixel")); far = len(mats)-1
    raiz, usa = [], set()
    def tira(*n): usa.update(n); return [p for x in n for p in P[x]]
    def grupos(ps, pre, M=None):
        return [malha("%s_%s" % (pre, mats[m]["nome"]), [p for p in ps if p[0] == m], m, M, transp=int(mats[m]["blend"])) for m in sorted({p[0] for p in ps})]
    for lado, ac, x in (("L", "L", 1), ("R", "R", -1)):
        for eixo, z, gz, ra in (("F", L*(1-front), 0, s["rf"]), ("R", -L*front, -2.5, s["rr"])):
            c = np.array([x*(s["track_f"] if eixo == "F" else s["track_r"])/2, ra, z]); M = no("", [], c)["M"]; suf = ac+eixo; roda = tira("wheel_"+eixo+lado); q = np.concatenate([p[1] for p in roda]); erro = np.abs((q.max(0)+q.min(0))/2-c)[1:].max(); assert erro < .004, (suf, erro)
            raiz.append(no("WHEEL_"+suf, grupos(roda, "roda_"+suf, M), c)); fixo = tira("hub_%s_%s" % (lado, "0" if eixo == "F" else "-2.5"), "pinca_%s_%s" % (lado, "0" if eixo == "F" else "-2.5")); raiz.append(no("SUSP_"+suf, grupos(fixo, "manga_"+suf, M), c))
    # Volante: gira em torno do z do proprio no; o eixo sai da menor espessura do aro
    rim = tira("steering_rim"); V = np.concatenate([p[1] for p in rim]); aro = np.concatenate([p[1] for p in rim if mats[p[0]]["nome"] == "camurca"]); w, U = np.linalg.eigh(np.cov((aro-aro.mean(0)).T)); ez = U[:, 0]*np.sign(U[2, 0]); ex = np.array([1., 0, 0]); ex -= ez*(ex@ez); ex /= np.linalg.norm(ex); ey = np.cross(ez, ex)
    piv = np.array([0, .598, .56]); rot = np.array([ex, ey, ez]); Mv = no("", [], piv, rot)["M"]; vol = no("STEER_HR", grupos(rim+tira("wheel_leds"), "volante", Mv), piv, rot); print(id_, "inclinacao do volante %.1f graus" % math.degrees(math.asin(-ez[1])))
    # Tela do painel: um no no meio, x para a esquerda do piloto e z para a frente (como o AC desenha texto)
    tela = tira("wheel_display")[0]; ce = tela[1].mean(0); nz = tela[2].mean(0); nz /= np.linalg.norm(nz); lx = np.ptp(tela[1]@np.array([1., 0, 0])); cab = [vol, malha("tela_ft", [tela], tela[0])]
    if nz[2] > 0: nz = -nz
    nz = -nz; nx = np.array([1., 0, 0]); nx -= nz*(nx@nz); nx /= np.linalg.norm(nx); cab.append(no("TELA_FT", [], ce-nz*.002, np.array([nx, np.cross(nz, nx), nz])))
    for q, l in enumerate("LR"):
        e = tira("mirror_glass_"+l)[0]; v = e[1]; uv = np.stack([(v[:, 0].max()-v[:, 0])/np.ptp(v[:, 0]), (v[:, 1].max()-v[:, 1])/np.ptp(v[:, 1])], -1); uv[:, 0] = uv[:, 0]*.5+.5*q; raiz.append(malha("ESPELHO_"+l, [(e[0], v, e[2], uv, e[4])], esp)); raiz.append(malha("LUZ_FREIO_"+l, tira("lamp_"+l), frei))
    fa = [k for k in P if k.startswith("farol_")]; fp = tira(*fa); raiz.append(malha("LUZ_FAROL", [p for p in fp if mats[p[0]]["nome"] == "lampada"], far)); raiz += grupos([p for p in fp if mats[p[0]]["nome"] != "lampada"], "farol")
    dentro = [k for k in P if k not in usa and re.match(r"arm_|luva|driver$|seat|headpad|helmet|dash|console|chave|botao|extintor|cage|ft_caixa|column|firewall|bulkhead|cab_floor|door_in|tampa_painel", k)]; cab += grupos(tira(*dentro), "cabine"); raiz.append(no("COCKPIT_HR", cab)); raiz += sorted(grupos([p for k in P if k not in usa for p in P[k]], "carro"), key=lambda x: x["transp"])
    kn5.grava(os.path.join(D, id_+".kn5"), tex, mats, no(id_, raiz))
    # Colisor: caixa baixa da carroceria
    T = np.concatenate([p[1] for k in P if k not in ("antena",) for p in P[k]]); a, b = T.min(0), T.max(0); a = np.array([a[0]+.05, .14, a[2]+.10]); b = np.array([b[0]-.05, .62, b[2]-.10]); c8 = np.array([[(a, b)[i & 1][0], (a, b)[i >> 1 & 1][1], (a, b)[i >> 2][2]] for i in range(8)]); fc = np.array([[0,2,1],[1,2,3],[4,5,6],[5,7,6],[0,1,4],[1,5,4],[2,6,3],[3,6,7],[0,4,2],[2,4,6],[1,3,5],[3,7,5]]); nn = c8-c8.mean(0); nn /= np.linalg.norm(nn, axis=1, keepdims=True)
    f = c8[fc]; assert (np.einsum("ij,ij->i", np.cross(f[:, 1]-f[:, 0], f[:, 2]-f[:, 0]), f.mean(1)-c8.mean(0)) > 0).all()
    kn5.grava(os.path.join(D, "collider.kn5"), [], [dict(nome="GL", shader="GL", prop={}, tex=[])], no("collider", [malha("collider", [(0, c8, nn, np.zeros((8, 2)), fc.ravel())], 0)]))
    def ini(n, t): open(os.path.join(D, "data", n), "w", encoding="ascii", newline="\r\n").write(t.strip()+"\n")
    lut = lambda n, q: ini(n, "\n".join("%g|%g" % x for x in q)); m = s["mass"]; X2, Y2, Z2 = 12*s["ixx"]/m, 12*s["iyy"]/m, 12*s["izz"]/m; dim = [math.sqrt((X2+Z2-Y2)/2), math.sqrt((X2+Y2-Z2)/2), math.sqrt((Y2+Z2-X2)/2)]; olho = (0, .84-cg, L*(1-front)-1.33)      # INERTIA = lados da caixa com a mesma inercia
    ini("car.ini", f"""[HEADER]\nVERSION=2\n[INFO]\nSCREEN_NAME=MC Tubarao MC40 ({ano})\nSHORT_NAME=MC40 {ano}\n[BASIC]\nGRAPHICS_OFFSET=0,{-cg:.3f},0\nGRAPHICS_PITCH_ROTATION=0\nTOTALMASS={m:.0f}\nINERTIA={dim[0]:.3f},{dim[1]:.3f},{dim[2]:.3f}
[GRAPHICS]\nDRIVEREYES={olho[0]},{olho[1]:.3f},{olho[2]:.3f}\nONBOARD_EXPOSURE=24\nOUTBOARD_EXPOSURE=31\nON_BOARD_PITCH_ANGLE=-3\nBUMPER_CAMERA_POS=0,0.10,2.05\nBONNET_CAMERA_POS=0,0.55,0.75\nCHASE_CAMERA_PITCH=-2\nMIRROR_POSITION=0,0.55,0.5\nVIRTUAL_MIRROR_ENABLED=1\nUSE_ANIMATED_SUSPENSIONS=0\nSHAKE_MUL=1.5\nFUEL_LIGHT_MIN_LITERS=5
[CONTROLS]\nFFMULT=2.4\nSTEER_ASSIST=1\nSTEER_LOCK={math.degrees(s['steer_lock']):.0f}\nSTEER_RATIO={-s['steer_ratio']:g}\nLINEAR_STEER_ROD_RATIO=0.00227\n[FUEL]\nCONSUMPTION=0.0030\nFUEL=20\nMAX_FUEL={s['tanque']:.0f}\n[FUELTANK]\nPOSITION=0,-0.10,-0.35\n[RIDE]\nPICKUP_FRONT_HEIGHT={.07-cg:.3f}\nPICKUP_REAR_HEIGHT={.08-cg:.3f}\n[RULES]\nMIN_HEIGHT=0.040
[PIT_STOP]\nTYRE_CHANGE_TIME_SEC=20\nFUEL_LITER_TIME_SEC=0.5\nBODY_REPAIR_TIME_SEC=20\nENGINE_REPAIR_TIME_SEC=20\nSUSP_REPAIR_TIME_SEC=20""")
    def susp(f):
        k, c, tr, r = (s["kf"], s["cf"], s["track_f"], s["rf"]) if f else (s["kr"], s["cr"], s["track_r"], s["rr"]); z = -.13
        return f"""[{'FRONT' if f else 'REAR'}]\nTYPE=DWB\nBASEY={r-cg:.3f}\nTRACK={tr}\nROD_LENGTH=0.0\nHUB_MASS={34 if f else 38}\nRIM_OFFSET=0\nWBCAR_TOP_FRONT=0.40,0.105,0.12\nWBCAR_TOP_REAR=0.40,0.095,-0.14\nWBCAR_BOTTOM_FRONT=0.46,-0.120,0.14\nWBCAR_BOTTOM_REAR=0.46,-0.125,-0.18\nWBTYRE_TOP=0.13,0.135,-0.012\nWBTYRE_BOTTOM=0.10,-0.130,0.012\nWBCAR_STEER=0.44,-0.070,{z}\nWBTYRE_STEER=0.115,-0.065,{z}
TOE_OUT={'0.0003' if f else '-0.0006'}\nSTATIC_CAMBER={-2.6 if f else -1.8}\nSPRING_RATE={k:.0f}\nPROGRESSIVE_SPRING_RATE=0\nBUMP_STOP_RATE=120000\nBUMPSTOP_UP=0.045\nBUMPSTOP_DN=0.060\nPACKER_RANGE=0.070\nDAMP_BUMP={c*.8:.0f}\nDAMP_FAST_BUMP={c*.45:.0f}\nDAMP_FAST_BUMPTHRESHOLD=0.10\nDAMP_REBOUND={c*1.2:.0f}\nDAMP_FAST_REBOUND={c*.7:.0f}\nDAMP_FAST_REBOUNDTHRESHOLD=0.10\n"""
    ini("suspensions.ini", f"[HEADER]\nVERSION=2\n[BASIC]\nWHEELBASE={L}\nCG_LOCATION={front}\n[ARB]\nFRONT={s['arb_f']/2:.0f}\nREAR={s['arb_r']/2:.0f}\n"+susp(1)+susp(0)+"[GRAPHICS_OFFSETS]\nWHEEL_LF=0\nSUSP_LF=0\nWHEEL_RF=0\nSUSP_RF=0\nWHEEL_LR=0\nSUSP_LR=0\nWHEEL_RR=0\nSUSP_RR=0")
    pneu = lambda f: f"""[{'FRONT' if f else 'REAR'}]\nNAME=Slick\nSHORT_NAME=S\nWIDTH={.25 if f else .28}\nRADIUS={s['rf'] if f else s['rr']}\nRIM_RADIUS=0.229\nANGULAR_INERTIA={s['iw_f'] if f else s['iw_r']}\nDAMP={s['ct']:.0f}\nRATE={s['kt']:.0f}\nDY0={s['mu']}\nDY1=-0.04\nDX0={s['mu']}\nDX1=-0.04\nWEAR_CURVE=desgaste.lut\nSPEED_SENSITIVITY=0.002\nRELAXATION_LENGTH=0.09\nROLLING_RESISTANCE_0=12\nROLLING_RESISTANCE_1=0.0002\nROLLING_RESISTANCE_SLIP=4500\nFLEX=0.0007\nCAMBER_GAIN=0.12\nDCAMBER_0=1.2\nDCAMBER_1=-13
FRICTION_LIMIT_ANGLE={math.degrees(s['peak_a'])*1.12:.2f}\nXMU=0.3\nPRESSURE_STATIC=20\nPRESSURE_SPRING_GAIN=9000\nPRESSURE_FLEX_GAIN=0.4\nPRESSURE_RR_GAIN=0.4\nPRESSURE_D_GAIN=0.004\nPRESSURE_IDEAL=26\nFZ0={s['fz0']:.0f}\nLS_EXPY=0.83\nLS_EXPX=0.85\nDY_REF={s['mu']}\nDX_REF={s['mu']}\nFLEX_GAIN=0.02\nFALLOFF_LEVEL=0.86\nFALLOFF_SPEED=3\nCX_MULT=1.05\nRADIUS_ANGULAR_K=0.005\nBRAKE_DX_MOD=0.05\n"""
    term = "SURFACE_TRANSFER=0.0140\nPATCH_TRANSFER=0.00027\nCORE_TRANSFER=0.0009\nINTERNAL_CORE_TRANSFER=0.0035\nFRICTION_K=0.075\nROLLING_K=0.18\nPERFORMANCE_CURVE=temperatura.lut\nGRAIN_GAMMA=1\nGRAIN_GAIN=0.3\nBLISTER_GAMMA=1\nBLISTER_GAIN=0.3\nCOOL_FACTOR=1.2\nSURFACE_ROLLING_K=0.8\n"
    ini("tyres.ini", "[HEADER]\nVERSION=10\n[VIRTUALKM]\nUSE_LOAD=1\n[COMPOUND_DEFAULT]\nINDEX=0\n"+pneu(1)+pneu(0)+"[THERMAL_FRONT]\n"+term+"[THERMAL_REAR]\n"+term); tb = s["t_bom"]; lut("temperatura.lut", [(0, .82), (tb-45, .93), (tb-15, .99), (tb, 1), (tb+15, 1), (tb+35, .96), (tb+70, .85)]); lut("desgaste.lut", [(0, 100), (40, 99.5), (90, 98), (150, 94), (200, 88)])
    pot = lambda n: min(s["torque_max"], s["power"]/(n*math.pi/30))*min(1, .34+.66*max(0, n-1500)/2700); curva = [(0, 0)]+[(n, round(pot(n), 1)) for n in range(1000, int(s["rpm_max"])+401, 250)]; lut("power.lut", curva)      # turbo cheio perto de 4200 rpm (E)
    ini("engine.ini", f"[HEADER]\nVERSION=1\nPOWER_CURVE=power.lut\nCOAST_CURVE=FROM_COAST_REF\n[ENGINE_DATA]\nALTITUDE_SENSITIVITY=0.05\nINERTIA={s['ie']}\nLIMITER={s['rpm_max']:.0f}\nLIMITER_HZ=30\nMINIMUM={s['rpm_idle']:.0f}\n[COAST_REF]\nRPM={s['rpm_max']:.0f}\nTORQUE=36\nNON_LINEARITY=0\n[DAMAGE]\nTURBO_BOOST_THRESHOLD=2.5\nTURBO_DAMAGE_K=0\nRPM_THRESHOLD={s['rpm_max']+400:.0f}\nRPM_DAMAGE_K=1")
    rel = [s["rpm_max"]*2*math.pi/60*s["rr"]/(v/3.6) for v in s["kmh"]]; fim = 3.2
    ini("drivetrain.ini", "[HEADER]\nVERSION=3\n[TRACTION]\nTYPE=RWD\n[GEARS]\nCOUNT=6\nGEAR_R=-3.2\n"+"".join("GEAR_%d=%.3f\n" % (k+1, x/fim) for k, x in enumerate(rel))+f"FINAL={fim}\n[DIFFERENTIAL]\nPOWER={s['lsd_k']}\nCOAST={s['lsd_k']}\nPRELOAD={s['lsd_pre']:.0f}\n[GEARBOX]\nCHANGE_UP_TIME=70\nCHANGE_DN_TIME=100\nAUTO_CUTOFF_TIME=70\nSUPPORTS_SHIFTER=0\nVALID_SHIFT_RPM_WINDOW=900\nCONTROLS_WINDOW_GAIN=0.4\nINERTIA=0.012\n[CLUTCH]\nMAX_TORQUE=600\n[AUTOCLUTCH]\nUPSHIFT_PROFILE=NONE\nDOWNSHIFT_PROFILE=REDUZ\nUSE_ON_CHANGES=0\nMIN_RPM=2200\nMAX_RPM=3500\nFORCED_ON=0\n[REDUZ]\nPOINT_0=10\nPOINT_1=120\nPOINT_2=180\n[AUTOBLIP]\nELECTRONIC=1\nPOINT_0=10\nPOINT_1=90\nPOINT_2=140\nLEVEL=0.7\n[AUTO_SHIFTER]\nUP=8400\nDOWN=5800\nSLIP_THRESHOLD=0.95\nGAS_CUTOFF_TIME=0.12\n[DOWNSHIFT_PROTECTION]\nACTIVE=1\nDEBUG=0\nOVERREV=300\nLOCK_N=1")
    asa = lambda k, n, y, z, cl, cd: f"[WING_{k}]\nNAME={n}\nCHORD=1\nSPAN=1\nPOSITION=0,{y:.3f},{z:.3f}\nLUT_AOA_CL=asa_cl.lut\nLUT_GH_CL=\nCL_GAIN={cl:.3f}\nLUT_AOA_CD=asa_cd.lut\nLUT_GH_CD=\nCD_GAIN={cd:.3f}\nANGLE={0 if k < 2 else 5}\nZONE_FRONT_CL=0\nZONE_FRONT_CD=0\nZONE_REAR_CL=0\nZONE_REAR_CD=0\nZONE_LEFT_CL=0\nZONE_LEFT_CD=0\nZONE_RIGHT_CL=0\nZONE_RIGHT_CD=0\nYAW_CL_GAIN=0\n"
    af = s["aero_front"]; ini("aero.ini", "[HEADER]\nVERSION=2\n"+asa(0, "BODY", 0, 0, 0, s["cda"]*.72)+asa(1, "FRONT", -.2, L*(1-front), s["cla"]*af, s["cda"]*.08)+asa(2, "REAR", .02, -L*front, s["cla"]*(1-af)/1.0, s["cda"]*.20)); lut("asa_cl.lut", [(-10, .4), (0, 1), (5, 1), (10, 1.18), (15, 1.28), (20, 1.2)]); lut("asa_cd.lut", [(-10, .9), (0, 1), (5, 1), (10, 1.25), (15, 1.6), (20, 2.1)])
    ini("brakes.ini", f"[HEADER]\nVERSION=1\n[DATA]\nMAX_TORQUE={s['brake']/2:.0f}\nFRONT_SHARE={s['brake_front']}\nHANDBRAKE_TORQUE=0\nCOCKPIT_ADJUSTABLE=1\nADJUST_STEP=0.5"); ini("electronics.ini", "[ABS]\nSLIP_RATIO_LIMIT=0.1\nPRESENT=0\nACTIVE=0\nRATE_HZ=200\n[TRACTION_CONTROL]\nSLIP_RATIO_LIMIT=0.1\nPRESENT=0\nACTIVE=0\nRATE_HZ=200\nMIN_SPEED_KMH=40")
    ini("colliders.ini", f"[COLLIDER_0]\nCENTRE=0,{.09-cg:.3f},0.1\nSIZE=1.5,0.06,3.4\nGROUND_ENABLE=1"); ini("lods.ini", f"[LOD_0]\nFILE={id_}.kn5\nIN=0\nOUT=1500"); ini("mirrors.ini", "[MIRROR_0]\nNAME=ESPELHO_L\n[MIRROR_1]\nNAME=ESPELHO_R"); ini("lights.ini", "[HEADER]\nVERSION=3\n[BRAKE_0]\nNAME=LUZ_FREIO_L\nCOLOR=180,2,1\nOFF_COLOR=6,0,0\n[BRAKE_1]\nNAME=LUZ_FREIO_R\nCOLOR=180,2,1\nOFF_COLOR=6,0,0\n[LIGHT_0]\nNAME=LUZ_FAROL\nCOLOR=120,118,105\nOFF_COLOR=0,0,0"); ini("ambient_shadows.ini", f"[SETTINGS]\nWIDTH={(T[:, 0].max()):.2f}\nLENGTH={np.ptp(T[:, 2])/2:.2f}")
    ini("driver3d.ini", "; O piloto ja faz parte do modelo; o do jogo fica fora de vista\n[MODEL]\nNAME=driver\nPOSITION=0,40,0\n[STEER_ANIMATION]\nNAME=steer.ksanim\nLOCK=360\n[SHIFT_ANIMATION]\nBLEND_TIME=100\nPOSITIVE_TIME=150\nSTATIC_TIME=10\nNEGATIVE_TIME=150\nPRELOAD_RPM=8000\nINVERT_SHIFTING_HANDS=0\n[HEAD_MOVEMENT]\nFILTER=0.15\nMAX_G=1.5\nROLL_MAX_DEG=-6\nPITCH_MAX_DEG=-5\nYAW_MAX_DEG=10")
    it = lambda k, t, x, y, h, c, al="CENTER", e="": f"[ITEM_{k}]\nPARENT=TELA_FT\nPOSITION={x},{y},0\nTYPE={t}\nSIZE={h}\nCOLOR={c}\nINTENSITY=1\nFONT=e92_big\nALIGN={al}\n{e}"; ini("digital_instruments.ini", it(0, "GEAR", 0, -.012, .040, "255,255,255")+it(1, "RPM", .045, .020, .014, "120,255,120")+it(2, "SPEED", 0, -.032, .015, "255,150,40")+it(3, "LAP_TIME", -.050, .020, .010, "255,255,255")+it(4, "FUEL", .050, -.032, .011, "255,255,255"))
    ini("sounds.ini", "[ENGINE]\nPOSITION=rear\n[SKIDS]\nENTRY_POINT=0.4\nMIX_VOLUME=0.6\nPITCH_BASE=1.5\nPITCH_GAIN=0.4\n[WIND]\nSPEED_GAIN_0=0.004\nSPEED_GAIN_1=0.000016\nVOLUME_GAIN=0.4\nPITCH_REFERENCE=60\nPITCH_GAIN=0.35\n[TYRE_ROLLING]\nSPEED_GAIN_0=0\nSPEED_GAIN_1=0.000025\nVOLUME_GAIN=0.5\nPITCH_REFERENCE=74\nPITCH_GAIN=0.24\n[BACKFIRE]\nMAXGAS=0.4\nMINRPM=5000\nMAXRPM=9000\nVOLUME_IN=0.8\nVOLUME_OUT=1\nVOLUME_SCALE_OUT=6\nTRIGGERGAS=0.8")
    cam = lambda k, p, q=1: f"[CAMERA_{k}]\nPOSITION={p}\nFORWARD=0,0,{q}\nUP=0,1,0\nFOV=60\nEXPOSURE=30\nEXTERNAL_SOUND={int(k > 1)}\n"; ini("cameras.ini", cam(0, "0,0.60,0.25")+cam(1, "0,0.35,1.4")+cam(2, "0.95,0.15,-0.4")+cam(3, "0,0.75,-1.7", -1)); ini("escmode.ini", "[SETTINGS]\nPOSITION=0,1.2,3.4\nFOV=45"); ini("fuel_cons.ini", "[FUEL_EVAL]\nKM_PER_LITER=2.0"); ini("damage.ini", "[SCRATCHES]\nMIN_SPEED=0\nMAX_SPEED=140\n[DAMAGE]\nINITIAL_LEVEL=0")
    ini("ai.ini", "[HEADER]\nVERSION=3\n[GEARS]\nUP=8300\nDOWN=5900\nSLIP_THRESHOLD=0.95\nGAS_CUTOFF_TIME=0.12\n[PEDALS]\nGASGAIN=3.0\nBRAKE_HINT=0.95\nTRAIL_HINT=0.6\n[LOOKAHEAD]\nBASE=13\nSPEED_GAIN=0.16\nGAS_BRAKE_LOOKAHEAD=10\n[STEER]\nSTEER_GAIN=2.0\n[ULTRA_GRIP]\nVALUE=1.1\n[PHYSICS_HINTS]\nAERO_HINT=1")
    aj = lambda n, tab, nome, a, b, c, x, y, aj="": f"[{n}]\nSHOW_CLICKS=0\nTAB={tab}\nNAME={nome}\nMIN={a}\nMAX={b}\nSTEP={c}\nPOS_X={x}\nPOS_Y={y}\nHELP=\n"; cs = (("LF", 0, 1), ("RF", 1, 1), ("LR", 0, 3), ("RR", 1, 3)); ini("setup.ini", "[DISPLAY_METHOD]\nSHOW_CLICKS=0\n[GEARS]\nUSE_GEARSET=0\n"+aj("FUEL", "GENERIC", "Fuel", 1, int(s["tanque"]), 1, .5, 0)+aj("FRONT_BIAS", "GENERIC", "Brake bias", 50, 70, 1, .5, 1)+aj("DIFF_PRELOAD", "DRIVETRAIN", "Diff preload", 0, 150, 10, .5, 1)+aj("WING_2", "AERO", "Rear wing", 0, 15, 1, .5, 1)+aj("ARB_FRONT", "SUSPENSION", "Front ARB", 5000, 40000, 1000, .5, 0)+aj("ARB_REAR", "SUSPENSION", "Rear ARB", 0, 30000, 1000, .5, 5)+"".join(aj("PRESSURE_"+c, "TYRES", "Pressure "+c, 14, 30, 1, x, y)+aj("CAMBER_"+c, "ALIGNMENT", "Camber "+c, -45, 0, 1, x, y)+aj("SPRING_RATE_"+c, "SUSPENSION", "Spring "+c, 50000, 140000, 5000, x, y) for c, x, y in cs))
    cv = s["power"]/745.7; vm = 236
    json.dump(dict(name="MC Tubarao MC40 (%d)" % ano, brand="MC Tubarao", description="Prototipo gaucho com silhueta do GT40, motor K20 turbo. Convertido do Eckertsim. Potencia, aerodinamica e pneus estimados; peso, acerto e marchas iguais aos do Eckertsim.", tags=["race", "prototype", "rwd", "turbo", "sequential", "brazil"], **{"class": "race"}, specs=dict(bhp="%.0fbhp" % cv, torque="%.0fNm" % s["torque_max"], weight="%.0fkg" % s["mass"], topspeed="%dkm/h" % vm, acceleration="--", pwratio="%.2fkg/hp" % (s["mass"]/cv)), torqueCurve=[[str(a), str(b)] for a, b in curva], powerCurve=[[str(a), str(round(b*a*math.pi/30/745.7, 1))] for a, b in curva], country="Brazil", author="Eckertsim", version="0.1"), open(os.path.join(D, "ui/ui_car.json"), "w"), indent=1)
    json.dump(dict(skinname="MC Tubarao %d" % ano, drivername="", country="Brazil", team="MC Tubarao", number="", priority=0), open(os.path.join(D, "skins/mc_tubarao/ui_skin.json"), "w"), indent=1)
    # Sombras no chao, icone e emblema (desenho proprio, sem logotipo)
    def sombra(n, w, h, borda, forca):
        a = Image.new("L", (w, h), 0); ImageDraw.Draw(a).rectangle([borda, borda, w-borda, h-borda], fill=forca); a = a.filter(ImageFilter.GaussianBlur(borda/2.2)); Image.merge("RGBA", [Image.new("L", (w, h), 0)]*3+[a]).save(os.path.join(D, n))
    sombra("body_shadow.png", 256, 512, 40, 235); [sombra("tyre_%d_shadow.png" % k, 64, 64, 14, 235) for k in range(4)]
    fundo, faixa = ((235, 236, 238), (20, 20, 22)) if ano == 2026 else ((18, 18, 20), (225, 226, 228)); ic = Image.new("RGB", (64, 64), fundo); dr = ImageDraw.Draw(ic); dr.rectangle([22, 0, 29, 63], fill=faixa); dr.rectangle([35, 0, 42, 63], fill=faixa); ic.save(os.path.join(D, "skins/mc_tubarao/livery.png"))
    em = Image.new("RGBA", (128, 128), (0, 0, 0, 0)); dr = ImageDraw.Draw(em); dr.ellipse([4, 4, 123, 123], fill=(24, 25, 28, 255), outline=(200, 30, 34, 255), width=6); dr.text((64, 64), "MC40", font=ImageFont.truetype(os.path.join(os.environ["WINDIR"], "Fonts/arialbd.ttf"), 34), fill=(240, 240, 240, 255), anchor="mm"); em.save(os.path.join(D, "ui/badge.png")); em.save(os.path.join(D, "logo.png"))
    # Confere relendo o arquivo gravado
    k = kn5.le(os.path.join(D, id_+".kn5")); tri = nv = 0; ruim = 0; cx = []
    def anda(x, M):
        nonlocal tri, nv, ruim
        if x["tipo"] == 1: M = x["M"]@M
        else:
            v = x["v"]["p"]@M[:3, :3]+M[3, :3]; n = x["v"]["n"]@M[:3, :3]; t = x["i"].reshape(-1, 3); q = np.cross(v[t[:, 1]]-v[t[:, 0]], v[t[:, 2]]-v[t[:, 0]]); ruim += int(((q*n[t].sum(1)).sum(1) < -1e-9).sum()); tri += len(t); nv += len(v); cx.append((v, x["v"]["uv"], t, k["mats"][x["mat"]]["tex"][0][2], x["transp"]))
        for f in x["filhos"]: anda(f, M)
    anda(k["raiz"], np.eye(4)); orig = sum(len(p[4])//3 for v in P.values() for p in v); assert tri == orig and k["sobra"] == 0, (tri, orig, k["sobra"]); A = np.concatenate([c[0] for c in cx]); print("  %d triangulos (todos os do original), %d com face virada, caixa %s a %s m, malhas %d, %.1f MB" % (tri, ruim, np.round(A.min(0), 2), np.round(A.max(0), 2), len(cx), os.path.getsize(os.path.join(D, id_+".kn5"))/1e6)); return D, cx, dict(k["tex"])
if __name__ == "__main__":
    for ano in (2026, 2022):
        D, cx, tx = carro(ano); pasta = os.path.join(R, "build/tmp/ac%d" % ano); os.makedirs(pasta, exist_ok=True)      # para a foto da pintura
        for n, d in tx.items(): open(os.path.join(pasta, n), "wb").write(d)
        np.savez(os.path.join(pasta, "m.npz"), n=len(cx), **{k+str(i): v for i, c in enumerate(cx) for k, v in zip(("v", "u", "t", "x", "b"), c)})
