import bpy
from mathutils import Matrix
bpy.ops.wm.open_mainfile(filepath='/home/claude/w/dtr/p0.blend');o=bpy.data.objects['carro'];o.data.transform(Matrix.Scale(4.2,4));o.data.materials.clear();g=bpy.data.materials.new('lataria');g.use_nodes=True;b=next(n for n in g.node_tree.nodes if n.type=='BSDF_PRINCIPLED');b.inputs['Base Color'].default_value=(.35,.35,.36,1);b.inputs['Roughness'].default_value=.4;o.data.materials.append(g)
bpy.ops.wm.save_as_mainfile(filepath='/home/claude/w/dtr/m0.blend')
