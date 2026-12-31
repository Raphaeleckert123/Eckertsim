p='/home/user/eck/tools/tripo/carros/ajr_limpa.py';s=open(p).read()
def r(a,b):
    global s
    assert a in s,a[:70];s=s.replace(a,b)
r("np.interp(f_(V), [-1900, -1500, -1185], [74, 96, 112]), 505-l_(V), -1900-f_(V)","np.interp(f_(V), [-2300, -1185], [38, 128]), 505-l_(V), -2300-f_(V)")
open(p,'w').write(s)
p='/home/user/eck/tools/tripo/carros/ajr.py';s=open(p).read()
r("P.append((a, s*l, z0+.017)); Q.append((a+.029, s*l, z1+.002))","P.append((a, s*l, z0+.017)); Q.append((a+.022, s*l, z1+.013))")
r("topo_(a+.029, l)","topo_(a+.022, l)")
r("p[1]+s*w, z+.006)","p[1]+s*w, z+.006+.35*w)")
r("tube('led', [tuple(p+[-.045, 0, 0])","p = np.array([p[0], s*l*E, z*E]); tube('led', [tuple(p+[-.045, 0, 0])")
r(".050, .046, .62)",".050, .041, .70)")
open(p,'w').write(s)
p='/home/user/eck/tools/tripo/comum.py';s=open(p).read()
r(".0205, .0118, .56, .88",".0250, .0140, .56, .88");open(p,'w').write(s)
s=open('gv.py').read()
if 'FOSCO' not in s:
    s=s.replace("s.cycles.samples=","\nif os.environ.get('FOSCO'):\n    for m_ in bpy.data.materials:\n        if m_.use_nodes:\n            for n_ in m_.node_tree.nodes:\n                if n_.type=='BSDF_PRINCIPLED':n_.inputs['Roughness'].default_value=.9;n_.inputs['Coat Weight'].default_value=0;n_.inputs['Specular IOR Level'].default_value=.1\ns.cycles.samples=",1);open('gv.py','w').write(s)
