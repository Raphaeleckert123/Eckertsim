import bpy,sys,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Rr
bpy.ops.wm.open_mainfile(filepath='mcr/bruto.blend');m=bpy.data.objects['bruto'].data
V=np.empty(len(m.vertices)*3,'f4');m.vertices.foreach_get('co',V);V=V.reshape(-1,3)
L=.9808*1.05/800
b=BVHTree.FromObject(bpy.data.objects['bruto'],bpy.context.evaluated_depsgraph_get())
def e(px,py): # painel lado
    y=(px-400)*L;z=.1255-(py-250)*L;h=b.ray_cast(Vector((1,y,z)),Vector((-1,0,0)));return tuple(h[0]) if h[0] else ('falhou e',px,py)
def f(px,py):
    x=(px-400)*L*.62;z=.1255-(py-250)*L*.62;h=b.ray_cast(Vector((x,-2,z)),Vector((0,1,0)));return tuple(h[0]) if h[0] else ('falhou f',px,py)
ey=lambda p:(p-400)*L; ez=lambda p:.1255-(p-250)*L; fx=lambda p:(p-400)*L*.62
F1=[('arco',(fx(464),ey(430),ez(156)),(686,414)),('placa ta',e(714,171),(934,457)),('placa tt',e(776,168),(971,450)),('placa bt',e(774,201),(970,484)),
 ('caixa d',e(180,246),(627,524)),('caixa t',(.222,ey(622),ez(243)),(873,536)),('soleira f',e(237,341),(657,622)),
 ('farol ti',f(614,284),(547,538)),('farol te',f(662,284),(580,541)),('farol bi',f(614,360),(511,599)),('farolD ti',f(186,284),(325,514)),('farolD te',f(138,284),(291,517)),('farolD bi',f(186,360),(300,571))]
F2=[('arco',(fx(464),ey(430),ez(156)),(479,350)),('farolE ti',f(614,284),(567,516)),('farolE te',f(662,284),(611,513)),('farolE bi',f(614,360),(576,589)),('farolD ti',f(186,284),(299,563)),('farolD te',f(138,284),(256,570)),('farolD bi',f(186,360),(304,632)),
 ('placaE t',f(665,112),(615,306)),('placaE b',f(665,199),(621,364)),('placaD t',f(135,112),(285,360)),('placaD b',f(135,199),(290,418))]
for q in F1+F2: print(q)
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
    for d,rl in (((1,-.75,.15),0),((.25,-1,.5),-10)):
        D=g*1000/550;p+=list(Rr.from_matrix(look(d,rl)).as_rotvec())+[0,0,np.log(D),np.log(g)]
    s=least_squares(res,p,loss='soft_l1',f_scale=3,max_nfev=2000,x_scale='jac');print(g,s.cost,s.x.round(3))
    if best is None or s.cost<best.cost: best=s
for Fz,o in zip(FS,res(best.x,True)):
    for q,r in zip(Fz,o): print(q[0],r.round(1))
np.save('mcr/cam.npy',best.x)
print('---- sz fixo')
for szf in (1.,1.04,1.08,1.12,1.16):
    s=least_squares(lambda q:res(np.r_[q[0],szf,q[1:]]),np.delete(best.x,1),loss='soft_l1',f_scale=3,max_nfev=3000,x_scale='jac');o=res(np.r_[s.x[0],szf,s.x[1:]],True)
    print(szf,round(s.cost),'sy',s.x[0].round(3),[abs(a).mean().round(1) for a in o],np.exp(s.x[[7,14]]).round(1))
s=least_squares(lambda q:res(np.r_[1.,1.09,q]),best.x[2:],loss='soft_l1',f_scale=3,max_nfev=3000,x_scale='jac');np.save('mcr/camf.npy',np.r_[1.,1.09,s.x]);print('final',s.cost)
