"""perto2.py carro.blend saida.png  az,el,dist,lente,f,l,z ; ... : closes livres em metros"""
import sys,re
src=open('foto.py').read().split("V={'34'")[0]; av=sys.argv; esp=av[3].split(';'); sys.argv=[av[0],av[1],av[2],'x']+av[4:5]; exec(src)
fs=[]
for i,e_ in enumerate(esp):
    az,el,d,f,ff,l,z=map(float,e_.split(',')); a,e=math.radians(az),math.radians(el); alvo=Vector((-l,ff+AX,z)) if (AX:=(0.63 and 0)) or True else 0
    alvo=Vector((-l,P[:,1].max()+ff,z)); co.location=alvo+Vector((-math.sin(a)*math.cos(e),math.cos(a)*math.cos(e),math.sin(e)))*d; c.lens=f; co.rotation_euler=(alvo-co.location).to_track_quat('-Z','Y').to_euler(); s.render.filepath=f'/tmp/p{os.getpid()}-{i}.png'; bpy.ops.render.render(write_still=True); fs.append(s.render.filepath)
from PIL import Image
S=Image.new('RGB',(W*len(fs),H)); [S.paste(Image.open(f).convert('RGB'),(i*W,0)) for i,f in enumerate(fs)]; S.save(out)
