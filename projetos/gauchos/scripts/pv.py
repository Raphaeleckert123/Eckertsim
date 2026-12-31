"""pv.py pasta saida vistas.. : junta lataria e chapas do g.npz e chama perto"""
import sys,numpy as np,subprocess
D=sys.argv[1];g=np.load(D+'/g.npz');V,F,cl=g['P'],g['F'],g['cl'].copy();E=float(__import__('os').environ.get('ESC','1.02'))
for k in [k[:-2] for k in g.files if k.endswith('_v')]:
    F=np.r_[F,g[k+'_f']+len(V)];V=np.r_[V,g[k+'_v']];cl=np.r_[cl,np.where(g[k+'_m']==1,0,2)]
np.savez(D+'/pv.npz',V=V/E,F=F,cl=cl);subprocess.run(['python3','perto.py',D+'/pv.npz',sys.argv[2]]+sys.argv[3:],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL) if len(sys.argv)>3 else 0
