import bpy,sys
W=sys.argv[1]+'/';ESC,SZ=float(sys.argv[2]),float(sys.argv[3]);n=int(sys.argv[4])
from mathutils import Matrix
bpy.ops.wm.open_mainfile(filepath=W+'bruto.blend');o=bpy.data.objects['bruto'];bpy.context.view_layer.objects.active=o
o.data.transform(Matrix.Diagonal((ESC,ESC,ESC*SZ,1)));o.name='carro'
d=o.modifiers.new('d','DECIMATE');d.ratio=n/len(o.data.polygons);bpy.ops.object.modifier_apply(modifier='d');bpy.ops.wm.save_as_mainfile(filepath=W+'p0.blend')
