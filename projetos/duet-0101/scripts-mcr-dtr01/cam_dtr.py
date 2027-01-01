import bpy,sys,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Rr
bpy.ops.wm.open_mainfile(filepath='dtr/p0.blend');m=bpy.data.objects['carro'].data
V=np.empty(len(m.vertices)*3,'f4');m.vertices.foreach_get('co',V);V=V.reshape(-1,3)
L=.981*1.05/800
b=BVHTree.FromObject(bpy.data.objects['carro'],bpy.context.evaluated_depsgraph_get())
def e(px,py): # painel lado
    y=(px-400)*L;z=.1255-(py-250)*L;h=b.ray_cast(Vector((1,y,z)),Vector((-1,0,0)));return tuple(h[0]) if h[0] else None
def f(px,py):
    x=(px-400)*L*.62;z=.1255-(py-250)*L*.62;h=b.ray_cast(Vector((x,-2,z)),Vector((0,1,0)));return tuple(h[0]) if h[0] else None
ey=lambda p:(p-400)*L; ez=lambda p:.1255-(p-250)*L; fx=lambda p:(p-400)*L*.62

pl=[('placaE',(fx(657),ey(718),ez(158))),('placaD',(fx(142),ey(718),ez(158)))]
F1=[('farolE',f(630,278),(728,389)),('farolD',f(188,278),(161,589)),('tomada',f(398,131),(452,240)),(*pl[0],(840,34)),(*pl[1],(205,250)),('bico',f(396,326),(451,578)),('lamD',f(114,405),(105,798))]
F2=[('farolE',f(630,278),(546,476)),('farolD',f(188,278),(220,547)),('tomada',f(398,131),(480,332)),(*pl[0],(828,180)),(*pl[1],(461,262)),('bico',f(396,326),(363,569)),('lamD',f(114,405),(160,667)),('cuboF',(.225,-.2807,.0573),(641,481)),('cuboT',(.225,.3155,.0547),(851,374))]
F1=[q for q in F1 if q[1]];F2=[q for q in F2 if q[1]]
FS=[F1,F2]
def res(p,full=False):
    sy,sz=p[:2];o=[]
    for k,Fz in enumerate(FS):
        r=p[2+k*7:9+k*7];R=Rr.from_rotvec(r[:3]).as_matrix();X=np.array([q[1] for q in Fz],float)*[1,sy,sz];u=np.array([q[2] for q in Fz],float)
        c=X@R.T+[r[3],r[4],np.exp(r[5])];g=np.exp(r[6])*1000;h=c[:,:2]/c[:,2:]*g+[550,425];o.append(h-u)
    return o if full else np.r_[np.concatenate(o).ravel(),(sy-1)*30,(sz-1)*30,(p[8]-1.8)*8,(p[15]-1.8)*8]
def look(d,roll=0,dist=10):
    d=np.array(d,float);d/=np.linalg.norm(d);z=-d;x=np.cross(z,[0,0,1.]);x/=np.linalg.norm(x);y=np.cross(z,x);return Rr.from_euler('z',roll,degrees=True).as_matrix()@np.array([x,y,z])
best=None
for g in (1.5,4):
    p=[1,1]
    for d,rl in (((.45,-1,.35),20),((.75,-1,.4),14)):
        D=g*1000/550;p+=list(Rr.from_matrix(look(d,rl)).as_rotvec())+[0,0,np.log(D),np.log(g)]
    s=least_squares(res,p,loss='soft_l1',f_scale=3,max_nfev=2000,x_scale='jac');print(g,s.cost,s.x.round(3))
    if best is None or s.cost<best.cost: best=s
for Fz,o in zip(FS,res(best.x,True)):
    for q,r in zip(Fz,o): print(q[0],r.round(1))
np.save('dtr/cam.npy',best.x)
