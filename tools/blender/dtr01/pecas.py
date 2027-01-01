"""Ferramentas de limpeza peca por peca, tudo dentro do Blender. x: esquerda do carro, -y: frente, z: cima, metros."""
import bpy,bmesh,math,numpy as np
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
def mat(n,c=(.4,.4,.4),r=.4,m=0,a=1,v=0.):
    k=bpy.data.materials.get(n) or bpy.data.materials.new(n);k.use_nodes=True;b=next(x for x in k.node_tree.nodes if x.type=='BSDF_PRINCIPLED');b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=m;b.inputs['Alpha'].default_value=a;b.inputs['Coat Weight'].default_value=v
    if a<1:k.surface_render_method='BLENDED'
    return k
def obj(n,V,F,m,liso=True):
    me=bpy.data.meshes.new(n);me.from_pydata([tuple(map(float,v)) for v in V],[],[tuple(map(int,f)) for f in F]);me.validate();o=bpy.data.objects.new(n,me);bpy.context.scene.collection.objects.link(o);me.materials.append(bpy.data.materials.get(m) or mat(m))
    b=bmesh.new();b.from_mesh(me);bmesh.ops.recalc_face_normals(b,faces=b.faces);b.to_mesh(me);b.free()
    if liso: me.shade_smooth();me.set_sharp_from_angle(angle=math.radians(35))
    return o
def bvh(o): return BVHTree.FromObject(o,bpy.context.evaluated_depsgraph_get())
def raio(b,p,d):
    h=b.ray_cast(Vector(p),Vector(d));return h[0]
def apaga(o,cond,tampa=True):
    """Apaga as faces onde cond(centro) e tampa o furo."""
    b=bmesh.new();b.from_mesh(o.data);F=[f for f in b.faces if cond(f.calc_center_median())];n=len(F);bmesh.ops.delete(b,geom=F,context='FACES');bmesh.ops.delete(b,geom=[v for v in b.verts if not v.link_faces],context='VERTS')
    if tampa:
        e=[x for x in b.edges if x.is_boundary];r=bmesh.ops.holes_fill(b,edges=e,sides=0)['faces'];t=bmesh.ops.triangulate(b,faces=r)['faces'];print('apagadas',n,'furos',len(r),'tampa',len(t),'bordas',sum(x.is_boundary for x in b.edges))
    b.to_mesh(o.data);b.free()
def booleana(o,c,op='DIFFERENCE',solver='MANIFOLD'):
    m=o.modifiers.new('b','BOOLEAN');m.operation=op;m.object=c;m.solver=solver;bpy.context.view_layer.objects.active=o;n=len(o.data.polygons);bpy.ops.object.modifier_apply(modifier='b');print('booleana',c.name,n,'->',len(o.data.polygons));bpy.data.objects.remove(c)
def prisma(n,P,y0,ys,m):
    """Prisma do contorno P [(x,z)] vindo de y0 ate ys(x,z)."""
    k=len(P);V=[(x,y0,z) for x,z in P]+[(x,ys(x,z),z) for x,z in P];return obj(n,V,[tuple(range(k)),tuple(range(2*k-1,k-1,-1))]+[(i,(i+1)%k,k+(i+1)%k,k+i) for i in range(k)],m,False)
def arred(P,r,n=5):
    """Cantos arredondados de um contorno 2D."""
    O=[];k=len(P)
    for i in range(k):
        a,b,c=[np.array(P[j%k],float) for j in (i-1,i,i+1)];u=a-b;v=c-b;lu,lv=np.linalg.norm(u),np.linalg.norm(v);q=min(r,lu*.45,lv*.45);p,s=b+u/lu*q,b+v/lv*q
        for t in np.linspace(0,1,n): O.append(tuple((1-t)**2*p+2*t*(1-t)*b+t*t*s))
    return O
def torno(n,P,c,eixo,m,k=40):
    """Gira o perfil P [(raio, avanco)] em volta do eixo."""
    e=Vector(eixo).normalized();u=e.orthogonal().normalized();w=e.cross(u);c=Vector(c);V=[c+e*a+(u*math.cos(2*math.pi*j/k)+w*math.sin(2*math.pi*j/k))*r for r,a in P for j in range(k)];return obj(n,V,[(i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j) for i in range(len(P)-1) for j in range(k)],m)
def lente(n,P,S,m='glass',passo=.008,recuo=0.):
    """Lente: preenche o contorno P (x,z) numa grade e poe y=S(x,z)+recuo."""
    b=bmesh.new();vs=[b.verts.new((x,0,z)) for x,z in P];b.faces.new(vs);bmesh.ops.triangulate(b,faces=b.faces)
    for _ in range(7):
        E=[e for e in b.edges if e.calc_length()>passo*2]
        if not E: break
        bmesh.ops.subdivide_edges(b,edges=E,cuts=1);bmesh.ops.triangulate(b,faces=b.faces)
    for v in b.verts: v.co.y=S(v.co.x,v.co.z)+recuo
    bmesh.ops.recalc_face_normals(b,faces=b.faces)
    if sum(f.normal.y*f.calc_area() for f in b.faces)*(-1)<0: bmesh.ops.reverse_faces(b,faces=b.faces)
    me=bpy.data.meshes.new(n);b.to_mesh(me);b.free();me.shade_smooth();me.materials.append(bpy.data.materials.get(m) or mat(m));o=bpy.data.objects.new(n,me);bpy.context.scene.collection.objects.link(o);return o
