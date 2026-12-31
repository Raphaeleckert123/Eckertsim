import bpy,sys,math
from mathutils import Vector
src=open('/tmp/shot.py').read().split("import itertools")[0].replace("sys.argv[2]","'x'");exec(src)
[bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o.name in('helmet','headpad')];cam.lens=20;cam.clip_start=.02;s.render.film_transparent=False
for i,(p,t) in enumerate([((.235,.10,.785),(.10,3,.70)),((.6,3.6,1.6),(0,.9,.55))]):
    co.location=p;co.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler();s.render.filepath=f'/tmp/d{i}.png';bpy.ops.render.render(write_still=True)
