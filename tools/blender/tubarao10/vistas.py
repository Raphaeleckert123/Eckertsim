import sys; A=sys.argv[:]; sys.argv=[A[0],A[1]]
from cmp10 import *
V={'f34':((-3.9,-4.6,1.7),(0,1.25,.42),40),'t34':((4.0,7.0,1.9),(0,1.5,.45),40),'cLado':((3.6,-.3,.75),(.5,1.15,.38),42),'cFrente':((.9,-3.0,.75),(.45,-.3,.33),50),'cTras':((-1.6,5.9,1.15),(-.1,3.0,.48),45),'cCab':((.9,-.6,1.9),(.05,1.45,.72),45),'cTopo':((1.3,4.4,2.2),(.1,2.3,.6),42),'cRoda':((2.6,-.6,.5),(.8,.25,.33),60)}
for q in A[2].split(','):
    p,a,l=V[q]; cam.location=p; cam.rotation_euler=(Vector(a)-Vector(p)).to_track_quat('-Z','Y').to_euler(); cd.lens=l; cd.clip_start=.05; cd.clip_end=200; S.render.resolution_x=800; S.render.resolution_y=450; S.cycles.samples=16; S.render.filepath=f'/home/user/t10/v_{q}.png'; bpy.ops.render.render(write_still=True)
