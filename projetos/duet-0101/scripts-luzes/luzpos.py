import json,struct,sys
import numpy as np
def M(n):
    if 'matrix' in n: return np.array(n['matrix']).reshape(4,4).T
    m=np.eye(4); x,y,z,w=n.get('rotation',(0,0,0,1)); m[:3,:3]=np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])*np.array(n.get('scale',(1,1,1))); m[:3,3]=n.get('translation',(0,0,0)); return m
D='/home/claude/eckertsim/game/carros/'
for c in sys.argv[1:]:
    d=c.split(':'); p=f'{D}{d[0]}/{d[-1]}.glb'; b=open(p,'rb').read(); n=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+n]); B=b[28+n:]
    def ac(i):
        a=j['accessors'][i]; v=j['bufferViews'][a['bufferView']]; o=v.get('byteOffset',0)+a.get('byteOffset',0); t={5126:'f4',5125:'u4',5123:'u2',5121:'u1'}[a['componentType']]; k={'VEC3':3,'SCALAR':1,'VEC2':2,'VEC4':4}[a['type']]; return np.frombuffer(B,t,a['count']*k,o).reshape(-1,k)
    al=[]
    def anda(i,m):
        q=j['nodes'][i]; m=m@M(q)
        if 'mesh' in q:
            for r in j['meshes'][q['mesh']]['primitives']:
                P=ac(r['attributes']['POSITION'])@m[:3,:3].T+m[:3,3]; al.append((q.get('name'),j['materials'][r['material']]['name'],P))
        for k in q.get('children',[]): anda(k,m)
    for i in j['scenes'][0]['nodes']: anda(i,np.eye(4))
    A=np.concatenate([x[2] for x in al]); print('##',d[-1],'caixa',A.min(0).round(2),A.max(0).round(2))
    E={}
    for no,mt,P in al:
        mt=mt.split('.')[0]
        if mt in('farol','lampada','lente','farol_capa','refletor','cromo','lanterna','red_light','pisca','lanterna_v','led','lanterna_fundo') and not no.startswith(('wheel','steer','luva','cabine')):
            for s,q in(('E',P[P[:,0]<-.05]),('D',P[P[:,0]>.05]),('m',P[abs(P[:,0])<=.05])):
                if len(q): E.setdefault((mt,s),[]).append(q)
    for k in sorted(E): q=np.concatenate(E[k]); print('  ',*k,q.min(0).round(3),q.max(0).round(3),len(q))
