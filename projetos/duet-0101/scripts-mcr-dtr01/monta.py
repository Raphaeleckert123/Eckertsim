"""Junta a carroceria limpa com rodas do jogo. monta.py mcr|dtr saida.blend"""
import sys;car,out=sys.argv[1:3];PASSO=sys.argv[3] if len(sys.argv)>3 else 'p2'
sys.path[:0]=['/home/claude/eckertsim/tools/tripo','/home/claude/s'];sys.argv=['x']
import comum as Q,math,bpy
from comum import *
CFG={'dtr':dict(WB=2.515,fr=.44,y0=-1.185,z0=.030,rod=(.295,.300,1.58,1.60,.28,.29,.228,('raios',10),.56),cor=(.02,.02,.022),pil=.20),'mcr':dict(WB=2.333,fr=.44,y0=-1.160,z0=.025,rod=(.285,.300,1.64,1.59,.23,.28,.178,('raios',6),.56),cor=(.03,.03,.033))}[car]
comeca(CFG['WB'],CFG['fr'])
arq='/home/claude/w/%s/%s.blend'%(car,PASSO)
with bpy.data.libraries.load(arq) as (a,b): b.objects=[n for n in a.objects if n not in('Camera','Light')]
from mathutils import Matrix
M=Matrix.Translation((0,I.A-0,CFG['z0']))@Matrix.Rotation(math.pi,4,'Z')@Matrix.Translation((0,-CFG['y0'],0))
for o in b.objects:
    if o and o.type=='MESH': bpy.context.scene.collection.objects.link(o);o.data.transform(M@o.matrix_world);o.matrix_world=Matrix()
rodas(*CFG['rod']);k=I.MAT['rim_prata'];next(n for n in k.node_tree.nodes if n.type=='BSDF_PRINCIPLED').inputs['Base Color'].default_value=(*CFG['cor'],1)
if 'pil' in CFG:
    S=CFG['pil'];piloto((-.665,S,.53),(-1.06,.17),(-1.21,.54),(-1.20,.725),(-.62,.40),(-.24,.27),cor='suit',vol='mrx')
bpy.ops.wm.save_as_mainfile(filepath=out);print('ok',len(bpy.data.objects))
