"""Pinta o ix.blend: corta a malha na linha entre as cores e troca o material da face. Listras lidas na foto de lado de 12/2018. uso: pinta.py entra.blend sai.blend vistas"""
import bpy,bmesh,sys,os; from mathutils import Vector
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); bpy.ops.wm.open_mainfile(filepath=sys.argv[1])
def mat(n,c,r):
    k=bpy.data.materials.get(n) or bpy.data.materials.new(n); k.use_nodes=True; b=k.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=r; b.inputs['Coat Weight'].default_value=.6; return k
PR,VE,BR=mat('preto_b',(.012,.012,.014),.25),mat('vermelho',(.55,.012,.015),.25),mat('branco',(.72,.72,.72),.25)
ZB,K0,K1=.47,.51,.9; T=[1.70,1.79,1.86,2.00,2.09,2.34,2.42]      # troca de cor ao longo da listra: preto|verm|preto|verm|preto|verm|preto|verm
def t(c): return c.y+(K0*(ZB-c.z) if c.z<ZB else K1*(min(c.z,.74)-ZB))
def cor(c):
    if c.y<1.2 and not(c.z<.125 and c.y>.64): return 0
    if c.z<.125 and .64<c.y and t(c)<T[0]: return 2
    return sum(t(c)>=a for a in T)%2
def pinta(o,bar=False):
    me=o.data; me.materials.clear(); [me.materials.append(m) for m in(PR,VE,BR)]; bm=bmesh.new(); bm.from_mesh(me)
    def corte(co,no,ok):
        g=[f for f in bm.faces if ok(f)]; bmesh.ops.bisect_plane(bm,geom=list({x for f in g for x in(*f.verts,*f.edges,f)}),plane_co=co,plane_no=no,dist=1e-5)
    m=lambda f:f.calc_center_median(); corte((0,0,ZB),(0,0,1),lambda f:1.2<m(f).y<2.9); corte((0,0,.74),(0,0,1),lambda f:1.2<m(f).y<2.9)
    for a in T:
        corte((0,a,ZB),(0,1,-K0),lambda f:m(f).z<ZB and abs(t(m(f))-a)<.12); corte((0,a,ZB),(0,1,K1),lambda f:ZB<=m(f).z<.74 and abs(t(m(f))-a)<.12); corte((0,a-K1*(.74-ZB),.74),(0,1,0),lambda f:m(f).z>=.74 and abs(t(m(f))-a)<.12)
    corte((0,0,.125),(0,0,1),lambda f:.5<m(f).y<1.95 and m(f).z<.2); corte((0,.64,0),(0,1,0),lambda f:m(f).z<.2 and .5<m(f).y<.8)
    if bar: corte((0,1.90,0),(0,1,.25),lambda f:True)
    for f in bm.faces: f.material_index=int(m(f).y+.25*m(f).z>1.90) if bar else cor(m(f)); f.smooth=True
    bm.to_mesh(me); bm.free()
def troca(n,m): o=bpy.data.objects[n]; o.data.materials.clear(); o.data.materials.append(m)
pinta(bpy.data.objects['carroceria'])
o=bpy.data.objects['barbatana']; bpy.context.view_layer.objects.active=o; dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data=me; pinta(o,True); o.data.shade_flat()
for n in('bolha','bandeja','espelho1','espelho-1'): troca(n,PR)
for n in('labio','lamina_borda'): troca(n,VE)
bpy.ops.wm.save_as_mainfile(filepath=sys.argv[2])
import vista; bpy.context.scene.cycles.samples=14; bpy.context.scene.world.node_tree.nodes['Background'].inputs[1].default_value=.8
vista.V['lado2']=((-9,1.35,1.7),(0,1.35,.42),78)
for q in sys.argv[3].split(','): vista.foto(q,f'/home/user/t9/p_{q}.png',800,440)
