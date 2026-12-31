import numpy as np,sys
D=sys.argv[1]+'/';p=np.load(D+'p.npy').astype(float);F=np.load(D+'f.npy');V=np.stack([p[:,0],-p[:,2],p[:,1]],1);V-=[0,(V[:,1].max()+V[:,1].min())/2,V[:,2].min()];V*=4500;np.savez(D+'cru.npz',P=V,F=F,cl=np.ones(len(V),int));print(V.min(0),V.max(0))
