import sys; sys.path.insert(0,'/home/claude/eckertsim/tools/luzes')
from glb import Glb; import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components as cc
D='/home/claude/eckertsim/game/carros/'
for car,mt in (('mrx/mrx','red_light'),('mc40/mc40','red_light'),('mc40/mc40_2022','red_light'),('aldee_spyder/aldee_spyder','lanterna'),('aldee_spyder/aldee_spyder','lampada'),('mc40/mc40','lampada'),('mc40/mc40_2022','lampada')):
    g=Glb(D+car+'.glb'); print('##',car,mt)
    for q in g.pecas(lambda n,m:m==mt):
        d=g.le(q);P,F=d['a']['POSITION'],d['f']; _,iv=np.unique(P.round(4),axis=0,return_inverse=True); G=iv.ravel()[F]; n=G.max()+1; c=cc(coo_matrix((np.ones(len(G)*2),(np.r_[G[:,0],G[:,1]],np.r_[G[:,1],G[:,2]])),(n,n)),False)[1][G[:,0]]
        nn=g.j['nodes'][q[0]]; print('  no',nn.get('name'),'prims',[g.nome(p['material']) for p in g.j['meshes'][q[1]]['primitives']][:8],'usos da malha',sum(x.get('mesh')==q[1] for x in g.j['nodes']))
        for k in np.unique(c)[:12]:
            f=F[c==k]; p=P[f].reshape(-1,3)
            if p[:,0].mean()>0 and len(f)>20: print('     ',len(f),p.min(0).round(4),p.max(0).round(4))
