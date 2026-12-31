import numpy as np,json,sys
d=sys.argv[1];m=json.load(open(d+'/m.json'))['meta'];P=[];F=[];o=0
for k,q in enumerate(m):
    a=q['pos'];t={5126:'<f4',5123:'<u2',5122:'<i2'}[a['ct']];z=np.dtype(t).itemsize
    b=np.fromfile(f'{d}/m.{k}.pos',np.uint8);s=a['stride'] or 3*z;b=b[:a['n']*s].reshape(a['n'],s)[:,:3*z].copy().view(t).astype(float)
    if a.get('norm'):b/=65535 if t=='<u2' else 32767
    i=q['idx'];u={5125:'<u4',5123:'<u2'}[i['ct']];f=np.fromfile(f'{d}/m.{k}.idx',u)[:i['n']].reshape(-1,3).astype(int)
    P.append(b);F.append(f+o);o+=len(b)
n=json.load(open(d+'/m.json'))['nodes'];print(n);P=np.concatenate(P)
for x in n:
    if 'scale' in x:P=P*x['scale']
    if 'translation' in x:P=P+x['translation']
np.save(d+'/p.npy',P);np.save(d+'/f.npy',np.concatenate(F));print(P.min(0),P.max(0),len(P))