def ajusta(b,P,d=(0,1,0),grau=3,y0=-4):
    """Superficie lisa y=S(x,z) ajustada na lataria dentro e em volta do contorno."""
    P=np.array(P);c=P.mean(0);X=[];Y=[]
    for s in (1.18,1.04,1.0,.97):
        for p in np.concatenate([np.linspace(P[i],P[(i+1)%len(P)],4,endpoint=False) for i in range(len(P))]):
            q=c+(p-c)*s;h=raio(b,(q[0],y0,q[1]),d)
            if h: X.append(q-c);Y.append(h.y)
    X=np.array(X)*5;Y=np.array(Y);T=lambda X:np.stack([X[...,0]**i*X[...,1]**j for i in range(grau+1) for j in range(grau+1-i)],-1);w=np.ones(len(Y))
    for _ in range(20): k=np.linalg.lstsq(T(X)*w[:,None],Y*w,rcond=None)[0];r=Y-T(X)@k;w=1/(1+(r/.003)**2)
    print('ajuste mm',np.percentile(abs(r),[50,90]).round(4)*1000);return lambda x,z:float(T((np.array([x,z])-c)*5)@k)

def dentro(P,x,z,folga=0.):
    """Ponto dentro do contorno (com folga para fora)."""
    k=len(P);c=False;j=k-1;dm=9.
    for i in range(k):
        (a,b),(u,v)=P[i],P[j]
        if (b>z)!=(v>z) and x<(u-a)*(z-b)/(v-b)+a: c=not c
        L=(u-a)**2+(v-b)**2;t=max(0,min(1,((x-a)*(u-a)+(z-b)*(v-b))/L)) if L else 0;dm=min(dm,math.hypot(x-a-t*(u-a),z-b-t*(v-b)));j=i
    return c or dm<folga
def pinta(o,cond,m):
    """Troca o material das faces onde cond(centro, normal)."""
    me=o.data;k=me.materials.find(m)
    if k<0: me.materials.append(bpy.data.materials.get(m) or mat(m));k=len(me.materials)-1
    n=0
    for f in me.polygons:
        if cond(f.center,f.normal): f.material_index=k;n+=1
    print('pinta',m,n)
def assenta(o,P,S,borda=.03,alt=.02):
    """Leva a lataria em volta do contorno para a superficie lisa S, com transicao suave: some parafuso e calombo na beira."""
    n=0
    for v in o.data.vertices:
        x,z=v.co.x,v.co.z
        if not dentro(P,x,z,borda): continue
        y=S(x,z)
        if abs(v.co.y-y)>alt: continue
        if dentro(P,x,z,borda*.5): k=1.
        else: k=next((1-i/6 for i in range(1,6) if dentro(P,x,z,borda*(.5+i/12))),0.)
        v.co.y+=(y-v.co.y)*k;n+=1
    o.data.update();print('assenta',n)
def longe(P,x,z):
    """Distancia do ponto ao contorno; 0 dentro."""
    P=np.asarray(P);A=P;B=np.roll(P,-1,0);p=np.array([x,z]);L=((B-A)**2).sum(1);t=np.clip(((p-A)*(B-A)).sum(1)/np.maximum(L,1e-12),0,1);return 0. if dentro(P.tolist(),x,z) else float(np.sqrt((((A+(B-A)*t[:,None])-p)**2).sum(1).min()))
def assenta(o,P,S,borda=.05,alt=.016):
    Q=np.array(P);lo,hi=Q.min(0)-borda,Q.max(0)+borda;n=0
    for v in o.data.vertices:
        x,z=v.co.x,v.co.z
        if not(lo[0]<x<hi[0] and lo[1]<z<hi[1]): continue
        h=v.co.y-S(x,z)
        if abs(h)>alt*1.5: continue
        d=longe(P,x,z)
        if d>=borda: continue
        k=min(1,max(0,(1-d/borda)*1.35));k=k*k*(3-2*k);q=min(1,max(0,(alt*1.5-abs(h))/(alt*.5)));v.co.y-=h*k*q;n+=1
    o.data.update();print('assenta',n)
def nicho(o,P,S,prof,lado,m='farol_corpo'):
    """Abre o nicho da luz (lado -1 frente, 1 tras) e pinta so paredes e fundo."""
    fundo=lambda x,z:S(x,z)-lado*prof;booleana(o,prisma('corte',P,lado*2.4,fundo,m))
    def c(q,n):
        d=(S(q.x,q.z)-q.y)*lado
        return d<prof+.003 and ((d>prof-.003 and dentro(P,q.x,q.z,.001)) or (d>.0004 and abs(n.y)<.55 and dentro(P,q.x,q.z,.0012)))
    lim=np.array(P);lo,hi=lim.min(0)-.01,lim.max(0)+.01;pinta(o,lambda q,n:lo[0]<q.x<hi[0] and lo[1]<q.z<hi[1] and q.y*lado>0 and c(q,n),m)
def friso_luz(n,P,S,lado,r=.0035,m='farol_corpo'):
    """Borracha fina em volta da lente."""
    Q=np.array(P);k=len(Q);V=[];c=Q.mean(0)
    for x,z in Q:
        u=np.array([x,z])-c;u/=np.linalg.norm(u)
        for a in range(8): w=2*math.pi*a/8;e=math.cos(w)*r*1.3;p=(x+u[0]*e,z+u[1]*e);V.append((p[0],S(*p)+lado*(math.sin(w)*r*.7+.0008),p[1]))
    return obj(n,V,[(i*8+a,i*8+(a+1)%8,((i+1)%k)*8+(a+1)%8,((i+1)%k)*8+a) for i in range(k) for a in range(8)],m)
