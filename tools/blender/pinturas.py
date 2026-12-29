"""Pinturas dos adversarios (cores e numeros ficticios) com os mesmos UV do IR-18 -> game/carros/ir18/pinturas/NN.jpg
Uso: blender -b --factory-startup -P pinturas.py -- parte total"""
import colorsys, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import ir18 as I, ir18_corpo as C, painel as K
p, n = map(int, sys.argv[sys.argv.index("--")+1:][:2]); out = os.path.join(I.R, "game/carros/ir18/pinturas"); os.makedirs(out, exist_ok=True); t = time.time()
NUM = "1 2 3 4 5 6 7 8 9 10 11 12 14 15 17 18 20 21 23 24 27 28 29 30 33 41 45 51 60 66 77 90".split(); G = C.glifo; atual = ["26"]
C.glifo = lambda s, *a, **k: G(atual[0] if s == "26" else s, *a, **k)
hsv = lambda h, s, v: tuple(x**2.2 for x in colorsys.hsv_to_rgb(h, s, v))
BASE = [(0, .88, .78), (.13, .92, .95), (.36, .85, .50), (.58, .85, .72), (0, 0, .90), (0, 0, .07), (.80, .70, .50), (.50, .85, .72), (.92, .75, .88), (.07, .92, .92), (.62, .85, .28)]
SEG = [(0, 0, .92), (0, 0, .06), (.14, .92, .95), (.0, .88, .80), (.57, .80, .80), (.31, .85, .75), (.92, .75, .90)]
def cores(i):
    a = BASE[i*4 % 11]; j = (i*3+i//11) % 7
    while abs(SEG[j][2]-a[2])+abs(SEG[j][1]-a[1])+3*min(abs(SEG[j][0]-a[0]), 1-abs(SEG[j][0]-a[0]))*min(1, 2*a[1]*SEG[j][1]) < .75: j = (j+1) % 7
    return hsv(*a), hsv(*SEG[j]), a, SEG[j]
if p == 0:
    import json; json.dump({"num": NUM, "cor": [cores(i)[1] for i in range(32)], "base": [cores(i)[0] for i in range(32)]}, open(os.path.join(R_ := out, "cores.json"), "w"))
I.build("speedway", lado=2048); print("montado", round(time.time()-t, 1), flush=True)
for i in range(p, 32, n):
    a, b, ha, hb = cores(i); C.AZUL, C.LARA = a, b; atual[0] = NUM[i]
    claro = lambda h: h[2] > .7 and (h[1] < .5 or .08 < h[0] < .2)
    C.BRAN = (.01, .01, .012) if claro(ha) and claro(hb) else (.80, .82, .85)
    C.txt_cor = None; im = K.atlas(C.cor, 4096, nome=f"p{i}"); im.scale(2048, 2048); im.filepath_raw = os.path.join(out, f"{i+1:02d}.jpg"); im.file_format = "JPEG"; bpy.context.scene.render.image_settings.quality = 92; im.save(); bpy.data.images.remove(im); print("pintura", i+1, NUM[i], round(time.time()-t, 1), flush=True)
