"""MCR 71 no jogo: carroceria limpa no Blender (mcr2, mcr3) + rodas, piloto, volante, pedais e espelhos do jogo. carro_mcr.py p3.blend saida.glb saida.blend"""
import sys,os;ent,glb,sai=[os.path.abspath(x) for x in sys.argv[1:4]];R=os.environ.get('ECK','/home/claude/eckertsim')
sys.path.insert(0,R+'/tools/tripo');sys.argv=['x']
import comum as Q,math,bpy,bmesh
from comum import *
from mathutils import Matrix
WB,Y0,Z0=2.333,-1.160,.025;comeca(WB,.44);m=I.mat
with bpy.data.libraries.load(ent) as (a,b): b.objects=list(a.objects)
M=Matrix.Translation((0,I.A,Z0))@Matrix.Rotation(math.pi,4,'Z')@Matrix.Translation((0,-Y0,0));ESP=[]
for o in b.objects:
    if not o or o.type!='MESH': continue
    bpy.context.scene.collection.objects.link(o)
    if o.name.startswith('carroceria'):
        k=bmesh.new();k.from_mesh(o.data);F=[f for f in k.faces if -.03<(c:=f.calc_center_median()).x<.42 and -.56<c.y<-.40 and .30<c.z<.80 and (c.x-.19)**2+(c.z-.55)**2<.18**2 and c.z<.72];print('volante do Tripo',len(F));bmesh.ops.delete(k,geom=F,context='FACES');k.to_mesh(o.data);k.free()
        for cx,cy,z in ((.62,-.73,.60),(-.21,-.80,.66)):
            q=[v.co for v in o.data.vertices if (v.co.x-cx)**2+(v.co.y-cy)**2<.13**2 and v.co.z>z];ESP.append((sum(p.x for p in q)/len(q),max(p.y for p in q),(max(p.z for p in q)+min(p.z for p in q))/2))
    o.data.transform(M@o.matrix_world);o.matrix_world=Matrix()
    if o.name.startswith('lente_'): o.name='vidro_'+o.name
rodas(.285,.300,1.64,1.59,.23,.28,.178,('raios',6),.56)
next(n for n in I.MAT['rim_prata'].node_tree.nodes if n.type=='BSDF_PRINCIPLED').inputs['Base Color'].default_value=(.03,.03,.033,1)
S=.19;piloto((-.655,S,.585),(-1.05,.215),(-1.20,.60),(-1.175,.79),(-.60,.42),(-.22,.27),cor='suit',vol='mrx');pedais(-.20,S,.20);tube('coluna_f',[(-.56,S,.56),(-.30,S,.47)],.018,'dark',16)
print('espelhos',ESP)
for t,(x,y,z) in zip(('L','R'),ESP): espelho(t,(-(y-Y0)-.006,x,z+Z0),(-.97,-.24 if t=='L' else .24,0),.125,.060)
bpy.ops.wm.save_as_mainfile(filepath=sai);grava(glb)
