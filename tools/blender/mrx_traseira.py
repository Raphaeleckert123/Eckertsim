"""Erro da traseira: distancia de 30 pontos lidos nas fotos (28 e 65) ate a superficie do modelo. Uso: python mrx_traseira.py [outro.glb]"""
import bpy, os, sys, numpy as np
from mathutils.bvhtree import BVHTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mrx_cam as K
L=lambda p,l:K.em('lado',p,'l',l); T=lambda p,l:K.em('tqb',p,'l',l)
P28={'topo do casulo, fim (28)':L((1337,288),760),'topo do casulo, meio (28)':L((1315,288),760),'ombro atras da roda (28)':L((1300,310),855),'pe da lanterna (28)':L((1337,335),848),'canto da prateleira (28)':L((1375,337),851),'canto baixo da lateral (28)':L((1375,424),851),
'tomada, apice':(-2132,711,660),'tomada, pe de dentro':(-2118,668,540),'tomada, pe de fora':(-2134,752,534),'suporte, alto':(-3498,106,744),'suporte, meio':(-3357,106,591),'suporte, tras':(-3514,106,601),'suporte, pe':(-3200,106,474),'duto, ponta da frente':(-1865,880,248)}
P65={'labio do conves E':(-3390,640,372),'labio meio':(-3390,126,372),'labio D':(-3390,-633,373),'prateleira E':(-3390,844,436),'prateleira dentro':(-3390,660,425),'casulo dentro, pe':(-3205,588,427),'casulo dentro, alto':(-3205,606,572),'corte da corcova E':(-3065,71,503),'corte da corcova D':(-3065,-100,501),'barbatana':(-3205,138,403),'corcova meio':(-2612,0,610),'crista':(-2583,173,585),'barra':(-3290,510,170),'escape':(-3300,-262,202),'lanterna de fora':(-3225,790,497),'lanterna de dentro':(-3225,654,497)}
def bvh(ob):
    V=[];F=[]
    for o in ob:
        n=len(V); V+=[tuple(o.matrix_world@v.co) for v in o.data.vertices]; F+=[tuple(n+i for i in p.vertices) for p in o.data.polygons]
    return BVHTree.FromPolygons(V,F)
def med(b):
    r={}
    for k,p in {**P28,**P65}.items(): f,l,z=np.array(p,float)/1000; r[k]=b.find_nearest((-l,f+2.76*.58,z))[3]*1000
    return r
bpy.ops.wm.read_factory_settings(use_empty=True)
R=[]
for g in [os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../game/carros/mrx/mrx.glb')]:
    a=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=g); bpy.context.view_layer.update(); R.append(med(bvh([o for o in bpy.data.objects if o not in a and o.type=='MESH'])))
for k in R[0]: print('%-32s %6.0f mm'%(k,R[0][k]))
for S,n in ((P28,'28'),(P65,'65')): print(n,[ (round(float(np.median([r[k] for k in S])),1),round(max(r[k] for k in S))) for r in R])
