"""DTR-01 no jogo: carroceria limpa no Blender (dtr0, dtr1, dtr3) + rodas, piloto, volante, pedais e espelhos do jogo. carro_dtr.py p3.blend saida.glb saida.blend"""
import sys,os;ent,glb,sai=[os.path.abspath(x) for x in sys.argv[1:4]];R=os.environ.get('ECK','/home/claude/eckertsim')
sys.path.insert(0,R+'/tools/tripo');sys.argv=['x']
import comum as Q,math,bpy,bmesh
from comum import *
from mathutils import Matrix
WB,Y0,Z0=2.515,-1.185,.030;comeca(WB,.44);m=I.mat
with bpy.data.libraries.load(ent) as (a,b): b.objects=list(a.objects)
M=Matrix.Translation((0,I.A,Z0))@Matrix.Rotation(math.pi,4,'Z')@Matrix.Translation((0,-Y0,0));ESP=[]
for o in b.objects:
    if not o or o.type!='MESH': continue
    bpy.context.scene.collection.objects.link(o)
    if o.name.startswith('carroceria'):
        V=[v.co for v in o.data.vertices if -.80<v.co.y<-.45 and v.co.z>.60 and .52<abs(v.co.x)<.97]
        for s in (1,-1):
            q=[v for v in V if v.x*s>0 and v.y>-.72 and v.z>.63]
            if q: ESP.append((sum(p.x for p in q)/len(q),max(p.y for p in q),(max(p.z for p in q)+min(p.z for p in q))/2))
    o.data.transform(M@o.matrix_world);o.matrix_world=Matrix()
    if o.name.startswith('lente_'): o.name='vidro_'+o.name
rodas(.295,.300,1.58,1.60,.28,.29,.228,('raios',10),.56)
next(n for n in I.MAT['rim_prata'].node_tree.nodes if n.type=='BSDF_PRINCIPLED').inputs['Base Color'].default_value=(.02,.02,.022,1)
S=.20;piloto((-.665,S,.53),(-1.06,.17),(-1.21,.54),(-1.20,.725),(-.62,.40),(-.24,.27),cor='suit',vol='mrx');pedais(-.22,S,.20);tube('coluna_f',[(-.57,S,.50),(-.40,S,.45)],.018,'dark',16)
print('espelhos',ESP)
for t,(x,y,z) in zip(('L','R'),ESP): espelho(t,(-(y-Y0)-.006,x,z+Z0),(-.97,-.24 if t=='L' else .24,0),.130,.055)
bpy.ops.wm.save_as_mainfile(filepath=sai);grava(glb)
