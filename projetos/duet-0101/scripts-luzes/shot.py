# shot.py glb saida res amostras vista...  vista = az,el,dist,lente,x,y,z (alvo em coord. do blender: x lado, y frente, z alto)
import bpy,sys,math
from mathutils import Vector
a=sys.argv; bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=a[1]); s=bpy.context.scene
w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; nt=w.node_tree; bg=nt.nodes['Background']
tc=nt.nodes.new('ShaderNodeTexCoord'); sp=nt.nodes.new('ShaderNodeSeparateXYZ'); r=nt.nodes.new('ShaderNodeValToRGB'); nt.links.new(tc.outputs['Generated'],sp.inputs[0]); nt.links.new(sp.outputs['Z'],r.inputs[0]); nt.links.new(r.outputs[0],bg.inputs[0])
c=r.color_ramp; c.elements[0].position=.46; c.elements[0].color=(.10,.10,.10,1); c.elements[1].position=.54; c.elements[1].color=(.75,.82,.9,1)
L=bpy.data.lights.new('s','SUN'); L.energy=3; L.angle=.02; lo=bpy.data.objects.new('s',L); lo.rotation_euler=(.75,.35,.4); s.collection.objects.link(lo)
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); s.collection.objects.link(co); s.camera=co; cam.clip_start=.01
W,H=map(int,a[3].split('x')); s.render.engine='CYCLES'; s.cycles.samples=int(a[4]); s.cycles.use_denoising=True; s.cycles.max_bounces=6; s.cycles.transparent_max_bounces=12; s.render.resolution_x=W; s.render.resolution_y=H; s.render.threads_mode='FIXED'; s.render.threads=2; s.view_settings.view_transform='AgX'; s.render.use_persistent_data=True
for i,v in enumerate(a[5:]):
    az,el,d,f,x,y,z=map(float,v.split(',')); az,el=math.radians(az),math.radians(el); t=Vector((x,y,z)); q=Vector((math.cos(el)*math.cos(az),math.cos(el)*math.sin(az),math.sin(el))); cam.lens=f; co.location=t+q*d; co.rotation_euler=(-q).to_track_quat('-Z','Y').to_euler(); s.render.filepath=f'{a[2]}{i}.png'; bpy.ops.render.render(write_still=True)
