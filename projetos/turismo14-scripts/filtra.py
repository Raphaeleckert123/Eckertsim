import sys,ctypes,time,numpy as np
_M=ctypes.CDLL('./malha.so'); p=lambda a:a.ctypes.data_as(ctypes.c_void_p)
def filtra(V,F,A,tr,sig=.10,itn=80,itv=25):
    V=np.ascontiguousarray(V,'f8').copy(); _M.filtra(p(V),p(np.ascontiguousarray(F,'i4')),p(np.ascontiguousarray(A,'i4')),ctypes.c_long(len(V)),ctypes.c_long(len(F)),p(np.ascontiguousarray(tr,'u1')),ctypes.c_double(sig),itn,itv); return V
if __name__=='__main__':
    from vista import mapa,sombra; from PIL import Image
    c=sys.argv[1]; z=np.load(c+'-m0.npz'); t=time.time(); V=filtra(z['V'],z['F'],z['A'],z['tr'],float(sys.argv[2]),int(sys.argv[3])); d=np.linalg.norm(V-z['V'],axis=1); print('t',round(time.time()-t),'mexeu mm',np.percentile(d,[50,95,99.9]).round(2)); np.savez(c+'-m1.npz',V=V.astype('f4'),F=z['F'],A=z['A'],tr=z['tr'])
    S=[]
    for v in (z['V'].astype(float),V):
        S.append(sombra(*mapa(v,z['F'],'lado',1.5,cx=(-500,800,150,1150))[:2],'lado'))
    Image.fromarray(np.hstack(S)).save('x.png')
